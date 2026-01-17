from .state import AgentState
from utils.data_fetcher import TechnicalAnalyzer, FundamentalAnalyzer, MarketContextAnalyzer
from utils.helpers import get_qwen_local_llm, extract_content_from_message
from langchain_core.messages import HumanMessage, SystemMessage
import re

# 获取本地LLM实例
llm = get_qwen_local_llm()

# 系统提示词模板
SYSTEM_PROMPT = """
你是一个专业的股票分析智能体。你的任务是根据提供的股票数据和市场信息，
为用户提供详细的技术分析、基本面分析和投资建议。

分析框架：
1. 技术分析：包含价格趋势、技术指标（RSI, MACD, MA等）、支撑阻力位
2. 基本面分析：包含PE、PB、ROE、营收增长率等关键指标
3. 市场情绪：当前市场对该股票的看法
4. 风险提示：投资风险和注意事项
5. 投资建议：基于分析给出的操作建议

请保持专业、客观和清晰的表达。
"""


def extract_ticker_node(state: AgentState) -> AgentState:
    """提取股票代码节点"""
    try:
        # 使用LLM从用户查询中提取股票代码
        extraction_prompt = f"""
        从以下查询中精确提取股票代码（股票代码通常为3-4个大写字母）：
        查询: {state['query']}

        常见的股票代码格式：
        - AAPL (苹果)
        - MSFT (微软) 
        - GOOGL (谷歌)
        - TSLA (特斯拉)
        - NVDA (英伟达)

        如果查询中包含多个股票代码，只返回第一个。
        如果没有明确的股票代码，返回'UNKNOWN'。
        只返回股票代码本身，不要其他文字。
        请确保返回的是标准的股票代码格式。
        """

        # 使用invoke方法获取响应
        ticker_response = llm.invoke([HumanMessage(content=extraction_prompt)])
        # 提取内容并清理
        ticker_content = extract_content_from_message(ticker_response)
        ticker = ticker_content.strip().upper()

        # 验证股票代码格式（通常是3-4个字母）
        if ticker != "UNKNOWN" and not re.match(r'^[A-Z]{1,6}$', ticker):
            ticker = "UNKNOWN"

        return {
            **state,
            "ticker": ticker if ticker != "UNKNOWN" else state.get("ticker", "")
        }
    except Exception as e:
        return {**state, "error": f"提取股票代码时出错: {str(e)}"}


def fetch_technical_data_node(state: AgentState) -> AgentState:
    """获取技术分析数据节点"""
    if not state["ticker"] or state["ticker"] == "UNKNOWN":
        return {**state, "error": "无法识别有效的股票代码"}

    try:
        # 使用更新后的TechnicalAnalyzer（不依赖yf）
        analyzer = TechnicalAnalyzer(state["ticker"])
        technical_data = analyzer.get_technical_indicators()

        return {
            **state,
            "technical_data": technical_data,
            "technical_data_retrieved": True  # 添加标记表示已尝试获取
        }
    except Exception as e:
        return {**state, "error": f"获取技术数据时出错: {str(e)}"}


def fetch_fundamental_data_node(state: AgentState) -> AgentState:
    """获取基本面数据节点"""
    if not state["ticker"]:
        return state

    try:
        analyzer = FundamentalAnalyzer(state["ticker"])
        fundamental_data = analyzer.get_fundamental_data()

        # 如果基本面数据为空，输出警告但不中断
        if not fundamental_data or all(v == 'N/A' for v in fundamental_data.values() if isinstance(v, str)):
            print(f"警告: 未找到股票 {state['ticker']} 的基本面数据")

        return {
            **state,
            "fundamental_data": fundamental_data,
            "fundamental_data_retrieved": True  # 添加标记表示已尝试获取
        }
    except Exception as e:
        print(f"获取基本面数据时出错 (非致命): {str(e)}")
        # 即使基本面数据获取失败，也可以继续执行
        return {
            **state,
            "fundamental_data": {},
            "fundamental_data_retrieved": True  # 添加标记表示已尝试获取
        }


def analyze_market_context_node(state: AgentState) -> AgentState:
    """分析市场上下文节点"""
    try:
        analyzer = MarketContextAnalyzer()
        market_context = analyzer.get_market_context()

        return {
            **state,
            "market_context": market_context,
            "market_context_retrieved": True  # 添加标记表示已尝试获取
        }
    except Exception as e:
        print(f"获取市场上下文时出错 (非致命): {str(e)}")
        # 即使市场上下文获取失败，也可以继续执行
        return {
            **state,
            "market_context": {},
            "market_context_retrieved": True  # 添加标记表示已尝试获取
        }


def generate_analysis_report_node(state: AgentState) -> AgentState:
    """生成分析报告节点"""
    try:
        # 构建分析提示
        analysis_prompt = f"""
        基于以下数据，为{state.get('ticker', 'UNKNOWN')}股票生成一份全面的分析报告：

        技术数据:
        {state.get('technical_data', {})}

        基本面数据:
        {state.get('fundamental_data', {})}

        市场上下文:
        {state.get('market_context', {})}

        请按照以下结构生成分析报告：
        1. 技术分析 - 包括当前价格、趋势、技术指标解读
        2. 基本面分析 - 包括估值、盈利能力、增长潜力（如果数据可用）
        3. 市场环境 - 结合大盘情况分析（如果数据可用）
        4. 风险提示 - 主要风险因素
        5. 投资建议 - 买入/持有/卖出建议及理由

        请使用专业但易懂的语言。如果某些数据不可用，请注明"数据不可用"。
        """

        analysis_response = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=analysis_prompt)
        ])

        report_content = extract_content_from_message(analysis_response)

        return {
            **state,
            "response": report_content,
            "analysis_result": {"report": report_content}
        }
    except Exception as e:
        return {**state, "error": f"生成分析报告时出错: {str(e)}"}


def validation_node(state: AgentState) -> str:
    """验证节点 - 决定是否需要重试或结束"""
    if state.get("error"):
        print(f"错误发生: {state['error']}")
        return "error_handler"

    # 检查ticker是否有效
    if not state.get("ticker") or state["ticker"] == "UNKNOWN":
        return "extract_ticker"

    # 检查是否已尝试获取技术数据
    if not state.get("technical_data_retrieved"):
        return "fetch_technical"

    # 检查是否已尝试获取基本面数据
    if not state.get("fundamental_data_retrieved"):
        return "fetch_fundamental"

    # 检查是否已尝试获取市场上下文
    if not state.get("market_context_retrieved"):
        return "analyze_market"

    # 检查是否生成了响应
    if not state.get("response"):
        return "generate_report"

    # 如果所有步骤都完成，结束流程
    return "end"


def error_handler_node(state: AgentState) -> AgentState:
    """错误处理节点"""
    error_msg = state.get("error", "未知错误")
    fallback_response = f"抱歉，在分析过程中遇到错误：{error_msg}。请检查股票代码是否正确。\n\n提示：\n- 股票代码通常为3-4个大写字母\n- 常见代码如AAPL(苹果), MSFT(微软), GOOGL(谷歌)\n- 请确保网络连接正常以获取数据"

    return {
        **state,
        "response": fallback_response,
        "error": None  # 清除错误以允许继续
    }