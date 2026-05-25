# IT 行业知识图谱

IT 行业全领域知识图谱，以 XMind 思维导图形式整合所有 IT 相关领域的知识体系。

## 快速使用

用 XMind 软件打开 `IT知识图谱.xmind` 即可浏览。

## 图谱范围（15大领域）

| # | 领域 | 涵盖内容 |
|:---|:---|:---|
| 1 | 计算机基础 | 数据结构与算法、操作系统、计算机网络、组成原理、编译原理、数据库原理 |
| 2 | 编程语言 | 前端/后端/系统级/数据科学/函数式/脚本语言，主流语言全覆盖 |
| 3 | 前端开发 | React/Vue/Angular/Svelte、Vite/Webpack、CSS方案、跨端(React Native/Flutter/Tauri) |
| 4 | 后端开发 | Web框架、微服务、消息队列、API设计(REST/GraphQL/gRPC)、认证授权、缓存策略 |
| 5 | 数据库 | MySQL/PG/Oracle、NoSQL(MongoDB/Redis/ES)、时序/图/向量数据库 |
| 6 | 云原生与DevOps | Docker/K8s、CI/CD、可观测性(Prometheus/Grafana)、IaC(Terraform)、Istio服务网格 |
| 7 | AI与机器学习 | 经典ML、深度学习(PyTorch/TF)、大模型(LLM/RAG/LoRA)、AI Agent、MLOps |
| 8 | 大数据 | Spark/Flink、数据湖仓(Delta/Iceberg/Hudi)、ETL(Airflow/dbt)、数据治理 |
| 9 | 信息安全 | 网络安全、OWASP、加密技术、SOC/SIEM、云安全(CSPM/CWPP) |
| 10 | 移动端开发 | iOS(Swift/SwiftUI)、Android(Kotlin/Compose)、Flutter/RN、鸿蒙 |
| 11 | 软件测试 | 单元/E2E测试、自动化工具、测试金字塔 |
| 12 | 区块链与Web3 | 公链/L2、智能合约(Solidity/Move)、DeFi/NFT/DAO |
| 13 | 物联网(IoT) | MQTT/CoAP、边缘计算(KubeEdge)、嵌入式(ESP32/RTOS) |
| 14 | 低代码与AI编程 | 低代码/零代码平台、Copilot/Cursor等AI编程工具 |
| 15 | 项目管理与职业发展 | Scrum/Kanban、架构设计(DDD/EDA)、系统设计面试、职业发展路径 |

## 更新与自定义

如需修改知识图谱内容，编辑 `generate_xmind.py` 中的 `CATALOG` 数据结构，重新运行即可：

```bash
python3 generate_xmind.py
```
