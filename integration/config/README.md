# 配置说明

## DeepSeek模型配置

### 1. 获取API Key
访问 [DeepSeek平台](https://platform.deepseek.com/) 获取API密钥

### 2. 配置环境变量
```bash
# 复制示例文件
cp .env.example .env

# 编辑.env文件
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx  # 你的DeepSeek API Key
OPENAI_API_BASE=https://api.deepseek.com/v1
```

### 3. 模型选择

#### DeepSeek-Chat（推荐）
- **模型名**: `deepseek-chat`
- **价格**: ¥1/百万tokens（输入），¥2/百万tokens（输出）
- **特点**: 性价比高，适合量化交易分析

#### DeepSeek-Coder（可选）
- **模型名**: `deepseek-coder`
- **特点**: 代码能力强，适合策略开发

### 4. 配置文件

在 `crypto_config.py` 中：

```python
CRYPTO_CONFIG = {
    "llm_provider": "openai",  # DeepSeek兼容OpenAI API
    "deep_think_llm": "deepseek-chat",
    "quick_think_llm": "deepseek-chat",
    "backend_url": "https://api.deepseek.com/v1",
}
```

### 5. 切换其他模型

#### 使用OpenAI
```python
"deep_think_llm": "gpt-4o-mini",
"quick_think_llm": "gpt-4o-mini",
"backend_url": "https://api.openai.com/v1",
```

#### 使用DeepSeek-Coder
```python
"deep_think_llm": "deepseek-coder",
"quick_think_llm": "deepseek-coder",
"backend_url": "https://api.deepseek.com/v1",
```

#### 混合使用
```python
"deep_think_llm": "deepseek-chat",      # 深度思考用DeepSeek
"quick_think_llm": "gpt-4o-mini",       # 快速响应用GPT
```

## 成本估算

### DeepSeek-Chat
- **输入**: ¥1/百万tokens
- **输出**: ¥2/百万tokens
- **单次分析**: 约5000-10000 tokens
- **成本**: ¥0.01-0.02/次

### GPT-4o-mini
- **输入**: $0.15/百万tokens
- **输出**: $0.60/百万tokens
- **成本**: 约$0.003-0.006/次

**结论**: DeepSeek成本约为GPT-4o-mini的1/5

## 性能调优

### 减少Token消耗
```python
"max_debate_rounds": 1,          # 减少辩论轮次
"max_risk_discuss_rounds": 1,    # 减少风险讨论
```

### 禁用不必要的分析师
```python
"enable_analysts": {
    "technical": True,      # 保留技术分析
    "sentiment": False,     # 禁用情绪分析（节省成本）
    "news": False,          # 禁用新闻分析
    "fundamentals": False,  # 禁用基本面
}
```

## 注意事项

1. ⚠️ **API密钥安全**: 不要将.env文件提交到Git
2. 💰 **成本控制**: 建议先用小额度测试
3. 🔄 **速率限制**: DeepSeek有请求频率限制
4. 📊 **质量对比**: 建议对比不同模型的分析质量
