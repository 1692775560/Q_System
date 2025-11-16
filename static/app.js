/**
 * QSystem Frontend Logic
 * 参考 open-nof1.ai 设计
 */

const API = 'http://localhost:8000/api';
let accountChart = null;
let currentModelId = null;

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    console.log('QSystem initializing...');
    
    initChart();
    loadCryptoPrices();
    loadModels();
    loadDashboard();
    
    // 定时刷新
    setInterval(loadCryptoPrices, 10000);  // 10秒刷新价格
    setInterval(loadDashboard, 10000);     // 10秒刷新仪表盘
    
    // 事件监听
    setupEventListeners();
});

// 设置事件监听
function setupEventListeners() {
    // Tab 切换
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const tab = btn.dataset.tab;
            switchTab(tab);
        });
    });
    
    // 添加模型
    document.getElementById('addModelBtn').addEventListener('click', () => {
        document.getElementById('addModelModal').classList.add('active');
    });
    
    document.getElementById('closeModal').addEventListener('click', () => {
        document.getElementById('addModelModal').classList.remove('active');
    });
    
    document.getElementById('cancelModal').addEventListener('click', () => {
        document.getElementById('addModelModal').classList.remove('active');
    });
    
    document.getElementById('confirmAddModel').addEventListener('click', addModel);
    
    // AI 分析
    document.getElementById('analyzeBtn').addEventListener('click', analyzeWithAI);
}

// Tab 切换
function switchTab(tabName) {
    // 更新导航按钮
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    
    // 更新内容
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tabName}Tab`).classList.add('active');
}

// 初始化图表
function initChart() {
    const chartDom = document.getElementById('accountChart');
    accountChart = echarts.init(chartDom);
    
    const option = {
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            top: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            boundaryGap: false,
            data: [],
            axisLine: { lineStyle: { color: '#e5e5e5' } },
            axisLabel: { color: '#737373' }
        },
        yAxis: {
            type: 'value',
            axisLine: { lineStyle: { color: '#e5e5e5' } },
            axisLabel: { color: '#737373' },
            splitLine: { lineStyle: { color: '#f5f5f5' } }
        },
        series: [{
            name: 'Account Value',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            data: [],
            lineStyle: {
                color: '#0a0a0a',
                width: 2
            },
            areaStyle: {
                color: {
                    type: 'linear',
                    x: 0,
                    y: 0,
                    x2: 0,
                    y2: 1,
                    colorStops: [{
                        offset: 0, color: 'rgba(10, 10, 10, 0.2)'
                    }, {
                        offset: 1, color: 'rgba(10, 10, 10, 0.02)'
                    }]
                }
            },
            itemStyle: {
                color: '#0a0a0a'
            }
        }],
        tooltip: {
            trigger: 'axis',
            backgroundColor: 'rgba(255, 255, 255, 0.95)',
            borderColor: '#e5e5e5',
            textStyle: { color: '#0a0a0a' }
        }
    };
    
    accountChart.setOption(option);
}

// 加载加密货币价格
async function loadCryptoPrices() {
    try {
        const response = await fetch(`${API}/market/prices`);
        const data = await response.json();
        
        if (data.success) {
            renderCryptoTicker(data.data);
        }
    } catch (error) {
        console.error('Error loading crypto prices:', error);
    }
}

// 渲染加密货币行情卡片
function renderCryptoTicker(prices) {
    const container = document.getElementById('cryptoTicker');
    
    const icons = {
        'BTC': 'bi-currency-bitcoin',
        'ETH': 'bi-ethereum',
        'SOL': 'bi-sun',
        'BNB': 'bi-coin',
        'XRP': 'bi-currency-exchange'
    };
    
    const colors = {
        'BTC': 'btc',
        'ETH': 'eth',
        'SOL': 'sol',
        'BNB': 'bnb',
        'XRP': 'xrp'
    };
    
    container.innerHTML = Object.entries(prices).map(([symbol, data]) => {
        const change = data.change_24h || 0;
        const changeClass = change >= 0 ? 'positive' : 'negative';
        const changeSign = change >= 0 ? '+' : '';
        
        return `
            <div class="crypto-card">
                <div class="crypto-header">
                    <i class="bi ${icons[symbol] || 'bi-coin'} crypto-icon ${colors[symbol]}"></i>
                    <div class="crypto-info">
                        <div class="symbol">${symbol}</div>
                        <div class="name">${data.name || symbol}</div>
                    </div>
                </div>
                <div class="crypto-price">$${formatNumber(data.price)}</div>
                <div class="crypto-change ${changeClass}">${changeSign}${change.toFixed(2)}%</div>
            </div>
        `;
    }).join('');
    
    // 更新最后更新时间
    document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString();
}

// 加载仪表盘数据
async function loadDashboard() {
    try {
        const response = await fetch(`${API}/dashboard`);
        const data = await response.json();
        
        if (data.success) {
            updateDashboard(data.data);
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// 更新仪表盘
function updateDashboard(data) {
    // 更新总值
    document.getElementById('totalValue').textContent = `$${formatNumber(data.total_value)}`;
    
    // 更新涨跌
    const change = data.total_change || 0;
    const changeEl = document.getElementById('totalChange');
    changeEl.textContent = `${change >= 0 ? '+' : ''}${change.toFixed(2)}%`;
    changeEl.className = `stat-change ${change >= 0 ? 'positive' : 'negative'}`;
    
    // 更新图表
    if (data.history && data.history.length > 0) {
        const times = data.history.map(h => new Date(h.timestamp).toLocaleTimeString());
        const values = data.history.map(h => h.total_value);
        
        accountChart.setOption({
            xAxis: { data: times },
            series: [{ data: values }]
        });
    }
    
    // 更新持仓
    if (data.positions && data.positions.length > 0) {
        renderPositions(data.positions);
    }
    
    // 更新交易历史
    if (data.trades && data.trades.length > 0) {
        renderTrades(data.trades);
    }
}

// 渲染持仓
function renderPositions(positions) {
    const tbody = document.getElementById('positionsTable');
    
    if (positions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No positions</td></tr>';
        return;
    }
    
    tbody.innerHTML = positions.map(pos => {
        const pnl = ((pos.current_price - pos.entry_price) / pos.entry_price * 100).toFixed(2);
        const pnlClass = pnl >= 0 ? 'positive' : 'negative';
        
        return `
            <tr>
                <td><strong>${pos.symbol}</strong></td>
                <td>${pos.amount.toFixed(4)}</td>
                <td>$${formatNumber(pos.entry_price)}</td>
                <td>$${formatNumber(pos.current_price)}</td>
                <td class="${pnlClass}">${pnl >= 0 ? '+' : ''}${pnl}%</td>
            </tr>
        `;
    }).join('');
}

// 渲染交易历史
function renderTrades(trades) {
    const tbody = document.getElementById('tradesTable');
    
    if (trades.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No trades yet</td></tr>';
        return;
    }
    
    tbody.innerHTML = trades.slice(0, 10).map(trade => {
        const sideClass = trade.side === 'BUY' ? 'positive' : 'negative';
        const total = trade.amount * trade.price;
        
        return `
            <tr>
                <td>${new Date(trade.timestamp).toLocaleString()}</td>
                <td><strong>${trade.symbol}</strong></td>
                <td class="${sideClass}">${trade.side}</td>
                <td>${trade.amount.toFixed(4)}</td>
                <td>$${formatNumber(trade.price)}</td>
                <td>$${formatNumber(total)}</td>
            </tr>
        `;
    }).join('');
}

// 加载模型列表
async function loadModels() {
    try {
        const response = await fetch(`${API}/models`);
        const data = await response.json();
        
        if (data.success) {
            renderModels(data.data);
        }
    } catch (error) {
        console.error('Error loading models:', error);
    }
}

// 渲染模型列表
function renderModels(models) {
    const container = document.getElementById('modelsList');
    
    if (models.length === 0) {
        container.innerHTML = '<div class="empty-state">No models yet. Click "Add Model" to create one.</div>';
        return;
    }
    
    container.innerHTML = models.map(model => {
        const profit = model.current_cash - model.initial_capital;
        const profitPercent = (profit / model.initial_capital * 100).toFixed(2);
        const profitClass = profit >= 0 ? 'positive' : 'negative';
        
        return `
            <div class="model-card ${model.id === currentModelId ? 'active' : ''}" data-id="${model.id}">
                <div class="model-name">${model.name}</div>
                <div class="model-stats">
                    <span>Value: <span class="model-value">$${formatNumber(model.current_cash)}</span></span>
                    <span class="${profitClass}">${profit >= 0 ? '+' : ''}${profitPercent}%</span>
                </div>
            </div>
        `;
    }).join('');
    
    // 添加点击事件
    container.querySelectorAll('.model-card').forEach(card => {
        card.addEventListener('click', () => {
            currentModelId = parseInt(card.dataset.id);
            loadModels();
            loadDashboard();
        });
    });
}

// 添加模型
async function addModel() {
    const name = document.getElementById('modelName').value;
    const apiKey = document.getElementById('modelApiKey').value;
    const capital = parseFloat(document.getElementById('modelCapital').value);
    
    if (!name || !apiKey || !capital) {
        alert('Please fill in all fields');
        return;
    }
    
    try {
        const response = await fetch(`${API}/models`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name,
                api_key: apiKey,
                model_name: 'deepseek-chat',
                initial_capital: capital
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('addModelModal').classList.remove('active');
            document.getElementById('modelName').value = '';
            document.getElementById('modelApiKey').value = '';
            document.getElementById('modelCapital').value = '10000';
            loadModels();
        } else {
            alert(data.error || 'Failed to add model');
        }
    } catch (error) {
        console.error('Error adding model:', error);
        alert('Failed to add model');
    }
}

// AI 分析
async function analyzeWithAI() {
    const coin = document.getElementById('analysisCoin').value;
    const btn = document.getElementById('analyzeBtn');
    const resultDiv = document.getElementById('analysisResult');
    
    btn.disabled = true;
    btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Analyzing...';
    resultDiv.innerHTML = '<div style="text-align: center; color: #737373;">AI is analyzing the market...</div>';
    
    try {
        const response = await fetch(`${API}/ai/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                coin,
                model_id: currentModelId
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            const decision = data.data;
            resultDiv.innerHTML = `
                <div style="margin-bottom: 1rem;">
                    <strong>Action:</strong> 
                    <span class="${decision.action === 'BUY' ? 'positive' : decision.action === 'SELL' ? 'negative' : ''}" style="font-weight: 600;">
                        ${decision.action}
                    </span>
                </div>
                <div style="margin-bottom: 1rem;">
                    <strong>Amount:</strong> $${formatNumber(decision.amount || 0)}
                </div>
                <div style="margin-bottom: 1rem;">
                    <strong>Confidence:</strong> ${(decision.confidence * 100).toFixed(0)}%
                </div>
                <div style="margin-bottom: 1rem;">
                    <strong>Reasoning:</strong>
                    <div style="margin-top: 0.5rem; white-space: pre-wrap;">${decision.reasoning || 'No reasoning provided'}</div>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `<div style="color: var(--danger);">Error: ${data.error}</div>`;
        }
    } catch (error) {
        console.error('Error analyzing:', error);
        resultDiv.innerHTML = `<div style="color: var(--danger);">Failed to analyze</div>`;
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-cpu"></i> Analyze with DeepSeek';
    }
}

// 格式化数字
function formatNumber(num) {
    if (num >= 1000) {
        return num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }
    return num.toFixed(2);
}

console.log('QSystem loaded successfully!');
