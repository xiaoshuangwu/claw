#!/usr/bin/env python3
"""生成 IT 知识精讲 Excel —— 知识点重点、面试考查点、精讲"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import os

OUTPUT = os.path.join(os.path.dirname(__file__), "IT知识精讲.xlsx")

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
SUB_FILL = PatternFill("solid", fgColor="D6E4F0")
SUB_FONT = Font(name="Arial", bold=True, size=10)
NORMAL_FONT = Font(name="Arial", size=10)
WRAP_ALIGN = Alignment(wrap_text=True, vertical="top")
HEADER_ALIGN = Alignment(wrap_text=True, vertical="center", horizontal="center")
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"))

HEADERS = ["知识领域", "知识点", "核心重点", "面试考查点", "精讲/要点说明"]
COL_WIDTHS = [18, 28, 40, 40, 55]

def setup_sheet(ws, title):
    ws.title = title
    for i, (h, w) in enumerate(zip(HEADERS, COL_WIDTHS), 1):
        cell = ws.cell(row=1, column=i, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGN
        cell.border = THIN_BORDER
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:E1"
    return ws

def write_rows(ws, rows):
    for r_idx, row_data in enumerate(rows, 2):
        for c_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = NORMAL_FONT
            cell.alignment = WRAP_ALIGN
            cell.border = THIN_BORDER
            # 知识领域列加粗/背景
            if c_idx == 1 and val:
                cell.font = SUB_FONT
                cell.fill = SUB_FILL

def build_data():
    return {
        "1-计算机基础": [
            # --- 数据结构与算法 ---
            ("数据结构与算法", "数组与链表",
             "连续内存vs链式存储；随机访问O(1) vs 顺序访问O(n)；缓存友好性",
             "反转链表(递归+迭代)、LRU缓存实现、两数之和(哈希表)、环检测(快慢指针)",
             "数组适合读多写少，链表适合频繁增删。面试高频题：链表反转必手写，注意边界条件(空链表/单节点)。LRU是经典设计题，需同时掌握LinkedHashMap和哈希+双向链表两种实现。"),
            ("数据结构与算法", "栈与队列",
             "栈LIFO、队列FIFO、单调栈/单调队列的应用场景、双端队列deque",
             "用栈实现队列(两个栈)、有效括号匹配、接雨水(单调栈)、滑动窗口最大值(单调队列)",
             "单调栈是面试最爱：找下一个更大/更小元素用递减/递增栈。接雨水三种解法(双指针/动态规划/单调栈)都要会。滑动窗口最大值用deque存下标，复杂度O(n)。"),
            ("数据结构与算法", "哈希表与字典",
             "哈希函数设计、冲突解决(拉链法/开放寻址)、负载因子与扩容、Python dict底层原理",
             "两数之和、字母异位词分组、设计HashMap、哈希表vs数组做计数统计",
             "Python 3.6+ dict保持插入顺序。面试常问rehash过程，开放寻址vs拉链的优缺点。两数之和用哈希表O(n)，不要用暴力O(n²)。"),
            ("数据结构与算法", "二叉树与BST",
             "遍历方式(前中后序/层序)、BST性质(左小右大)、平衡树(AVL/红黑树)",
             "二叉树遍历递归+迭代、验证BST、最近公共祖先(LCA)、二叉树最大深度/min深度",
             "二叉树递归三板斧：终止条件、处理当前节点、递归子节点。LCA是面试必考：分别查找p和q的路径，找最后一个相同节点。迭代遍历用栈模拟递归过程。"),
            ("数据结构与算法", "堆与优先队列",
             "大顶堆/小顶堆、堆化O(n)、插入/删除O(logn)、堆排序",
             "TopK问题(小顶堆O(nlogk))、合并K个有序链表、数据流中位数(大小堆)、任务调度器",
             "TopK系列是面试宠儿：找第K大用小顶堆只维持K个元素；合并K个有序链表用最小堆每次取最小值。中位数问题用两个堆(大顶堆存小半+小顶堆存大半)。"),
            ("数据结构与算法", "排序算法",
             "快排(平均O(nlogn)/最坏O(n²))、归并(稳定O(nlogn)需O(n)空间)、堆排(不稳定原地O(nlogn))",
             "手写快速排序(partition函数)、归并排序、排序算法稳定性与适用场景、外排序思路",
             "快排partition是必考手写代码：选pivot、双指针交换。稳定性：冒泡/插入/归并稳定；快排/堆排/选择不稳定。面试追问：1TB数据排序怎么办→外排序(分块+归并)。"),
            ("数据结构与算法", "动态规划",
             "DP三要素(状态定义/转移方程/边界条件)、自顶向下(记忆化)vs自底向上(递推)",
             "爬楼梯/斐波那契、背包问题(0-1/完全)、最长公共子序列LCS、编辑距离、股票买卖系列",
             "DP入门从斐波那契理解记忆化搜索→递推。背包是经典模型：0-1背包从后往前遍历、完全背包从前往后。面试套路：先定义dp[i]含义→找递推关系→初始化base case。"),
            ("数据结构与算法", "贪心与回溯",
             "贪心：局部最优→全局最优需证明、区间调度问题；回溯：递归枚举+剪枝优化",
             "跳跃游戏、区间合并/调度、N皇后(回溯+剪枝)、全排列(回溯)、括号生成",
             "贪心不能求全局最优时需用回溯。回溯模板：终止条件→for遍历→做选择→递归→撤销选择。剪枝是加分项(排序去重、剩余元素不够等)。"),
            ("数据结构与算法", "图论",
             "图的表示(邻接矩阵/邻接表)、DFS/BFS遍历、最短路径(Dijkstra/Floyd/Bellman-Ford)、拓扑排序",
             "课程表(拓扑排序)、岛屿数量(DFS/BFS)、克隆图、最短路径问题、并查集(连通性)",
             "图论面试以BFS/DFS和拓扑排序为主。岛屿问题扩展：矩阵DFS模板(边界检查+标记已访问)。拓扑排序用入度表+BFS队列，检测环。并查集解决连通性问题。"),
            # --- 操作系统 ---
            ("操作系统", "进程与线程",
             "进程是资源分配单位、线程是CPU调度单位；PCB/TCB；上下文切换开销；进程间通信IPC",
             "进程vs线程的区别与联系、协程vs线程、进程通信方式(管道/消息队列/共享内存/信号)、上下文切换过程",
             "经典八股：进程线程区别(开销/共享/独立性)。协程(Goroutine/Python asyncio)用户态调度更轻量。IPC方式需知道每种的特点：共享内存最快但需同步、管道半双工。"),
            ("操作系统", "死锁",
             "死锁四条件(互斥/占有且等待/不可抢占/循环等待)、银行家算法、死锁预防vs避免vs检测",
             "死锁的必要条件(四个)、如何避免死锁(破坏任一条件)、银行家算法思路、死锁与饥饿的区别",
             "必考八股：四条件缺一不可。预防死锁破坏条件(如按序申请破坏循环等待)。银行家算法是死锁避免的代表，实际系统少用(开销大)，更多用超时+重试。"),
            ("操作系统", "内存管理",
             "虚拟内存(页表/MMU)、缺页中断、页面置换算法(FIFO/LRU/LFU/Clock)、分段vs分页",
             "虚拟内存的作用、页表结构与TLB加速、缺页中断处理流程、LRU实现(链表/时钟)",
             "虚拟地址→物理地址转换过程要能口述(查页表+偏移)。LRU实现：哈希表+双向链表O(1)。TLB是页表缓存命中率高。Linux用多级页表减少内存浪费。"),
            ("操作系统", "IO模型",
             "BIO(阻塞)、NIO(非阻塞)、IO多路复用(select/poll/epoll)、AIO(异步)、零拷贝(Zero Copy)",
             "五种IO模型的区别、epoll原理(红黑树+就绪链表+回调)、select/poll/epoll对比、零拷贝sendfile",
             "面试高频：epoll为什么快(事件驱动+mmap减少拷贝)。BIO/NIO/AIO的区别。select 1024限制、poll无限制但需遍历、epoll无限制+只遍历就绪fd。零拷贝使用sendfile系统调用，kafka/netty均采用。"),
            ("操作系统", "进程调度",
             "调度算法(FCFS/SJF/时间片轮转/多级队列/CFS)、上下文切换、抢占vs非抢占、优先级反转",
             "CFS完全公平调度(Linux默认)原理、各调度算法的优缺点、抢占式vs非抢占式场景",
             "CFS用红黑树维护vruntime，每次选vruntime最小的进程运行。优先级反转经典案例(火星探路者bug)，解决方案：优先级继承。"),
            # --- 计算机网络 ---
            ("计算机网络", "TCP协议",
             "三次握手(SYN→SYN-ACK→ACK)、四次挥手(FIN→ACK→FIN→ACK)、TIME_WAIT、拥塞控制",
             "三次握手为什么不是两次？四次挥手为什么是四次？TIME_WAIT=2MSL原因？TCP拥塞控制算法(慢启动/拥塞避免/快重传/快恢复)",
             "TCP八股之王：握手防止旧连接请求(已失效的SYN)。挥手需要四次因为全双工(一方发完但另一方可能还在发)。拥塞控制用拥塞窗口cwnd和慢启动阈值ssthresh配合。"),
            ("计算机网络", "UDP协议",
             "无连接/不可靠/面向报文、头部8字节(TCP 20字节)、适用场景(视频/语音/DNS)",
             "TCP vs UDP对比(可靠性/速度/连接/头部开销)、UDP如何实现可靠传输(QUIC)、DNS为什么用UDP",
             "UDP应用：实时音视频丢包可接受，DNS小请求无需连接开销。QUIC在UDP上实现可靠传输+0-RTT握手指的是这个思路。"),
            ("计算机网络", "HTTP协议",
             "HTTP/1.1(持久连接/管线化)、HTTP/2(多路复用/头部压缩/Server Push)、HTTP/3(QUIC)、HTTPS(TLS握手)",
             "HTTP各版本区别与演进、HTTPS TLS 1.3握手过程、HTTP/2多路复用vs HTTP/1.1队头阻塞、状态码(200/301/302/304/400/401/403/404/500/502/503)",
             "HTTP/2一大改进是二进制分帧+多路复用(同一连接并发多请求)。HTTP/3底层用QUIC替代TCP解决队头阻塞。HTTPS：TLS 1.3握手只需1-RTT，完美前向安全性。状态码3xx重定向/4xx客户端错/5xx服务端错。"),
            ("计算机网络", "DNS与CDN",
             "DNS解析流程(递归/迭代)、DNS记录类型(A/AAAA/CNAME/NS/MX)、CDN原理(智能调度/边缘节点)",
             "浏览器输入URL后发生了什么(含DNS解析)、DNS劫持与HTTPDNS、CDN如何选择最近的节点",
             "经典面试题：从输入URL到页面展示完整过程。DNS先查缓存(浏览器→系统→路由器→ISP)→递归/迭代查询。CDN用CNAME指向智能DNS，根据IP返回边缘节点。"),
            # --- 计算机组成原理 ---
            ("计算机组成原理", "CPU与指令",
             "冯·诺依曼架构(五部分)、CPU流水线(取指/译码/执行/访存/写回)、指令集CISC vs RISC、超标量与乱序执行",
             "流水线冒险(结构/数据/控制)与解决方案(转发/分支预测)、RISC-V特点与x86/ARM对比",
             "流水线核心是并行思维。数据冒险通过转发(forwarding)解决，控制冒险通过分支预测+冲刷。RISC-V开源指令集优势：简洁模块化、无历史包袱。对比：x86复杂(CISC)但兼容、ARM功耗低(移动端)。"),
            ("计算机组成原理", "存储层次",
             "存储金字塔(寄存器→L1/L2/L3缓存→内存→SSD→HDD）、缓存映射(直接/组相联/全相联)、MESI缓存一致性",
             "缓存局部性原理(时间/空间局部性)、缓存映射方式对比、MESI四种状态、写回vs写直达",
             "缓存命中率决定性能。组相联是折中选择。MESI解决多核缓存一致性问题(Modified/Exclusive/Shared/Invalid)。Volatile在Java中防止指令重排、保证可见性。"),
            # --- 编译原理 ---
            ("编译原理", "编译过程",
             "编译阶段(词法分析→语法分析→语义分析→中间代码生成→优化→目标代码生成)、AST抽象语法树、符号表",
             "编译前端vs后端、AST在ESLint/Babel/Prettier中的应用、静态分析vs动态分析",
             "前端开发中编译原理应用广泛：Babel用AST转换JSX、ESLint遍历AST检查规则、TypeScript编译器tsc做类型检查。掌握AST就掌握了代码工具链的核心。"),
            ("编译原理", "LLVM体系",
             "LLVM架构(前端Clang→IR优化→后端代码生成)、IR语言、Pass机制、跨平台编译",
             "GCC vs LLVM对比、LLVM IR的三种形式(内存/字节码/文本)、如何写一个LLVM Pass",
             "LLVM的核心思想是三段式设计：前端只负责生成IR、后端只负责IR到目标代码、中间Pass做优化。这使新语言只需写前端即可复用量的优化和后端。Rust/Swift均基于LLVM。"),
            # --- 数据库原理 ---
            ("数据库原理", "索引",
             "B+树(多路平衡|层高低)、聚簇索引vs非聚簇索引、覆盖索引、最左前缀原则、回表查询",
             "为什么B+树适合磁盘存储(树低IO少)、联合索引最左前缀使用规则、索引失效的场景(函数/运算/类型转换/负向查询)",
             "B+树是关键：非叶子节点只存键不存数据→层数更低(3层可存千万级)→IO次数少。聚簇索引叶子存行数据，非聚簇叶存主键值。最左前缀原理：联合索引(a,b,c)相当于(a)、(a,b)、(a,b,c)三个索引。"),
            ("数据库原理", "事务与隔离级别",
             "ACID(原子性/一致性/隔离性/持久性)、MVCC多版本并发控制、隔离级别(读未提交/读已提交/可重复读/串行化)",
             "MySQL InnoDB的MVCC原理(undo log+ReadView+隐藏列)、幻读解决方案(间隙锁/Next-Key Lock)、脏读/不可重复读/幻读的区别",
             "MVCC核心：每行有trx_id和roll_pointer，Undo Log链提供历史版本。可重复读通过快照读(Snapshot Read)实现，读第一次查询前的版本。Next-Key Lock=记录锁+间隙锁，解决幻读。"),
            ("数据库原理", "SQL优化",
             "EXPLAIN分析执行计划(type/key/rows/Extra)、最左匹配、覆盖索引、避免回表、分页优化",
             "如何分析慢查询、EXPLAIN各字段的含义(type需达到range及以上)、大分页优化(延迟关联)、JOIN优化(小表驱动大表)",
             "SQL优化核心：EXPLAIN看type(ALL<index<range<ref<eq_ref<const<system)。大分页优化用延迟关联(先查主键ID再回表)。JOIN驱动表小表在前，被驱动表走索引。"),
        ],
        "2-编程语言": [
            ("Python", "GIL与并发",
             "GIL全局解释器锁/多线程IO密集、多进程CPU密集、asyncio协程、GIL的释放时机(IO操作/100个字节码)",
             "GIL是什么、为什么有GIL、GIL对多线程的影响、如何绕过GIL(多进程/用C扩展释放GIL/Python 3.13的Nogil实验)",
             "GIL是CPython遗产问题：保证引用计数安全但限制多线程并行。IO密集型用多线程(GIL在IO时释放)，CPU密集型用多进程或C扩展。asyncio单线程事件驱动不依赖GIL。Python 3.13引入PEP 703 No-GIL。"),
            ("Python", "装饰器与元类",
             "装饰器本质(闭包+高阶函数)、带参装饰器(三层嵌套)、functools.wraps、元类控制类创建(type)",
             "手写计时装饰器、装饰器和闭包的关系、@staticmethod/@classmethod/@property区别",
             "装饰器=函数的函数。常见面试：实现@retry(n=3)、@cache、@log。核心理解：装饰器在定义时执行(不是调用时)；functools.wraps保留原函数元信息。"),
            ("Python", "生成器与迭代器",
             "yield/yield from、生成器惰性求值(节省内存)、iter/next协议、send/close/throw",
             "可迭代对象vs迭代器vs生成器区别、生成器如何节省大文件内存、 yield from作用(委派子生成器)",
             "生成器适合大文件/无限序列/数据流场景。迭代器协议：__iter__返回self、__next__返回下一个值。yield from简化嵌套生成器，Python 3.3+引入。"),
            ("Java", "JVM内存模型",
             "运行时数据区(堆/方法区/虚拟机栈/本地方法栈/程序计数器)、堆内存(新生代Eden/S0/S1/老年代)、元空间Metaspace",
             "JVM内存区域划分、堆栈的区别、OOM的场景(堆/栈/元空间/直接内存)、GC Roots可达性分析",
             "Java八股：堆存对象实例(所有线程共享)、栈存局部变量/方法调用(线程私有)。GC Roots：静态变量/栈帧引用/JNI引用等。OOM排查：-XX:+HeapDumpOnOutOfMemoryError生成dump后用MAT/JProfiler分析。"),
            ("Java", "垃圾回收(GC)",
             "GC算法(标记-清除/标记-整理/复制)、分代回收(Minor GC/Full GC/Mixed GC)、G1/ZGC/Shenandoah",
             "GC触发条件(内存分配失败)、G1 GC原理(Region+Remembered Set)、CMS vs G1对比、Stop The World的影响",
             "G1成为Java 9+默认GC：Region化(取消物理分代)、并发标记+SATB、Mixed GC。ZGC目标STW<1ms(TB级堆)。GC日志分析：jstat -gc、GCViewer可视化。"),
            ("Java", "并发编程(JUC)",
             "AQS(AbstractQueuedSynchronizer)、synchronized锁升级(偏向→轻量→重量)、volatile(可见性+禁止指令重排)、CAS(Compare And Swap)",
             "synchronized vs ReentrantLock、volatile vs synchronized、CAS原理与ABA问题(AtomicStampedReference)、ThreadLocal内存泄漏原因",
             "AQS是JUC核心：ReentrantLock/CountDownLatch/Semaphore均基于AQS。synchronized在JDK6后性能接近Lock(锁优化)。volatile保证可见性不保证原子性，i++不安全。ThreadLocal内存泄漏：key弱引用但value强引用，remove防止泄漏。"),
            ("Go", "Goroutine与Channel",
             "goroutine(用户态轻量线程2KB起)、GMP调度模型(G→P→M)、channel(无缓冲/有缓冲)、select多路复用",
             "GMP调度原理(G本地队列→全局队列→窃取)、goroutine泄漏场景(channel阻塞/未关闭)、channel关闭规则(不能重复关/不能发数据到已关闭chan)",
             "Go核心优势：goroutine比线程轻量百倍、用户态调度无需陷入内核。GMP：G(goroutine)→P(逻辑处理器=GOMAXPROCS)→M(系统线程)。channel使用原则：谁写谁关，读者用range或_,ok判断。"),
            ("Go", "内存与GC",
             "栈内存管理(动态扩缩)、逃逸分析(go build -gcflags '-m')、GC三色标记+混合写屏障",
             "Go GC特点(STW时间短)、逃逸分析判断(函数返回指针→堆分配)、内存对齐与struct优化",
             "Go的GC低延迟是核心卖点：并发三色标记+混合写屏障实现STW<1ms。逃逸分析：-gcflags '-m'查看，变量被外部引用或过大时逃逸堆上。struct字段按大小排列可减少内存对齐浪费。"),
            ("C/C++", "内存管理",
             "栈vs堆分配、new/malloc vs delete/free、RAII(资源获取即初始化)、智能指针(unique_ptr/shared_ptr/weak_ptr)",
             "new/malloc区别、内存泄漏检测(valgrind/AddressSanitizer)、shared_ptr引用计数与循环引用(weak_ptr解决)、C++ 11/14/17/20新特性",
             "RAII是C++核心思想：将资源生命周期绑定到对象生命周期(构造函数获取/析构函数释放)。智能指针：unique_ptr独占、shared_ptr共享引用计数(循环引用用weak_ptr打破)。现代C++推荐用智能指针替代裸指针。"),
            ("Rust", "所有权系统",
             "所有权规则(每个值唯一所有者)、借用(可变引用&mut独占/不可变引用&共享)、生命周期(lifetime)、Send+Sync trait",
             "Rust如何保证内存安全(编译期检查/无需GC)、所有权vs垃圾回收、生命周期标注场景、用unsafe的注意事项",
             "Rust的核心创新：所有权+借用系统在编译期保证内存安全(无悬垂指针/双重释放/数据竞争)。生命周期标注让编译器知道引用有效性。unsafe是逃生舱，用于FFI和底层操作。"),
        ],
        "3-前端开发": [
            ("JavaScript", "原型链与继承",
             "原型(prototype)与__proto__、原型链查找机制、ES6 class本质(构造函数+原型语法糖)、继承方式(原型链/借用构造函数/组合/寄生)与优缺点",
             "new操作符做了什么、instanceof原理、如何实现继承(ES5/ES6)、原型链性能影响",
             "每个JS对象都有__proto__指向构造函数的prototype。instanceof沿原型链查找。new四步：创建空对象→bind this→赋值属性→返回this。class本质是语法糖，底层仍是原型。"),
            ("JavaScript", "闭包与作用域",
             "词法作用域(定义时确定)、闭包(函数+其外部变量引用)、IIFE/模块模式、闭包内存释放",
             "手写防抖/节流函数、循环中var vs let(i闭包问题)、闭包的实际应用(私有变量/柯里化/模块化)",
             "闭包使内部函数可访问外部变量(即使外部函数已返回)。var在循环中i共享同一变量→用let解决(块级作用域)。防抖(延迟执行最后触发)vs节流(固定频率执行)。"),
            ("JavaScript", "事件循环(Event Loop)",
             "宏任务(script/setTimeout/setInterval/IO)与微任务(Promise.then/MutationObserver/queueMicrotask)、执行栈→清空微任务→渲染→取一个宏任务",
             "console.log输出顺序题、Promise vs setTimeout执行先后、process.nextTick vs setImmediate(Node.js)、requestAnimationFrame的位置(rAF在渲染前)",
             "面试必考：同步→微任务→宏任务。async/await中的await是then的语法糖。经典题：setTimeout(fn,0)实际延迟≥4ms(浏览器限制)。rAF在渲染帧前执行(60fps时每16.6ms一次)。"),
            ("JavaScript", "Promise与Async/Await",
             "Promise三种状态(pending/fulfilled/rejected)、链式调用、Promise.all/race/allSettled/any、async/awaid错误处理(try-catch)",
             "手写Promise.all、Promise实现原理(simple)、async/await的异常捕获、并发控制(限制同时请求数)",
             "Promise是面试手写高频题：构造函数+then链式调用+状态机。async/await本质是generate+Promise语法糖。并发控制题：用Promise队列+race控制并发度。"),
            ("React", "Hooks核心",
             "useState(状态保留+批量更新)、useEffect(同步/清理)、useMemo/useCallback(缓存避免重渲染)、useRef(mutable ref+DOM引用)",
             "Hooks与Class组件对比、useEffect vs useLayoutEffect(同步执行/在DOM更新后)、useMemo vs React.memo、避免useEffect无限循环",
             "Hooks核心规则：只在顶层调用+只从React函数调用(解决=链表存储状态)。useMemo缓存值useCallback缓存函数。React 18使用自动批处理。useEffect依赖项为空数组[]→仅在挂载时执行一次。"),
            ("React", "虚拟DOM与Fiber",
             "虚拟DOM(JS对象描述UI分层)、Diff算法(O(n)同层对比/key优化)、Fiber架构(可中断的异步渲染)、Concurrent Mode",
             "虚拟DOM vs 真实DOM、Diff比对的三个策略(tree/component/element)、key为什么不能用index、Fiber如何实现时间切片",
             "虚拟DOM通过批量更新+Diff减少DOM操作。Diff三策略：跨层只增删、同类型复用不同类型重建、key标识移动。Fiber将渲染任务切片(链表结构)，允许优先级调度(resume/pause/abort)。"),
            ("Vue", "响应式系统",
             "Vue2 Object.defineProperty vs Vue3 Proxy、computed缓存原理(依赖收集+dirty标记)、watch(deep/immediate)、响应式局限性(对象新增属性/数组索引)",
             "Vue2 vs Vue3响应式对比、computed vs watch、nextTick原理(微任务)、Vue更新策略(异步批量更新)",
             "Vue3用Proxy解决了Vue2的两个痛点：1.无法检测对象属性新增删除(需Vue.set)；2.无法检测数组length变化。依赖收集(watcher)是响应式的核心：get时收集依赖、set时通知更新。"),
            ("Vue", "组件通信与渲染",
             "Props/Events(父子)、Provide/Inject(跨层级)、Vuex/Pinia(全局)、插槽slot(作用域/具名slot)、v-model(语法糖)、keep-alive缓存",
             "组件通信方式及适用场景(inject+provide适合祖先→后代而非任意层级)、nextTick作用(vDOM更新后获取新DOM)、v-if vs v-show、v-for中key作用",
             "Pinia替代Vuex成为官方推荐：与Vue3组合式API深度集成、类型安全(TypeScript)、模块化更简洁。插槽是Vue的组件组合核心模式。v-if惰性渲染(切换开销大)v-show初始渲染后只切换display。"),
            ("CSS", "Flex与Grid",
             "Flex(主轴/交叉轴、justify-content/align-items/flex-grow/flex-shrink)、Grid(grid-template/auto-fill/fr单位/命名区域)",
             "Flex垂直居中、均等分布、圣杯布局Flex版、Grid vs Flex(二维vs一维)的场景选择",
             "Flex实现居中：display:flex+justify-content:center+align-items:center(一行代码)。Grid适合复杂二维布局(传统需嵌套多层Flex)。面试考察：Flex实现九宫格/瀑布流。"),
            ("性能优化", "首屏与加载",
             "SSR/SSG(减少首屏白屏)、Code Splitting(路由懒加载)、Tree Shaking(ES模块静态分析)、Prefetch/Preload、图片优化(WebP/Lazy Load)",
             "Webpack/Vite中的Code Splitting如何配置、React.lazy+Suspense、Prerender vs SSR vs SSG、Web Vitals(LCP/FID/CLS)含义与优化",
             "首屏优化三板斧：减小包体积(Tree Shaking)、加速加载(CDN/SSR)、延迟加载(Splitting)。LCP(最大内容绘制)<2.5s为优、FID(首次输入延迟)<100ms、CLS(视觉稳定性)<0.1。"),
        ],
        "4-后端与数据库": [
            # --- 后端 ---
            ("Spring Boot", "核心机制",
             "IoC容器(DI依赖注入/Bean生命周期)、AOP面向切面(横切关注点/动态代理JDK/CGLIB)、自动配置(@EnableAutoConfiguration/条件注解)",
             "Spring Bean生命周期(实例化→属性填充→初始化→使用→销毁)、Spring如何解决循环依赖(三级缓存)、@Transactional失效场景",
             "IoC：控制反转(对象创建由容器管理而非手动new)，DI是IoC的一种实现方式。循环依赖：Spring用三级缓存(singletonFactories→earlySingletonObjects→singletonObjects)解决setter注入循环依赖(构造器注入无法解决)。@Transactional：同类方法调用不代理→事务失效；非public方法不生效。"),
            ("Spring Boot", "设计模式",
             "单例模式(容器管理的Bean默认单例)、工厂模式(BeanFactory/FactoryBean)、代理模式(AOP动态代理)、观察者模式(ApplicationEvent)、模板方法(JdbcTemplate/RestTemplate)",
             "Spring中有哪些设计模式运用、责任链模式在Filter/Interceptor的使用、策略模式替换if-else",
             "Spring是设计模式的教科书：IoC-工厂模式、AOP-代理模式、事件监听-观察者模式、DispatcherServlet-前端控制器模式。面试需能说出5+个并解释运用场景。"),
            ("微服务", "服务治理",
             "服务发现(注册中心Nacos/Consul/Eureka)、负载均衡(Ribbon/Spring Cloud LoadBalancer)、熔断降级(Sentinel)、限流(令牌桶/漏桶/滑动窗口)、配置中心(Nacos/Apollo)",
             "Sentinel vs Hystrix(功能更丰富/易配置)、Nacos CP+AP双模式、网关(Kong/APISIX/Spring Cloud Gateway)、分布式事务的几种方案",
             "微服务核心理念：去中心化+服务自治。注册中心(服务发现)、配置中心(动态更新)、网关(统一入口)、熔断(防止雪崩)是四大件。Sentinel对比Hystrix更灵活(支持流量整形/热点限流/自适应降级)。"),
            ("消息队列", "Kafka核心",
             "高吞吐(顺序读写+零拷贝sendfile+页缓存)、分区机制(并行消费)、ISR与高水位(HW/LEO)、消费者组(组内均分分区)、幂等性+事务",
             "Kafka如何保证消息不丢失(producer ack=all/broker min.insync/consumer手动提交)、消息重复的消费幂等处理、Kafka vs RocketMQ选型(吞吐/延迟/功能)",
             "Kafka核心设计：producer→broker partition(顺序写日志)→consumer offset。partition内有序、跨partition无序。数据可靠性三端保证：producer ack、partition多副本ISR、consumer手动commit。"),
            ("API设计", "RESTful vs GraphQL vs gRPC",
             "RESTful(资源URI/HTTP动词/无状态)、GraphQL(按需查询/单端点/强类型Schema)、gRPC(ProtoBuf/HTTP2/流式RPC/bi-directional streaming)",
             "RESTful设计原则(资源命名用名词+动词映射HTTP方法)、GraphQL的N+1问题与DataLoader方案、gRPC vs REST何时使用(内部微服务建议gRPC)",
             "RESTful适用对外开放API(简单/缓存友好)。GraphQL适用移动端/前端多变需求(减少多次请求)。gRPC适用内部微服务通信(高性能/类型安全/支持流)。选型取决于场景。"),
            ("认证与安全", "OAuth2.0 + JWT",
             "OAuth2授权码流程(Authorization Code+PKCE)、JWT结构(Header.Payload.Signature)/无状态/防篡改、OIDC(=OAuth2+身份认证)",
             "OAuth2.0四种授权模式(授权码/隐式/密码/客户端凭证)、JWT优缺点(无状态但不支持主动失效)、Token刷新(refresh token轮换)、SSO单点登录方案",
             "授权码流程最安全：用户→授权服务器→授权码→后端换Token(后端持有secret避泄露)。JWT黑名单处理：Redis存revoked token+短有效期(15min)。refresh token用于无感续期。SSO核心：CAS/OAuth2协议+共享认证中心。"),
            # --- 数据库 ---
            ("MySQL", "索引与锁",
             "B+树索引/聚簇索引/回表查询、行锁(Record Lock+间隙锁+临键锁)、表锁(MDL/意向锁)、死锁检测(等待图/超时机制)",
             "InnoDB的锁类型(RR隔离级别下的Next-Key Lock)、索引下推(ICP:减少回表)、覆盖索引(避免回表)、explain分析",
             "Next-Key=Record+间隙锁防幻读。ICP索引下推5.6引入(存储引擎层过滤减少回表)。死锁：InnoDB自动检测(配置innodb_deadlock_detect)。优化：读写分离+分库分表+合理索引。"),
            ("MySQL", "分库分表",
             "垂直拆分(按业务/功能拆分)、水平拆分(按范围/hash/时间)、ShardingSphere(Sharding-JDBC/Proxy)、分布式ID(雪花算法Snowflake)",
             "分库分表的分片键选择、跨分片查询(聚合/排序问题)、数据迁移方案(双写+历史数据)、分布式事务",
             "分片键选择最重要：考虑查询模式(大部分查询走单分片)。跨分片查询用ShardingSphere支持有限。雪花算法：1bit+41bit时间+10bit机器+12bit序列支持QPS 409万/s。"),
            ("Redis", "数据结构与缓存",
             "String/Hash/List/Set/Zset五种基础类型、Bitmap/HyperLogLog/GEO/Stream高级类型、缓存穿透/击穿/雪崩(布隆过滤器/互斥锁/随机过期)",
             "Zset跳表原理(多层索引O(logn))、缓存三大问题解决方案(布隆过滤/分布式锁/随机TTL)、Redis vs Memcached(持久化/数据结构/集群)",
             "缓存穿透(查不存在数据)：布隆过滤器+缓存空值。击穿(hot key过期)：互斥锁更新。雪崩(大量同时过期)：随机过期时间+多级缓存。Zset跳表：每层按概率向上提升实现平衡。"),
            ("Redis", "持久化与集群",
             "RDB(快照/bgsave fork子进程)、AOF(追加日志/每次秒写/重写)、混合持久化(4.0+)、主从+哨兵(高可用)、Cluster(分片hash slot 16384)",
             "RDB vs AOF对比(数据安全性/恢复速度)、哨兵选举过程(主观下线→客观下线→Leader选举)、Cluster数据迁移(hash slot重新分配)",
             "RDB适合备份、AOF保证数据安全(丢失最多1秒)。混合持久化用RDB存快照+AOF存增量(恢复快+数据新)。Cluster 16384个slot CRC16(key)%16384确定位置。哨兵至少3个节点(多数派选举)。"),
        ],
        "5-云原生与DevOps": [
            ("Docker", "核心概念",
             "镜像(image分层/UnionFS)、容器(镜像实例化/Namespace隔离/Cgroups限制)、仓库(Docker Hub/Harbor)、Dockerfile多阶段构建",
             "Docker vs 虚拟机(共享宿主机内核vs独立OS)、镜像分层原理(写时复制COW)、如何减小镜像体积(Alpine/distorless/多阶段构建)",
             "Docker轻量核心：共享宿主机内核→秒级启动、内存占用少。镜像每层只读+容器层可写(COW机制)。多阶段构建：第一阶段编译→第二阶段只复制二进制到精简镜像(Go应用最终镜像可<10MB)。"),
            ("Docker", "网络与存储",
             "网络模式(Bridge/Host/None/Container)、端口映射(-p)、Volume(持久化数据)vs Bind Mount、Docker Compose多容器编排",
             "Docker Bridge网络原理(虚拟网桥docker0)、容器间通信(link/自定义网络)、Volume数据持久化(NFS/云存储)",
             "Bridge是默认模式：容器→docker0网桥→宿主机网卡NAT出去。自定义网络提供DNS解析(容器名访问)。Volume优于Bind Mount(容器管理+跨平台+支持驱动)。Compose管理多容器(一键启动+网络自动创建)。"),
            ("Kubernetes", "核心资源",
             "Pod(Atomic最小调度单元内含Pause容器)、Deployment(声明式滚动更新)、Service(ClusterIP/NodePort/LoadBalancer)、Ingress/Ingress Controller(Nginx/Traefik)、ConfigMap+Secret",
             "Pod生命周期(InitContainer→PostStart→Readiness/LivenessProbe→PreStop)、蓝绿/金丝雀/滚动更新策略、Service类型选择(四层vs七层负载均衡)、探针配置(健康检查)",
             "Pod共享网络/存储/IPC命名空间(Pause容器创建)。Deployment协调ReplicaSet管理Pod副本。Service提供稳定访问入口(kube-proxy实现iptables/IPVS规则)。LivenessProbe(存活)/ReadinessProbe(就绪)/StartupProbe(慢启动)。"),
            ("Kubernetes", "调度与存储",
             "调度流程(预选→优选)、亲和性与反亲和性(Affinity/Taint+Toleration)、HPA自动扩缩(资源指标+自定义指标)、PV(声明)/PVC(请求)/StorageClass(动态供给)",
             "HPA计算与扩缩策略、Pod打散与互相排斥(拓扑约束)、NodeSelector/NodeName vs Affinity、PV绑定流程(PVC匹配StorageClass→创建PV→绑定)",
             "调度：预选(过滤不符合条件的节点)+优选(打分排序)。Affinity更灵活(支持软/硬策略)，Taint+Toleration控制哪些Pod可调度到节点。HPA默认基于CPU/memory(需metrics-server)，可扩展自定义指标(Prometheus Adapter)。"),
            ("CI/CD", "GitOps",
             "声明式配置(Git作为单一事实来源)、ArgoCD(持续部署+自动同步+UI管理)/Flux CD、Pull模式(Agent拉取vs Push模式)、回滚(DRY/Self-Healing)",
             "GitOps vs 传统CI/CD、ArgoCD工作原理(对比配置+检测漂移+自动同步)、金丝雀发布结合Service Mesh(Istio流量权重)",
             "GitOps核心理念：集群状态实时=Git仓库中声明状态。ArgoCD检测偏离(Self-Healing auto-sync可恢复)。对比传统Push CD(难以感知环境偏离和状态漂移)。GitOps结合Service Mesh实现高级发布策略。"),
            ("可观测性", "监控体系",
             "Prometheus(TSDB数据模型Pull/多维标签)、Grafana(可视化面板+告警)、Metrics/Logs/Traces三维度关联、OpenTelemetry统一可观测标准",
             "Prometheus四大Metric类型(Counter/Gauge/Histogram/Summary)、PromQL查询、RED/Four Golden Signals四个黄金指标(延迟/流量/错误/饱和度)",
             "Prometheus独有的Pull模型(主动拉取)优势：服务端控制拉取频率、PromQL功能强大、高可用Federation。OpenTelemetry是CNCF孵化的统一标准(收集+处理+导出)取代OpenTracing/OpenCensus。"),
            ("运维", "高可用(HA)与灾备",
             "故障转移(Failover)/负载均衡/LB健康检查、数据备份(RPO+恢复RTO)、异地多活vs同城双活、降级/熔断/限流",
             "CAP定理取舍、RPO(恢复点目标) vs RTO(恢复时间目标)的区别、Kubernetes集群的高可用架构",
             "高可用度量：99.9%(3个9全年宕机约8.76h) vs 99.99%(4个9约52.6min) vs 99.999%(5个9约5.26min)。RPO=可容忍丢失多少数据(0为最高)；RTO=恢复业务需多久(越小越好)。K8s HA：多Master堆叠(etcd多数派)+多Worker。"),
        ],
        "6-AI与大数据": [
            # --- 机器学习 ---
            ("机器学习", "模型评估与调参",
             "过拟合(overfitting)vs欠拟合、偏差bias与方差variance权衡、交叉验证(k-fold CV)、正则化(L1稀疏/L2缩小)、模型评估指标(混淆矩阵/ROC-AUC/F1)",
             "Bias-Variance分解、L1 vs L2对比(特征选择vs权重衰减)、如何处理样本不平衡(SMOTE/class_weight/focal loss)、AUC含义及计算思路",
             "高偏差→欠拟合(增加模型复杂度/特征)；高方差→过拟合(正则化/更多数据/集成)。L1产生稀疏解(可用于特征选择)；L2使权重趋于0但不为0。AUC=随机取正样本排负样本前的概率。"),
            ("机器学习", "集成学习",
             "Bagging(随机森林每个基学习器独立训练降低方差)、Boosting(XGBoost/LightGBM/CatBoost 每个基学习器纠正前一个残差降低偏差)、Stacking元学习器组合",
             "RF vs XGBoost(方差vs偏差侧重)、XGBoost vs LightGBM(分裂方式Level-wise vs Leaf-wise)、GBDT原理(梯度提升+决策树)、特征重要性",
             "XGBoost：二阶泰勒展开近似损失+正则化+列采样防止过拟合。LightGBM：直方图算法+Leaf-wise(更快但需控制深度防过拟合)+GOSS梯度单边采样。RF：随机双样本+bootstrap(降低方差适合高方差模型)。"),
            # --- 深度学习 ---
            ("深度学习", "CNN",
             "卷积核(Kernel)滑动与特征图、池化Pooling(降维平移不变性)、经典网络(ResNet残差连接解决梯度消失)、Batch Norm加速+正则化",
             "卷积vs全连接(参数共享/局部感知)、ResNet为什么能训练更深(残差学习F(x)=H(x)-x)、1x1卷积作用(改变通道数/跨通道融合)、BatchNorm的训练vs推理差异",
             "CNN核心：权重共享大幅减少参数量。ResNet残差连接使梯度可直传底层(解决退化)。BatchNorm：训练时用mini-batch μ/σ推理时用全局统计量(running_mean/running_var)。"),
            ("深度学习", "Transformer",
             "Self-Attention公式(QKV、scaled dot-product)、Multi-Head Attention(多角度关注)、Positional Encoding(位置信息)、LayerNorm",
             "Transformer对比RNN/LSTM(并行计算/捕捉长距离依赖)、QKV各自的含义(Query查/K被查/V实际取出值)、Self-Attention计算复杂度O(n²)(长序列瓶颈)",
             "Transformer是当代AI基石：Self-Attention高效捕捉序列任意位置的依赖(无距离衰减)。Q=我要查什么/K=我有什么/V=取出什么值。Multi-Head扩展模型关注不同特征子空间。O(n²)→稀疏注意力/Longformer等优化。"),
            # --- 大模型(LLM) ---
            ("大模型(LLM)", "Prompt Engineering",
             "Zero-shot/Few-shot/CoT思维链、System Prompt设定角色与约束、结构化输出(XML/JSON prompt)、角色扮演(Persona)",
             "CoT(Chain-of-Thought)提升推理能力、Few-shot训练示例选择、Prompt注入攻击与防御",
             "CoT让模型像人一样一步步推理(Let's think step by step)显著提升数学/逻辑能力。Few-shot给3-5个示例(quality>quantity)。通过System Prompt设定角色和行为约束(如仅回答技术问题)。"),
            ("大模型(LLM)", "RAG(检索增强生成)",
             "Embedding向量检索(Chunk→TopK document→LLM答案合成)、Chunking策略(大小/overlap)、混合检索(向量+BM25关键词)、Re-ranking精排",
             "RAG vs 微调(知识更新/幻觉/解释性)、RAG pipeline环节(Node Parsing→Indexing→Retrieval→Postprocessing→生成)、常见问题(回答不完整/上下文碎片化)",
             "RAG核心：给LLM外部知识库(避免幻觉+可溯源)。Chunk过小→缺乏上下文、过大量→稀释信号。Reranking用Cross-encoder精排TopK(提升信噪比)。结合混合检索提高关键词+语义双覆盖率。"),
            ("大模型(LLM)", "Fine-tuning与LoRA",
             "Full Fine-Tuning(全参数调整成本高)、LoRA(低秩分解适配、冻结原模型仅训额外参数)、QLoRA(量化+LoRA更省显存)",
             "LoRA原理(ΔW=BA低秩矩阵)、Full FT vs LoRA效率对比、量化Quantization(int8/int4/GGUF)、RLHF(PPO奖励模型训练)",
             "LoRA核心：预训练权重矩阵W有内在维度(低秩假设)→冻结W+训练BA低秩适配器(参数量降低1000x且效果好)。RLHF三步：SFT supervised→训练Reward Model→PPO强化学习优化→DPO直接偏好优化(简化)。"),
            # --- 大数据 ---
            ("大数据", "Spark核心",
             "RDD(弹性分布式数据集)惰性执行/Transform/Action、Spark SQL DataFrame(catalyst优化器)、Shuffle触发(宽依赖/distinct/groupByKey)、内存管理",
             "RDD vs DataFrame vs DataSet(类型安全)、宽依赖vs窄依赖(Shuffle判断)、reduceByKey vs groupByKey(是否为Map端预聚合)",
             "Shuffle是大数据性能瓶颈：宽依赖(Shuffle) vs 窄依赖(不Shuffle)。DataFrame用Catalyst优化器(逻辑→物理计划+代价优化)比RDD快。reduceByKey在Map端预先聚合(减少Shuffle数据量)→性能远优于groupByKey。"),
            ("大数据", "Flink流处理",
             "Event Time vs Processing Time、Watermark水位线(乱序容忍)、Window(翻滚/滑动/会话)、State状态后端、Checkpoint/Savepoint、Exactly-Once语义",
             "Flink vs Spark Streaming(真正流处理vs微批处理)、Watermark+Allowed Lateness解决乱序、Checkpoint原理(Chandy-Lamport分布式快照)、两阶段提交实现端到端Exactly-Once",
             "Flink是真正流处理引擎(Spark Streaming是微批≈真流)。Watermark：超过watermark的事件被丢弃(设置延迟上限)。Checkpoint实现Exactly-Once：基于异步轻量快照、对齐或未对齐模式(避免反压阻塞)。"),
        ],
        "7-信息安全": [
            ("Web安全", "OWASP Top 10",
             "注入Injection(SQL/XSS/Command)、失效身份认证、敏感数据泄露、XML外部实体(XXE)、失效访问控制、安全配置错误、跨站脚本XSS、不安全反序列化、含已知漏洞组件、日志监控不足",
             "SQL注入防范(参数化查询/ORM/输入验证)、XSS分类(反射/存储/DOM/型)、CSRF跨站请求伪造(token防护)、SSRF服务端请求伪造",
             "SQL注入最高危→永远不要拼接SQL用参数化查询。XSS防御：输出编码+Content-Security-Policy(CSP)。CSRF防御：SameSite Cookie+CSRF Token。SSRF禁止请求内网地址(黑名单/白名单URL)。"),
            ("网络安全", "加密与TLS",
             "对称加密(AES-256-GCM加密+认证)、非对称加密(RSA/ECDHE)、Diffie-Hellman密钥交换、TLS1.3握手(RTT-1支持0-RTT)和完美前向保密",
             "HTTPS握手过程(TLS1.3)、对称vs非对称加密使用场景(组合使用)、中间人攻击防范、数字证书(X.509)与CA",
             "TLS1.3 1-RTT握手：ClientHello(预选密钥)+ServerHello(证书+加密)→Finished。0-RTT可复用之前PSK(但有重放风险)。ECDHE密钥交换实现完美前向保密(每个会话独立密钥)。"),
            ("安全体系", "零信任与SDL",
             "零信任架构(ZTNA不信任任何节点每次验证)、安全开发SDL(威胁建模/安全测试/代码审计)、SSDLC安全开发生命周期、身份与权限(最小权限/多因素认证)",
             "零信任vs传统边界安全(Perimeter)、SAST/DAST安全测试区别、DevSecOps安全左移(CI中集成安全扫描)",
             "零信任核心：永不信任始终验证+最小权限+微分段。SDL：微软提出的安全开发流程(安全需求→威胁建模STRIDE→安全测试→响应)。DevSecOps = DevOps+自动化安全扫描(CI管道集成SAST/依赖扫描/容器扫描)。"),
        ],
        "8-移动端与测试": [
            # --- 移动端 ---
            ("iOS", "Swift与SwiftUI",
             "Swift特性(可选类型Optional/值类型struct/协议Protocol/不透明类型some)、SwiftUI声明式UI(@State/@Binding/@Observable)、Combine响应式框架",
             "Swift vs Objective-C(安全性/现代特性/性能)、协议vs类(Protocol-Oriented Programming)、@escaping闭包逃逸",
             "SwiftUI数据流：@State(视图私有)/@Binding(双向传递)/@Environment(全局注入)。POP(面向协议)比OOP(面向对象)更Swift风格。Combine是Apple官方响应式框架(Publishers/Subscribers/Operators)。"),
            ("Android", "Kotlin与Jetpack Compose",
             "Kotlin(空安全/nullable/扩展函数/协程)、Jetpack Compose(声明式UI/recomposition重组)、ViewModel+LiveData+Flow(MVVM架构)、协程(suspend+结构化并发)",
             "Kotlin协程(轻量级线程/suspend+CoroutineScope+结构化并发)、ViewModel如何保存数据(横竖屏切换数据存活)、Recomposition重组机制(状态变化驱动重组)",
             "Compose是Android的声明式UI(类似React)：状态改变→重组受影响组件(位置记忆+跳过优化)。Kotlin协程：结构化并发(coroutineScope内子协程报错会取消兄弟协程)。ViewModel在配置变更时存活(onCleared才销毁)。"),
            ("Flutter", "声明式UI与渲染",
             "Widget三棵树(Widget/Element/RenderObject)、Stateless vs Stateful Widget、setState vs Provider/BLoC状态管理、自渲染引擎(Impeller取代Skia)",
             "Flutter vs RN对比(自渲染vs桥接原生/性能/Dart vs JS)、三棵树原理(Widget树→Element树→RenderObject树)、Hot Reload原理",
             "Flutter自绘制(不依赖原生控件)→跨平台一致性极高。三棵树：Widget(配置/描述)、Element(实例/生命周期管理)、RenderObject(实际渲染/布局绘制)。Stateful setState触发rebuild(Element树的标记与更新)。"),
            # --- 测试 ---
            ("软件测试", "单元测试与TDD",
             "测试金字塔(单元:集成:E2E≈70:20:10)、TDD(红→绿→重构)循环、AAA模式(Arrange-Act-Assert)、Mock/Stub(测试替身隔离外部依赖)",
             "Mock vs Stub vs Spy(行为验证vs状态验证)、静态方法/单例如何Mock、JUnit(JUnit5)+Mockito最佳实践",
             "TDD:先写失败的测试→实现最小功能→重构优化(保证设计可靠性+文档即测试)。Mock用于行为验证(检查调用次数/参数)。测试覆盖率不应追求100%(80%+有价值/关键逻辑优先)。"),
            ("软件测试", "E2E与性能测试",
             "Playwright(多浏览器/自动等待/录制生成)、k6负载测试(Go+JS脚本/CI集成)、JMeter GUI设计计划",
             "Selenium vs Playwright对比(自动等待/多标签/拦截网络)、k6设计(k6 run脚本→Metrics→Dashboard)、性能测试指标(P99延迟/吞吐量/错误率)",
             "Playwright优势：自动等待元素(更稳定)、API拦截(Mock)、Trace Viewer(调试利器)。k6用Go编写(高性能)JS脚本灵活(CI可集成)，支持Grafana可视化。性能测试需模拟真实用户行为(思考时间)。"),
        ],
        "9-区块链与物联网": [
            ("区块链", "共识机制",
             "PoW(工作量证明/算力竞赛)→PoS(权益证明/质押经济)、BFT类(PBFT/Tendermint)、DPoS(委托验证/理事会机制)、以太坊Merge(PoW→PoS)",
             "PoW vs PoS安全性对比、PBFT三阶段消息(Pre-prepare/Prepare/Commit+2f+1容错)、PoS如何防止无利害攻击(Nothing at Stake slash惩罚)",
             "PoW安全依赖算力分散(51%攻击成本高)，PoS安全依赖质押经济(作恶导致slash没收)。以太坊转为PoS减能99.95%。PBFT可容忍≤f个故障(共3f+1节点)。"),
            ("区块链", "智能合约安全",
             "重入(Reentrancy:DAO攻击)、整数溢出(SafeMath)、访问控制(Ownable)、套利MEV(抢先交易三明治攻击)、预言机Oracle操纵(闪电贷+价格操纵)",
             "Solidity重入攻击原理与防范(checks-effects-interactions模式/ReentrancyGuard)、gas优化(状态变量vs内存/交易数据calldata)、常见漏洞",
             "重入：递归调用withdraw函数→余额检查在转账前→re-entrant→多次取出(需要apply-check→ checks-effects-interactions)。SafeMath在Solidity 0.8+已内置溢出检查。MEV是矿工抽取的额外收入(排序交易获取套利机会)。"),
            ("物联网", "MQTT协议",
             "MQTT发布/订阅模式(Topic通配符+QoS)、Broker桥接(EMQX/VerneMQ)、QoS 0-2(最多一次/至少一次/恰好一次)、遗嘱消息(Last Will)/保留消息(Retained)",
             "MQTT vs HTTP(长连接/低带宽/推送vs轮询高开销)、MQTT 5.0新特性(Session Expiry/流控/用户属性)、IoT安全TLS+认证",
             "MQTT是为IoT设计的轻量协议：最小包仅2字节、Keep Alive保持长连接、Topic层级过滤。QoS 1保证至少到达(可重复)；QoS 2保证恰好一次(开销大)。EMQX是高并发MQTT Broker(百万连接级)。"),
            ("物联网", "边缘计算",
             "KubeEdge(云边协同/K8s扩展/边缘自治+离线)、EdgeX Foundry(即插即用架构微服务)、MQTT+边缘流处理、云边消息通道",
             "边缘vs云计算(低延迟vs集中处理/离线vs在线)、KubeEdge架构(CloudCore+EdgeCore)、边云消息可靠性(离线mqtt消息存储本地)",
             "边缘计算解决：超低延迟(WiFi→本地方案<10ms)、带宽压力(边缘过滤/聚合减少云端数据量)、隐私(敏感数据留本地)。KubeEdge通过CloudCore(云端)→EdgeCore(边缘)消息通道管理应用。"),
        ],
        "10-项目管理与职业": [
            ("架构设计", "DDD领域驱动设计",
             "战略设计(限界上下文/通用语言/上下文映射)、战术设计(实体Entity/值对象ValueObject/聚合Aggregate/领域事件)、六边形架构(端口+适配器+核心域)",
             "DDD建模流程(Event Storming事件风暴→限界上下文→聚合设计)、贫血模型vs充血模型、CQRS命令查询职责分离",
             "DDD核心：让代码结构反映业务领域。限界上下文划分后→每个上下文独立微服务。实体有唯一标识(可变)、值对象无标识(不可变需整体替换)。聚合根保护聚合内实体一致性边界。CQRS分离读写模型(Event Sourcing配合使用)。"),
            ("架构设计", "分布式系统",
             "CAP定理(一致性/可用性/分区容错不能同时满足→选CP或AP)、BASE(最终一致性)、一致性协议(Raft/Paxos)、分布式锁(Redisson/Zookeeper)、分布式ID",
             "CAP取舍实际场景(银行选CP/社交媒体选AP)、Raft协议过程(Leader选举→日志复制→提交)、幂等性设计(数据库唯一索引/Token分布式锁)、分布式事务",
             "分布式三要素：CAP定理总得取舍(分区容错必须满足→选CP牺牲可用性或AP牺牲一致性)。Raft：选举随机超时(避免脑裂分票)→Leader处理所有写请求→日志复制大多数成功则commit。分布式锁注意事项：过期时间(业务未完锁已释放→Redisson WatchDog自动续期)+释放判断(谁加锁谁释放)。"),
            ("项目管理", "敏捷与Scrum",
             "Scrum三支柱(透明/检验/适应)、三大角色(PO产品负责人/SM教练/开发团队)、5个事件(Sprint/每日站会/评审/回顾/计划)、3个工件(Product Backlog/Sprint Backlog/增量)",
             "Scrum vs Kanban(固定迭代vs持续流动)、用户故事(格式: As a.. I want.. So that..)、估算方法(Planning Poker+故事点)",
             "Scrum核心是1-4周的Sprint短迭代。每日站会不是汇报(承诺今日目标/暴露障碍)。Sprint回顾是持续改进机制。度量：Velocity(团队速率/每个Sprint完成故事点)→用于Sprint计划参考。"),
            ("职业发展", "技术面试体系",
             "LeetCode(题型分类:数组/DP/图/设计)、系统设计面试(需求确认→API设计→数据模型→架构视图→深挖细节)、行为面试(BQ STAR情境/任务/行动/结果)",
             "算法面试刷题策略(按tag+定时训练+总结)、系统设计面试框架(估算QPS/存储/Bandwidth)、常见系统设计(设计TinyURL/设计聊天系统/设计限流器)",
             "算法：刷LeetCode高频/重点公司tag(200-300题足够)、每道题总结多种解法(暴力→优化)。系统设计：重点不是背方案而是沟通需求(功能范围/非功能需求)+迭代设计(先简单再优化)。BQ：用STAR故事展示领导力/冲突解决/失败学习。"),
            ("职业发展", "技术写作与输出",
             "技术博客(个人成长+社区影响力)、开源贡献(提bug/pr→写文档→成为maintainer)、技术分享(组内→部门→公司→行业)、专利/论文",
             "如何开始技术写作(从笔记→分享→深度文章→系列教程)、开源参与路径(Good First Issue→minor fix→feature→review→maintainer)",
             "技术写作提升：教别人是最好的学习方式(Feynman效应)。写作三阶段：1.记录学习笔记→2.整理成分享文章→3.打磨深度系列。开源从简单开始：翻译文档→修复拼写→修bug→实现feature→新项目。成为maintainer带来review代码/设计架构/社区治理的多维能力提升。"),
        ],
    }

wb = Workbook()
wb.remove(wb.active)

for sheet_name, rows in build_data().items():
    ws = wb.create_sheet()
    setup_sheet(ws, sheet_name)
    write_rows(ws, rows)
    # Set alternating row heights for readability
    for r in range(2, len(rows) + 2):
        ws.row_dimensions[r].height = 60

wb.save(OUTPUT)
file_size = os.path.getsize(OUTPUT)
print(f"✅ Excel 已生成: {OUTPUT}")
print(f"   文件大小: {file_size / 1024:.1f} KB")
print(f"   包含 {len(wb.sheetnames)} 个Sheet")
for s in wb.sheetnames:
    print(f"     - {s}")
