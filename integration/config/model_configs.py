"""不同LLM模型的配置预设"""

# DeepSeek配置（推荐，性价比高）
DEEPSEEK_CONFIG = {
    "llm_provider": "openai",
    "deep_think_llm": "deepseek-chat",
    "quick_think_llm": "deepseek-chat",
    "backend_url": "https://api.deepseek.com/v1",
}

# OpenAI配置（质量高，成本高）
OPENAI_CONFIG = {
    "llm_provider": "openai",
    "deep_think_llm": "gpt-4o-mini",
    "quick_think_llm": "gpt-4o-mini",
    "backend_url": "https://api.openai.com/v1",
}

# 混合配置（平衡质量和成本）
HYBRID_CONFIG = {
    "llm_provider": "openai",
    "deep_think_llm": "gpt-4o-mini",      # 深度思考用GPT
    "quick_think_llm": "deepseek-chat",   # 快速响应用DeepSeek
    "backend_url": "https://api.openai.com/v1",  # 主要用OpenAI
}

# 本地模型配置（需要Ollama等）
LOCAL_CONFIG = {
    "llm_provider": "openai",
    "deep_think_llm": "llama3",
    "quick_think_llm": "llama3",
    "backend_url": "http://localhost:11434/v1",
}

# 成本优化配置（最省钱）
BUDGET_CONFIG = {
    "llm_provider": "openai",
    "deep_think_llm": "deepseek-chat",
    "quick_think_llm": "deepseek-chat",
    "backend_url": "https://api.deepseek.com/v1",
    "max_debate_rounds": 1,           # 减少辩论
    "max_risk_discuss_rounds": 1,     # 减少讨论
    "enable_analysts": {
        "technical": True,            # 只保留技术分析
        "sentiment": False,
        "news": False,
        "fundamentals": False,
    }
}

# 完整分析配置（最全面，成本高）
FULL_CONFIG = {
    "llm_provider": "openai",
    "deep_think_llm": "gpt-4o",           # 最强模型
    "quick_think_llm": "gpt-4o-mini",
    "backend_url": "https://api.openai.com/v1",
    "max_debate_rounds": 3,
    "max_risk_discuss_rounds": 2,
    "enable_analysts": {
        "technical": True,
        "sentiment": True,
        "news": True,
        "fundamentals": False,  # 加密货币无财报
    }
}


def get_model_config(config_name: str = "deepseek"):
    """
    获取指定的模型配置
    
    Args:
        config_name: 配置名称
            - "deepseek": DeepSeek配置（默认）
            - "openai": OpenAI配置
            - "hybrid": 混合配置
            - "local": 本地模型
            - "budget": 成本优化
            - "full": 完整分析
    
    Returns:
        配置字典
    """
    configs = {
        "deepseek": DEEPSEEK_CONFIG,
        "openai": OPENAI_CONFIG,
        "hybrid": HYBRID_CONFIG,
        "local": LOCAL_CONFIG,
        "budget": BUDGET_CONFIG,
        "full": FULL_CONFIG,
    }
    
    return configs.get(config_name, DEEPSEEK_CONFIG)
