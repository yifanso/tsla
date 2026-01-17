import asyncio
from agent.graph_builder import create_stock_analyzer_graph
from agent.state import AgentState
import argparse


async def run_stock_analysis(query: str):
    """运行股票分析"""
    # 创建智能体实例
    stock_analyzer_agent = create_stock_analyzer_graph()

    initial_state = {
        "query": query,
        "ticker": "",
        "analysis_result": {},
        "technical_data": {},
        "fundamental_data": {},
        "market_context": {},
        "response": "",
        "error": ""
    }

    print(f"初始状态: {initial_state}")

    try:
        result = await stock_analyzer_agent.ainvoke(initial_state)
        return result["response"]
    except Exception as e:
        print(f"执行过程中发生错误: {e}")
        return f"分析过程中发生错误: {str(e)}"


def main():
    import argparse

    parser = argparse.ArgumentParser(description='股票分析智能体')
    parser.add_argument('--query', type=str, required=True,
                        help='股票分析查询，例如: "分析苹果股票 AAPL"')

    args = parser.parse_args()

    print("正在分析...")
    analysis_result = asyncio.run(run_stock_analysis(args.query))
    print("\n分析结果:")
    print("=" * 50)
    print(analysis_result)


if __name__ == "__main__":
    main()