import os
from dotenv import load_dotenv

load_dotenv()

# Ollama配置 - 通常Ollama运行在本地8080端口
MODEL_API_BASE = os.getenv("MODEL_API_BASE", "http://localhost:11434/v1")
MODEL_API_KEY = os.getenv("MODEL_API_KEY", "ollama")  # Ollama API密钥
MODEL_NAME = os.getenv("MODEL_NAME", "qwen3")  # 在Ollama中拉取的模型名

# LLM参数配置
TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))
MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))
TOP_P = float(os.getenv("LLM_TOP_P", "0.9"))

# API配置
YFINANCE_TIMEOUT = int(os.getenv("YFINANCE_TIMEOUT", "10"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "stock_analyzer.log")