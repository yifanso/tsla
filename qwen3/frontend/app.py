from flask import Flask, render_template, request, jsonify, session
import asyncio
import threading
import queue
import time
from agent.graph_builder import create_stock_analyzer_graph
from agent.state import AgentState

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # 生产环境中请使用安全的密钥

# 创建智能体实例
stock_analyzer_agent = create_stock_analyzer_graph()


def run_stock_analysis_async(query: str):
    """异步运行股票分析"""
    initial_state = {
        "query": query,
        "ticker": "",
        "analysis_result": {},
        "technical_data": {},
        "fundamental_data": {},
        "market_context": {},
        "response": "",
        "error": "",
        "technical_data_retrieved": False,
        "fundamental_data_retrieved": False,
        "market_context_retrieved": False
    }

    try:
        result = asyncio.run(stock_analyzer_agent.ainvoke(initial_state))
        return result
    except Exception as e:
        return {"response": f"分析过程中发生错误: {str(e)}", "error": str(e)}


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """股票分析API端点"""
    data = request.json
    query = data.get('query', '')

    if not query:
        return jsonify({"error": "请输入股票代码或查询"}), 400

    # 运行分析
    result = run_stock_analysis_async(query)

    return jsonify({
        "success": True,
        "response": result.get("response", ""),
        "ticker": result.get("ticker", ""),
        "technical_data": result.get("technical_data", {}),
        "fundamental_data": result.get("fundamental_data", {}),
        "market_context": result.get("market_context", {})
    })


@app.route('/health')
def health():
    """健康检查端点"""
    return jsonify({"status": "healthy"})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)