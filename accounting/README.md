# 自助记账工具

一个轻量级的个人/家庭记账工具，支持 Web 端和手机端使用。

## 功能特性

- ✏️ **快速记账**：收入/支出记录，分类选择，关联账户
- 📊 **数据概览**：月度收支汇总、日均统计、收支趋势图、分类占比饼图、净资产展示
- 💳 **多账户体系**：现金/银行卡/支付平台等多账户管理，账户间转账，实时余额
- 🎯 **预算管理**：按分类设定月度预算，进度条可视化，超支预警
- 🔁 **周期账单**：房租/工资/订阅等自动生成，支持每天/每周/每月/每年频率
- 📋 **明细查询**：按月份、类型、分类、关键词筛选，分页浏览
- 📥 **Excel导入**：支持 `.xlsx` 和 `.csv` 格式，自动识别列名（中英文兼容）
- 📤 **Excel导出**：导出交易明细 + 月度汇总 + 账户汇总三个Sheet，带专业格式
- 🏷️ **分类管理**：自定义收支分类和图标
- 📱 **移动端适配**：响应式设计，手机浏览器完美使用

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动服务
python app.py

# 3. 打开浏览器访问
# http://localhost:5200
```

## 手机端访问

手机和电脑连接**同一个 WiFi**，在手机浏览器中输入电脑的局域网 IP 地址即可：

```
http://<你的电脑IP>:5200
```

### 查看电脑局域网 IP

**macOS**:
```bash
ipconfig getifaddr en0
```

**Windows**:
```bash
ipconfig | findstr IPv4
```

**示例**：假设电脑 IP 为 `192.168.1.4`，手机浏览器访问 `http://192.168.1.4:5200`。

> 页面已做响应式适配，在手机浏览器上会自动调整布局，记账、查看统计、管理账户/预算/周期账单均可在手机上操作。

## 项目结构

```
accounting/
├── app.py              # Flask 后端
├── requirements.txt    # Python 依赖
├── accounting.db       # SQLite 数据库（自动生成）
├── templates/
│   └── index.html      # 前端页面
└── static/
    ├── style.css       # 样式（移动端优先）
    └── app.js          # 前端逻辑
```

## Excel 导入格式

导入文件需包含以下列（支持中英文列名混合）：

| 列名 | 说明 | 示例 |
|------|------|------|
| 日期 / date | 交易日期 | 2026-05-25 |
| 金额 / amount | 金额（正数） | 35.50 |
| 类型 / type | 收入或支出 | 支出 |
| 分类 / category | 交易分类 | 餐饮 |
| 备注 / description | 可选备注 | 午餐外卖 |

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/transactions | 查询交易列表（支持筛选分页） |
| POST | /api/transactions | 添加交易记录 |
| PUT | /api/transactions/:id | 更新交易记录 |
| DELETE | /api/transactions/:id | 删除交易记录 |
| GET | /api/categories | 获取分类列表 |
| POST | /api/categories | 添加分类 |
| DELETE | /api/categories/:id | 删除分类 |
| GET | /api/stats/summary | 月度收支汇总 |
| GET | /api/stats/category | 分类支出统计 |
| GET | /api/stats/trend | 近12月收支趋势 |
| POST | /api/import | 导入 Excel/CSV |
| GET | /api/export | 导出 Excel |
