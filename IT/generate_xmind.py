#!/usr/bin/env python3
"""生成 IT 行业全领域知识图谱 XMind 思维导图（含权威学习资源）"""

import zipfile
import uuid
import time
import os

def gen_id():
    return str(uuid.uuid4())

def ts():
    return str(int(time.time() * 1000))

def xml_escape(text):
    """转义XML特殊字符"""
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    text = text.replace('"', "&quot;")
    text = text.replace("'", "&apos;")
    return text

OUTPUT = os.path.join(os.path.dirname(__file__), "IT知识图谱.xmind")

# ============ 资源常量 ============
B = "📖 "   # 书籍
C = "🎓 "   # 课程
W = "🔗 "   # 网站/文档
P = "💻 "   # 实践/项目

# ============ 知识图谱数据结构 ============
# 格式: (标题, 子节点列表, 资源列表-可选)
# 子节点可以是 (标题, [子子节点], [资源]) 或 (标题, None/省略资源)
# 资源列表格式: ["📖 书名(作者)", "🎓 课程名(平台)", ...]

CATALOG = [
    ("1. 计算机基础", [
        ("数据结构与算法", [
            ("基本数据结构", ["数组/链表", "栈/队列", "哈希表", "树/二叉树", "堆", "图"]),
            ("算法思想", ["递归/分治", "动态规划", "贪心算法", "回溯算法", "搜索(BFS/DFS)"]),
            ("排序算法", ["快速排序", "归并排序", "堆排序", "计数排序"]),
            ("字符串算法", ["KMP", "Trie树", "AC自动机"]),
            ("高级数据结构", ["并查集", "线段树", "树状数组", "跳表"]),
        ], [
            B+"算法导论(CLRS) - MIT经典", B+"算法(第4版) - Sedgewick",
            B+"剑指Offer - 面试必刷", B+"labuladong的算法小抄",
            C+"MIT 6.006 算法导论", C+"Princeton Algorithms(Coursera)",
            C+"数据结构与算法之美(极客时间)", W+"LeetCode - leetcode.com",
            W+"牛客网 - nowcoder.com", W+"VisuAlgo可视化算法",
        ]),
        ("操作系统", [
            ("进程与线程", ["进程调度", "同步与互斥", "死锁检测", "协程"]),
            ("内存管理", ["虚拟内存", "分页/分段", "页面置换", "内存映射"]),
            ("文件系统", ["inode", "VFS", "EXT4/XFS/NTFS"]),
            ("IO模型", ["BIO/NIO/AIO", "epoll/select", "零拷贝", "mmap"]),
        ], [
            B+"深入理解计算机系统(CSAPP)", B+"现代操作系统(Tanenbaum)",
            B+"操作系统导论(OSTEP) - 免费在线", B+"Linux内核设计与实现",
            C+"MIT 6.S081 操作系统工程", C+"CMU 15-213 CSAPP",
            C+"哈工大操作系统(李治军)", P+"xv6教学操作系统",
            P+"Linux源码阅读", W+"OSTEP免费书 - pages.cs.wisc.edu/~remzi/OSTEP/",
        ]),
        ("计算机网络", [
            ("网络分层", ["OSI七层", "TCP/IP四层", "五层模型"]),
            ("传输层", ["TCP三次握手", "流量控制/拥塞控制", "UDP"]),
            ("应用层协议", ["HTTP/1.1-3.0", "HTTPS/TLS", "DNS", "WebSocket", "gRPC"]),
            ("网络编程", ["Socket编程", "IO多路复用", "Netty框架"]),
        ], [
            B+"计算机网络:自顶向下方法(Kurose)", B+"TCP/IP详解卷1(Stevens)",
            B+"HTTP权威指南", B+"图解HTTP",
            C+"Stanford CS144 计算机网络", C+"国防科大计算机网络(中国MOOC)",
            W+"RFC文档 - rfc-editor.org", W+"MDN Web Docs - developer.mozilla.org",
            P+"Wireshark抓包分析", P+"手写简易TCP协议栈",
        ]),
        ("计算机组成原理", [
            ("CPU架构", ["x86/x64", "ARM/RISC-V", "流水线/乱序执行", "SIMD"]),
            ("存储层次", ["寄存器/L1/L2/L3缓存", "内存/RAM", "SSD/HDD"]),
            ("指令系统", ["CISC vs RISC", "汇编语言", "链接/加载"]),
        ], [
            B+"计算机组成与设计(Patterson&Hennessy)", B+"深入理解计算机系统(CSAPP)",
            C+"Coursera Nand2Tetris 从与非门到俄罗斯方块", W+"RISC-V官方文档",
        ]),
        ("编译原理", [
            ("编译前端", ["词法分析", "语法分析(LL/LR)", "语义分析", "AST"]),
            ("编译后端", ["中间代码", "优化技术", "寄存器分配", "代码生成"]),
            ("LLVM体系", ["Clang/LLVM IR", "Pass体系"]),
        ], [
            B+"编译原理-龙书(Aho)", B+"Engineering a Compiler(Cooper)",
            B+"Crafting Interpreters - 免费在线", C+"Stanford CS143 编译原理",
            C+"LLVM官方教程 - Kaleidoscope", P+"手写JSON解析器/Lisp解释器",
        ]),
        ("数据库原理", [
            ("关系模型", ["ER模型", "范式(1NF-3NF)", "关系代数"]),
            ("事务与并发", ["ACID", "MVCC", "锁机制", "隔离级别"]),
            ("查询优化", ["索引B+树", "执行计划", "SQL优化"]),
        ], [
            B+"数据库系统概念(Korth)", B+"高性能MySQL(第4版)",
            B+"Designing Data-Intensive Applications(DDIA)", B+"Redis设计与实现",
            C+"CMU 15-445/645 数据库系统", C+"MySQL实战45讲(极客时间)",
            W+"MySQL官方文档", W+"PostgreSQL官方文档",
        ]),
    ]),
    ("2. 编程语言", [
        ("前端语言", [
            ("JavaScript/TypeScript", ["ES6+", "TypeScript类型系统", "异步编程(Promise/async)", "Deno/Bun"]),
            ("HTML/CSS", ["语义化HTML", "CSS3/Flex/Grid", "CSS预处理器(SCSS/Less)", "CSS-in-JS"]),
        ], [
            B+"JavaScript高级程序设计(红宝书)", B+"你不知道的JavaScript(上中下)",
            B+"TypeScript编程(Boris Cherny)", W+"MDN JavaScript文档",
            W+"TypeScript官方手册", P+"TypeScript类型体操",
        ]),
        ("后端语言", [
            ("Python", ["Django/Flask/FastAPI", "异步(asyncio)", "类型注解", "GIL与并发"]),
            ("Java", ["Spring生态", "JVM调优", "并发编程(JUC)", "Kotlin/协程"]),
            ("Go", ["goroutine/channel", "GMP调度模型", "GC优化", "标准库"]),
            ("C#", [".NET Core/ASP.NET", "Entity Framework", "LINQ", "Blazor"]),
        ], [
            B+"流畅的Python(Fluent Python)", B+"Effective Java(第3版)",
            B+"Go语言设计与实现", B+"CLR via C#(Richter)",
            B+"深入理解Java虚拟机(JVM)", C+"MIT SICP(Python版)",
            W+"Python官方文档", W+"Go by Example", W+"Microsoft .NET文档",
        ]),
        ("系统级语言", [
            ("Rust", ["所有权/生命周期", "trait/泛型", "unsafe", "Cargo生态"]),
            ("C/C++", ["指针/内存管理", "STL/模板", "RAII", "C++11/14/17/20/23"]),
            ("Zig", ["编译期计算", "无隐式分配"]),
        ], [
            B+"The Rust Programming Language(官方书)", B+"Rust实战",
            B+"C++ Primer(第5版)", B+"Effective Modern C++(Meyers)",
            B+"C程序设计语言(K&R)", W+"Rust官方文档 - doc.rust-lang.org",
            W+"cppreference.com", P+"Rustlings练习项目",
            P+"用Rust重写Redis(Tokio教程)",
        ]),
        ("数据科学语言", [
            ("R", ["tidyverse", "Shiny"]),
            ("Julia", ["高性能数值计算", "多重派发"]),
            ("Scala", ["函数式+OO", "Spark原生"]),
        ], [
            B+"R语言实战", B+"Advanced R(Hadley Wickham)",
            W+"Julia官方文档", W+"Scala Tour官方教程",
        ]),
        ("函数式语言", [
            ("Haskell", ["Monad/Functor", "惰性求值"]),
            ("Elixir/Erlang", ["Actor模型", "OTP", "Phoenix"]),
            ("Clojure", ["Lisp方言", "不可变数据", "STM"]),
        ], [
            B+"Learn You a Haskell(免费)", B+"Elixir实战(Phoenix)",
            C+"Programming Languages(UW Coursera)", W+"Elixir官方教程",
        ]),
        ("脚本语言", [
            ("Shell", ["Bash/zsh", "awk/sed"]),
            ("Perl", ["正则处理"]),
            ("Lua", ["游戏/嵌入式", "OpenResty(Nginx+Lua)"]),
        ], [
            B+"Shell脚本学习指南", W+"Advanced Bash-Scripting Guide(TLDP)",
            W+"Lua 5.4参考手册", P+"写Shell脚本自动化日常任务",
        ]),
    ]),
    ("3. 前端开发", [
        ("UI框架", [
            ("React生态", ["Hooks/Concurrent", "Next.js(SSR/SSG)", "React Native", "Redux/Zustand"]),
            ("Vue生态", ["Composition API", "Nuxt.js", "Pinia", "Vite"]),
            ("Angular", ["RxJS/依赖注入", "Angular Universal"]),
            ("新兴框架", ["Svelte", "Solid.js", "Qwik", "Astro"]),
        ], [
            B+"React设计原理(Cassidoo)", B+"Vue.js设计与实现(霍春阳)",
            C+"React官方文档(Beta版)", C+"Vue官方教程",
            W+"Next.js官方文档 - nextjs.org/docs", W+"Vue.js官方文档 - vuejs.org",
            W+"React Patterns - reactpatterns.com", P+"从零手写Mini React/Vue",
        ]),
        ("构建工具", [
            ("Vite", ["ESM原生", "Rollup底层"]),
            ("Webpack", ["loader/plugin", "Module Federation"]),
            ("新兴工具", ["esbuild", "Turbopack", "Rspack", "SWC"]),
            ("包管理", ["npm/yarn/pnpm", "Monorepo(Turborepo/Nx)"]),
        ], [
            W+"Vite官方文档", W+"Webpack Concepts",
            B+"深入浅出Webpack(吴浩麟)", P+"手写简易Bundler",
        ]),
        ("CSS方案", [
            ("原子化CSS", ["Tailwind CSS", "UnoCSS", "Windi CSS"]),
            ("组件样式", ["CSS Modules", "styled-components", "Vanilla Extract"]),
            ("设计系统", ["Ant Design", "Material UI", "TDesign", "shadcn/ui"]),
        ], [
            B+"CSS揭秘(Lea Verou)", W+"Tailwind CSS官方文档",
            W+"CSS-Tricks", C+"CSS Grid/Flexbox全解(Web Bos) ",
        ]),
        ("跨端开发", [
            ("React Native", ["新架构(JSI/Fabric)", "Expo"]),
            ("Flutter", ["Dart语言", "Widget体系", "Impeller渲染"]),
            ("桌面端", ["Electron", "Tauri(Rust)", "Wails(Go)"]),
            ("小程序", ["微信/支付宝小程序", "uni-app", "Taro"]),
        ], [
            B+"Flutter实战", B+"Electron实战",
            W+"Flutter官方文档 - flutter.dev", W+"React Native官方文档",
            W+"微信小程序官方文档", W+"Tauri官方文档 - tauri.app",
        ]),
        ("性能优化", [
            ("Core Web Vitals", ["LCP/FID/CLS"]),
            ("优化手段", ["代码分割", "懒加载", "预加载/预渲染", "Service Worker/PWA"]),
        ], [
            W+"web.dev/performance", W+"Chrome DevTools性能面板",
            W+"Next.js性能优化指南", B+"Web性能权威指南(Grigorik)",
        ]),
    ]),
    ("4. 后端开发", [
        ("Web框架", [
            ("Java", ["Spring Boot", "Spring Cloud", "Quarkus"]),
            ("Python", ["Django", "FastAPI", "Flask"]),
            ("Go", ["Gin", "Fiber", "Echo"]),
            ("Rust", ["Actix-web", "Axum", "Rocket"]),
            ("Node.js", ["Express", "Fastify", "NestJS"]),
        ], [
            B+"Spring实战(第6版)", B+"深入理解Spring Boot(翟永超)",
            W+"FastAPI官方文档", W+"Gin官方文档",
            W+"Spring.io官方文档", C+"Django官方教程",
        ]),
        ("微服务架构", [
            ("服务治理", ["服务发现(Nacos/Consul)", "负载均衡", "熔断降级(Sentinel)", "限流"]),
            ("API网关", ["Kong", "APISIX", "Spring Cloud Gateway", "Envoy"]),
            ("配置中心", ["Nacos", "Apollo", "Consul"]),
            ("分布式事务", ["Seata", "Saga模式", "TCC", "最终一致性"]),
        ], [
            B+"微服务架构设计模式(Richardson)", B+"Spring微服务实战",
            W+"Martin Fowler微服务文章", W+"Sentinel官方文档",
            W+"Nacos官方文档", C+"微服务架构核心20讲(极客时间)",
        ]),
        ("消息队列", [
            ("Kafka", ["高吞吐", "分区机制", "流处理(KSQL)"]),
            ("RabbitMQ", ["AMQP协议", "交换机模式"]),
            ("RocketMQ", ["事务消息", "顺序消息"]),
            ("Pulsar", ["存储计算分离", "多租户"]),
        ], [
            B+"Kafka权威指南(Neha Narkhede)", B+"深入理解Kafka(朱忠华)",
            W+"Kafka官方文档", W+"RabbitMQ官方教程",
            W+"RocketMQ官方文档", P+"基于Kafka构建事件驱动系统",
        ]),
        ("API设计", [
            ("RESTful", ["资源化设计", "HATEOAS", "OpenAPI/Swagger"]),
            ("GraphQL", ["Apollo", "Relay", "Schema设计"]),
            ("gRPC", ["Protobuf", "HTTP/2多路复用", "流式RPC"]),
        ], [
            B+"RESTful Web APIs(Richardson)", W+"Swagger/OpenAPI规范",
            W+"GraphQL官方文档", W+"gRPC官方文档",
            W+"JSON:API规范", C+"Designing RESTful APIs(Udacity) ",
        ]),
        ("认证与授权", [
            ("OAuth 2.0 / OIDC", ["授权码流程", "PKCE", "Keycloak"]),
            ("JWT/Session", ["Token刷新", "黑名单机制"]),
            ("SSO与RBAC", ["CAS", "LDAP", "权限模型设计"]),
        ], [
            W+"OAuth 2.0规范(RFC 6749)", W+"Keycloak官方文档",
            W+"JWT.io", W+"Auth0开发者文档",
            P+"实现OAuth2.0授权服务器", P+"搭建CAS单点登录",
        ]),
        ("任务调度", [
            ("XXL-JOB", ["分片", "失败重试"]),
            ("分布式调度", ["Elastic-Job", "SchedulerX", "DolphinScheduler"]),
            ("工作流", ["Temporal", "Airflow", "Camunda"]),
        ], [
            W+"XXL-JOB官方文档(Gitee)", W+"Apache Airflow官方文档",
            W+"Temporal官方文档", P+"基于Airflow构建数据管道",
        ]),
        ("缓存策略", [
            ("Redis", ["数据结构", "持久化(RDB/AOF)", "集群/哨兵", "缓存穿透/击穿/雪崩"]),
            ("本地缓存", ["Caffeine", "Guava Cache"]),
            ("多级缓存", ["CDN->Nginx->Redis->本地缓存"]),
        ], [
            B+"Redis设计与实现(黄健宏)", B+"Redis实战(Josiah)",
            W+"Redis官方文档", W+"Redis University免费课程",
            C+"Caching at Scale(Facebook/YouTube技术博客) ",
        ]),
    ]),
    ("5. 数据库", [
        ("关系型数据库", [
            ("MySQL", ["InnoDB引擎", "索引优化", "主从复制", "分库分表(ShardingSphere)"]),
            ("PostgreSQL", ["MVCC实现", "丰富类型(JSON/Array)", "PostGIS", "TimescaleDB扩展"]),
            ("Oracle", ["RAC", "DataGuard", "ASM"]),
            ("SQLite", ["嵌入式", "WAL模式", "移动端首选"]),
        ], [
            B+"高性能MySQL(第4版)", B+"MySQL技术内幕:InnoDB存储引擎(姜承尧)",
            B+"PostgreSQL指南:内幕探索", C+"MySQL实战45讲(极客时间)",
            W+"MySQL官方参考手册", W+"PostgreSQL官方文档",
            W+"Use The Index Luke", P+"从零实现简易数据库(CMU Bustub) ",
        ]),
        ("NoSQL数据库", [
            ("文档型", ["MongoDB", "查询/聚合管道", "分片集群"]),
            ("键值型", ["Redis", "Memcached", "etcd(Raft一致性)"]),
            ("宽列存储", ["Cassandra", "HBase", "ScyllaDB"]),
            ("搜索引擎", ["Elasticsearch", "倒排索引", "ELK技术栈", "OpenSearch"]),
        ], [
            B+"MongoDB权威指南", B+"Elasticsearch权威指南(在线免费)",
            W+"Redis官方文档", W+"etcd官方文档",
            W+"Elasticsearch官方指南", C+"MongoDB University免费课程",
        ]),
        ("新兴数据库", [
            ("时序数据库", ["InfluxDB", "TimescaleDB", "TDengine", "VictoriaMetrics"]),
            ("图数据库", ["Neo4j", "JanusGraph", "NebulaGraph", "Amazon Neptune"]),
            ("向量数据库", ["Milvus", "Pinecone", "Weaviate", "Chroma/Qdrant"]),
            ("列式/OLAP", ["ClickHouse", "Doris/StarRocks", "DuckDB", "BigQuery"]),
        ], [
            W+"ClickHouse官方文档", W+"Neo4j官方文档(Graph Academy)",
            W+"Milvus官方文档", W+"TDengine官方文档",
            B+"ClickHouse原理解析(朱凯)", C+"CMU 15-721 高级数据库系统 ",
        ]),
        ("数据中间件", [
            ("分库分表", ["ShardingSphere", "Vitess", "MyCat"]),
            ("数据同步", ["Canal", "Debezium", "Flink CDC", "Maxwell"]),
            ("连接池", ["HikariCP", "Druid"]),
        ], [
            W+"ShardingSphere官方文档", W+"Debezium官方文档",
            W+"Canal(GitHub/Alibaba)", W+"Flink CDC官方文档",
        ]),
    ]),
    ("6. 云原生与DevOps", [
        ("容器技术", [
            ("Docker", ["Dockerfile最佳实践", "多阶段构建", "网络/存储", "Compose"]),
            ("容器运行时", ["containerd", "CRI-O", "gVisor/Kata安全容器"]),
            ("镜像管理", ["Harbor", "镜像优化(Alpine/Distroless)"]),
        ], [
            B+"Docker技术入门与实战(杨保华)", W+"Docker官方文档",
            W+"Dockerfile最佳实践指南", C+"Play with Docker在线实验",
            P+"容器化部署全栈应用", P+"多阶段构建减小镜像体积90%",
        ]),
        ("Kubernetes", [
            ("核心概念", ["Pod/Deployment/Service", "ConfigMap/Secret", "PV/PVC", "Ingress/Gateway API"]),
            ("调度与编排", ["HPA/VPA", "亲和性/污点容忍", "自定义调度器"]),
            ("生态工具", ["Helm", "Kustomize", "ArgoCD(声明式GitOps)", "KEDA(事件驱动)"]),
            ("Operator模式", ["CRD/Controller", "Operator SDK"]),
        ], [
            B+"Kubernetes权威指南(第6版)", B+"Kubernetes in Action(第2版)",
            B+"深入剖析Kubernetes(张磊)", C+"Kubernetes官方教程",
            C+"CNCF Kubernetes认证(CKA/CKAD)", W+"Kubernetes官方文档",
            P+"K3s/MicroK8s本地搭建集群", P+"手写K8s Operator",
        ]),
        ("CI/CD", [
            ("流水线", ["GitHub Actions", "GitLab CI", "Jenkins", "Tekton"]),
            ("策略", ["蓝绿部署", "金丝雀发布", "滚动更新", "A/B测试"]),
            ("质量门", ["SonarQube", "单元测试", "E2E测试", "安全扫描"]),
        ], [
            B+"持续交付(Jez Humble)", W+"GitHub Actions官方文档",
            W+"GitLab CI官方文档", W+"ArgoCD官方文档",
            P+"从零搭建GitOps工作流(ArgoCD+GitHub)", P+"蓝绿部署+K8s实现",
        ]),
        ("可观测性", [
            ("监控", ["Prometheus + Grafana", "Metrics/Logs/Traces", "OpenTelemetry"]),
            ("日志", ["ELK/Loki", "日志采集(Fluentd/Bit)", "结构化日志"]),
            ("链路追踪", ["Jaeger", "Zipkin", "SkyWalking"]),
        ], [
            B+"Prometheus监控实战(Brian Brazil)", W+"Prometheus官方文档",
            W+"Grafana官方文档", W+"OpenTelemetry官方文档",
            W+"Loki(Grafana)文档", P+"搭建Prometheus+Grafana+AlertManager",
        ]),
        ("IaC(基础设施即代码)", [
            ("Terraform", ["HCL语言", "Provider生态", "Terraform Cloud/Atlantis"]),
            ("Ansible", ["Playbook", "无Agent架构"]),
            ("Pulumi", ["通用编程语言定义基础设施"]),
        ], [
            B+"Terraform:Up & Running(Brikman)", W+"Terraform官方文档",
            W+"Ansible官方文档", C+"HashiCorp Learn在线教程",
            P+"用Terraform部署AWS/阿里云ECS集群",
        ]),
        ("服务网格", [
            ("Istio", ["Sidecar模式", "Envoy代理", "流量管理/安全"]),
            ("无Sidecar方案", ["Cilium(eBPF)", "Istio Ambient Mesh"]),
        ], [
            W+"Istio官方文档", B+"Istio服务网格解析(Lee Calcote)",
            W+"Cilium官方文档(eBPF)", W+"Envoy Proxy官方文档",
        ]),
    ]),
    ("7. 人工智能与机器学习", [
        ("机器学习基础", [
            ("经典算法", ["线性/逻辑回归", "决策树/随机森林", "SVM", "朴素贝叶斯", "K-Means/PCA"]),
            ("集成学习", ["XGBoost", "LightGBM", "CatBoost", "Stacking/Blending"]),
            ("特征工程", ["特征选择", "编码/归一化", "交叉验证"]),
        ], [
            B+"统计学习方法(李航)", B+"机器学习(西瓜书/周志华)",
            B+"Pattern Recognition and Machine Learning(Bishop)",
            B+"Hands-On ML(O'Reilly/Géron)", C+"吴恩达 Machine Learning(Coursera)",
            C+"机器学习基石/技法(林轩田)", W+"Kaggle竞赛平台",
            P+"Kaggle Titanic/Tabular实战", P+"Scikit-learn官方示例",
        ]),
        ("深度学习", [
            ("框架", ["PyTorch(主流)", "TensorFlow/Keras", "JAX(高性能)", "PaddlePaddle"]),
            ("CV(计算机视觉)", ["CNN(ResNet/EfficientNet)", "YOLO系列", "ViT/Transformer视觉", "Stable Diffusion"]),
            ("NLP(自然语言处理)", ["Transformer架构", "BERT/GPT系列", "LLaMA/开源大模型", "Embedding/向量化"]),
        ], [
            B+"深度学习(花书/Goodfellow)", B+"动手学深度学习(d2l.ai/李沐) ",
            C+"李沐 动手学深度学习(B站/免费)", C+"Stanford CS224N(NLP)",
            C+"Stanford CS231N(CV)", C+"Fast.ai 深度学习实战",
            P+"d2l.ai配套代码(Jupyter)", P+"复现ResNet训练ImageNet",
            W+"Papers With Code", W+"Hugging Face - huggingface.co",
        ]),
        ("大模型(LLM)", [
            ("基础模型", ["GPT-4/5系列", "Claude", "Gemini", "DeepSeek", "QWEN/通义千问"]),
            ("核心技术", ["Prompt Engineering", "RAG(检索增强)", "Fine-tuning/LoRA", "RLHF/DPO"]),
            ("应用开发", ["LangChain", "LlamaIndex", "Semantic Kernel", "Dify/低代码LLM平台"]),
            ("推理优化", ["量化(GGUF/GPTQ)", "vLLM/TGI部署", "KV Cache优化", "模型蒸馏"]),
        ], [
            C+"吴恩达 LLM Application Development", C+"吴恩达 Building Systems with ChatGPT",
            C+"李宏毅 生成式AI导论", W+"Hugging Face NLP Course",
            W+"LangChain/LlamaIndex官方文档", W+"Ollama本地大模型部署",
            W+"OpenAI Cookbook", P+"RAG从零实现(LangChain+Chroma)",
            P+"LoRA微调LLaMA开源模型", P+"vLLM部署大模型推理服务",
        ]),
        ("AI Agent", [
            ("框架", ["AutoGPT", "MetaGPT", "CrewAI", "AutoGen"]),
            ("能力模块", ["规划/推理", "工具调用(Function Call)", "记忆管理", "多Agent协作"]),
            ("MCP协议", ["Model Context Protocol", "Agent工具生态"]),
        ], [
            W+"LangChain Agent文档", W+"AutoGen(Microsoft)官方文档",
            W+"CrewAI官方文档", W+"MCP协议规范(GitHub)",
            C+"吴恩达 AI Agentic Design Patterns", P+"构建Multi-Agent协作系统",
        ]),
        ("MLOps", [
            ("实验管理", ["MLflow", "Weights & Biases", "TensorBoard"]),
            ("训练平台", ["Kubeflow", "Ray", "AWS SageMaker"]),
            ("模型部署", ["Triton Inference Server", "TorchServe", "BentoML"]),
            ("特征存储", ["Feast", "Tecton"]),
        ], [
            B+"MLOps工程实践(Google)", W+"MLflow官方文档",
            W+"Kubeflow官方文档", W+"Weights & Biases官方文档",
            C+"Made With ML(在线免费课程)", P+"MLflow+Kubeflow搭建ML平台",
        ]),
        ("强化学习", [
            ("基础", ["Markov决策过程", "Q-Learning", "Policy Gradient"]),
            ("深度RL", ["DQN", "PPO", "A3C", "SAC"]),
            ("前沿", ["RLHF", "GRPO(DeepSeek)"]),
        ], [
            B+"Reinforcement Learning(Sutton&Barto)", C+"David Silver RL课程(DeepMind)",
            C+"李宏毅 深度强化学习", W+"OpenAI Spinning Up(RL教程)",
            P+"Gym/Gymnasium环境实战",
        ]),
    ]),
    ("8. 大数据", [
        ("计算引擎", [
            ("批处理", ["Spark(核心)", "MapReduce", "Presto/Trino(OLAP)"]),
            ("流处理", ["Flink(状态/窗口)", "Kafka Streams", "Spark Streaming", "RisingWave"]),
            ("交互式查询", ["Impala", "Drill", "StarRocks"]),
        ], [
            B+"Spark权威指南(Chambers)", B+"Flink原理与实践(鲁蔚征)",
            B+"Streaming Systems(Akidau/Google)", C+"Apache Spark官方教程",
            W+"Flink官方文档(中文版)", W+"Trino官方文档",
            P+"Spark+Iceberg构建数据湖", P+"Flink实时计算(阿里云实战)",
        ]),
        ("数据湖与仓库", [
            ("数据仓库", ["Hive", "Snowflake(云原生)", "Databricks(Lakehouse)", "Redshift"]),
            ("数据湖", ["Delta Lake", "Apache Iceberg", "Apache Hudi"]),
            ("湖仓一体", ["Lakehouse架构", "格式选型对比"]),
        ], [
            B+"数据仓库工具箱(Kimball)", W+"Databricks官方文档",
            W+"Delta Lake官方文档", W+"Iceberg官方文档",
            C+"Databricks Academy免费课程", P+"Spark+Delta搭建Lakehouse",
        ]),
        ("数据集成与ETL", [
            ("工作流调度", ["Apache Airflow", "DolphinScheduler", "Dagster"]),
            ("数据集成", ["Apache NiFi", "Airbyte", "Fivetran"]),
            ("数据转换", ["dbt(T)", "Spark SQL/JDBC"]),
        ], [
            B+"Data Pipelines with Airflow(Harenslak)", W+"Airflow官方文档",
            W+"dbt官方文档", W+"Airbyte官方文档",
            P+"dbt+Airflow构建ELT流水线",
        ]),
        ("数据可视化", [
            ("BI工具", ["Tableau", "Power BI", "Metabase", "Superset", "FineBI"]),
            ("可视化库", ["ECharts", "D3.js", "Plotly", "matplotlib/seaborn"]),
        ], [
            B+"用数据讲故事(Nussbaumer)", W+"ECharts官方示例",
            W+"D3.js Gallery", W+"Superset官方文档",
            C+"Tableau Public免费学习",
        ]),
        ("数据治理", [
            ("元数据管理", ["Atlas", "DataHub", "Amundsen"]),
            ("数据质量", ["Great Expectations", "Soda", "Deequ"]),
            ("数据血缘/目录", ["数据地图", "影响分析"]),
        ], [
            W+"DataHub官方文档(LinkedIn开源)", W+"Great Expectations官方文档",
            W+"Apache Atlas官方文档", B+"数据治理(Data Governance)",
        ]),
    ]),
    ("9. 信息安全", [
        ("网络安全", [
            ("边界防护", ["防火墙", "WAF(Web应用防火墙)", "IDS/IPS"]),
            ("安全架构", ["零信任(ZTNA)", "SASE", "微分段"]),
            ("加密通信", ["TLS/mTLS", "VPN/IPSec", "SSH"]),
        ], [
            B+"网络安全基础(Cisco Press)", B+"白帽子讲Web安全(吴翰清)",
            C+"Stanford CS253 Web Security", W+"NIST网络安全框架",
            W+"Cloudflare学习中心", P+"搭建pfSense防火墙",
        ]),
        ("应用安全", [
            ("OWASP Top 10", ["注入攻击(SQL/XSS/CSRF)", "SSRF", "认证失效", "敏感数据泄露"]),
            ("安全测试", ["SAST(静态分析)", "DAST(动态分析)", "渗透测试", "Fuzzing模糊测试"]),
            ("供应链安全", ["SBOM", "依赖扫描", "SLSA框架"]),
        ], [
            B+"Web安全开发指南(Hoffman)", W+"OWASP Top 10(2021)",
            W+"OWASP Testing Guide", W+"OWASP Cheat Sheet系列",
            W+"PortSwigger Web Security Academy(免费)", P+"OWASP WebGoat/ DVWA靶场练习",
            P+"Burp Suite渗透测试实战", P+"参与Bug Bounty(漏洞悬赏)",
        ]),
        ("数据与隐私安全", [
            ("加密技术", ["对称(AES)/非对称(RSA/ECC)", "哈希(SHA/Argon2)", "同态加密"]),
            ("隐私合规", ["GDPR", "个人信息保护法", "数据分类分级", "脱敏技术"]),
            ("密钥管理", ["HSM", "KMS(Vault/AWS KMS)", "证书管理(Let's Encrypt)"]),
        ], [
            B+"密码编码学与网络安全(Stallings)", C+"Stanford/Coursera Cryptography I(Boneh)",
            W+"Cryptopals密码学挑战", W+"HashiCorp Vault官方文档",
            W+"Let's Encrypt官方文档",
        ]),
        ("安全运营", [
            ("SOC体系", ["SIEM(Splunk/ELK)", "SOAR自动化", "XDR"]),
            ("威胁情报", ["MITRE ATT&CK", "ATT&CK for Cloud", "威胁狩猎"]),
        ], [
            W+"MITRE ATT&CK框架 - attack.mitre.org", W+"Splunk免费培训",
            W+"Elastic Security文档", B+"蓝队实战(Blue Team Handbook)",
        ]),
        ("云安全", [
            ("CSPM", ["云安全态势管理", "合规检测"]),
            ("CWPP", ["云工作负载保护", "容器安全(Falco/Trivy)"]),
            ("CIEM", ["云基础设施权限管理"]),
        ], [
            W+"AWS Security Hub", W+"Falco(CNCF运行时安全)官方文档",
            W+"Trivy(Aqua Security)漏洞扫描器", C+"AWS云安全认证专用训练",
        ]),
    ]),
    ("10. 移动端开发", [
        ("iOS生态", [
            ("语言", ["Swift", "Objective-C"]),
            ("UI框架", ["SwiftUI(最新)", "UIKit"]),
            ("工具链", ["Xcode", "CocoaPods/SPM", "TestFlight"]),
        ], [
            B+"Swift编程权威指南", W+"Apple Swift官方文档(Swift.org)",
            C+"Stanford CS193p SwiftUI(免费)", W+"Apple人机界面指南(HIG)",
            P+"开发并发布一个iOS App(App Store)",
        ]),
        ("Android生态", [
            ("语言", ["Kotlin(主流)", "Java"]),
            ("UI框架", ["Jetpack Compose(最新)", "View系统"]),
            ("架构组件", ["ViewModel/LiveData/Flow", "Room数据库", "Navigation"]),
        ], [
            B+"Kotlin实战(Dmitry Jemerov)", W+"Android官方开发者文档",
            C+"Android Basics with Compose(Google官方/免费)",
            W+"Kotlin官方文档 - kotlinlang.org", P+"发布Google Play应用",
        ]),
        ("跨平台方案", [
            ("Flutter", ["Dart", "自渲染引擎Skia/Impeller", "Floor/Drift数据库"]),
            ("React Native", ["Bridge/JSI新架构", "Expo生态"]),
            ("鸿蒙(HarmonyOS)", ["ArkTS语言", "ArkUI框架", "一次开发多端部署"]),
        ], [
            W+"Flutter官方文档", W+"React Native官方文档",
            W+"鸿蒙开发者文档", C+"Flutter Codelabs(Google)",
            P+"Flutter/RN实现同款App两端对比", P+"鸿蒙元服务开发",
        ]),
        ("发布与运营", [
            ("应用商店", ["App Store审核", "Google Play", "TestFlight/内部测试"]),
            ("ASO/增长", ["关键词优化", "转化率优化"]),
        ], [
            W+"App Store审核指南", W+"Google Play政策中心",
            W+"App Annie/Data.ai数据分析",
        ]),
    ]),
    ("11. 软件测试", [
        ("测试类型", [
            ("功能测试", ["单元测试", "集成测试", "E2E端到端测试", "回归测试"]),
            ("非功能测试", ["性能测试", "安全测试", "兼容性测试", "可用性测试"]),
        ], [
            B+"软件测试的艺术(Myers)", B+"Google软件测试之道",
            B+"测试驱动开发(Kent Beck)", C+"软件测试(南京大学/中国MOOC)",
        ]),
        ("测试工具", [
            ("单元测试", ["JUnit(Mockito)", "pytest", "Jest/Vitest(前端)", "Go testing"]),
            ("E2E/UI", ["Playwright(现代化)", "Cypress", "Selenium", "Appium(移动端)"]),
            ("性能测试", ["JMeter", "k6(Grafana)", "Locust(Python)", "Gatling(Scala)"]),
            ("安全测试", ["OWASP ZAP", "Burp Suite", "Nuclei"]),
        ], [
            W+"Playwright官方文档", W+"Cypress官方文档",
            W+"Jest官方文档", W+"k6官方文档(Grafana)",
            W+"Locust官方文档", P+"为真实项目编写完整测试套件",
        ]),
        ("测试策略", [
            ("测试金字塔", ["单元>集成>E2E"]),
            ("TDD/BDD", ["红绿重构", "Cucumber/Behave"]),
            ("持续测试", ["CI集成", "覆盖率报告", "变异测试"]),
        ], [
            W+"Martin Fowler 测试金字塔", W+"Cucumber官方文档",
            P+"CI流水线集成自动化测试(覆盖率>80%)",
        ]),
    ]),
    ("12. 区块链与Web3", [
        ("公链技术", [
            ("Layer 1", ["Bitcoin", "Ethereum(EVM)", "Solana(高TPS)", "Aptos/Sui(Move)"]),
            ("Layer 2", ["Optimistic Rollup(Arbitrum/Optimism)", "ZK Rollup(zkSync/StarkNet)", "侧链(Polygon)"]),
            ("共识机制", ["PoW", "PoS", "DPoS", "PBFT"]),
        ], [
            B+"精通比特币(Andreas)", B+"精通以太坊(Andreas)",
            W+"Bitcoin白皮书", W+"Ethereum官方文档",
            W+"Solana开发者文档", C+"MIT Blockchain and Money(Gensler)",
        ]),
        ("智能合约", [
            ("Solidity(EVM)", ["ERC标准(20/721/1155)", "OpenZeppelin", "Foundry/Hardhat", "重入/溢出等漏洞"]),
            ("Move语言", ["Aptos/Sui合约", "资源模型", "Move Prover形式化验证"]),
            ("Rust(Wasm)", ["ink!(Polkadot)", "Solana Program"]),
        ], [
            W+"Solidity官方文档", W+"OpenZeppelin Contracts",
            W+"Foundry官方文档", P+"CryptoZombies交互式Solidity教程",
            P+"Ethernaut CTF安全挑战", P+"Deploy合约到测试网(Goerli/Sepolia)",
        ]),
        ("应用生态", [
            ("DeFi", ["DEX/AMM", "借贷协议", "稳定币", "收益聚合器"]),
            ("NFT", ["NFT标准", "交易市场", "GameFi"]),
            ("DAO", ["治理机制", "多签钱包", "去中心化自治"]),
        ], [
            W+"DeFi Llama数据平台", W+"OpenSea开发者文档",
            W+"Uniswap V3文档", C+"DeFi Primitives(Finematics/YouTube)",
        ]),
        ("联盟链", [
            ("Hyperledger Fabric", ["通道/链码", "私有数据"]),
            ("国内平台", ["长安链", "FISCO BCOS", "蚂蚁链"]),
        ], [
            W+"Hyperledger Fabric官方文档", W+"FISCO BCOS官方文档(中文)",
            W+"长安链ChainMaker文档", P+"搭建FISCO BCOS联盟链+WeBase管理",
        ]),
    ]),
    ("13. 物联网(IoT)", [
        ("通信协议", [
            ("应用层", ["MQTT(主流)", "CoAP(资源受限)", "HTTP/2(云IoT)", "AMQP"]),
            ("网络/传输", ["WiFi/BLE/Zigbee/Z-Wave", "LoRa/NB-IoT(低功耗广域)", "5G/eMTC"]),
        ], [
            W+"MQTT v5.0规范", W+"HiveMQ MQTT Essentials系列",
            B+"IoT开发实战(MQTT+CoAP)", P+"ESP32+MQTT连接云平台实践",
        ]),
        ("IoT平台", [
            ("云IoT", ["AWS IoT Core", "阿里云IoT", "腾讯云IoT", "ThingsBoard"]),
            ("消息中间件", ["EMQX(MQTT Broker)", "VerneMQ"]),
        ], [
            W+"AWS IoT Core文档", W+"阿里云物联网平台文档",
            W+"EMQX官方文档(中文)", W+"ThingsBoard官方文档",
        ]),
        ("边缘计算", [
            ("框架", ["KubeEdge", "EdgeX Foundry", "OpenYurt", "Baetyl"]),
            ("场景", ["视频流边缘AI", "工业IoT网关"]),
        ], [
            W+"KubeEdge官方文档", W+"EdgeX Foundry官方文档",
            C+"Edge Computing(Coursera)", P+"树莓派+EdgeX边缘计算",
        ]),
        ("嵌入式系统", [
            ("硬件", ["ESP32/Arduino", "树莓派", "ARM Cortex-M", "RISC-V嵌入式"]),
            ("RTOS", ["FreeRTOS", "Zephyr", "RT-Thread(国产)"]),
        ], [
            W+"ESP-IDF编程指南(乐鑫)", W+"Arduino官方文档",
            W+"FreeRTOS官方文档", W+"RT-Thread官方文档(中文)",
            P+"ESP32+FreeRTOS+MQTT智能设备",
        ]),
    ]),
    ("14. 低代码与AI编程", [
        ("低代码平台", [
            ("企业级", ["OutSystems", "Mendix", "Salesforce Lightning"]),
            ("国内平台", ["简道云", "轻流", "明道云", "钉钉宜搭"]),
        ], [
            W+"OutSystems开发者文档", W+"Mendix Academy免费学习",
            W+"简道云帮助文档", P+"用简道云搭建完整业务系统",
        ]),
        ("零代码/无代码", [
            ("数据库类", ["Airtable", "Notion", "飞书多维表格"]),
            ("自动化", ["Zapier", "Make(Integromat)", "n8n"]),
        ], [
            W+"Notion API文档", W+"Airtable API文档",
            W+"n8n官方文档(开源)", P+"Zapier/Make构建自动化工作流",
        ]),
        ("AI编程助手", [
            ("代码生成", ["GitHub Copilot", "Cursor", "CodeBuddy", "Windsurf/Cline"]),
            ("流程自动化", ["AI生成API/页面", "Text-to-SQL"]),
        ], [
            W+"GitHub Copilot文档", W+"Cursor官方文档",
            P+"AI辅助开发完整项目(全流程记录)", P+"对比Copilot/Cursor效率提升",
        ]),
        ("可视化搭建", [
            ("页面搭建", ["Retool", "Appsmith", "ToolJet"]),
            ("流程编排", ["Camunda Modeler", "Temporal UI"]),
        ], [
            W+"Appsmith官方文档(开源)", W+"Retool官方文档",
            W+"ToolJet官方文档", P+"用Appsmith搭建内部管理后台",
        ]),
    ]),
    ("15. 项目管理与职业发展", [
        ("项目管理", [
            ("敏捷方法论", ["Scrum", "Kanban(看板)", "极限编程(XP)"]),
            ("DevOps/DevSecOps", ["CI/CD文化", "持续反馈", "安全左移"]),
            ("平台工程", ["IDP(内部开发平台)", "Backstage(Spotify开源)", "自助服务"]),
        ], [
            B+"敏捷软件开发(Cockburn)", B+"DevOps实践指南(Kim)",
            B+"凤凰项目(Kim)", B+"加速(Accelerate/Forsgren)",
            W+"Scrum Guide - scrumguides.org", W+"Backstage(Spotify)官方文档",
            C+"Google Project Management(Coursera)",
        ]),
        ("架构设计", [
            ("架构模式", ["分层架构/六边形架构", "CQRS/Event Sourcing", "DDD领域驱动设计", "EDA事件驱动"]),
            ("架构属性", ["高可用/容错", "可扩展/弹性", "CAP定理取舍", "设计原则(SOLID/KISS)"]),
        ], [
            B+"领域驱动设计(Evans)", B+"实现领域驱动设计(Vernon)", B+"软件架构:架构模式(Vernon)",
            B+"Designing Data-Intensive Applications(DDIA)", B+"软件架构设计(Richards)",
            B+"系统设计面试(Sys Design Interview)", C+"DDD实践(极客时间)",
            W+"Martin Fowler博客 - martinfowler.com", W+"InfoQ架构专栏",
            P+"设计并实现一个微服务系统(从0到1)",
        ]),
        ("系统设计", [
            ("经典场景", ["短链系统", "秒杀系统", "IM系统", "推荐系统", "搜索引擎"]),
            ("容量规划", ["QPS/TPS估算", "数据库选型", "缓存/队列使用"]),
        ], [
            W+"System Design Primer(GitHub/donnemartin)",
            W+"ByteByteGo系统设计(YouTube/Newsletter)",
            C+"Grokking the System Design Interview", P+"手绘并实现短链/秒杀系统方案",
        ]),
        ("职业发展", [
            ("技术路线", ["T型人才", "全栈vs专精", "技术管理双通道"]),
            ("影响力建设", ["技术博客", "开源贡献", "技术分享", "专利/论文"]),
            ("面试准备", ["LeetCode/算法", "系统设计面试", "行为面试(STAR)"]),
            ("行业认证", ["AWS/Azure/GCP", "CKA/CKAD(Kubernetes)", "CISSP(信息安全)", "PMP(项目管理)"]),
        ], [
            B+"软技能:代码之外的生存指南(John Sonmez)", B+"程序员修炼之道(Hunt&Thomas)",
            W+"LeetCode - leetcode.com", W+"牛客网 - nowcoder.com",
            W+"Roadmap.sh 开发者学习路线", W+"GitHub Trending/Explore",
            W+"InfoQ/掘金/美团技术博客/字节技术博客", P+"坚持写技术博客每周一篇",
            P+"参与知名开源项目提交PR", P+"模拟系统设计面试(录音复盘)",
        ]),
    ]),
]

# ============ XMind XML 生成函数 ============

def leaf_topics(items):
    """将字符串列表转为 XMind topic XML"""
    result = []
    for item in items:
        result.append(f'''
                <topic id="{gen_id()}">
                    <title>{xml_escape(item)}</title>
                </topic>''')
    return result


def topic_xml(node, depth=0):
    """递归: 将节点转为 XMind topic XML，支持资源节点"""
    if len(node) == 2:
        title, children = node[0], node[1]
        resources = None
    else:
        title, children, resources = node[0], node[1], node[2]

    has_children = children is not None
    has_resources = resources is not None

    if not has_children and not has_resources:
        return f'''<topic id="{gen_id()}"><title>{xml_escape(title)}</title></topic>'''

    sub_items = []
    if has_children and isinstance(children, list) and len(children) > 0:
        first = children[0]
        if isinstance(first, str):
            sub_items = leaf_topics(children)
        else:
            for child in children:
                sub_items.append(topic_xml(child, depth + 1))

    # 添加资源节点（作为子节点，附带特殊标识）
    if has_resources:
        # 按类型分组
        books = [r for r in resources if r.startswith(B)]
        courses = [r for r in resources if r.startswith(C)]
        websites = [r for r in resources if r.startswith(W)]
        practice = [r for r in resources if r.startswith(P)]

        resource_groups = []
        if books:
            resource_groups.append((f"📖 经典书籍({len(books)}本)", books))
        if courses:
            resource_groups.append((f"🎓 权威课程({len(courses)}门)", courses))
        if websites:
            resource_groups.append((f"🔗 官方文档/网站({len(websites)}个)", websites))
        if practice:
            resource_groups.append((f"💻 实战项目({len(practice)}个)", practice))

        if resource_groups:
            res_parent_id = gen_id()
            res_items = []
            for group_title, group_items in resource_groups:
                leaf_xmls = []
                for item in group_items:
                    lid = gen_id()
                    leaf_xmls.append(f'''
                        <topic id="{lid}">
                            <title>{xml_escape(item)}</title>
                        </topic>''')
                gid = gen_id()
                res_items.append(f'''
                        <topic id="{gid}">
                            <title>{xml_escape(group_title)}</title>
                            <children>
                                <topics type="attached">
                                    {"".join(leaf_xmls)}
                                </topics>
                            </children>
                        </topic>''')

            res_xml = f'''
            <topic id="{res_parent_id}">
                <title>📚 推荐学习资源</title>
                <children>
                    <topics type="attached">
                        {"".join(res_items)}
                    </topics>
                </children>
            </topic>'''
            sub_items.insert(0, res_xml)

    sub_xml = "\n".join(sub_items)
    return f'''
            <topic id="{gen_id()}">
                <title>{xml_escape(title)}</title>
                <children>
                    <topics type="attached">
                        {sub_xml}
                    </topics>
                </children>
            </topic>'''


# ============ 生成 XMind 文件 ============
topics_xml_list = []
for item in CATALOG:
    topics_xml_list.append(topic_xml(item, 0))

all_topics_xml = "\n".join(topics_xml_list)

content_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<xmap-content xmlns="urn:xmind:xmap:xmlns:content:2.0"
              xmlns:fo="http://www.w3.org/1999/XSL/Format"
              xmlns:svg="http://www.w3.org/2000/svg"
              xmlns:xhtml="http://www.w3.org/1999/xhtml"
              xmlns:xlink="http://www.w3.org/1999/xlink"
              timestamp="{ts()}" version="2.0">
    <sheet id="{gen_id()}" timestamp="{ts()}">
        <topic id="{gen_id()}" timestamp="{ts()}" structure-class="org.xmind.ui.logic.right">
            <title>IT行业全领域知识图谱（含学习资源）</title>
            <children>
                <topics type="attached">
{all_topics_xml}
                </topics>
            </children>
        </topic>
        <title>知识图谱</title>
    </sheet>
</xmap-content>'''

manifest_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<manifest xmlns="urn:xmind:xmap:xmlns:manifest:1.0">
    <file-entry full-path="content.xml" media-type="text/xml"/>
</manifest>'''

# 创建 ZIP (XMind 文件)
with zipfile.ZipFile(OUTPUT, 'w', zipfile.ZIP_DEFLATED) as zf:
    zf.writestr('content.xml', content_xml)
    zf.writestr('META-INF/manifest.xml', manifest_xml)

file_size = os.path.getsize(OUTPUT)
print(f"✅ XMind 文件已生成: {OUTPUT}")
print(f"   文件大小: {file_size / 1024:.1f} KB")
print(f"   包含 {len(CATALOG)} 大领域 + 权威学习资源")
