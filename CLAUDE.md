# 毕业设计：基于深度学习的多模型服务动态调度策略设计与实现

## 基本信息

- **学生**：徐媛媛，学号 20221503，重庆大学（CQU）
- **导师**：见任务书（open/ 目录）
- **题目**：基于深度学习的多模型服务动态调度策略设计与实现
- **方向**：多模型推理服务、GPU 资源调度、LSTM 负载预测、K8s 自动扩缩容

## 代码与文档位置

- **本地文档目录**：`d:/XYY/final/`（本目录）
  - `diary/progress.md` — 完整工作周记（第1-8周），含 v1→v5 实验记录和操作命令
  - `diary/中期.pdf` — 中期答辩 PPT（2026-04-13）
  - `open/` — 任务书 + 开题报告（开题内容与中期有出入，以中期为准）
  - `template/毕设要求.md` — 毕业论文格式规范（重庆大学 2023 年修订）
- **远程实验服务器**：`root@ai-training-cluster-229`
  - Triton/K8s 环境，conda 环境名 `triton-autoscaler`
  - 核心代码目录：`/sdb/TrainingPlatform/ScheduleTest/autoscaler-v5/`
  - 部署 YAML：`/sdb/TrainingPlatform/ScheduleTest/exp_yaml/`
  - K8s namespace：`default`（Triton Deployment）、`monitor`（Prometheus）

## 系统架构

```
Triton Inference Server（多模型推理执行层）
  → Metrics 采集（/metrics 接口，每 5s 拉取）
  → 特征工程（差分计算 QPS、延迟、队列、GPU/CPU 利用率）
  → LSTM 预测模型（多特征输入，预测未来 QPS）
  → 决策引擎（预测值 + 队列强触发 + 全局 GPU 预算约束）
  → Kubernetes API（patch Deployment replicas）
```

### 部署架构
- 每个模型 = 1 个独立 Triton Deployment + Service（单 Pod 单 GPU）
- 模型间通过 K8s Service 的 ClusterIP 隔离
- 本地通过 `kubectl port-forward` 访问各模型 metrics 和推理接口

## 版本演进

| 版本 | 核心能力 | 模型 |
|------|---------|------|
| v1 | MVP：moving average 预测 + K8s 扩缩容 | resnet50 |
| v2 | 离线训练 LSTM + 在线加载 LSTM 预测 | resnet50 |
| v3 | 多特征 LSTM（QPS+延迟+队列+GPU/CPU）+ 队列强触发扩容 | resnet50 |
| v4 | 多模型总控 + 全局 GPU 预算(4副本) + 优先级调度 | resnet50, unet, yolov5s |
| v5 | 大模型替换 + 资源感知调度 + run_id 实验管理 | ViT, EfficientNet-B7, FasterRCNN |

### v5 代码目录结构
```
autoscaler-v5/
├── app.py / app_v5.py          # 在线主循环
├── train.py / train_v5.py      # 离线训练入口
├── collector/                   # Triton metrics 采集 + Prometheus
├── predictor/                   # LSTM 模型、特征工程、推理
├── decision/                    # 决策规则（rules_v4.py 等）
├── executor/                    # K8s scale API
├── storage/                     # CSV 存储、状态管理、runs/ 目录
├── models/                      # 训练好的 .pt / .json 模型文件
├── config/                      # YAML 配置文件
├── utils/                       # 配置加载器
└── analyze_results*.py          # 实验结果分析与绘图
```

## 当前状态（截至 2026-05-03）

### 已完成
- v1→v5 五个版本的完整开发与初步实验
- 中期答辩（2026-04-13）
- 论文题目已确定为：**基于资源感知的多模型推理服务调度策略设计与实现**
- 实验框架完善（新增策略系统 + 消融开关 + 对比实验编排 + 增强负载生成）

### 实验框架（最新）
- **4 种策略**：static（无扩缩容）、threshold（反应式阈值）、moving_average（MA 预测）、lstm（本方法）
- **3 种负载模式**：staircase（阶梯式）、sine（正弦波周期）、burst（随机突发）
- **3 种消融变体**：single_signal（仅 QPS）、no_queue_trigger（无队列触发）、no_gpu_budget（无全局预算）
- 实验编排器：`experiment_runner.py`（自动运行全部 15 轮实验）
- 对比分析：`analyze_comparison.py`（生成论文级对比图表）
- 负载生成器：`exp_yaml/send_multi_model_schedule_experiment.py`（确定性负载，保证跨策略可比）

### 中期评审问题
1. **数据集强度不够**：负载场景变化不够丰富，实验时长偏短
2. **缺少基线对比实验**：没有实现静态扩缩容、阈值法、moving average 等基线方法作为对比

### 待完成
1. 在服务器上运行全部 15 轮实验（对比 12 轮 + 消融 3 轮，约 9 小时）
2. 运行 analyze_comparison.py 生成对比图表
3. 撰写毕业论文（1.5 万字+，理工类 ≥10 篇参考文献，外文 ≥1/3）
4. 完成译文翻译（≥3000 字译文 + 原文）

## 论文结构（按规范）

按 `template/毕设要求.md` 格式：
1. 摘要（中英文，中文 300-500 字）
2. 目录
3. 绪论（研究背景、意义、国内外现状、研究内容与技术路线）
4. 相关技术基础（Triton、K8s、LSTM 等）
5. 系统设计与实现（架构、各模块设计）
6. 实验设计与结果分析（含基线对比实验）
7. 结论与展望
8. 参考文献（≥10 篇，外文 ≥1/3）
9. 附录 + 致谢
附件：任务书、开题报告、译文及原文（单独装订）

## 论文写作时的注意事项

- 字体：中文宋体/黑体，西文 Times New Roman
- 字号：一级标题黑体三号居中，二级黑体小三号居左，三级黑体四号居左，正文宋体小四
- 行距：固定值 20 磅
- 参考文献格式：GB/T 7714-2015 顺序编码制，标点英文半角
- 图片规范：图题在图下（宋体五号），表题在表上，按章编号（图2.1、表3.2）
- 不得使用 logo/商标/品牌名称在图片中

## 协作偏好

- 代码在远程 K8s 服务器上，本地只有文档，操作需 SSH 到远程
- 工作语言：中文（论文）+ 英文（代码/技术术语）
- 实验管理：以 run_id 隔离每次实验，数据存 storage/runs/<run_id>/
- 已有压测脚本：send_multi_model_schedule_v5.py，支持 --preset train（长时采集）和 --preset dev（快速验证）
- 分析工具：analyze_results_v5.py --run-id <id> 生成图表
