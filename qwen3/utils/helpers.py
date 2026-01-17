from langchain_openai import ChatOpenAI
from config.settings import (
    MODEL_API_BASE,
    MODEL_API_KEY,
    MODEL_NAME,
    TEMPERATURE,
    MAX_TOKENS,
    TOP_P
)
from langchain_core.messages import BaseMessage

def get_qwen_local_llm():
    """获取本地Ollama部署的Qwen模型实例"""
    try:
        # 使用OpenAI兼容的API接口访问Ollama
        llm = ChatOpenAI(
            openai_api_key=MODEL_API_KEY,  # Ollama通常不需要API密钥
            openai_api_base=MODEL_API_BASE,  # Ollama API地址
            model_name=MODEL_NAME,  # Ollama中的模型名
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
            top_p=TOP_P,
            request_timeout=120,  # Ollama响应可能较慢，增加超时时间
            default_headers={"Content-Type": "application/json"}
        )
        return llm
    except Exception as e:
        print(f"初始化Ollama Qwen模型失败: {e}")
        raise

def extract_content_from_message(message):
    """从消息对象中提取内容"""
    if isinstance(message, BaseMessage):
        return message.content
    elif hasattr(message, 'content'):
        return message.content
    elif isinstance(message, str):
        return message
    else:
        return str(message)