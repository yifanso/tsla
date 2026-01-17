import yfinance as yf
import pandas as pd
import requests
from datetime import datetime


def test_internet_connection():
    """测试网络连接"""
    try:
        response = requests.get("https://httpbin.org/get", timeout=5)
        return response.status_code == 200
    except:
        return False


def test_multiple_stocks():
    """测试多个股票代码"""
    symbols = ["AAPL", "MSFT", "GOOGL", "TSLA", "NFLX", "SPY", "^GSPC"]

    print("=== 测试网络连接 ===")
    if test_internet_connection():
        print("✓ 网络连接正常")
    else:
        print("✗ 网络连接异常")
        return

    print("\n=== 测试股票代码访问 ===")
    for symbol in symbols:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="1d")
            if not hist.empty:
                print(f"✓ {symbol}: 可访问 (最新价格: ${hist['Close'].iloc[-1]:.2f})")
            else:
                print(f"✗ {symbol}: 无数据")
        except Exception as e:
            print(f"✗ {symbol}: 错误 - {str(e)}")


def test_yfinance_manual():
    """手动测试yfinance"""
    try:
        # 尝试直接访问Yahoo Finance API
        import urllib.request
        import json

        url = "https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=1d&interval=1d"

        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        if 'chart' in data and 'result' in data['chart'] and len(data['chart']['result']) > 0:
            print("✓ Yahoo Finance API 访问正常")
            result = data['chart']['result'][0]
            if 'indicators' in result and 'quote' in result['indicators']:
                quote = result['indicators']['quote'][0]
                print(f"  - AAPL最新价格: ${quote['close'][0]:.2f}")
        else:
            print("✗ Yahoo Finance API 返回数据异常")

    except Exception as e:
        print(f"✗ Yahoo Finance API 访问失败: {str(e)}")


def test_alternative_source():
    """测试备用数据源"""
    try:
        # 尝试使用alpha_vantage或其他库
        print("尝试安装和测试其他数据源...")
        # 这里可以尝试其他数据源
        pass
    except ImportError:
        print("其他数据源未安装")


def test_timezone_and_dates():
    """测试时区和日期"""
    import pytz
    from datetime import datetime

    eastern = pytz.timezone('US/Eastern')
    ny_time = datetime.now(eastern)

    print(f"纽约时间: {ny_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")

    # 股票市场开放时间检查
    market_open = ny_time.replace(hour=9, minute=30, second=0, microsecond=0)
    market_close = ny_time.replace(hour=16, minute=0, second=0, microsecond=0)

    if market_open <= ny_time <= market_close and ny_time.weekday() < 5:
        print("✓ 当前为美国股市交易时间")
    else:
        print("ℹ 当前非美国股市交易时间（但这不应该影响历史数据获取）")


if __name__ == "__main__":
    print("=== yfinance 诊断工具 ===\n")

    test_timezone_and_dates()
    print()
    test_yfinance_manual()
    print()
    test_multiple_stocks()