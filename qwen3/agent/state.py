from typing import Dict, List, Tuple, Any, TypedDict

class AgentState(TypedDict):
    query: str  # 用户输入的查询
    ticker: str  # 股票代码
    analysis_result: Dict[str, Any]  # 分析结果
    technical_data: Dict[str, Any]  # 技术指标数据
    fundamental_data: Dict[str, Any]  # 基本面数据
    market_context: Dict[str, Any]  # 市场上下文
    response: str  # 最终响应
    error: str  # 错误信息
    # 添加标记字段
    technical_data_retrieved: bool  # 技术数据是否已尝试获取
    fundamental_data_retrieved: bool  # 基本面数据是否已尝试获取
    market_context_retrieved: bool  # 市场上下文是否已尝试获取