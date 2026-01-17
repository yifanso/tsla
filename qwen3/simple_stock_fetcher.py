import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def fetch_aapl_info():
    """简单获取AAPL股票信息"""
    try:
        # 创建AAPL股票对象
        ticker = "AAPL"
        stock = yf.Ticker(ticker)

        print(f"正在获取 {ticker} 的信息...")

        # 获取基本信息
        info = stock.info
        print("\n=== 公司基本信息 ===")
        print(f"公司名称: {info.get('longName', 'N/A')}")
        print(f"行业: {info.get('sector', 'N/A')}")
        print(f"市值: {info.get('marketCap', 'N/A')}")
        print(f"市盈率: {info.get('trailingPE', 'N/A')}")
        print(f"市净率: {info.get('priceToBook', 'N/A')}")
        print(f"股息收益率: {info.get('dividendYield', 'N/A')}")

        # 获取最近的股价信息
        hist = stock.history(period="5d")
        if not hist.empty:
            latest = hist.iloc[-1]
            print(f"\n=== 最新股价信息 ===")
            print(f"当前价格: ${latest['Close']:.2f}")
            print(f"开盘价: ${latest['Open']:.2f}")
            print(f"最高价: ${latest['High']:.2f}")
            print(f"最低价: ${latest['Low']:.2f}")
            print(f"成交量: {latest['Volume']:,}")

            # 计算涨跌幅
            if len(hist) > 1:
                prev_close = hist.iloc[-2]['Close']
                change = latest['Close'] - prev_close
                change_pct = (change / prev_close) * 100
                print(f"涨跌额: ${change:.2f}")
                print(f"涨跌幅: {change_pct:+.2f}%")
        else:
            print("未能获取历史数据")

        # 获取最近6个月的技术指标
        hist_6m = stock.history(period="6mo")
        if not hist_6m.empty and len(hist_6m) > 20:
            print(f"\n=== 简单技术指标 ===")
            # 计算移动平均线
            hist_6m['MA20'] = hist_6m['Close'].rolling(window=20).mean()
            hist_6m['MA50'] = hist_6m['Close'].rolling(window=50).mean()

            latest_ma = hist_6m.iloc[-1]
            print(f"20日均线: ${latest_ma['MA20']:.2f}")
            print(f"50日均线: ${latest_ma['MA50']:.2f}")

            # 计算RSI (简化版)
            close_prices = hist_6m['Close']
            delta = close_prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))

            current_rsi = rsi.iloc[-1]
            print(f"RSI (14天): {current_rsi:.2f}")
            if current_rsi > 70:
                print("  - RSI状态: 超买")
            elif current_rsi < 30:
                print("  - RSI状态: 超卖")
            else:
                print("  - RSI状态: 正常")

        print(f"\n数据获取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    except Exception as e:
        print(f"获取股票信息时出错: {str(e)}")


def test_ticker_exists(ticker_symbol):
    """测试股票代码是否存在"""
    try:
        stock = yf.Ticker(ticker_symbol)
        hist = stock.history(period="1d")
        if hist.empty:
            print(f"错误: 未找到股票代码 '{ticker_symbol}' 的数据")
            return False
        else:
            print(f"✓ 股票代码 '{ticker_symbol}' 存在且可访问")
            return True
    except Exception as e:
        print(f"测试股票代码时出错: {str(e)}")
        return False


if __name__ == "__main__":
    print("=== 测试股票代码有效性 ===")
    if test_ticker_exists("AAPL"):
        print("\n=== 获取AAPL详细信息 ===")
        fetch_aapl_info()
    else:
        print("\nAAPL股票代码无效或无法访问")