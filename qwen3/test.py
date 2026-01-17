# 首先，确保安装必要的库：
# pip install langchain langgraph langchain-community langchain-core requests pandas akshare

import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama
from langgraph import Graph, Node, Edge
import akshare as ak  # 用于获取A股数据
import pandas as pd

# 设置Ollama模型（假设本地Ollama服务器运行在默认端口11434）
llm = Ollama(model="qwen3", base_url="http://localhost:11434")

# 定义提示模板：用于量化分析，例如生成策略建议或分析数据
analysis_prompt = ChatPromptTemplate.from_template(
    "你是一个A股市场量化专家。基于以下数据：{data}\n"
    "用户查询：{query}\n"
    "请提供量化分析，包括潜在策略、风险评估和建议。"
)

# 输出解析器
parser = StrOutputParser()

# 定义节点函数

# 节点1: 数据获取节点
def fetch_a_stock_data(state):
    # 示例：获取指定股票的历史数据
    stock_code = state.get("stock_code", "000001")  # 默认平安银行
    data = ak.stock_zh_a_hist(symbol=stock_code, period="daily", start_date="20230101", end_date="20240101")
    state["data"] = data.to_json(orient="records")  # 转换为JSON字符串
    return state

# 节点2: LLM分析节点
def analyze_data(state):
    chain = analysis_prompt | llm | parser
    query = state.get("query", "分析这个股票的趋势和潜在量化策略")
    data = state["data"]
    result = chain.invoke({"data": data, "query": query})
    state["analysis"] = result
    return state

# 节点3: 输出节点
def output_result(state):
    print("量化分析结果：")
    print(state["analysis"])
    return state

# 构建LangGraph图形
graph = Graph()

# 添加节点
data_node = Node(id="fetch_data", func=fetch_a_stock_data)
analysis_node = Node(id="analyze", func=analyze_data)
output_node = Node(id="output", func=output_result)

graph.add_node(data_node)
graph.add_node(analysis_node)
graph.add_node(output_node)

# 添加边
graph.add_edge(Edge(from_node="fetch_data", to_node="analyze"))
graph.add_edge(Edge(from_node="analyze", to_node="output"))

# 设置入口点
graph.set_entry_point("fetch_data")

# 编译图形
app = graph.compile()

# 示例运行：传入初始状态
initial_state = {
    "stock_code": "600000",  # 示例股票代码：浦发银行
    "query": "基于历史数据，建议一个简单的均线交叉量化策略"
}

result = app.invoke(initial_state)

# 注意：这个是基本框架。你可以扩展节点，例如添加更多数据源、回测逻辑等。
# 对于回测，可以集成backtrader或zipline，但这里保持简单。
# 确保Ollama服务器运行，并调整base_url如果需要。