from langgraph.graph import StateGraph, END
from .state import AgentState  # 导入AgentState
from .nodes import (
    extract_ticker_node,
    fetch_technical_data_node,
    fetch_fundamental_data_node,
    analyze_market_context_node,
    generate_analysis_report_node,
    validation_node,
    error_handler_node
)


def create_stock_analyzer_graph():
    """创建股票分析智能体的状态图"""
    workflow = StateGraph(AgentState)  # 现在AgentState已被正确定义

    # 添加节点
    workflow.add_node("extract_ticker", extract_ticker_node)
    workflow.add_node("fetch_technical", fetch_technical_data_node)
    workflow.add_node("fetch_fundamental", fetch_fundamental_data_node)
    workflow.add_node("analyze_market", analyze_market_context_node)
    workflow.add_node("generate_report", generate_analysis_report_node)
    workflow.add_node("error_handler", error_handler_node)

    # 设置条件边 - 所有返回的键都必须在这里定义
    workflow.add_conditional_edges(
        "extract_ticker",
        validation_node,
        {
            "fetch_technical": "fetch_technical",  # 这里定义了fetch_technical键
            "error_handler": "error_handler",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "fetch_technical",
        validation_node,
        {
            "fetch_fundamental": "fetch_fundamental",
            "error_handler": "error_handler",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "fetch_fundamental",
        validation_node,
        {
            "analyze_market": "analyze_market",
            "error_handler": "error_handler",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "analyze_market",
        validation_node,
        {
            "generate_report": "generate_report",
            "error_handler": "error_handler",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "generate_report",
        validation_node,
        {
            "error_handler": "error_handler",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "error_handler",
        validation_node,
        {
            "extract_ticker": "extract_ticker",
            "end": END
        }
    )

    # 设置入口点
    workflow.set_entry_point("extract_ticker")

    return workflow.compile()