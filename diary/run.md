# 实验运行指南（论文实验完整版）

## 前置准备

### 环境
```bash
ssh root@ai-training-cluster-229
conda activate triton-autoscaler
cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v5
```

### 代码更新
将本地修改后的文件同步到服务器：
```
autoscaler-v5/
  app_v5.py              ← 修改（支持 --config 参数 + 策略驱动预测器）
  config/config_v5.yaml  ← 修改（新增 strategy / ablation 字段）
  predictor/baseline.py  ← 修改（新增 static_predict / threshold_predict）
  predictor/predict_main.py ← 修改（新增 static / threshold 分发）
  decision/rules_v4.py   ← 修改（新增策略模式 + 消融开关）
  experiment_runner.py   ← 新建（实验编排器）
  analyze_comparison.py  ← 新建（跨策略对比分析）

exp_yaml/
  send_multi_model_schedule_experiment.py ← 新建（增强负载生成器）
```

---

## 第一阶段：部署与训练

### 1. 部署 Triton 模型
```bash
cd /sdb/TrainingPlatform/ScheduleTest/exp_yaml
kubectl apply -f triton-vit.yaml
kubectl apply -f triton-eb7.yaml
kubectl apply -f triton-fasterrcnn.yaml

# 确认就绪
kubectl get deploy,pod,svc -n default | grep triton
kubectl get pods | grep triton | awk '{print $1}' | xargs kubectl get pod -o wide
```

### 2. 开启端口转发（3 个终端）
```bash
# 终端 A
kubectl port-forward -n default svc/triton-vit 8000:8000 8002:8002

# 终端 B
kubectl port-forward -n default svc/triton-eb7 8010:8000 8012:8002

# 终端 C
kubectl port-forward -n default svc/triton-fasterrcnn 8020:8000 8022:8002
```

### 3. 验证模型
```bash
curl -i localhost:8000/v2/health/ready    # vit
curl -i localhost:8010/v2/health/ready    # eb7
curl -i localhost:8020/v2/health/ready    # fasterrcnn
```

### 4. 收集训练数据
修改 `config/config_v5.yaml` 中 `predictor.default_type: "moving_average"`

```bash
# 终端 D：启动采集
python app_v5.py

# 终端 E：运行训练压测（约 15 分钟）
cd /sdb/TrainingPlatform/ScheduleTest/exp_yaml
python send_multi_model_schedule_v5.py --preset train
```

采集结束后 Ctrl+C 停掉 app_v5.py。记录终端输出的 run_id。

### 5. 训练 LSTM 模型
```bash
cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v5
python train_v5.py --run-id <上一步的run_id> --model-name vit
python train_v5.py --run-id <上一步的run_id> --model-name eb7
python train_v5.py --run-id <上一步的run_id> --model-name fasterrcnn
```

确认 models/ 目录生成了 .pt 文件。

---

## 第二阶段：对比实验（12 轮）

### 自动运行（推荐）
```bash
cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v5

# 先预览
python experiment_runner.py --dry-run --only comparison

# 确认无误后执行（全程约 6 小时）
python experiment_runner.py --only comparison
```

每轮约 30 分钟，按顺序执行：
1. static + staircase
2. static + sine
3. static + burst
4. threshold + staircase
5. threshold + sine
6. threshold + burst
7. moving_average + staircase
8. moving_average + sine
9. moving_average + burst
10. lstm + staircase
11. lstm + sine
12. lstm + burst

### 手动单轮运行（调试用）
```bash
# 1) 修改 config/config_v5.yaml：
#    strategy: "static"    # 改为对应策略
#    （threshold 策略无需模型文件，其他策略需确保 predictor.type 匹配）

# 2) 清理旧状态
rm -f storage/runs/*/models/*/state.json

# 3) 启动 autoscaler
python app_v5.py

# 4) 终端另开，运行负载（约 30 分钟）
cd /sdb/TrainingPlatform/ScheduleTest/exp_yaml
python send_multi_model_schedule_experiment.py --preset staircase

# 5) 压测结束后 Ctrl+C 停 autoscaler
# 6) 记录 run_id
```

---

## 第三阶段：消融实验（3 轮）

```bash
# 自动运行
python experiment_runner.py --only ablation

# 共 3 轮（仅 burst 负载），约 1.5 小时
#   1. lstm + burst + single_signal  （仅 QPS 信号）
#   2. lstm + burst + no_queue_trigger（无队列触发）
#   3. lstm + burst + no_gpu_budget   （无全局预算）
```

### 手动运行消融实验
```bash
# 消融 1：仅 QPS 信号
# config 中设置：strategy: "lstm"
#   ablation.multi_signal_enabled: false
python app_v5.py &
python send_multi_model_schedule_experiment.py --preset burst
# Ctrl+C 停 app

# 消融 2：无队列触发
#   ablation.queue_trigger_enabled: false

# 消融 3：无全局 GPU 预算
#   ablation.gpu_budget_enabled: false
```

---

## 第四阶段：结果分析

### 单轮分析
```bash
python analyze_results_v5.py --run-id <run_id>
# 输出：storage/runs/<run_id>/analysis_output_v4/
```

### 跨策略对比分析（论文核心图表）
```bash
# 使用 manifest（推荐）
python analyze_comparison.py --manifest storage/experiment_manifest.csv

# 或手动指定
python analyze_comparison.py \
  --run-ids <run_id_1> <run_id_2> ... <run_id_N>

# 输出目录：storage/comparison_output/
#   by_load_pattern/    ← 按负载模式分组的对比图
#   aggregate/          ← 全局汇总柱状图
#   ablation/           ← 消融实验对比
#   summary_metrics.csv ← 全部指标汇总表
```

### 输出图表清单（对应论文章节）
```
storage/comparison_output/
├── by_load_pattern/
│   ├── staircase/
│   │   ├── qps_vit.png          ← 4 策略 QPS 对比
│   │   ├── qps_eb7.png
│   │   ├── qps_fasterrcnn.png
│   │   ├── replicas_vit.png     ← 4 策略副本数对比
│   │   ├── replicas_eb7.png
│   │   ├── replicas_fasterrcnn.png
│   │   ├── latency_vit.png      ← 4 策略延迟箱线图
│   │   ├── latency_eb7.png
│   │   ├── latency_fasterrcnn.png
│   │   ├── gpu_vit.png          ← 4 策略 GPU 利用率对比
│   │   ├── gpu_eb7.png
│   │   └── gpu_fasterrcnn.png
│   ├── sine/                    ← 同上结构
│   └── burst/                   ← 同上结构
├── aggregate/
│   ├── avg_latency.png          ← 各策略平均延迟柱状图
│   ├── avg_gpu.png              ← 各策略 GPU 利用率柱状图
│   ├── scaling_ops.png          ← 扩缩容操作次数对比
│   ├── pred_mae.png             ← QPS 预测 MAE 对比
│   └── pred_rmse.png            ← QPS 预测 RMSE 对比
├── ablation/
│   └── ablation_summary.csv     ← 消融实验汇总
└── summary_metrics.csv          ← 全部指标数据表
```

---

## 实验矩阵速查

### 对比实验（4 × 3 = 12）
| 策略 | staircase | sine | burst |
|------|-----------|------|-------|
| static | #1 | #2 | #3 |
| threshold | #4 | #5 | #6 |
| moving_average | #7 | #8 | #9 |
| **LSTM（本方法）** | #10 | #11 | #12 |

### 消融实验（3）
| 变体 | 负载 | 说明 |
|------|------|------|
| single_signal | burst | 仅用 QPS 信号 |
| no_queue_trigger | burst | 关闭队列强触发 |
| no_gpu_budget | burst | 关闭全局预算 |

### 总耗时估算
- 对比实验：12 × 35min ≈ 7 小时
- 消融实验：3 × 35min ≈ 2 小时
- 合计：约 9 小时（建议分两次跑完）

---

## 常见问题

### Q: experiment_runner 中途断了怎么办？
```bash
# 查看 manifest 确定断点
cat storage/experiment_manifest.csv
# 从第 N 个实验续跑
python experiment_runner.py --resume-from <N>
```

### Q: 某轮实验失败如何单独重跑？
```bash
# 手动配置运行，run_id 手动指定确保不被跳过
# 或用 experiment_runner 的 --start-idx 参数
```

### Q: port-forward 断了怎么办？
每轮实验开始前检查 3 个 port-forward 终端是否正常。如果断了重新执行步骤 2。

### Q: 清理所有实验数据重来？
```bash
rm -rf storage/runs/*
rm -f storage/experiment_manifest.csv
```
