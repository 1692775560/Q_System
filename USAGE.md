# 使用说明

## 🚀 快速开始

### 1. 配置DeepSeek API

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env，添加DeepSeek API Key
nano .env
```

在`.env`中添加：
```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx  # 你的DeepSeek API Key
OPENAI_API_BASE=https://api.deepseek.com/v1
```

### 2. 运行分析

#### 使用DeepSeek（默认，推荐）
```bash
python run_with_model.py BTC_USDT 2024-11-14
```

#### 使用OpenAI
```bash
python run_with_model.py BTC_USDT 2024-11-14 --model openai
```

#### 使用成本优化配置
```bash
python run_with_model.py BTC_USDT 2024-11-14 --model budget
```

#### 使用完整分析
```bash
python run_with_model.py BTC_USDT 2024-11-14 --model full
```

## 📊 模型选择

### DeepSeek（推荐）⭐
```bash
--model deepseek
```
- **成本**: ¥0.01-0.02/次
- **速度**: 快
- **适用**: 日常交易分析

### OpenAI
```bash
--model openai
```
- **成本**: $0.003-0.006/次
- **质量**: 高
- **适用**: 重要决策

### 混合模式
```bash
--model hybrid
```
- **深度思考**: GPT-4o-mini
- **快速响应**: DeepSeek
- **适用**: 平衡质量和成本

### 成本优化
```bash
--model budget
```
- **成本**: 最低
- **功能**: 仅技术分析
- **适用**: 批量分析

### 完整分析
```bash
--model full
```
- **成本**: 最高
- **功能**: 全部智能体
- **适用**: 深度研究

## 💡 使用示例

### 分析BTC
```bash
python run_with_model.py BTC_USDT 2024-11-14 -m deepseek
```

### 分析ETH（使用OpenAI）
```bash
python run_with_model.py ETH_USDT 2024-11-14 -m openai
```

### 批量分析（成本优化）
```bash
for pair in BTC_USDT ETH_USDT SOL_USDT; do
    python run_with_model.py $pair 2024-11-14 -m budget
done
```

## 📈 支持的交易对

```
BTC_USDT, ETH_USDT, BNB_USDT, SOL_USDT, XRP_USDT
ADA_USDT, TRX_USDT, SUI_USDT, ICP_USDT
LINK_USDT, DOGE_USDT, SHIB_USDT, LTC_USDT
FET_USDT, WLD_USDT, HBAR_USDT, GT_USDT
USDC_USDT, CFX_USDT
```

## 🔧 高级配置

### 自定义配置
编辑 `integration/config/crypto_config.py`:

```python
CRYPTO_CONFIG = {
    "max_debate_rounds": 2,  # 增加辩论轮次
    "enable_analysts": {
        "technical": True,
        "sentiment": True,   # 启用情绪分析
        "news": False,
    }
}
```

### 切换模型
编辑 `integration/config/model_configs.py` 添加自定义配置

## 💰 成本对比

| 模型 | 单次成本 | 100次成本 | 适用场景 |
|------|---------|----------|---------|
| DeepSeek | ¥0.01-0.02 | ¥1-2 | 日常分析 |
| OpenAI | $0.003-0.006 | $0.3-0.6 | 重要决策 |
| Budget | ¥0.005-0.01 | ¥0.5-1 | 批量分析 |
| Full | $0.01-0.02 | $1-2 | 深度研究 |

## ⚠️ 注意事项

1. **API密钥**: 确保.env文件配置正确
2. **成本控制**: 建议从budget模式开始测试
3. **数据源**: 当前使用Gate.io测试网数据
4. **速率限制**: 注意API调用频率限制

## 🐛 故障排除

### API Key错误
```bash
# 检查环境变量
echo $OPENAI_API_KEY

# 重新加载
source .env
```

### 模块导入错误
```bash
# 安装依赖
pip install -r requirements.txt
cd TradingAgents && pip install -r requirements.txt
```

### 数据获取失败
```bash
# 测试Gate.io连接
python -c "from gate_api import GateAPI; api = GateAPI(); print(api.get_ticker('BTC_USDT'))"
```

## 📚 更多信息

- [DeepSeek文档](https://platform.deepseek.com/docs)
- [TradingAgents文档](https://github.com/TauricResearch/TradingAgents)
- [Gate.io API文档](https://www.gate.io/docs/developers/apiv4)
