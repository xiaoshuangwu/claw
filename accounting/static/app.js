/* ============================================================
   自助记账 v2.0 - 前端逻辑
   新增：多账户、预算、周期账单
   ============================================================ */

// ========== 全局状态 ==========
const state = {
    currentMonth: new Date().toISOString().slice(0, 7),
    budgetMonth: new Date().toISOString().slice(0, 7),
    currentType: "expense",
    categories: [],
    accounts: [],
    filterTimeout: null,
    listPage: 1,
    trendChart: null,
    pieChart: null,
};

// ========== 初始化 ==========
document.addEventListener("DOMContentLoaded", () => {
    initTabs();
    initDatePicker();
    Promise.all([loadCategories(), loadAccounts()]).then(() => {
        loadDashboard();
        loadTransactions();
    });
});

// ========== Tab 切换 ==========
function initTabs() {
    document.querySelectorAll(".tab-nav .tab").forEach(tab => {
        tab.addEventListener("click", () => {
            document.querySelectorAll(".tab-nav .tab").forEach(t => t.classList.remove("active"));
            document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
            tab.classList.add("active");
            document.getElementById("tab-" + tab.dataset.tab).classList.add("active");

            if (tab.dataset.tab === "dashboard") loadDashboard();
            if (tab.dataset.tab === "list") loadTransactions();
            if (tab.dataset.tab === "category") renderCategoryManager();
            if (tab.dataset.tab === "accounts") renderAccounts();
            if (tab.dataset.tab === "budget") loadBudgets();
            if (tab.dataset.tab === "recurring") loadRecurring();
        });
    });
}

function switchTab(name) {
    const tab = document.querySelector(`.tab-nav .tab[data-tab="${name}"]`);
    if (tab) tab.click();
}

// ========== 工具函数 ==========
function initDatePicker() {
    document.getElementById("txn-date").value = new Date().toISOString().slice(0, 10);
    document.getElementById("filter-month").value = state.currentMonth;
    document.getElementById("transfer-date").value = new Date().toISOString().slice(0, 10);
    document.getElementById("new-rec-start").value = new Date().toISOString().slice(0, 10);
}

function changeMonth(delta) {
    const [y, m] = state.currentMonth.split("-").map(Number);
    const d = new Date(y, m - 1 + delta, 1);
    state.currentMonth = d.toISOString().slice(0, 7);
    document.getElementById("display-month").textContent = state.currentMonth;
    document.getElementById("filter-month").value = state.currentMonth;
    loadDashboard();
    if (document.querySelector(".tab[data-tab='list']").classList.contains("active")) {
        loadTransactions();
    }
}

function goCurrentMonth() {
    state.currentMonth = new Date().toISOString().slice(0, 7);
    document.getElementById("display-month").textContent = state.currentMonth;
    document.getElementById("filter-month").value = state.currentMonth;
    loadDashboard();
    loadTransactions();
}

function changeBudgetMonth(delta) {
    const [y, m] = state.budgetMonth.split("-").map(Number);
    const d = new Date(y, m - 1 + delta, 1);
    state.budgetMonth = d.toISOString().slice(0, 7);
    document.getElementById("display-budget-month").textContent = state.budgetMonth;
    loadBudgets();
}

// ========== API 调用 ==========
async function api(path, options = {}) {
    const url = "/api" + path;
    const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...options });
    return res.json();
}

// ========== 分类 ==========
async function loadCategories() {
    const data = await api("/categories");
    state.categories = data;
    renderCategoryGrid();
    renderCategoryFilter();
    return data;
}

function renderCategoryGrid() {
    const grid = document.getElementById("category-grid");
    const cats = state.categories.filter(c => c.type === state.currentType);
    grid.innerHTML = cats.map(c => `
        <div class="cat-option" data-id="${c.id}" onclick="selectCategory(${c.id})">
            <span class="cat-icon">${c.icon || '📋'}</span>
            ${c.name}
        </div>
    `).join("");
}

function selectCategory(id) {
    document.querySelectorAll(".cat-option").forEach(el => el.classList.remove("selected"));
    const el = document.querySelector(`.cat-option[data-id="${id}"]`);
    if (el) el.classList.add("selected");
    document.getElementById("txn-category").value = id;
}

function renderCategoryFilter() {
    const sel = document.getElementById("filter-category");
    const currentVal = sel.value;
    sel.innerHTML = '<option value="">全部分类</option>';
    state.categories.forEach(c => {
        sel.innerHTML += `<option value="${c.id}">${c.icon || ''} ${c.name}</option>`;
    });
    sel.value = currentVal;
}

function switchType(type) {
    state.currentType = type;
    document.querySelectorAll(".toggle-btn").forEach(b => b.classList.toggle("active", b.dataset.type === type));
    document.getElementById("txn-category").value = "";
    document.querySelectorAll(".cat-option").forEach(el => el.classList.remove("selected"));
    renderCategoryGrid();
}

// ========== 账户 ==========
async function loadAccounts() {
    const data = await api("/accounts");
    state.accounts = data;
    renderAccountSelects();
    return data;
}

function renderAccountSelects() {
    // 记账表单的账户选择
    const sel = document.getElementById("txn-account");
    const currentVal = sel.value;
    sel.innerHTML = '<option value="">选择账户(可选)</option>';
    state.accounts.forEach(a => {
        sel.innerHTML += `<option value="${a.id}">${a.icon} ${a.name} (¥${a.balance.toFixed(0)})</option>`;
    });
    sel.value = currentVal;

    // 周期账单表单的账户选择
    const recSel = document.getElementById("new-rec-account");
    recSel.innerHTML = '<option value="">选择账户(可选)</option>';
    state.accounts.forEach(a => {
        recSel.innerHTML += `<option value="${a.id}">${a.icon} ${a.name}</option>`;
    });

    // 预算表单的分类选择
    const catSel = document.getElementById("new-budget-category");
    catSel.innerHTML = '';
    state.categories.filter(c => c.type === 'expense').forEach(c => {
        catSel.innerHTML += `<option value="${c.id}">${c.icon} ${c.name}</option>`;
    });

    // 周期账单的分类选择
    const recCatSel = document.getElementById("new-rec-category");
    recCatSel.innerHTML = '';
    state.categories.forEach(c => {
        recCatSel.innerHTML += `<option value="${c.id}">${c.icon} ${c.name}</option>`;
    });
}

function renderAccounts() {
    const cards = document.getElementById("account-cards");
    if (!state.accounts.length) {
        cards.innerHTML = '<div class="empty-state"><div class="empty-icon">💳</div><p>暂无账户</p></div>';
        return;
    }

    const totalNet = state.accounts.reduce((s, a) => s + a.balance, 0);
    cards.innerHTML = `
        <div class="accounts-total">净资产总额：<strong>¥${totalNet.toFixed(2)}</strong></div>
        ${state.accounts.map(a => {
            let typeLabel = "";
            switch(a.type) {
                case "cash": typeLabel = "现金"; break;
                case "bank": typeLabel = "储蓄卡"; break;
                case "credit": typeLabel = "信用卡"; break;
                case "ewallet": typeLabel = "电子钱包"; break;
            }
            return `
            <div class="account-card">
                <div class="acc-main">
                    <span class="acc-icon">${a.icon}</span>
                    <div class="acc-info">
                        <div class="acc-name">${a.name}</div>
                        <div class="acc-type">${typeLabel}</div>
                    </div>
                    <div class="acc-balance ${a.balance >= 0 ? 'positive' : 'negative'}">¥${a.balance.toFixed(2)}</div>
                </div>
                <div class="acc-actions">
                    <button class="btn btn-sm" onclick="editAccount(${a.id})">编辑</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteAccount(${a.id})">删除</button>
                </div>
            </div>`;
        }).join("")}
    `;
}

async function addAccount() {
    const name = document.getElementById("new-acc-name").value.trim();
    const icon = document.getElementById("new-acc-icon").value.trim() || "💳";
    const type = document.getElementById("new-acc-type").value;
    const balance = parseFloat(document.getElementById("new-acc-balance").value) || 0;

    if (!name) { alert("请输入账户名称"); return; }
    await api("/accounts", { method: "POST", body: JSON.stringify({ name, icon, type, initial_balance: balance }) });
    document.getElementById("new-acc-name").value = "";
    document.getElementById("new-acc-balance").value = "";
    await loadAccounts();
    renderAccounts();
}

function editAccount(id) {
    const a = state.accounts.find(a => a.id === id);
    if (!a) return;
    const name = prompt("修改账户名称：", a.name);
    if (!name) return;
    const icon = prompt("修改图标：", a.icon);
    api(`/accounts/${id}`, { method: "PUT", body: JSON.stringify({ name, icon }) }).then(() => {
        loadAccounts().then(renderAccounts);
    });
}

async function deleteAccount(id) {
    if (!confirm("确定删除该账户？")) return;
    const r = await api(`/accounts/${id}`, { method: "DELETE" });
    if (r.error) { alert(r.error); return; }
    await loadAccounts();
    renderAccounts();
}

// ========== 转账 ==========
function showTransferDialog() {
    document.getElementById("transfer-dialog").style.display = "flex";
    document.getElementById("transfer-date").value = new Date().toISOString().slice(0, 10);
    const from = document.getElementById("transfer-from");
    const to = document.getElementById("transfer-to");
    [from, to].forEach(sel => {
        sel.innerHTML = '<option value="">请选择</option>';
        state.accounts.forEach(a => {
            sel.innerHTML += `<option value="${a.id}">${a.icon} ${a.name} (¥${a.balance.toFixed(0)})</option>`;
        });
    });
    document.getElementById("transfer-amount").value = "";
}

function closeTransferDialog() {
    document.getElementById("transfer-dialog").style.display = "none";
}

async function doTransfer() {
    const from = document.getElementById("transfer-from").value;
    const to = document.getElementById("transfer-to").value;
    const amount = parseFloat(document.getElementById("transfer-amount").value);
    const date = document.getElementById("transfer-date").value;

    if (!from || !to) { alert("请选择转入和转出账户"); return; }
    if (!amount || amount <= 0) { alert("请输入有效金额"); return; }
    if (from === to) { alert("不能转账到同一账户"); return; }

    const r = await api("/accounts/transfer", {
        method: "POST",
        body: JSON.stringify({ from_account_id: parseInt(from), to_account_id: parseInt(to), amount, date, description: "账户转账" })
    });
    if (r.error) { alert(r.error); return; }
    alert("转账成功！");
    closeTransferDialog();
    await loadAccounts();
    renderAccounts();
    loadDashboard();
}

// ========== 记账表单提交 ==========
document.getElementById("record-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("txn-id").value;
    const accountId = document.getElementById("txn-account").value;
    const data = {
        date: document.getElementById("txn-date").value,
        type: state.currentType,
        amount: parseFloat(document.getElementById("txn-amount").value),
        category_id: parseInt(document.getElementById("txn-category").value),
        account_id: accountId ? parseInt(accountId) : null,
        description: document.getElementById("txn-desc").value,
    };

    if (!data.date || !data.amount || !data.category_id) {
        alert("请完整填写日期、金额和分类");
        return;
    }

    if (id) {
        await api(`/transactions/${id}`, { method: "PUT", body: JSON.stringify(data) });
        document.getElementById("txn-id").value = "";
        document.getElementById("submit-btn").textContent = "💾 保存记录";
    } else {
        await api("/transactions", { method: "POST", body: JSON.stringify(data) });
    }

    document.getElementById("record-form").reset();
    document.getElementById("txn-date").value = new Date().toISOString().slice(0, 10);
    document.getElementById("txn-desc").value = "";
    document.getElementById("txn-category").value = "";
    document.getElementById("txn-id").value = "";
    document.getElementById("txn-amount").value = "";
    document.getElementById("submit-btn").textContent = "💾 保存记录";
    document.querySelectorAll(".cat-option").forEach(el => el.classList.remove("selected"));

    loadDashboard();
    loadTransactions();
    loadAccounts().then(renderAccountSelects);
});

// ========== 仪表盘 ==========
async function loadDashboard() {
    document.getElementById("display-month").textContent = state.currentMonth;

    const sum = await api(`/stats/summary?month=${state.currentMonth}`);
    document.getElementById("summary-income").textContent = sum.income.toFixed(2);
    document.getElementById("summary-expense").textContent = sum.expense.toFixed(2);
    document.getElementById("summary-balance").textContent = sum.balance.toFixed(2);
    document.getElementById("summary-avg").textContent = sum.daily_avg.toFixed(2);
    document.getElementById("summary-networth").textContent = sum.net_worth.toFixed(2);

    const trend = await api("/stats/trend");
    renderTrendChart(trend);

    const catData = await api(`/stats/category?month=${state.currentMonth}&type=expense`);
    renderPieChart(catData);

    // 预算概览
    loadBudgetsMini();
}

async function loadBudgetsMini() {
    const budgets = await api(`/budgets?month=${state.currentMonth}`);
    const container = document.getElementById("budget-overview-mini");
    if (!budgets.length) {
        container.innerHTML = "";
        return;
    }
    const warning = budgets.filter(b => b.percent >= 80);
    const over = budgets.filter(b => b.percent >= 100);
    let html = '<h3 style="font-size:14px;color:#7F8C8D;margin-bottom:8px">🎯 本月预算执行</h3>';
    budgets.forEach(b => {
        const cls = b.percent >= 100 ? "danger" : b.percent >= 80 ? "warning" : "safe";
        html += `
            <div class="budget-item-mini">
                <span class="bim-label">${b.category_icon} ${b.category_name}</span>
                <div class="budget-bar">
                    <div class="budget-fill ${cls}" style="width:${Math.min(b.percent, 100)}%"></div>
                </div>
                <span class="bim-amount ${cls}">¥${b.actual}/${b.amount}</span>
            </div>`;
    });
    container.innerHTML = html;
}

function renderTrendChart(data) {
    const ctx = document.getElementById("trendChart").getContext("2d");
    if (state.trendChart) state.trendChart.destroy();
    state.trendChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: data.months,
            datasets: [
                { label: "收入", data: data.income, backgroundColor: "rgba(39,174,96,0.6)", borderColor: "#27AE60", borderWidth: 1, borderRadius: 4 },
                { label: "支出", data: data.expense, backgroundColor: "rgba(231,76,60,0.6)", borderColor: "#E74C3C", borderWidth: 1, borderRadius: 4 },
            ],
        },
        options: {
            responsive: true, maintainAspectRatio: true,
            plugins: { legend: { position: "bottom" } },
            scales: { x: { grid: { display: false } }, y: { beginAtZero: true, ticks: { callback: v => "¥" + v } } },
        },
    });
}

function renderPieChart(data) {
    const ctx = document.getElementById("pieChart").getContext("2d");
    if (state.pieChart) state.pieChart.destroy();
    const filtered = data.filter(d => d.total > 0);
    if (filtered.length === 0) { state.pieChart = null; return; }
    const colors = ["#E74C3C","#F39C12","#3498DB","#2ECC71","#9B59B6","#1ABC9C","#E67E22","#2980B9","#D35400","#27AE60"];
    state.pieChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: filtered.map(d => d.icon + " " + d.name),
            datasets: [{ data: filtered.map(d => d.total), backgroundColor: colors.slice(0, filtered.length), borderWidth: 2, borderColor: "#fff" }],
        },
        options: {
            responsive: true, maintainAspectRatio: true,
            plugins: { legend: { position: "bottom", labels: { padding: 12, font: { size: 12 } } } },
        },
    });
}

// ========== 交易列表 ==========
async function loadTransactions() {
    const params = new URLSearchParams();
    params.set("page", state.listPage);
    params.set("per_page", 30);

    const filterMonth = document.getElementById("filter-month").value;
    if (filterMonth) {
        params.set("date_from", filterMonth + "-01");
        const [y, m] = filterMonth.split("-").map(Number);
        const lastDay = new Date(y, m, 0).getDate();
        params.set("date_to", `${filterMonth}-${String(lastDay).padStart(2, "0")}`);
    }
    const ft = document.getElementById("filter-type").value;
    if (ft) params.set("type", ft);
    const fc = document.getElementById("filter-category").value;
    if (fc) params.set("category_id", fc);
    const kw = document.getElementById("filter-keyword").value.trim();
    if (kw) params.set("keyword", kw);

    const data = await api(`/transactions?${params}`);
    const listEl = document.getElementById("transaction-list");

    if (!data.items || data.items.length === 0) {
        listEl.innerHTML = '<div class="empty-state"><div class="empty-icon">📭</div><p>暂无记录</p></div>';
        document.getElementById("pagination").innerHTML = "";
        return;
    }

    const grouped = {};
    data.items.forEach(item => {
        if (!grouped[item.date]) grouped[item.date] = [];
        grouped[item.date].push(item);
    });

    let html = "";
    for (const [date, items] of Object.entries(grouped)) {
        const dayTotal = items.reduce((s, i) => {
            if (i.type === "transfer_out") return s - i.amount;
            if (i.type === "transfer_in") return s + i.amount;
            return s + (i.type === "income" ? i.amount : -i.amount);
        }, 0);
        const dateObj = new Date(date);
        const weekDay = ["日", "一", "二", "三", "四", "五", "六"][dateObj.getDay()];
        html += `<div class="date-group"><div class="date-header"><span>${date} 周${weekDay}</span><span class="date-balance ${dayTotal >= 0 ? 'positive' : 'negative'}">${dayTotal >= 0 ? '+' : ''}${dayTotal.toFixed(2)}</span></div>`;
        items.forEach(item => {
            if (item.type === "transfer_out" || item.type === "transfer_in") {
                html += `
                    <div class="txn-item transfer-item">
                        <div class="txn-icon">↔️</div>
                        <div class="txn-info">
                            <div class="txn-category">转账：${item.account_name || '?'} → ${item.to_account_name || '?'}</div>
                            <div class="txn-desc">${item.description || ''}</div>
                        </div>
                        <div class="txn-amount transfer">¥${item.amount.toFixed(2)}</div>
                    </div>`;
            } else {
                const sign = item.type === "income" ? "+" : "-";
                html += `
                    <div class="txn-item" onclick="editTransaction(${item.id})">
                        <div class="txn-icon">${item.category_icon || '📋'}</div>
                        <div class="txn-info">
                            <div class="txn-category">${item.category_name}</div>
                            <div class="txn-desc">${item.description || '无备注'} ${item.account_name ? '· ' + item.account_name : ''}</div>
                        </div>
                        <div class="txn-amount ${item.type}">${sign}¥${item.amount.toFixed(2)}</div>
                    </div>`;
            }
        });
        html += `</div>`;
    }
    listEl.innerHTML = html;
    renderPagination(data);
}

function renderPagination(data) {
    const el = document.getElementById("pagination");
    if (data.pages <= 1) { el.innerHTML = ""; return; }
    let html = `<button onclick="goPage(${data.page - 1})" ${data.page <= 1 ? "disabled" : ""}>◀</button>`;
    const start = Math.max(1, data.page - 2);
    const end = Math.min(data.pages, data.page + 2);
    for (let i = start; i <= end; i++) {
        html += `<button class="${i === data.page ? 'active' : ''}" onclick="goPage(${i})">${i}</button>`;
    }
    html += `<button onclick="goPage(${data.page + 1})" ${data.page >= data.pages ? "disabled" : ""}>▶</button>`;
    el.innerHTML = html;
}

function goPage(p) { state.listPage = p; loadTransactions(); }

function debounceLoad() {
    clearTimeout(state.filterTimeout);
    state.filterTimeout = setTimeout(() => { state.listPage = 1; loadTransactions(); }, 400);
}

async function editTransaction(id) {
    const data = await api("/transactions?per_page=500");
    const item = data.items.find(i => i.id === id);
    if (!item) return;

    document.getElementById("txn-id").value = item.id;
    document.getElementById("txn-date").value = item.date;
    document.getElementById("txn-amount").value = item.amount;
    document.getElementById("txn-desc").value = item.description || "";
    document.getElementById("txn-account").value = item.account_id || "";
    document.getElementById("submit-btn").textContent = "✏️ 更新记录";
    switchType(item.type);
    setTimeout(() => selectCategory(item.category_id), 50);
    switchTab("record");
}

async function deleteTransaction(id) {
    if (!confirm("确定要删除这条记录吗？")) return;
    await api(`/transactions/${id}`, { method: "DELETE" });
    loadTransactions();
    loadDashboard();
    loadAccounts().then(renderAccounts);
}

// ========== 预算 ==========
async function loadBudgets() {
    document.getElementById("display-budget-month").textContent = state.budgetMonth;
    const data = await api(`/budgets?month=${state.budgetMonth}`);
    const container = document.getElementById("budget-list");

    if (!data.length) {
        container.innerHTML = '<div class="empty-state"><div class="empty-icon">🎯</div><p>暂无预算</p><p style="font-size:12px">在下方为支出分类设置月度预算</p></div>';
        return;
    }

    container.innerHTML = data.map(b => {
        const cls = b.percent >= 100 ? "danger" : b.percent >= 80 ? "warning" : "safe";
        const icon = b.percent >= 100 ? "🔴" : b.percent >= 80 ? "🟡" : "🟢";
        return `
            <div class="budget-card">
                <div class="budget-header">
                    <span>${b.category_icon} ${b.category_name}</span>
                    <span class="budget-status ${cls}">${icon} ${b.percent >= 100 ? '已超支' : b.percent >= 80 ? '接近上限' : '正常'}</span>
                </div>
                <div class="budget-bar" style="height:12px">
                    <div class="budget-fill ${cls}" style="width:${Math.min(b.percent, 100)}%"></div>
                </div>
                <div class="budget-detail">
                    <span>已用 ¥${b.actual.toFixed(2)}</span>
                    <span>预算 ¥${b.amount.toFixed(2)}</span>
                    <span class="${b.remain >= 0 ? 'positive' : 'negative'}">剩余 ¥${b.remain.toFixed(2)}</span>
                </div>
                <div class="budget-actions">
                    <button class="btn btn-sm" onclick="editBudget(${b.id}, ${b.amount})">修改</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteBudget(${b.id})">删除</button>
                </div>
            </div>`;
    }).join("");
}

async function addBudget() {
    const catId = document.getElementById("new-budget-category").value;
    const amount = parseFloat(document.getElementById("new-budget-amount").value);
    if (!catId || !amount) { alert("请选择分类和金额"); return; }
    const r = await api("/budgets", {
        method: "POST",
        body: JSON.stringify({ category_id: parseInt(catId), month: state.budgetMonth, amount })
    });
    if (r.error) { alert(r.error); return; }
    document.getElementById("new-budget-amount").value = "";
    loadBudgets();
}

function editBudget(id, currentAmount) {
    const amount = parseFloat(prompt("修改预算金额：", currentAmount));
    if (!amount || amount <= 0) return;
    api(`/budgets/${id}`, { method: "PUT", body: JSON.stringify({ amount }) }).then(loadBudgets);
}

async function deleteBudget(id) {
    if (!confirm("删除此预算？")) return;
    await api(`/budgets/${id}`, { method: "DELETE" });
    loadBudgets();
}

// ========== 周期账单 ==========
async function loadRecurring() {
    const data = await api("/recurring");
    const container = document.getElementById("recurring-list");
    if (!data.length) {
        container.innerHTML = '<div class="empty-state"><div class="empty-icon">🔁</div><p>暂无周期账单</p><p style="font-size:12px">添加房租、工资等周期性收支</p></div>';
        return;
    }
    const freqLabels = { daily: "每天", weekly: "每周", monthly: "每月", yearly: "每年" };
    container.innerHTML = data.map(r => `
        <div class="recurring-card ${r.is_active ? '' : 'inactive'}">
            <div class="rec-main">
                <span class="rec-icon">${r.category_icon || '📋'}</span>
                <div class="rec-info">
                    <div class="rec-name">${r.name}</div>
                    <div class="rec-detail">
                        ${freqLabels[r.frequency]} · ${r.type === 'income' ? '收入' : '支出'} ·
                        ${r.account_name || '无账户'}
                        ${r.last_generated ? ' · 最近: ' + r.last_generated : ''}
                    </div>
                </div>
                <div class="rec-amount ${r.type}">${r.type === 'income' ? '+' : '-'}¥${r.amount.toFixed(2)}</div>
            </div>
            <div class="rec-actions">
                <button class="btn btn-sm" onclick="toggleRecurring(${r.id}, ${r.is_active ? 0 : 1})">${r.is_active ? '⏸ 暂停' : '▶ 启用'}</button>
                <button class="btn btn-sm btn-danger" onclick="deleteRecurring(${r.id})">删除</button>
            </div>
        </div>
    `).join("");
}

async function addRecurring() {
    const data = {
        name: document.getElementById("new-rec-name").value.trim(),
        type: document.getElementById("new-rec-type").value,
        amount: parseFloat(document.getElementById("new-rec-amount").value),
        category_id: parseInt(document.getElementById("new-rec-category").value),
        account_id: document.getElementById("new-rec-account").value ? parseInt(document.getElementById("new-rec-account").value) : null,
        frequency: document.getElementById("new-rec-freq").value,
        frequency_day: parseInt(document.getElementById("new-rec-day").value) || 1,
        start_date: document.getElementById("new-rec-start").value,
        end_date: document.getElementById("new-rec-end").value || null,
    };
    if (!data.name || !data.amount || !data.category_id) { alert("请完整填写名称、金额和分类"); return; }

    await api("/recurring", { method: "POST", body: JSON.stringify(data) });
    document.getElementById("new-rec-name").value = "";
    document.getElementById("new-rec-amount").value = "";
    loadRecurring();
}

async function toggleRecurring(id, active) {
    const item = await api("/recurring");
    const tpl = (await api("/recurring")).find(r => r.id === id);
    if (!tpl) return;
    await api(`/recurring/${id}`, {
        method: "PUT",
        body: JSON.stringify({
            name: tpl.name, type: tpl.type, amount: tpl.amount,
            category_id: tpl.category_id, account_id: tpl.account_id,
            description: tpl.description, frequency: tpl.frequency,
            frequency_day: tpl.frequency_day, start_date: tpl.start_date,
            end_date: tpl.end_date, is_active: active
        })
    });
    loadRecurring();
}

async function deleteRecurring(id) {
    if (!confirm("删除此周期账单？")) return;
    await api(`/recurring/${id}`, { method: "DELETE" });
    loadRecurring();
}

async function generateNow() {
    const r = await api("/recurring/generate", { method: "POST" });
    alert(r.message);
    loadTransactions();
    loadDashboard();
    loadAccounts().then(renderAccounts);
}

async function initRecurring() {
    if (!confirm("将自动生成周期账单并检查预算，确定？")) return;
    const r = await api("/system/init-recurring", { method: "POST" });
    alert(r.message);
    loadDashboard();
    loadTransactions();
    loadAccounts().then(renderAccounts);
}

// ========== 分类管理 ==========
function renderCategoryManager() {
    renderCatSection("income-categories", state.categories.filter(c => c.type === "income"));
    renderCatSection("expense-categories", state.categories.filter(c => c.type === "expense"));
}
function renderCatSection(containerId, cats) {
    document.getElementById(containerId).innerHTML = cats.map(c => `
        <div class="cat-item">
            <span class="cat-name">${c.icon || '📋'} ${c.name}</span>
            <button class="btn btn-sm btn-danger" onclick="deleteCategory(${c.id})">删除</button>
        </div>
    `).join("");
}
async function addCategory() {
    const name = document.getElementById("new-cat-name").value.trim();
    const icon = document.getElementById("new-cat-icon").value.trim();
    const type = document.getElementById("new-cat-type").value;
    if (!name) { alert("请输入分类名称"); return; }
    await api("/categories", { method: "POST", body: JSON.stringify({ name, icon, type }) });
    document.getElementById("new-cat-name").value = "";
    document.getElementById("new-cat-icon").value = "";
    await loadCategories();
    renderCategoryManager();
}
async function deleteCategory(id) {
    const result = await api(`/categories/${id}`, { method: "DELETE" });
    if (result.error) { alert(result.error); return; }
    await loadCategories();
    renderCategoryManager();
}

// ========== Excel 导入 ==========
function showImportDialog() {
    document.getElementById("import-dialog").style.display = "flex";
    document.getElementById("import-result").className = "import-result";
    document.getElementById("import-result").textContent = "";
    document.getElementById("import-file").value = "";
}
function closeImportDialog() { document.getElementById("import-dialog").style.display = "none"; }
async function doImport() {
    const fileInput = document.getElementById("import-file");
    const file = fileInput.files[0];
    const resultEl = document.getElementById("import-result");
    if (!file) { resultEl.className = "import-result error"; resultEl.textContent = "请选择文件"; return; }
    const formData = new FormData();
    formData.append("file", file);
    resultEl.className = "import-result";
    resultEl.textContent = "正在导入...";
    try {
        const res = await fetch("/api/import", { method: "POST", body: formData });
        const data = await res.json();
        resultEl.className = res.ok ? "import-result success" : "import-result error";
        resultEl.textContent = res.ok ? (data.message + (data.errors?.length ? ` (${data.errors.length}条错误)` : "")) : (data.error || "导入失败");
        await loadCategories();
        await loadAccounts();
        loadDashboard();
        loadTransactions();
    } catch (err) {
        resultEl.className = "import-result error";
        resultEl.textContent = "网络错误：" + err.message;
    }
}

// ========== Excel 导出 ==========
function exportExcel() {
    const filterMonth = document.getElementById("filter-month").value;
    const params = new URLSearchParams();
    if (filterMonth) {
        params.set("date_from", filterMonth + "-01");
        const [y, m] = filterMonth.split("-").map(Number);
        const lastDay = new Date(y, m, 0).getDate();
        params.set("date_to", `${filterMonth}-${String(lastDay).padStart(2, "0")}`);
    }
    window.open(`/api/export?${params}`, "_blank");
}

// 点击遮罩层关闭
document.addEventListener("click", (e) => {
    if (e.target.id === "import-dialog") closeImportDialog();
    if (e.target.id === "transfer-dialog") closeTransferDialog();
});

/* ========== 日期分组样式（动态注入） ========== */
const dateGroupStyles = document.createElement("style");
dateGroupStyles.textContent = `
    .date-group { margin-bottom: 12px; }
    .date-header { display: flex; justify-content: space-between; padding: 8px 12px; font-size: 13px; color: #7F8C8D; font-weight: 500; }
    .date-balance.positive { color: #27AE60; }
    .date-balance.negative { color: #E74C3C; }
`;
document.head.appendChild(dateGroupStyles);
