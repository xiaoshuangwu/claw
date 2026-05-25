#!/usr/bin/env python3
"""为 IT知识精讲.xlsx 每个Sheet追加「初级→专家学习路径」明细表"""

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import os

INPUT = os.path.join(os.path.dirname(__file__), "IT知识精讲.xlsx")
OUTPUT = INPUT  # 覆盖原文件

# ===== 样式 =====
SECTION_FILL = PatternFill("solid", fgColor="2E75B6")
SECTION_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=12)
LEVEL_FILLS = {
    "初级": PatternFill("solid", fgColor="E2EFDA"),
    "中级": PatternFill("solid", fgColor="DAEEF3"),
    "高级": PatternFill("solid", fgColor="FDE9D9"),
    "专家": PatternFill("solid", fgColor="F2DCDB"),
}
LEVEL_FONTS = {
    "初级": Font(name="Arial", bold=True, color="2E7D32", size=10),
    "中级": Font(name="Arial", bold=True, color="1565C0", size=10),
    "高级": Font(name="Arial", bold=True, color="E65100", size=10),
    "专家": Font(name="Arial", bold=True, color="B71C1C", size=10),
}
PATH_HEADER_FILL = PatternFill("solid", fgColor="4472C4")
PATH_HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
NORMAL_FONT = Font(name="Arial", size=10)
WRAP_ALIGN = Alignment(wrap_text=True, vertical="top")
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"))

PATH_HEADERS = ["级别", "核心能力要求", "应掌握知识点清单", "推荐学习顺序与时长", "可胜任岗位", "考核标准"]
PATH_WIDTHS = [8, 32, 45, 38, 28, 35]

# ===== 各Sheet的学习路径数据 =====
# 格式: {sheet_name: [(级别, 核心能力, 知识点, 学习顺序, 岗位, 考核)]}

LEARNING_PATHS = {
    "1-计算机基础": [
        ("初级", "掌握常见数据结构并能手写基本算法；理解进程/线程区别、TCP/UDP区别",
         "数组/链表/栈/队列/哈希表/二叉树遍历、基础排序(冒泡/快排/归并)、二分查找、递归思想；TCP三次握手/四次挥手、HTTP状态码；进程vs线程、死锁四条件",
         "1.数据结构入门(2周)→2.基础算法(3周)→3.网络基础(2周)→4.OS基础(1周)，LeetCode简单50题",
         "初级后端开发、Web前端开发",
         "LeetCode简单题10/15min内正确完成；能口述TCP握手过程及原因；能解释进程与线程区别"),
        ("中级", "掌握高级数据结构与算法设计；深入理解OS内存/IO/调度机制；理解TCP拥塞控制与HTTP各版本差异",
         "动态规划(背包/LCS)、图算法(BFS/DFS/拓扑排序/Dijkstra)、并查集/线段树；虚拟内存/页面置换/IO多路复用epoll；TCP拥塞控制/HTTP2多路复用；MVCC/索引B+树",
         "1.高级数据结构(3周)→2.DP系统训练(4周)→3.Linux内核入门(3周)→4.数据库原理深化(2周)，LeetCode中等100题",
         "中高级后端、基础架构开发",
         "LeetCode中等题20min内完成；能解释epoll原理并对比select；能分析MySQL慢查询Explain输出"),
        ("高级", "能独立设计复杂系统；对OS/网络/DB有源码级理解；能优化大规模系统性能",
         "分布式一致性协议(Raft/Paxos)、CAP定理实践；Linux内核调度(CFS)/内存管理源码分析；TCP/IP协议栈实现；自研KV存储/简易DB实现、事务实现",
         "1.分布式系统理论(3周)→2.Linux内核源码精读(4周)→3.数据库内核实现(4周)→4.高性能网络编程(3周)，LeetCode困难50题+系统设计20题",
         "资深后端/架构师、基础设施工程师",
         "能设计并实现一个简易分布式KV存储；能分析内核OOM/内存泄漏问题；系统设计面试30min内完成合理方案"),
        ("专家", "领域前沿研究能力(如新存储引擎/新调度算法)；能在OS/DB等底层系统领域有创新贡献",
         "自研数据库存储引擎、自研容器运行时/调度器、分布式共识算法优化、eBPF/XDP内核技术、持久内存/NVMe存储优化",
         "1.领域论文精读(持续)→2.开源项目深度参与(如Linux/MySQL贡献)→3.自研底层系统原型(6月+)→4.技术会议分享/论文发表",
         "首席架构师、技术专家/科学家",
         "有被社区认可的底层系统贡献(内核patch/学术论文/大型开源项目核心maintainer)；能独立设计并实现工业级底层系统"),
    ],
    "2-编程语言": [
        ("初级", "熟练使用至少一门语言的基本语法、标准库、常用框架进行CRUD开发",
         "Python:基本语法/list/dict/函数/类基础、pip/虚拟环境、Flask简单API；Java:基本语法/OOP/集合框架/异常处理、Spring Boot入门CRUD",
         "1.语言基础语法(1周)→2.标准库常用模块(1周)→3.Web框架入门(1周)→4.完成一个简单Web项目(1周)",
         "初级软件开发工程师",
         "能独立完成一个含CRUD+数据库连接的项目；代码通过基本lint检查"),
        ("中级", "深入理解语言特性(GC/内存模型/并发)；掌握主流框架的高级用法；能进行性能优化",
         "Python:asyncio/GIL/decorator/生成器/类型注解、FastAPI异步开发；Java:JVM内存模型/GC调优/JUC并发包/Spring生态高级特性",
         "1.语言高级特性(2周)→2.JVM/Python解释器原理(3周)→3.并发编程深入(3周)→4.框架源码阅读(4周)",
         "中高级后端/全栈开发",
         "能解释JVM GC日志并调优；能分析Python内存泄漏问题；能阅读框架核心源码并讲清设计思想"),
        ("高级", "多语言精通且能对比选型；掌握语言底层实现(编译器/VM)；能自研DSL/框架",
         "多语言(Go/Rust/C++)交叉学习对比；JVM/CPython/Go Runtime源码级理解；语言特性设计(ownership/type system/pattern matching)；AST/编译器前端实战",
         "1.第二/第三语言学习(3月)→2.语言运行时源码精读(3月)→3.编译原理+LLVM实践(3月)→4.自研DSL或框架(3月)",
         "资深架构师、语言工具链开发",
         "能对比3种语言在并发/内存/性能上的trade-off并有量化数据；能基于LLVM实现一个简单语言前端"),
        ("专家", "在编程语言领域有创新(新语言/新范式/编译器优化)；为语言标准委员会或主流语言贡献",
         "类型系统理论(Hindley-Milner/依赖类型)、编译器优化(SSA/内联/逃逸分析)、JIT编译技术、形式化验证(Coq/TLA+)",
         "1.PL理论深入学习(持续)→2.编译器/JIT研究(持续)→3.参与语言标准讨论(如Python PEP/Java JSR)→4.发表PL相关论文",
         "语言设计者、编译器工程师、技术研究员",
         "有被采纳的语言提案(PEP/JS提案等)；有编译器/JIT相关学术成果或工业级实现"),
    ],
    "3-前端开发": [
        ("初级", "掌握HTML/CSS/JS基础；能使用React/Vue开发页面；能处理常见布局",
         "HTML语义化/CSS Flex+Grid/JS ES6+/DOM操作、React Hooks(useState/useEffect/useRef)/Vue3 Composition API、组件化/Props/Events",
         "1.HTML+CSS基础(1周)→2.JS核心(2周)→3.React或Vue选一(2周)→4.完整前端项目实战(2周)",
         "初级前端开发",
         "能独立完成响应式静态页面+简单交互；熟悉至少一种UI组件库使用"),
        ("中级", "掌握前端工程化(构建/模块化/TypeScript)；能进行性能优化；理解框架原理",
         "TypeScript类型系统、Vite/Webpack配置与优化、React Fiber/Vue响应式原理、性能优化(Core Web Vitals/Code Splitting/Lazy Load)、状态管理(Redux/Zustand/Pinia)",
         "1.TypeScript深化(2周)→2.构建工具原理(2周)→3.框架原理源码阅读(3周)→4.性能优化实战(2周)",
         "中高级前端开发",
         "能独立搭建工程化脚手架；能分析并优化LCP/FID/CLS指标；能手写简易版React/Vue核心机制"),
        ("高级", "前端架构设计能力；跨端方案选型与落地；Node.js全栈能力；可视化/低代码",
         "微前端(qiankun/Module Federation)、跨端方案选型(RN/Flutter/Electron/Tauri)、Node.js中间层/BFF、前端监控/埋点体系、可视化(ECharts/D3/Three.js)",
         "1.前端架构模式(2周)→2.跨端方案深入学习(3周)→3.Node.js服务端开发(3周)→4.自研前端工具/框架(3月+)",
         "前端架构师、全栈工程师",
         "能制定团队前端规范与架构；能自研一个解决实际问题的前端工具或库"),
        ("专家", "在前端领域有开创性贡献(新框架/新范式/标准提案)；浏览器内核/渲染引擎理解",
         "浏览器工作原理(渲染引擎Blink/WebKit)、前端安全攻防、W3C标准参与/TC39提案、WebAssembly/WebGPU前沿、前端智能化(AI生成UI)",
         "1.浏览器内核源码研究(持续)→2.W3C标准跟踪与参与→3.前端+AI融合(持续)→4.技术布道(会议/文章/开源)",
         "前端技术专家、TC39/W3C成员",
         "有被主流框架或标准采纳的提案/贡献；有影响力的开源项目或技术文章"),
    ],
    "4-后端与数据库": [
        ("初级", "能使用主流框架开发RESTful API；掌握基本SQL(CRUD/多表JOIN)；理解索引基本概念",
         "Spring Boot基础/Django基础/Gin基础；MySQL基本CRUD/JOIN/GROUP BY、索引概念与创建；Redis String/Hash用法；RESTful API设计(OpanAPI/Swagger)",
         "1.Web框架入门(2周)→2.SQL基础+MySQL(2周)→3.Redis入门(1周)→4.综合项目实战(2周)",
         "初级后端开发",
         "能独立完成一个包含用户认证+数据库CRUD+缓存的Web API项目"),
        ("中级", "掌握微服务架构核心组件；能进行MySQL索引优化与慢查询分析；掌握Redis高级用法",
         "微服务(注册中心/配置中心/网关/熔断限流)、MySQL Explain分析+索引优化+分库分表方案、Redis(Zset/Stream/持久化/集群)、消息队列(Kafka/RabbitMQ)基础、分布式事务方案",
         "1.微服务组件学习(3周)→2.MySQL优化实战(3周)→3.Redis深入(2周)→4.消息队列(2周)→5.分布式事务(2周)",
         "中高级后端开发",
         "能独立设计微服务拆分方案；能优化慢查询(借助Explain)；能设计缓存/消息队列方案解决实际问题"),
        ("高级", "分布式系统设计(高可用/高并发/最终一致性)；数据库内核级理解；消息队列性能调优",
         "分布式架构(CAP/BASE/一致性协议Raft)、MySQL内核(InnoDB存储引擎/事务实现/锁机制/redo/undo log)、Kafka高性能设计(零拷贝/页缓存/ISR)、DDD领域驱动设计",
         "1.分布式系统理论+实践(4周)→2.数据库内核源码阅读(4周)→3.Kafka源码精读(3周)→4.DDD实战(3周)",
         "资深后端/架构师",
         "能设计千万级QPS系统架构；能分析MySQL/Kafka源码理解设计取舍；能用DDD指导团队架构设计"),
        ("专家", "自研数据库/消息中间件/分布式存储；极大规模系统(亿级)治理；技术影响力输出",
         "自研存储引擎(RocksDB/LevelDB研究)、分布式存储(Ceph/MinIO)、NewSQL(TiDB/CockroachDB)、Service Mesh控制面、云原生数据中间件",
         "1.存储/数据库领域论文精读(持续)→2.参与TiDB/ShardingSphere等开源项目→3.自研数据中间件(6月+)→4.技术布道+专利",
         "首席架构师、基础设施专家",
         "有工业级数据基础设施贡献；对分布式系统有原创性理解(文章/会议演讲/专利)"),
    ],
    "5-云原生与DevOps": [
        ("初级", "会写Dockerfile并部署容器；了解K8s基本概念(Pod/Service/Deployment)；会使用Git和基本CI",
         "Docker(镜像构建/运行/Compose多容器)、K8s基本概念(Pod/Deployment/Service/ConfigMap)、Git分支管理、GitHub Actions/GitLab CI基本流水线",
         "1.Docker基础(1周)→2.K8s核心概念(2周)→3.Git+CI入门(1周)→4.部署应用上K8s实践(1周)",
         "初级DevOps/后端开发",
         "能Dockerize一个应用并部署到K8s集群；能写简单的CI流水线"),
        ("中级", "掌握K8s调度/存储/网络/HPA；能搭建可观测性体系；能使用Terraform/IaC；掌握GitOps",
         "K8s高级特性(Scheduler/Affinity/HPA/PV-PVC/Ingress)、Prometheus+Grafana+AlertManager监控体系、Terraform编写基础设施代码、ArgoCD GitOps、Helm Chart编写",
         "1.K8s进阶(3周)→2.监控体系搭建(2周)→3.IaC实践(2周)→4.GitOps完整流水线(2周)",
         "中高级DevOps/SRE",
         "能搭建生产级K8s监控+日志+告警体系；能用Terraform管理云资源并用ArgoCD部署"),
        ("高级", "大规模集群管理(千节点)；自定义K8s Operator/Controller；eBPF/Cilium网络优化；混沌工程",
         "大规模K8s集群治理(多集群/多租户)、Operator开发(CRD/Controller)、eBPF可观测性/网络、Cilium服务网格、混沌工程(Chaos Mesh)、FinOps成本优化",
         "1.Operator开发(3周)→2.eBPF深入学习(3周)→3.大规模集群治理实践(3周)→4.混沌工程(2周)",
         "资深SRE/平台工程师",
         "能开发K8s Operator解决运维自动化问题；能设计多集群管理方案并实施"),
        ("专家", "云原生技术前沿(Serverless/WebAssembly/WASM)；自研PaaS/FaaS平台；CNCF生态贡献",
         "Serverless(Knative/OpenFunction)、WebAssembly(WasmEdge/wasi)、自研PaaS平台设计、eBPF/XDP深度应用、CNCF项目核心贡献",
         "1.Serverless/WASM研究(持续)→2.自研平台(6月+)→3.CNCF项目贡献(持续)→4.技术方案输出+会议分享",
         "平台架构专家、CNCF Maintainer",
         "有CNCF项目核心贡献(代码/设计)；能设计并实现支撑万级应用的企业PaaS平台"),
    ],
    "6-AI与大数据": [
        ("初级", "理解ML基本概念(监督/无监督/过拟合)；能用Scikit-learn跑经典模型；会用SQL与Pandas处理数据",
         "ML基础(线性回归/逻辑回归/决策树/KMeans)、Scikit-learn使用、Pandas数据分析、NumPy基础、特征工程(归一化/编码/缺失值)、分类评估指标",
         "1.Python数据科学栈(1周)→2.ML基础理论(2周)→3.Scikit-learn实战(2周)→4.Kaggle入门赛(1周)",
         "初级数据分析师、初级ML工程师",
         "能独立完成从数据清洗到模型训练评估的完整pipeline；通过一个简单的Kaggle比赛"),
        ("中级", "掌握深度学习基础(CNN/RNN/Transformer)；能使用PyTorch训练模型；理解Spark/Flink大数据处理",
         "PyTorch模型训练完整流程、CNN/RNN/Transformer架构理解、Spark SQL/DataFrame操作、Flink流处理基础、特征存储/实验管理MLflow、模型部署(BentoML/TorchServe)",
         "1.深度学习入门PyTorch(3周)→2.CNN/Transformer精讲(3周)→3.Spark/Flink基础(3周)→4.MLOps流程(3周)",
         "中级ML工程师、大数据开发",
         "能独立完成图像分类或文本分类项目；能用Spark处理TB级数据并建模"),
        ("高级", "LLM应用开发(RAG/Fine-tuning/LoRA)；大规模数据管道设计(MLE)；模型优化与推理加速",
         "LLM应用栈(LangChain/RAG/LoRA微调/vLLM部署)、分布式训练(DeepSpeed/FSDP)、大规模数据管道(Spark+Flink+Iceberg流批一体)、特征平台与模型服务化",
         "1.LLM应用开发(4周)→2.分布式训练(3周)→3.数据管道架构设计(3周)→4.模型服务化+优化(3周)",
         "高级ML工程师、大数据架构师",
         "能搭建RAG系统或微调开源LLM；能设计支撑千万特征的数据管道并能处理实时/批数据"),
        ("专家", "大模型训练/对齐/安全(RLHF/DPO)；AI Infra(训练框架优化)；数据湖仓架构设计",
         "大模型全流程(预训练/SFT/RLHF/DPO)、AI Infra(训练框架/推理优化/GPU算力调度)、数据湖仓(Lakehouse)+实时特征平台、联邦学习/隐私计算",
         "1.大模型训练全流程研究(持续)→2.AI Infra深入(持续)→3.前沿论文跟踪→4.开源大模型项目贡献",
         "AI研究科学家、AI Infra专家",
         "有LLM相关学术成果或开源贡献；能设计大规模AI训练平台架构"),
    ],
    "7-信息安全": [
        ("初级", "理解常见Web漏洞并会防御；了解基本密码学概念；能使用安全工具扫描",
         "OWASP Top 10(注入/XSS/CSRF/SSRF)原理与防御、HTTPS/TLS原理、基本加解密(对称/非对称/哈希)、Burp Suite/ZAP基础使用、安全编码规范",
         "1.Web安全基础(2周)→2.密码学基础(1周)→3.安全工具实战(1周)→4.安全编码实践(1周)",
         "初级安全工程师、安全开发",
         "能识别代码中的OWASP Top 10漏洞并修复；能用Burp Suite完成基本渗透测试"),
        ("中级", "掌握安全架构设计(认证授权/零信任)；能进行渗透测试与漏洞挖掘；SIEM安全运营",
         "OAuth2.0/OIDC安全设计、零信任架构、渗透测试方法论(信息收集→漏洞发现→提权→后渗透)、SIEM(Splunk/ELK+威胁检测规则)、云安全(AWS/Azure安全最佳实践)",
         "1.安全架构(2周)→2.渗透测试深入(3周)→3.SIEM运营(2周)→4.云安全(2周)",
         "中级安全工程师、渗透测试工程师",
         "能独立完成一个应用的渗透测试并输出报告；能搭建SIEM系统并编写检测规则"),
        ("高级", "安全体系建设(SDL/DevSecOps)；APT威胁狩猎；逆向/二进制安全；安全架构评审",
         "SDL安全开发生命周期、DevSecOps(CI集成SAST/DAST/SCA)、威胁建模(STRIDE)、APT攻防/威胁情报、逆向工程(IDA Pro/Ghidra)、安全架构评审方法论",
         "1.安全体系设计(3周)→2.逆向工程(4周)→3.威胁情报/APT(3周)→4.安全架构评审实战(3周)",
         "高级安全工程师、安全架构师",
         "能制定企业级安全开发流程；能独立完成恶意软件逆向分析"),
        ("专家", "前沿安全研究(零日漏洞/AI安全/量子安全)；红队/蓝队指挥；安全标准制定",
         "AI安全(对抗攻击/模型窃取/数据投毒)、零日漏洞挖掘与利用、硬件安全(SGX/TEE)、量子密码学与后量子密码、企业安全战略与合规",
         "1.安全前沿研究(持续)→2.漏洞挖掘研究(持续)→3.安全标准跟踪/参与→4.顶级安全会议演讲(BlackHat/DefCon)",
         "首席安全官(CSO)、安全研究员",
         "有CVE编号或安全paper发表；能领导企业安全体系建设"),
    ],
    "8-移动端与测试": [
        ("初级", "掌握iOS或Android基础开发；能使用Flutter/React Native跨端；会写单元测试",
         "iOS(SwiftUI/UIKit基础)/Android(Kotlin/Compose基础)或Flutter(Widget/State管理)；Jest/pytest/JUnit单元测试编写；Git基本使用",
         "1.平台基础SDK(2周)→2.UI框架(2周)→3.网络+存储(1周)→4.单元测试(1周)",
         "初级移动端开发、初级测试工程师",
         "能独立完成一个简单App(列表+详情+网络请求)并包含单元测试"),
        ("中级", "掌握复杂UI/动画/性能优化；能编写集成测试与E2E测试；理解自动化测试框架设计",
         "iOS(性能优化/Instruments)/Android(Profiler/ANR优化)/Flutter(渲染优化)；E2E测试(Playwright/Cypress/Appium)；测试框架设计(Page Object模式/数据驱动)；CI测试集成",
         "1.性能优化(2周)→2.E2E自动化测试(3周)→3.测试框架设计(2周)→4.CI测试集成(1周)",
         "中高级移动端开发、测试开发工程师",
         "能优化App启动速度/帧率；能搭建E2E自动化测试框架并集成到CI"),
        ("高级", "移动端架构设计(MVVM/MVI/Clean Architecture)；跨端方案深度定制；测试平台/工具开发",
         "移动端架构模式深度对比与设计、Flutter Engine定制/原生桥接优化、测试平台开发(用例管理/失败自动分析/可视化)、性能测试平台(Locust/k6定制)",
         "1.架构设计与演进(3周)→2.跨端引擎定制(3周)→3.测试平台开发(4周)",
         "高级移动端/测试开发、架构师",
         "能设计大规模App的架构方案；能自研测试平台提高团队效率"),
        ("专家", "移动端基础设施(自研跨端框架/构建系统)；测试领域创新(AI测试/混沌测试)",
         "自研跨端渲染引擎/构建工具链、端智能(AI on-device/CoreML/TFLite)、AI驱动测试(自动生成用例/智能探索)、移动端安全体系、专利/开源项目",
         "1.引擎/基础设施研究(持续)→2.端智能/AI测试研究(持续)→3.开源项目/专利(持续)",
         "移动端技术专家、测试技术专家",
         "有影响力的开源项目或专利；在顶级会议演讲(WWDC/Google IO)"),
    ],
    "9-区块链与物联网": [
        ("初级", "理解区块链基本原理；会用Solidity写简单合约；掌握MQTT协议与IoT设备连接",
         "区块链概念(区块/链/共识/钱包)、Solidity基础(数据类型/函数/事件)、MQTT连接ESP32/Arduino、发布订阅模式",
         "1.区块链概念入门(1周)→2.Solidity基础(2周)→3.IoT硬件入门(2周)→4.综合小项目(1周)",
         "初级区块链/IoT开发",
         "能部署简单ERC20合约到测试网；能实现ESP32通过MQTT上报数据到云平台"),
        ("中级", "熟练开发DApp(合约+前端+The Graph)；掌握IoT平台架构(EMQX+边缘计算)",
         "DApp全栈(合约+Hardhat/Foundry测试+Web3前端)、DeFi协议理解(Uniswap V2/Compound)、IoT平台(EMQX集群/KubeEdge边缘计算)、通信协议深度(MQTT QOS/TLS)",
         "1.DApp全栈开发(3周)→2.DeFi协议源码阅读(3周)→3.IoT平台搭建(3周)",
         "中级区块链/IoT工程师",
         "能独立开发完整DApp并部署；能搭建IoT设备管理平台支持万级设备"),
        ("高级", "智能合约安全审计；共识算法优化/L2方案；IoT大规模边缘计算架构",
         "合约安全审计(Mythril/Slither/形式化验证)、L2扩容方案(Rollup/ZK证明)、DeFi协议设计、IoT边缘计算架构(KubeEdge/EdgeX大规模部署)",
         "1.合约安全深入(3周)→2.L2/ZKP研究(3周)→3.边缘计算架构(3周)",
         "高级区块链/IoT架构师",
         "能完成合约安全审计并输出报告；能设计支撑十万级IoT设备边缘架构"),
        ("专家", "自研区块链/共识算法；密码学(ZKP/MPC/同态)；IoT+AI融合",
         "自研共识算法/区块链框架、前沿密码学(ZK-Rollup电路/MPC多方安全计算)、IoT+边缘AI(TinyML)、Web3基础设施(去中心化存储/预言机/跨链)",
         "1.密码学/ZKP深入研究(持续)→2.区块链底层自研(6月+)→3.IoT+AI交叉研究(持续)",
         "区块链科学家、IoT首席架构师",
         "有密码学/区块链学术贡献；有工业级区块链平台或IoT平台设计经验"),
    ],
    "10-项目管理与职业": [
        ("初级", "能正确使用Git工作流；会写清晰的技术文档；了解敏捷Scrum流程；会写单元测试",
         "Git分支策略(Git Flow/Trunk Based)、Markdown/Confluence文档协作、Scrum流程(Sprint/站会/回顾)、代码Review规范、单元测试习惯",
         "1.Git协作规范(0.5周)→2.文档写作(0.5周)→3.敏捷流程体验(在工作中)→4.代码质量意识培养(持续)",
         "初级工程师(能独立完成任务)",
         "代码Review通过率>80%；能按时完成Sprint任务且质量达标；文档让新人能独立看懂"),
        ("中级", "能从需求到上线独立负责模块；能做技术方案评审；能指导初级工程师",
         "技术方案编写(需求分析→方案调研→方案设计→评审)、项目排期与风险管理、跨团队沟通协作、Code Review质量把控、技术分享能力(组内)",
         "1.技术方案编写实践(持续)→2.项目管理(TAPD/Jira+排期)→3.指导初级工程师(实践)→4.定期技术分享",
         "中级工程师(能独立负责模块)",
         "方案评审通过率>80%；能提前识别并规避项目风险；带1-2个新人独立完成任务"),
        ("高级", "能主导跨团队项目；系统架构设计能力；技术选型与演进规划；面试与人才招聘",
         "架构设计(DDD/事件驱动/CQRS)、技术选型决策(多方案对比+数据支撑)、系统重构策略(绞杀者/蓝绿)、团队技术规划(季度/年度Roadmap)、面试官技能(结构化面试)",
         "1.架构设计实战(持续)→2.技术管理入门(持续)→3.面试培训(公司流程)→4.行业交流/会议",
         "高级工程师/技术Leader(能主导方向)",
         "主导完成1个以上跨团队项目并达预期；能制定团队技术演进Roadmap；面试评价准确率>85%"),
        ("专家", "技术战略制定；组织级技术影响力(跨部门/行业)；技术创新与专利；团队文化建设",
         "技术战略规划(行业趋势+公司战略结合)、组织级影响力(技术委员会/行业标准)、创新落地(从idea到产品)、技术品牌建设(开源/演讲/文章)、人才梯队建设",
         "1.行业/技术趋势持续研究→2.平台级项目主导(持续)→3.技术品牌建设(持续)→4.管理+技术双通道深耕",
         "技术专家/总监/VPE(能定义技术方向)",
         "有行业级影响力(开源项目/会议演讲/专利族)；能定义并落地组织技术战略；培养出多位高级工程师"),
    ],
}

# ===== 执行追加 =====
wb = load_workbook(INPUT)

for sheet_name, level_rows in LEARNING_PATHS.items():
    if sheet_name not in wb.sheetnames:
        continue
    ws = wb[sheet_name]

    # 找到已有数据的最后行
    last_row = ws.max_row
    start_row = last_row + 3  # 空两行

    # --- 写入分区标题 ---
    section_title = f"📊 {sheet_name} — 初级→专家学习路径"
    ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row, end_column=6)
    title_cell = ws.cell(row=start_row, column=1, value=section_title)
    title_cell.font = SECTION_FONT
    title_cell.fill = SECTION_FILL
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    for c in range(1, 7):
        ws.cell(row=start_row, column=c).border = THIN_BORDER
    ws.row_dimensions[start_row].height = 30

    # --- 写入表头 ---
    header_row = start_row + 1
    for c_idx, h in enumerate(PATH_HEADERS, 1):
        cell = ws.cell(row=header_row, column=c_idx, value=h)
        cell.font = PATH_HEADER_FONT
        cell.fill = PATH_HEADER_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = THIN_BORDER
    ws.row_dimensions[header_row].height = 25

    # --- 写入数据行 ---
    for r_offset, (level, ability, knowledge, sequence, position, standard) in enumerate(level_rows):
        data_row = header_row + 1 + r_offset
        values = [level, ability, knowledge, sequence, position, standard]
        for c_idx, val in enumerate(values, 1):
            cell = ws.cell(row=data_row, column=c_idx, value=val)
            cell.font = LEVEL_FONTS.get(level, NORMAL_FONT)
            cell.fill = LEVEL_FILLS.get(level, PatternFill())
            cell.alignment = WRAP_ALIGN
            cell.border = THIN_BORDER
        ws.row_dimensions[data_row].height = 80

    # 自动调整列宽（只对新增部分）
    for c_idx, w in enumerate(PATH_WIDTHS, 1):
        cur_w = ws.column_dimensions[get_column_letter(c_idx)].width or 18
        ws.column_dimensions[get_column_letter(c_idx)].width = max(cur_w, w)

    print(f"  ✅ {sheet_name}: 追加学习路径(4级) -> 行 {start_row}-{data_row}")

wb.save(OUTPUT)
file_size = os.path.getsize(OUTPUT)
print(f"\n✅ 增强版Excel已生成: {OUTPUT}")
print(f"   文件大小: {file_size / 1024:.1f} KB")
print(f"   每个Sheet均新增「初级→专家」学习路径明细表")
