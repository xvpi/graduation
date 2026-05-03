# 工作周记

## **工作时间段：第1周**

**一、本周计划及执行情况**

1. 做多模型服务、GPU调度、负载预测相关文献调研：完成
2. 做毕业设计选题问题分析与研究目标细化：完成
3. 做开题报告框架设计与资料整理：完成
4. 做技术路线初步梳理：完成

本周计划完成度：90％

 

**二、实际工作**

1. 针对本周计划1，围绕多模型服务部署、GPU 资源管理、负载预测等方向查阅并整理了相关文献资料，重点阅读了 Triton Inference Server 官方文档、机器学习推理服务部署平台设计类文献以及云计算资源负载预测相关论文，初步了解了多模型推理服务系统的典型架构、监控指标和调度思路。
2. 针对本周计划2，结合课题“基于深度学习的多模型服务动态调度策略设计与实现”，对研究对象进行了初步界定，明确了课题以多模型推理服务为基础，围绕资源利用率提升、调度策略设计与系统实现展开。
3. 针对本周计划3，完成了开题报告整体结构的设计，梳理了研究背景、研究意义、国内外研究现状、研究内容与技术路线等模块，并开始整理参考文献。
4. 针对本周计划4，形成了初步技术路线：以 NVIDIA Triton 为多模型服务底座，采集 GPU 利用率、显存占用、请求量等状态信息，后续结合预测与调度策略开展研究。

 

**三、存在问题**

1. 问题1：相关研究方向较多，推理服务、云调度、GPU 资源管理、负载预测之间交叉较强，当前对课题边界把握还不够清晰。
2. 问题2：文献多为平台设计或算法研究，如何与本人实验环境相结合仍需进一步分析。

 

**四、下周计划**

1. 继续补充多模型服务和 GPU 调度相关文献阅读；
2. 完成开题报告正文初稿撰写；
3. 细化系统功能模块和总体技术路线；
4. 整理中英文参考文献并规范格式。



## **工作时间段：第2周**

**一、本周计划及执行情况**

1. 继续补充多模型服务和 GPU 调度相关文献阅读：完成
2. 完成开题报告正文初稿撰写：完成
3. 细化系统功能模块和总体技术路线：完成
4. 整理中英文参考文献并规范格式：完成

本周计划完成度：95％

 

**二、实际工作**

1. 针对本周计划1，进一步阅读并归纳了多模型服务与 GPU 调度方向的代表性研究，重点整理了多模型部署、推理干扰、资源共享、负载预测等主题的研究思路，为后续设计研究方案打下基础。
2. 针对本周计划2，完成了《开题报告》正文的初稿撰写，明确了研究目标：构建多模型服务环境，采集关键运行指标，设计动态调度机制，并通过实验验证调度效果。
3. 针对本周计划3，细化了系统的初始模块划分，包括多模型服务层、系统监控层、负载预测层、调度决策层和执行控制层，形成了较完整的技术路线图。
4. 针对本周计划4，对参考文献进行了初步筛选和格式统一，整理了中英文文献条目，为后续报告提交和论文撰写做好准备。

 

**三、存在问题**

1. 问题1：开题阶段技术路线偏理想化，默认实验环境为单机单卡，后续实际环境可能与开题时设想不完全一致。
2. 问题2：预测模块与调度模块的耦合方式尚未完全确定，需要在系统搭建后再进一步调整。

 

**四、下周计划**

1. 根据开题报告内容，开始准备实验环境搭建；
2. 了解服务器环境、GPU 资源和容器化部署条件；
3. 学习 Triton Inference Server 的部署方式和模型仓库结构；
4. 规划基准模型的选型与部署顺序。



## **工作时间段：第3周**

**一、本周计划及执行情况**

1. 根据开题报告内容，开始准备实验环境搭建：完成
2. 了解服务器环境、GPU 资源和容器化部署条件：完成
3. 学习 Triton Inference Server 的部署方式和模型仓库结构：完成
4. 规划基准模型的选型与部署顺序：完成

本周计划完成度：90％

 

**二、实际工作**

1. 针对本周计划1，开始进行实验环境摸底，明确后续开发和实验以服务器环境为主，不再采用本地单机环境。
2. 针对本周计划2，初步了解了实验服务器的 GPU 资源情况和 Docker 环境情况，确定后续主要使用带 NVIDIA GPU 的远程服务器进行实验。
3. 针对本周计划3，重点学习了 Triton Inference Server 的基本使用方法，包括模型仓库组织形式、配置文件编写、HTTP/gRPC 服务接口、健康检查接口及指标接口等内容。
4. 针对本周计划4，结合可获得模型资源，初步选择了 ResNet、UNet、YOLO 等作为视觉方向基准模型，为后续构建多模型服务池做准备。

 

**三、存在问题**

1. 问题1：与开题时设想相比，实际服务器资源更复杂，后续系统设计可能需要从“单机单卡”调整为“单机多卡”甚至“K8s 环境下的资源调度”。
2. 问题2：当前只完成了部署资料学习，尚未真正跑通模型服务。

 

**四、下周计划**

1. 完成 Triton 基础环境验证；
2. 部署第一个基准模型并测试服务接口；
3. 继续扩展到多个模型，形成初步多模型服务池；
4. 记录部署中出现的问题并整理配置方法。



## **工作时间段：第4周**

**一、本周计划及执行情况**

1. 完成 Triton 基础环境验证：完成
2. 部署第一个基准模型并测试服务接口：完成
3. 继续扩展到多个模型，形成初步多模型服务池：完成
4. 记录部署中出现的问题并整理配置方法：完成

本周计划完成度：95％

 

**二、实际工作**

1. 完成 Triton 基础环境验证：完成
2. 部署第一个基准模型并测试服务接口：完成
3. 继续扩展到多个模型，形成初步多模型服务池：完成
4. 记录部署中出现的问题并整理配置方法：完成

 

**三、存在问题**

1. 问题1：虽然多模型服务已经跑通，但最初设想中的“动态加载/卸载”在当前模式下受 Triton 启动配置影响，需要调整模型控制模式后才能进一步测试。
2. 问题2：当前模型集合以视觉模型为主，模型规模和异质性仍偏弱，后续可能需要补充更大或不同类型模型。

 

**四、下周计划**

1. 进一步验证多模型服务池的稳定性；
2. 测试 Triton 指标接口，准备后续监控采集；
3. 调研模型干扰与 GPU 资源分配相关文献；
4. 梳理后续调度模块的研究重点。



## **工作时间段：第5周**

**一、本周计划及执行情况**

1. 进一步验证多模型服务池的稳定性：完成
2. 测试 Triton 指标接口，准备后续监控采集：完成
3. 调研模型干扰与 GPU 资源分配相关文献：完成
4. 梳理后续调度模块的研究重点：完成

本周计划完成度：90％

 

**二、实际工作**

1. 针对本周计划 1，完成多模型服务部署与基础功能验证，确保 ResNet50、UNet、YOLOv5s 可正常加载与推理。
2. 针对本周计划 2，完成 Triton /metrics 接口测试，确认可采集推理请求、延迟、队列、GPU 利用率等指标。
3. 针对本周计划 3，继续阅读负载预测、自动扩缩容、GPU 资源调度相关文献，明确系统设计思路。
4. 针对本周计划 4，完成整体系统模块梳理，确定采集层、预测层、决策层、执行层的分工与交互方式。

 

**三、存在问题**

1. 尚未开始编写监控采集脚本，数据采集流程未落地。
2. 预测模型（LSTM）仅停留在方案设计，未进行代码实现。
3. 多模型协同调度策略仍在构思阶段，未形成具体方案。

 

**四、下周计划**

1. 开始编写 Triton 指标采集与存储模块；
2. 完成时序数据特征工程设计；
3. 初步搭建 LSTM 预测模型框架；
4. 设计自动扩缩容决策规则。
5. 



## **工作时间段：第6周**

**一、本周计划及执行情况**

1. 完成 Triton 指标采集模块开发：部分完成
2. 设计时序数据特征工程与存储结构：完成
3. 搭建 LSTM 预测模型基础框架：部分完成
4. 设计扩缩容决策规则：基本完成

本周计划完成度：85％

 

**二、实际工作**

1. 针对本周计划 1，完成指标采集接口调试，但尚未实现稳定定时采集与存储。
2. 针对本周计划 2，完成 QPS、延迟、队列时间等特征计算逻辑设计，确定 CSV 存储格式。
3. 针对本周计划 3，完成 LSTM 模型结构定义，但未开展训练与在线推理测试。
4. 针对本周计划 4，完成基于阈值与预测值的扩缩容规则设计。

 

**三、存在问题**

1. 采集模块稳定性不足，容易出现数据丢失。
2. LSTM 模型未训练，无法验证预测效果。
3. 尚未接入 Kubernetes API，扩缩容无法实际执行。

 

**四、下周计划**

1. 完善指标采集与存储功能
2. 开展 LSTM 模型训练与测试
3. 实现 K8s 自动扩缩容接口
4. 进行系统模块整合联调，完成 v4 多模型版本



## **工作时间段：第7周**

**一、本周计划及执行情况**

1. 完善指标采集与存储功能：完成
2. 开展 LSTM 模型训练与测试：完成
3. 实现 K8s 自动扩缩容接口：完成
4. 进行系统模块整合联调，完成 v4 多模型版本：完成

本周计划完成度：95％

 

**二、实际工作**

1. 针对本周计划 1，完成 Triton 指标定时采集、CSV 存储、run_id 实验目录隔离，确保数据不混淆。
2. 针对本周计划 2，完成时序数据构造与 LSTM 模型训练，实现在线加载与 QPS 预测。
3. 针对本周计划 3，完成 Kubernetes API 接入，实现 Deployment 自动扩缩容执行。
4. 针对本周计划 4，完成模块整合，开发并跑通v4 多模型智能扩缩容系统，支持多模型并行监控、全局 GPU 预算、优先级调度，并开始设计 v5 升级方案。

 

**三、存在问题**

1. 轻量级模型导致 GPU 利用率偏低，扩缩容信号不够明显。
2. 决策逻辑仅依赖预测 QPS，对队列延迟不敏感。
3. LSTM 仅使用单特征输入，预测精度仍有提升空间。

 

**四、下周计划**

1. 完成 v5 版本升级：多特征 LSTM + 队列驱动扩容策略；
2. 替换更大模型，优化 Triton 动态批处理配置；
3. 开展高负载压测，采集完整实验数据；
4. 绘制实验图表，整理中期检查成果。



## **工作时间段：第****8****周**

**一、本周计划及执行情况**

1. 完成 v5 资源感知型扩缩容系统开发：完成
2. 完成大模型部署与高负载压测：完成
3. 开展对比实验并分析结果：部分完成
4. 整理中期汇报材料，梳理系统成果：完成

本周计划完成度：90％

 

**二、实际工作**

1. 针对本周计划 1，完成v5 版本开发，升级为多特征 LSTM（QPS + 延迟 + 队列 + GPU/CPU），加入队列强触发扩容机制，调度更灵敏。
2. 针对本周计划 2，部署更大规模模型，优化 Triton 配置，显著提升 GPU 利用率与实验压力。
3. 针对本周计划 3，设计多组负载场景实验，完成数据采集、图表绘制与效果分析。
4. 针对本周计划 4，整理 v4→v5 系统演进、核心功能、实验结果，完成中期检查全部汇报材料。

 

**三、存在问题**

1. 部分实验数据需进一步清洗与对比；
2. 论文实验章节仍需完善细节；
3. 全局资源硬约束回收机制可继续优化。

 

**四、下周计划**

1. 完善论文系统设计与实验章节；
2. 补充消融实验与对比实验数据；
3. 优化系统稳定性与日志输出；
4. 推进论文整体撰写与定稿准备。



# 

# 一、进度1记录

4.13 19：00 下周一（13号）晚上7：00在DS1408中期检查，请准备好除开题报告和译文以外的工作汇报。收到请回复

 

239

![img](D:\XYY\final\diary\assets\wps1.jpg)![img](D:\XYY\final\diary\assets\wps2.jpg) 

conda activate triton

 

docker run --gpus device=0 -p 8000:8000 -p 8001:8001 -p 8002:8002 \

 -v /home/triton/triton_model:/models \

 --name triton-test \

 nvcr.io/nvidia/tritonserver:23.11-py3 \

 tritonserver --model-repository=/models

 

curl -i localhost:8000/v2/health/ready

 

## ***\*第一推荐\****

**基于资源感知的多模型推理服务调度策略设计与实现**

最稳，最贴合你现在进度。

## ***\*第二推荐\****

**面向服务质量保障的多模型推理服务资源管理机制设计与实现**

更实际，也更像系统论文。

## ***\*第三推荐\****

**面向冷启动开销优化的多模型推理服务管理机制设计与实现**

[基于算网状态感知的多集群GPU算力资源调度平台设计与实现](https://www.joconline.com.cn/zh/article/doi/10.11959/j.issn.1000-436x.2025189/)

 

Kubernetes（资源调度）
↑
调度器（你写的核心逻辑：预测 + 决策）
↑
监控 + 预测（LSTM/TCN）
↑
Triton（执行层，多模型推理）

 

1. 收集指标（Prometheus / Triton metrics）
2. 预测未来负载（LSTM/TCN）
3. 做决策：

  \- 是否扩容 Pod？

  \- 是否缩容？

  \- 是否切换 GPU 类型？（不做）

  \- 是否预热模型？

4. 调用 K8s API：

  \- scale deployment

  \- 修改 node affinity

5. 调用 Triton API（可选）：

  \- load/unload model

 

 

0412

ctr -n k8s.io images import /sdb/TrainingPlatform/ScheduleTest/tritonserver_25.03-py3.tar

crictl images | grep tritonserver

ls -lah /sdb/TrainingPlatform/ScheduleTest/triton_model

kubectl delete pod triton-test-237

kubectl apply -f triton-pod-229.yaml

kubectl get pod triton-test-229 -o wide -w

kubectl logs -f triton-test-229

![img](D:\XYY\final\diary\assets\wps3.jpg) 

![img](D:\XYY\final\diary\assets\wps4.jpg) 

curl -X POST localhost:8000/v2/repository/index

curl -i localhost:8000/v2/models/resnet50/ready

curl -i localhost:8000/v2/models/unet/ready

curl -i localhost:8000/v2/models/yolov5s/ready

curl localhost:8000/v2/models/resnet50

curl localhost:8002/metrics | head -n 30

(base) root@ai-training-cluster-229:~# curl -X POST localhost:8000/v2/repository/index

[{"name":"resnet50","version":"1","state":"READY"},{"name":"unet","version":"1","state":"READY"},{"name":"yolov5s","version":"1","state":"READY"}]

(base) root@ai-training-cluster-229:~# curl -X POST localhost:8000/v2/repository/index  

curl -X POST localhost:8000/v2/repository/index

[{"name":"resnet50","version":"1","state":"READY"},{"name":"unet","version":"1","state":"READY"},{"name":"yolov5s","version":"1","state":"READY"}](base) root@ai-training-cluster-229:~# 

![img](D:\XYY\final\diary\assets\wps5.jpg) 

![img](D:\XYY\final\diary\assets\wps6.jpg) 

 

![img](D:\XYY\final\diary\assets\wps7.png) 

![img](D:\XYY\final\diary\assets\wps8.png) 

autoscaler-v1/
├── collector/
│ ├── prometheus_client.py
│ ├── triton_metrics_parser.py
│ └── collector_main.py
├── predictor/
│ ├── baseline.py
│ ├── lstm_model.py
│ ├── preprocess.py
│ └── predict_main.py
├── decision/
│ ├── rules.py
│ └── decision_main.py
├── executor/
│ ├── k8s_scale.py
│ └── executor_main.py
├── storage/
│ ├── metrics.csv
│ └── actions.log
├── config/
│ └── config.yaml
└── app.py

 

(base) root@ai-training-cluster-229:~# kubectl get svc -n monitor | grep -i prometheus

prometheus-grafana             NodePort   10.150.33.226  <none>     80:30903/TCP         144d

prometheus-kube-prometheus-alertmanager  NodePort   10.150.45.239  <none>     9093:30902/TCP        144d

prometheus-kube-prometheus-operator    NodePort   10.150.38.185  <none>     443:30900/TCP         144d

prometheus-kube-prometheus-prometheus   NodePort   10.150.60.129  <none>     9090:30901/TCP        144d

prometheus-kube-state-metrics       ClusterIP  10.150.40.250  <none>     8080/TCP           144d

prometheus-operated            ClusterIP  None       <none>     9090/TCP           144d

prometheus-prometheus-node-exporter    ClusterIP  10.150.40.22   <none>     9100/TCP           144d

 

## ***\*Prometheus\*******\*第一步\****

开一个新终端，执行：

kubectl port-forward -n monitor svc/prometheus-kube-prometheus-prometheus 9090:9090

 

Triton:

kubectl port-forward -n default pod/triton-test-229 8002:8002

如果成功，你会看到类似：

Forwarding from 127.0.0.1:9090 -> 9090
Forwarding from [::1]:9090 -> 9090

这个窗口先别关。

## ***\*第二步\****

另开一个终端，执行：

curl http://localhost:9090/-/healthy

## ***\*第三步\****

再试最基础查询：

curl "http://localhost:9090/api/v1/query?query=up"

 

你这周只做这个：

### ***\*资源层\****

· 3 个 Triton Deployment 

· 3 个 Service 

### ***\*数据层\****

· 每 5 秒采 1 次 metrics 

· 存 CSV 

### ***\*算法层\****

· moving average predictor 

### ***\*决策层\****

· predicted_qps -> target_replicas 

### ***\*执行层\****

· patch Deployment replicas

 

 

 

 

 

 

 

(base) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# kubectl get deploy,pod,svc -n default | grep triton-resnet50

deployment.apps/triton-resnet50  1/1   1       1      5m50s

pod/triton-resnet50-85b5dd67fb-656ws  1/1   Running   0      22s

service/triton-resnet50  ClusterIP  10.150.39.86  <none>     8000/TCP,8001/TCP,8002/TCP  5m50s

(base) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# curl -s http://localhost:8002/metrics | grep resnet50

nv_inference_request_success{model="resnet50",version="1"} 0

nv_inference_request_failure{model="resnet50",reason="OTHER",version="1"} 0

nv_inference_request_failure{model="resnet50",reason="BACKEND",version="1"} 0

nv_inference_request_failure{model="resnet50",reason="CANCELED",version="1"} 0

nv_inference_request_failure{model="resnet50",reason="REJECTED",version="1"} 0

nv_inference_count{model="resnet50",version="1"} 0

nv_inference_exec_count{model="resnet50",version="1"} 0

nv_inference_request_duration_us{model="resnet50",version="1"} 0

nv_inference_queue_duration_us{model="resnet50",version="1"} 0

nv_inference_compute_input_duration_us{model="resnet50",version="1"} 0

nv_inference_compute_infer_duration_us{model="resnet50",version="1"} 0

nv_inference_compute_output_duration_us{model="resnet50",version="1"} 0

nv_inference_pending_request_count{model="resnet50",version="1"} 0

nv_model_load_duration_secs{model="resnet50",version="1"} 1.436577948

(base) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# curl -i localhost:8000/v2/models/resnet50/ready

HTTP/1.1 200 OK

Content-Length: 0

Content-Type: text/plain

 

(base) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# curl -i localhost:8000/v2/health/ready

HTTP/1.1 200 OK

Content-Length: 0

Content-Type: text/plain

 

MVP :

 

 

压力测试：

root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# python send_resnet50.py

转发triton参数

(base) root@ai-training-cluster-229:~# kubectl port-forward -n default svc/triton-resnet50 8000:8000 8002:8002

Forwarding from 127.0.0.1:8000 -> 8000

Forwarding from [::1]:8000 -> 8000

Forwarding from 127.0.0.1:8002 -> 8002

Forwarding from [::1]:8002 -> 8002

Handling connection for 8000

Handling connection for 8002

转发pro:

(base) root@ai-training-cluster-229:~# kubectl port-forward -n monitor svc/prometheus-kube-prometheus-prometheus 9090:9090

Forwarding from 127.0.0.1:9090 -> 9090

Forwarding from [::1]:9090 -> 9090

 

运行：

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/autoscaler-v1# python app.py

Autoscaler V1 started.

[NOOP] current=1 target=1 predicted_qps=0.00 reason=target_equals_current

[SCALE] action=scale_out current=1 target=3 predicted_qps=3.80

[NOOP] current=3 target=3 predicted_qps=3.70 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.73 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.73 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.80 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.80 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.73 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.73 reason=target_equals_current

[NOOP] current=3 target=3 predicted_qps=3.73 reason=target_equals_current

 

![img](D:\XYY\final\diary\assets\wps9.jpg) 

## ***\*步骤 1：进入项目目录\****

cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v1
conda activate triton-autoscaler

## ***\*步骤 2：清理旧数据\****

避免旧 CSV 和状态影响当前实验：

rm -f storage/metrics.csv
rm -f storage/actions.log
rm -f storage/state.json

## ***\*步骤 3：开启 Triton 端口转发\****

终端 A：

kubectl port-forward -n default svc/triton-resnet50 8000:8000 8002:8002

这个终端必须一直开着。

## ***\*步骤 4：确认 Triton 正常\****

终端 B：

curl -i localhost:8000/v2/health/ready
curl -s localhost:8002/metrics | grep resnet50

## ***\*步骤 5：准备请求输入\****

你已经查出来 resnet50 的输入配置是：

· name: x 

· datatype: FP32 

· shape: [1,3,224,224] 

所以先生成输入 JSON：

python - <<'PY'
import json
payload = {
  "inputs": [
    {
      "name": "x",
      "shape": [1, 3, 224, 224],
      "datatype": "FP32",
      "data": [0.0] * (1 * 3 * 224 * 224)
    }
  ]
}
with open("input_resnet50.json", "w") as f:
  json.dump(payload, f)
print("wrote input_resnet50.json")
PY

## ***\*步骤 6：手工验证一次推理\****

curl -s -X POST localhost:8000/v2/models/resnet50/infer \
 -H "Content-Type: application/json" \
 -d @input_resnet50.json

然后看计数是否增长：

curl -s localhost:8002/metrics | grep 'nv_inference_request_success{model="resnet50"'

## ***\*步骤 7：启动 autoscaler\****

终端 C：

python app.py

正常启动时，会先打印：

Autoscaler V1 started.

## ***\*步骤 8：持续发请求\****

终端 D，创建 send_resnet50.py 后运行：

import time
import requests

URL = "http://localhost:8000/v2/models/resnet50/infer"

payload = {
  "inputs": [
    {
      "name": "x",
      "shape": [1, 3, 224, 224],
      "datatype": "FP32",
      "data": [0.0] * (1 * 3 * 224 * 224)
    }
  ]
}

while True:
  try:
    r = requests.post(URL, json=payload, timeout=30)
    print(r.status_code)
  except Exception as e:
    print("ERROR:", e)
  time.sleep(0.2)

运行：

python send_resnet50.py

## ***\*步骤 9：观察 autoscaler 输出\****

你应该能看到类似：

[NOOP] current=1 target=1 predicted_qps=0.00 reason=target_equals_current
[SCALE] action=scale_out current=1 target=3 predicted_qps=3.80
[NOOP] current=3 target=3 predicted_qps=3.73 reason=target_equals_current

这表示：

· 初始无历史数据，不扩容 

· 有了请求后，预测 qps 上升 

· 算出目标副本数 3 

· 成功扩容到 3 

· 之后维持稳定 

## ***\*步骤 10：检查副本变化\****

终端 E：

kubectl get deploy,pod -n default | grep triton-resnet50



------



# ***\*六、MVP 运行过程中看什么\****

## ***\*1. 看 Triton 请求计数\****

watch -n 2 "curl -s http://localhost:8002/metrics | grep 'nv_inference_request_success{model=\"resnet50\"}'"

## ***\*2. 看采样 CSV\****

tail -n 5 storage/metrics.csv

CSV 里应该出现这些字段：

· request_success_total 

· request_duration_us_total 

· queue_duration_us_total 

· gpu_util 

· cpu_util 

· replicas 

## ***\*3. 看动作日志\****

tail -n 20 storage/actions.log

会记录：

· 当前 metrics 

· predicted_qps 

· current_replicas 

· target_replicas 

· action 



------



# ***\*七、这个 MVP 目前做到了什么\****

这个 MVP 现在已经完成：

· 基于 Triton /metrics 的真实采集 

· 基于累计 counter 差分计算 qps / 平均延迟 

· 基于 moving average 的短期预测 

· 基于预测值的 Deployment 扩容决策 

· 基于 Kubernetes API 的真实副本调整 

也就是说，你已经有了一个**最小可运行的预测式扩缩容系统**。核心主程序、决策规则、配置和执行器都已经接起来了。



------



# ***\*八、当前 MVP 的边界\****

现在这版还没做这些：

· 没上 LSTM 

· 没做超参数优化 

· 没做 GPU 类型切换 

· 没做 Triton load/unload 

· 没做多模型联动 

· 没做 Prometheus 抓 Triton metrics 

但这不影响它作为第一版系统验证。



------



# ***\*九、下一步应该做什么\****

我建议你下一步不要再扩代码范围，先做两件事：

## ***\*1. 做一组最基本实验\****

至少记录两组：

### ***\*组 A：固定 1 副本\****

关闭 autoscaler，只持续打请求，记录：

· qps 

· avg_latency_ms 

· pending_request_count 

### ***\*组 B：开启 autoscaler\****

同样流量下，记录：

· qps 

· replicas 

· avg_latency_ms 

· pending_request_count 

这样你就已经能做出第一张对比图了。

## ***\*2. 测真实\**** safe_capacity_per_pod

你现在 safe_capacity_per_pod: 2.0 只是为了让扩容容易触发。
下一步应该固定 1 个 Pod，逐步加压，测出在你 SLA 下单 Pod 的真实承载能力，再把配置改成真实值。

#  进度二记录

# ***\*一、清理：\****

## ***\*1. 停掉本地 autoscaler 和压测脚本\****

如果你当前终端里在跑：

· python app.py 

· python send_resnet50.py 

直接在对应终端按：

Ctrl + C

如果你不确定还有没有残留进程，查一下：

ps -ef | grep -E "python app.py|send_resnet50.py|send_resnet50_burst.py" | grep -v grep

有的话杀掉：

pkill -f "python app.py"
pkill -f "send_resnet50.py"
pkill -f "send_resnet50_burst.py"

## ***\*2. 停掉 port-forward\****

如果你有终端在跑：

kubectl port-forward -n default svc/triton-resnet50 8000:8000 8002:8002

也直接 Ctrl + C。

如果忘了哪个终端在跑，可以查：

ps -ef | grep "kubectl port-forward" | grep -v grep

杀掉：

pkill -f "kubectl port-forward"

## ***\*3. 删除当前 Triton 实验资源\****

删除 resnet50 这一套：

kubectl delete deployment triton-resnet50 -n default
kubectl delete svc triton-resnet50 -n default

确认：

kubectl get deploy,pod,svc -n default | grep triton

如果后面你还建过 triton-unet、triton-yolov5s，也一并删掉：

kubectl delete deployment triton-unet -n default --ignore-not-found
kubectl delete svc triton-unet -n default --ignore-not-found

kubectl delete deployment triton-yolov5s -n default --ignore-not-found
kubectl delete svc triton-yolov5s -n default --ignore-not-found

 

kubectl delete deployment triton-eb7 -n default --ignore-not-found
kubectl delete svc triton-eb7 -n default --ignore-not-found

kubectl delete deployment triton-vit -n default --ignore-not-found
kubectl delete svc triton-vit -n default --ignore-not-found

kubectl delete deployment triton-fasterrcnn -n default --ignore-not-found
kubectl delete svc triton-fasterrcnn -n default --ignore-not-found

## ***\*4. 清理本地实验数据\****

旧 CSV 和状态最好也清掉，避免污染新实验：

cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v1
rm -f storage/metrics.csv storage/actions.log storage/state.json

 

### ***\*1. 查看所有命名空间（推荐）\****

bash

运行

kubectl get pods -A | grep triton

· -A：查看***\*所有命名空间\****的 Pod

· | grep triton：过滤出名称含 triton 的行

### ***\*2. 查看指定命名空间\****

bash

运行

kubectl get pods -n your-namespace | grep triton

#  

# ***\*一\*******\*键删除所有含 triton 的 Pod（所有命名空间）\****

bash

运行

kubectl get pods -A -o name | grep triton | xargs kubectl delete

# ***\*二、V2版本\****

因为你的 MVP 已经证明最关键的工程闭环是通的：

· Triton 服务能跑 

· metrics 能采 

· K8s scale 能执行 

· 自动扩容逻辑能触发

**算法接入版完整系统**
也就是：

1. 指标采集 
2. 负载样本构建 
3. 预测模型训练 / 加载 
4. 在线预测 
5. 决策 
6. 执行扩缩容 

### ***\*先暂时不做\****

· 复杂对比实验 

· 多种算法横向比较 

· 论文里的大规模消融 

· GPU 类型切换 

· 多模型联合优化

## ***\*第一层：离线训练层\****

这层负责：

· 从 Triton metrics / CSV 读取历史数据 

· 做样本预处理 

· 训练预测模型 

· 保存模型文件 

输出：

· 一个训练好的预测器模型 

## ***\*第二层：在线控制层\****

这层负责：

· 实时采样 

· 读取最近窗口 

· 调用训练好的模型预测未来 qps 

· 根据预测结果计算目标副本数 

· 调用 K8s API scale 

输出：

· 实时扩缩容动作

autoscaler-v2/

├── app.py            # 在线主循环

├── train.py           # 离线训练入口

├── collector/

├── predictor/

│  ├── baseline.py

│  ├── feature_engineering.py

│  ├── dataset.py

│  ├── lstm_model.py

│  ├── inference.py

│  └── model_io.py

├── decision/

├── executor/

├── storage/

├── utils/

├── models/

│  └── resnet50_lstm.pt

└── config/

└── config.yaml

 

建议不要在 autoscaler-v1 上直接改，单独复制一份。

cd /sdb/TrainingPlatform/ScheduleTest
cp -r autoscaler-v1 autoscaler-v2
cd autoscaler-v2

然后清理 v1 里遗留的运行数据：

rm -f storage/metrics.csv storage/actions.log storage/state.json
mkdir -p models



------



三、autoscaler-v2 的目标

你说“先不考虑对比试验，要加入算法跑通逻辑”，那我建议 v2 的目标定成：

**离线训练 LSTM → 在线加载 LSTM → 用 LSTM 预测 qps → 触发扩缩容**

也就是：

 

Triton /metrics
-> CSV
-> 差分特征
-> LSTM训练(train.py)
-> 保存模型(models/resnet50_lstm.pt)
-> 在线预测(app.py)
-> 决策
-> scale deployment

 

# ***\*三 采样\****

## ***\*第 1 步：确认 Triton 服务在跑\****

如果你前面删掉了，就重新部署：

kubectl apply -f triton-resnet50.yaml

确认：

kubectl get deploy,pod,svc -n default | grep triton-resnet50

你要看到类似：

· deployment 1/1 

· pod Running 

· service 正常 



------



## ***\*第 2 步：清理旧数据\****

进入 v2 根目录：

cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v2

清掉旧 CSV：

rm -f storage/metrics.csv
rm -f storage/actions.log
rm -f storage/state.json



------



## ***\*第 3 步：确认\**** config.yaml ***\*处于“只采集不扩容”状态\****

临时改成：

app:
 loop_interval_seconds: 5
 metrics_history_size: 50

triton:
 metrics_url: "http://localhost:8002/metrics"
 model_name: "resnet50"

scaling:
 namespace: "default"
 deployment_name: "triton-resnet50"
 min_replicas: 1
 max_replicas: 1
 safe_capacity_per_pod: 1000.0
 safety_factor: 1.0
 cooldown_seconds: 60
 scale_in_consecutive_low_windows: 3

storage:
 metrics_csv_path: "storage/metrics.csv"
 actions_log_path: "storage/actions.log"

predictor:
 type: "moving_average"
 moving_average_window: 3

model:
 model_path: "models/resnet50_lstm.pt"
 sequence_length: 12
 hidden_size: 32
 num_layers: 1

training:
 learning_rate: 0.001
 epochs: 20
 batch_size: 16

### ***\*为什么这里先不用\**** lstm

因为你现在还没训练出模型文件：

· models/resnet50_lstm.pt 

· models/resnet50_lstm.json 

所以采集阶段先保持：

predictor:
 type: "moving_average"

但因为 min_replicas=max_replicas=1，它不会真的扩容。



------



## ***\*第 4 步：开启 port-forward\****

终端 A：

kubectl port-forward -n default svc/triton-resnet50 8000:8000 8002:8002

这个终端要一直保持。



------



## ***\*第 5 步：启动采集主程序\****

终端 B：

conda activate triton-autoscaler
cd /sdb/TrainingPlatform/ScheduleTest/autoscaler-v2
python app.py

你会看到类似：

Autoscaler V1 started.
[NOOP] current=1 target=1 predicted_qps=...

这里虽然会打印预测，但由于副本锁死，不会真正扩缩容。



------



五、关键：怎么制造“几百个时间点”的负载

如果你一直用固定速率打请求，LSTM 训练效果会很差。
你需要的是**有变化的时间序列**。

所以不要只跑一个固定速率脚本。
建议做成 **分阶段负载**。



------



## ***\*推荐的负载计划（30 分钟）\****

每段负载持续一段时间，让时间序列里有“低、中、高、突发、回落”。

### ***\*方案\****

| ***\*阶段\**** | ***\*时长\**** | ***\*频率建议\**** |
| -------------- | -------------- | ------------------ |
| 阶段 1         | 5 分钟         | 低负载             |
| 阶段 2         | 5 分钟         | 中负载             |
| 阶段 3         | 5 分钟         | 高负载             |
| 阶段 4         | 3 分钟         | 突发高负载         |
| 阶段 5         | 5 分钟         | 回落到中负载       |
| 阶段 6         | 5 分钟         | 低负载             |
| 阶段 7         | 2 分钟         | 空闲或很低负载     |

这样总共 30 分钟左右，约 360 个点。



------



六、推荐你直接用“分阶段压测脚本”

你已经有 input_resnet50.json 的话，最稳的是用 Python 控速。

创建文件：

## send_resnet50_schedule.py

import time
import requests
import concurrent.futures

URL = "http://localhost:8000/v2/models/resnet50/infer"

payload = {
  "inputs": [
    {
      "name": "x",
      "shape": [1, 3, 224, 224],
      "datatype": "FP32",
      "data": [0.0] * (1 * 3 * 224 * 224)
    }
  ]
}

def send_one():
  r = requests.post(URL, json=payload, timeout=30)
  return r.status_code

def run_stage(stage_name: str, duration_sec: int, requests_per_round: int, sleep_sec: float):
  print(f"=== {stage_name} start: duration={duration_sec}s, burst={requests_per_round}, sleep={sleep_sec}s ===")
  start = time.time()
  while time.time() - start < duration_sec:
    with concurrent.futures.ThreadPoolExecutor(max_workers=requests_per_round) as ex:
      futures = [ex.submit(send_one) for _ in range(requests_per_round)]
      ok = 0
      for f in futures:
        try:
          if f.result() == 200:
            ok += 1
        except Exception:
          pass
    print(f"{stage_name}: ok={ok}/{requests_per_round}")
    time.sleep(sleep_sec)
  print(f"=== {stage_name} end ===")

schedule = [
  ("low_1",   300, 1, 1.0),  # 约 1 qps
  ("medium_1",  300, 3, 1.0),  # 约 3 qps
  ("high_1",   300, 6, 1.0),  # 约 6 qps
  ("burst",   180, 12, 0.5),  # 更高突发
  ("medium_2",  300, 4, 1.0),  # 回落
  ("low_2",   300, 1, 1.0),  # 低负载
  ("idle",    120, 1, 3.0),  # 接近空闲
]

if __name__ == "__main__":
  for item in schedule:
    run_stage(*item)



------



## ***\*运行它\****

终端 C：

python send_resnet50_schedule.py

这个脚本会自动制造：

· 低负载 

· 中负载 

· 高负载 

· 突发 

· 回落 

非常适合训练一个“预测未来 qps”的 LSTM。

## ***\*七、采样过程中怎么确认数据在长\****

## ***\*1. 看 CSV 行数\****

终端 D：

watch -n 5 'wc -l storage/metrics.csv'

如果采样正常，每 5 秒会多一行。
30 分钟后应该有大约 360+ 行（加表头）。



------



## ***\*2. 看最新数据\****

tail -n 5 storage/metrics.csv

你应该看到：

· request_success_total 在增长 

· request_duration_us_total 在增长 

· replicas 一直是 1 



------



## ***\*3. 看 Triton 计数增长\****

watch -n 2 "curl -s http://localhost:8002/metrics | grep 'nv_inference_request_success{model=\"resnet50\"}'"



------



## ***\*4. 看程序输出是否一直 NOOP\****

因为你锁死了副本，所以 app.py 里应该一直类似：

[NOOP] current=1 target=1 ...

这正是你想要的。



------



## ***\*八、什么时候可以停止采样\****

我建议至少满足下面任意一个条件：

## ***\*条件 A\****

CSV 行数超过 300：

wc -l storage/metrics.csv

## ***\*条件 B\****

完整跑完上面的 send_resnet50_schedule.py

## ***\*条件 C\****

你看到数据里明显经历了：

· 低负载 

· 中负载 

· 高负载 

· 回落 



------



## ***\*九、采样完成后做什么\****

采完之后：

## ***\*1. 停掉压测脚本\****

在压测终端按：

Ctrl + C

## ***\*2. 停掉\**** app.py

按：

Ctrl + C

## ***\*3. 保留\**** metrics.csv

不要删。

## ***\*4. 跑训练\****

然后你就可以训练 LSTM：

python train.py

成功后会生成：

models/resnet50_lstm.pt
models/resnet50_lstm.json

1.

![img](D:\XYY\final\diary\assets\wps10.jpg) 

2.

![img](D:\XYY\final\diary\assets\wps11.jpg) 

3. Config

Type:moving_average

Scaling:固定

![img](D:\XYY\final\diary\assets\wps12.jpg) 

4.

![img](D:\XYY\final\diary\assets\wps13.jpg) 

5

![img](D:\XYY\final\diary\assets\wps14.jpg) 

6config lstm scale 允许

![img](D:\XYY\final\diary\assets\wps15.jpg) 

 

7. 设计为run_id驱动

输出图片

Python app.py

python analyze_results.py --run-id 20260412_102715

train训练同理

![img](D:\XYY\final\diary\assets\wps16.jpg) 

 

![img](D:\XYY\final\diary\assets\wps17.jpg) 

 

# ***\*四 v3\****

### ***\*v3：\****

predicted_qps + queue + gpu + pending → scale

 

 

# ***\*多模型v4：\****

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# kubectl apply -f triton-yolov5s.yaml

deployment.apps/triton-yolov5s created

service/triton-yolov5s created

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# kubectl get deploy,pod,svc -n default | grep triton

deployment.apps/triton-yolov5s  1/1   1       1      51s

pod/triton-yolov5s-7dcb85d4bd-k5jp5  1/1   Running   0      51s

service/triton-yolov5s  ClusterIP  10.150.15.57  <none>     8000/TCP,8001/TCP,8002/TCP  51s

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# 

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# kubectl apply -f triton-unet.yaml

deployment.apps/triton-unet created

service/triton-unet created

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# kubectl apply -f triton-resnet50.yaml

deployment.apps/triton-resnet50 created

service/triton-resnet50 created

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# kubectl get deploy,pod,svc -n default | grep triton

deployment.apps/triton-resnet50  1/1   1       1      30s

deployment.apps/triton-unet    1/1   1       1      41s

deployment.apps/triton-yolov5s   1/1   1       1      2m

pod/triton-resnet50-85b5dd67fb-9qhvq  1/1   Running   0      30s

pod/triton-unet-84c58854d-7sv65     1/1   Running   0      41s

pod/triton-yolov5s-7dcb85d4bd-k5jp5   1/1   Running   0      2m

service/triton-resnet50  ClusterIP  10.150.9.74   <none>     8000/TCP,8001/TCP,8002/TCP  30s

service/triton-unet    ClusterIP  10.150.53.178  <none>     8000/TCP,8001/TCP,8002/TCP  41s

service/triton-yolov5s   ClusterIP  10.150.15.57   <none>     8000/TCP,8001/TCP,8002/TCP  2m

![img](D:\XYY\final\diary\assets\wps18.jpg) 

 

## ***\*运行方式\****

## ***\*1) 先开 3 个 port-forward\****

kubectl port-forward -n default svc/triton-resnet50 8000:8000 8002:8002
kubectl port-forward -n default svc/triton-yolov5s 8010:8000 8012:8002
kubectl port-forward -n default svc/triton-unet 8020:8000 8022:8002

config_v4.yaml 里我已经按这个端口写了。

## ***\*2) 先直接跑 v4\****

python app_v4.py

这时：

· resnet50 用你已有的 LSTM 

· yolov5s / unet 先 fallback 到 moving average 

· 数据会分别写到
storage/runs/<run_id>/models/resnet50/
storage/runs/<run_id>/models/yolov5s/
storage/runs/<run_id>/models/unet/ 

## ***\*3) 跑并行压测\****

你后面要把压测脚本改成**三模型并行**。当前单模型脚本是写死 resnet50 的，不适合 v4。
这一步我建议你下一条再发你当前的压测脚本，我直接给你改成 send_multi_model_schedule.py。

## ***\*4) 后续训练\****

等收集到一轮多模型 run 之后，再分别训练：

python train_v4.py --run-id 20260412_xxxxxx --model-name yolov5s
python train_v4.py --run-id 20260412_xxxxxx --model-name unet



------



## ***\*这版 v4 的边界\****

这版是**真的多模型总控**，但还不是 Prometheus/全局调度终极版。

它现在的全局视角是：

· 每模型的 Triton 指标 

· 每模型的预测负载 

· 总 GPU 副本预算 = 4 

这已经能实现你要的：

“综合每个模型情况和总体情况进行扩缩容”

![img](D:\XYY\final\diary\assets\wps19.jpg) 

![img](D:\XYY\final\diary\assets\wps20.jpg) 

![img](D:\XYY\final\diary\assets\wps21.jpg) 

![img](D:\XYY\final\diary\assets\wps22.jpg) 

跑完训练：

watch -n 5 'wc -l storage/runs/20260412_175701/models/yolov5s/metrics.csv'

![img](D:\XYY\final\diary\assets\wps23.jpg) 

![img](D:\XYY\final\diary\assets\wps24.jpg) 

![img](D:\XYY\final\diary\assets\wps25.jpg) 

跑dev:

接口开；python app.py 

python send_multi_model_schedule.py --preset dev

python analyze_results_v4.py --run-id 20260412_190620

![img](D:\XYY\final\diary\assets\wps26.jpg) 

 

# ***\*V5\****

 

模型更改：

![img](D:\XYY\final\diary\assets\wps27.jpg)![img](D:\XYY\final\diary\assets\wps28.jpg)![img](D:\XYY\final\diary\assets\wps29.jpg) 

![img](D:\XYY\final\diary\assets\wps30.jpg) 

![img](D:\XYY\final\diary\assets\wps31.jpg) 

kubectl apply -f triton-vit.yaml

kubectl apply -f triton-eb7.yaml

kubectl apply -f triton-fasterrcnn.yaml

转发

kubectl port-forward -n default svc/triton-vit 8000:8000 8002:8002

kubectl port-forward -n default svc/triton-eb7 8010:8000 8012:8002

kubectl port-forward -n default svc/triton-fasterrcnn 8020:8000 8022:8002

 

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/exp_yaml# python send_multi_model_schedule_v5.py --preset train

 

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/SEcheduleTest/autoscaler-v4# kubectl get deploy,pod,svc -n default | grep triton

deployment.apps/triton-eb7      0/1   1       0      14s

deployment.apps/triton-fasterrcnn  0/1   1       0      14s

deployment.apps/triton-vit      0/1   1       0      14s

pod/triton-eb7-58686d8795-kbsz8     0/1   Error    1 (9s ago)  14s

pod/triton-fasterrcnn-86f675bff-pf6tb  0/1   Error    1 (9s ago)  14s

pod/triton-vit-856677d7db-pbjbz     0/1   Error    1 (9s ago)  14s

service/triton-eb7      ClusterIP  10.150.45.241  <none>     8000/TCP,8001/TCP,8002/TCP  14s

service/triton-fasterrcnn  ClusterIP  10.150.36.71   <none>     8000/TCP,8001/TCP,8002/TCP  14s

service/triton-vit      ClusterIP  10.150.23.45   <none>     8000/TCP,8001/TCP,8002/TCP  14s

 

查看所在节点：
kubectl get pods | grep triton | awk '{print $1}' | xargs kubectl get pod -o wide

 

python train_v5.py --run-id 20260412_211244 --model-name vit
python train_v5.py --run-id 20260412_211244 --model-name eb7

python train_v5.py --run-id 20260412_211244 --model-name fasterrcnn

![img](D:\XYY\final\diary\assets\wps32.jpg) 

![img](D:\XYY\final\diary\assets\wps33.jpg) 

![img](D:\XYY\final\diary\assets\wps34.jpg) 

 

(triton-autoscaler) root@ai-training-cluster-229:/sdb/TrainingPlatform/ScheduleTest/autoscaler-v5# tree -L 2

.

├── analysis_output_1

│  ├── derived_metrics.csv

│  ├── gpu_cpu.png

│  ├── latency_and_queue.png

│  ├── qps_and_predicted.png

│  └── replicas.png

├── analyze_results.py

├── analyze_results_v4.py

├── analyze_results_v5.py

├── app.py

├── app_v5.py

├── collector

│  ├── collector_main.py

│  ├── collector_triton_main.py

│  ├── collector_triton_multi.py

│  ├── __init__.py

│  ├── prometheus_client.py

│  ├── __pycache__

│  └── triton_metrics_parser.py

├── config

│  ├── config_v4.yaml

│  ├── config_v5.yaml

│  ├── config.yaml

│  └── __init__.py

├── decision

│  ├── decision_main.py

│  ├── feature_builder.py

│  ├── __init__.py

│  ├── __pycache__

│  ├── rules.py

│  └── rules_v4.py

├── executor

│  ├── __init__.py

│  ├── k8s_scale.py

│  └── __pycache__

├── models

│  ├── eb7_lstm.json

│  ├── eb7_lstm.pt

│  ├── fasterrcnn_lstm.json

│  ├── fasterrcnn_lstm.pt

│  ├── resnet50_lstm.json

│  ├── resnet50_lstm.pt

│  ├── unet_lstm.json

│  ├── unet_lstm.pt

│  ├── vit_lstm.json

│  ├── vit_lstm.pt

│  ├── yolov5s_lstm.json

│  └── yolov5s_lstm.pt

├── predictor

│  ├── baseline.py

│  ├── dataset.py

│  ├── feature_engineering.py

│  ├── inference.py

│  ├── __init__.py

│  ├── lstm_model.py

│  ├── model_io.py

│  ├── predict_main.py

│  └── __pycache__

├── storage

│  ├── actions.log

│  ├── csv_store.py

│  ├── __init__.py

│  ├── metrics.csv

│  ├── __pycache__

│  ├── runs

│  ├── state.json

│  ├── state_store.py

│  └── v4_store.py

├── train.py

├── train_v4.py

├── train_v5.py

└── utils

  ├── config_loader.py

  ├── config_loader_v4.py

  ├── config_loader_v5.py

  ├── __init__.py

  └── __pycache__

![img](D:\XYY\final\diary\assets\wps35.jpg) 

# v5总结

### **对比实验设计步骤：**

1. **目标设定**： 
2. 比较不同模型在负载预测、扩缩容决策等方面的性能。 
3. 评估不同模型的**GPU利用率**、**延迟（latency）**、**队列长度（queue length）**、**QPS预测的准确性**以及**扩缩容效果**。 
4. **实验变量**： 
5. **独立变量（Input）**：使用的模型类型（yolov5m, resnet152, bert）。 
6. **因变量（Output）**：包括以下多个指标： 
7. **GPU利用率**：用于衡量模型对GPU资源的占用情况。 
8. **QPS（Queries Per Second）**：衡量模型的处理能力。 
9. **延迟（Latency）**：每个请求的处理时间。 
10. **队列长度（Queue Length）**：等待处理的请求数，反映系统压力。 
11. **扩缩容决策成功率**：是否按照预期进行扩容和缩容。 
12. **预测准确度**：模型的QPS预测准确度。 
13. **压力评分**：根据资源使用情况的压力评分，用于评估决策是否有效。 
14. **实验条件**： 
15. 使用相同的测试集对所有三个模型进行测试。 
16. 每个模型都使用相同的配置文件（例如相同的batch size、loop interval等）。 
17. 设置相同的**负载条件**，包括不同级别的请求（低负载、中负载、高负载、突发负载）。 
18. 每个实验运行多个回合，以确保结果的稳定性和一致性。 
19. **测试场景设计**： 
20. **低负载（Low Load）**：模拟每个模型处理较低的请求量。 
21. **中负载（Medium Load）**：模拟每个模型的中等负载。 
22. **高负载（High Load）**：模拟每个模型的高负载，测试模型在高压力下的表现。 
23. **突发负载（Spike Load）**：模拟突发的高流量请求，测试模型的弹性和扩缩容反应。 
24. **实验步骤**： 
25. **实验设置**： 
26. 设置好所有模型的初始配置，确保每个模型的资源分配和最大实例数合理。 
27. 配置负载生成脚本（你可以使用send_multi_model_schedule.py来并发生成多个模型的请求负载）。 
28. **运行实验**： 
29. 对每个负载场景（低、中、高、突发）进行多轮实验（建议至少3次）。 
30. 每轮实验运行结束后，收集并记录以下数据： 
31. 各个模型的**GPU利用率**、**CPU利用率**、**内存使用情况**、**QPS**。 
32. **扩缩容决策**：模型是否按照预期进行了扩容或缩容。 
33. **延迟**：每个请求的平均延迟。 
34. **队列长度**：每个时间点的队列长度。 
35. **数据统计与对比**： 
36. 对比不同模型在各个负载场景下的性能，统计每个模型的**平均QPS**、**平均延迟**、**GPU利用率**等。 
37. 分析模型的**扩缩容反应速度**和**决策成功率**。 
38. 比较不同模型的**预测准确性**，评估其在负载预测上的表现。 
39. **统计分析**： 
40. **性能对比**： 
41. 对每个模型的各项指标（QPS、延迟、GPU利用率等）进行**均值、标准差**统计。 
42. 使用**箱线图**（Boxplot）和**折线图**（Line chart）展示各个指标的变化。 
43. **扩缩容决策**： 
44. 统计每个模型的**扩缩容决策成功率**（例如模型是否能够及时、准确地进行扩容/缩容）。 
45. 计算扩缩容决策的**响应时间**，即模型从检测到压力变化到执行扩缩容所花费的时间。 
46. **预测准确性**： 
47. 计算**预测误差（Prediction Error）**：实际QPS与预测QPS之间的差值。 
48. 使用**平均绝对误差（MAE）**或**均方根误差（RMSE）**来量化模型的预测精度。 

### **需要收集的数据：**

以下是你需要收集和记录的数据，以便做对比分析：

1. **QPS**：每个模型在每个负载场景下的请求处理速度。 
2. **延迟（Latency）**：每个请求的处理延迟。 
3. **队列长度（Queue Length）**：请求在等待处理时的队列长度。 
4. **GPU利用率（GPU Utilization）**：每个模型占用的GPU资源情况。 
5. **CPU利用率（CPU Utilization）**：每个模型占用的CPU资源情况。 
6. **扩缩容决策**： 
7. **扩容/缩容操作**：是否执行了扩容/缩容。 
8. **决策延迟**：决策做出与扩缩容实际执行之间的时间差。 
9. **决策成功率**：决策是否有效，是否达到了预期的负载分配效果。 

### **实验结果展示：**

1. **性能对比图**： 
2. 各模型的**QPS**、**延迟**和**GPU利用率**的对比图。 
3. 可以使用**柱状图**或**折线图**来展示不同负载下各模型的性能差异。 
4. **扩缩容决策对比**： 
5. 展示不同模型在各个负载下扩缩容的**反应时间**和**成功率**，通过**条形图**或**堆叠图**展示。 
6. **预测精度**： 
7. 比较不同模型的预测误差，使用**散点图**或**线性回归图**来展示预测与实际的差异。 

### **总结：**

通过这些对比实验，你能够全面评估不同模型在实际负载下的表现，分析每个模型的优势和不足，为之后的模型选择、扩缩容决策和资源优化提供数据支持。

如果你需要进一步的代码示例或帮助设计实验脚本，请告诉我！