import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any


class TechnicalAnalyzer:
    """技术分析器 - 使用直接API调用"""

    def __init__(self, ticker: str):
        self.ticker = ticker
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def _fetch_data_from_api(self, period="6mo"):
        """从Yahoo Finance API获取数据"""
        try:
            # 构建API URL
            periods_map = {
                "1d": "1d", "5d": "5d", "1mo": "1mo", "3mo": "3mo",
                "6mo": "6mo", "1y": "1y", "2y": "2y", "5y": "5y",
                "10y": "10y", "ytd": "ytd", "max": "max"
            }

            if period not in periods_map:
                period = "6mo"  # 默认6个月

            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{self.ticker}?range={period}&interval=1d"

            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                data = response.json()

                if 'chart' in data and 'result' in data['chart']:
                    result = data['chart']['result'][0]

                    if 'timestamp' in result and 'indicators' in result:
                        timestamp = result['timestamp']
                        quotes = result['indicators']['quote'][0]

                        # 构造DataFrame
                        df_data = {
                            'Date': pd.to_datetime([datetime.fromtimestamp(ts) for ts in timestamp]),
                            'Open': quotes['open'],
                            'High': quotes['high'],
                            'Low': quotes['low'],
                            'Close': quotes['close'],
                            'Volume': quotes.get('volume', [0] * len(timestamp))
                        }

                        hist = pd.DataFrame(df_data)
                        hist.set_index('Date', inplace=True)

                        return hist
        except Exception as e:
            print(f"API获取数据失败: {e}")

        return pd.DataFrame()  # 返回空DataFrame

    def get_technical_indicators(self) -> Dict[str, Any]:
        """获取技术指标数据"""
        hist = self._fetch_data_from_api("6mo")

        if hist.empty:
            raise ValueError(f"未找到股票 {self.ticker} 的历史数据")

        # 计算技术指标
        data = hist.copy()

        # 移动平均线
        data['MA_20'] = data['Close'].rolling(window=20).mean()
        data['MA_50'] = data['Close'].rolling(window=50).mean()

        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))

        # MACD
        exp1 = data['Close'].ewm(span=12).mean()
        exp2 = data['Close'].ewm(span=26).mean()
        data['MACD'] = exp1 - exp2
        data['Signal'] = data['MACD'].ewm(span=9).mean()

        # 当前技术指标值
        latest = data.iloc[-1]

        return {
            "current_price": float(latest['Close']),
            "previous_close": float(data['Close'].iloc[-2]) if len(data) > 1 else float(latest['Close']),
            "price_change": float(latest['Close'] - data['Close'].iloc[-2]) if len(data) > 1 else 0.0,
            "price_change_pct": float(
                ((latest['Close'] - data['Close'].iloc[-2]) / data['Close'].iloc[-2]) * 100) if len(data) > 1 else 0.0,
            "volume": int(latest['Volume']) if pd.notna(latest['Volume']) else 0,
            "ma_20": float(latest['MA_20']) if pd.notna(latest['MA_20']) else None,
            "ma_50": float(latest['MA_50']) if pd.notna(latest['MA_50']) else None,
            "rsi": float(latest['RSI']) if pd.notna(latest['RSI']) else None,
            "macd": float(latest['MACD']) if pd.notna(latest['MACD']) else None,
            "signal": float(latest['Signal']) if pd.notna(latest['Signal']) else None,
            "support_level": float(data['Low'].rolling(20).min().iloc[-1]),
            "resistance_level": float(data['High'].rolling(20).max().iloc[-1]),
            "data_points": len(hist),
            "date_range": f"{data.index[0].strftime('%Y-%m-%d')} to {data.index[-1].strftime('%Y-%m-%d')}"
        }


class FundamentalAnalyzer:
    """基本面分析器 - 使用直接API调用"""

    def __init__(self, ticker: str):
        self.ticker = ticker
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def _fetch_summary_profile(self):
        """获取公司概况"""
        try:
            url = f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{self.ticker}?modules=summaryProfile,financialData,defaultKeyStatistics,calendarEvents"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if 'quoteSummary' in data and 'result' in data['quoteSummary'] and len(
                        data['quoteSummary']['result']) > 0:
                    return data['quoteSummary']['result'][0]
        except Exception as e:
            print(f"获取公司概况失败: {e}")

        return None

    def get_fundamental_data(self) -> Dict[str, Any]:
        """获取基本面数据"""
        profile_data = self._fetch_summary_profile()

        if not profile_data:  # 修正了语法错误
            return {}

        # 提取基本信息
        summary_profile = profile_data.get('summaryProfile', {})
        financial_data = profile_data.get('financialData', {})
        key_stats = profile_data.get('defaultKeyStatistics', {})
        calendar_events = profile_data.get('calendarEvents', {})

        return {
            "company_name": summary_profile.get('longName', 'N/A'),
            "sector": summary_profile.get('sector', 'N/A'),
            "industry": summary_profile.get('industry', 'N/A'),
            "website": summary_profile.get('website', 'N/A'),
            "employees": summary_profile.get('fullTimeEmployees', 'N/A'),
            "description": summary_profile.get('longBusinessSummary', 'N/A'),
            "market_cap": key_stats.get('marketCap', {}).get('raw', 'N/A'),
            "pe_ratio_ttm": financial_data.get('trailingPE', 'N/A'),
            "forward_pe": financial_data.get('forwardPE', 'N/A'),
            "peg_ratio": financial_data.get('pegRatio', 'N/A'),
            "pb_ratio": financial_data.get('priceToBook', 'N/A'),
            "debt_to_equity": financial_data.get('debtToEquity', 'N/A'),
            "current_ratio": financial_data.get('currentRatio', 'N/A'),
            "return_on_assets": financial_data.get('returnOnAssets', 'N/A'),
            "return_on_equity": financial_data.get('returnOnEquity', 'N/A'),
            "revenue": financial_data.get('totalRevenue', {}).get('raw', 'N/A'),
            "revenue_growth": financial_data.get('revenueGrowth', 'N/A'),
            "gross_profit_margin": financial_data.get('grossMargins', 'N/A'),
            "operating_margin": financial_data.get('operatingMargins', 'N/A'),
            "profit_margin": financial_data.get('profitMargins', 'N/A'),
            "earnings_per_share": financial_data.get('trailingEps', 'N/A'),
            "forward_eps": financial_data.get('forwardEps', 'N/A'),
            "dividend_rate": financial_data.get('dividendRate', 'N/A'),
            "dividend_yield": financial_data.get('dividendYield', 'N/A'),
            "payout_ratio": financial_data.get('payoutRatio', 'N/A'),
            "shares_outstanding": key_stats.get('sharesOutstanding', {}).get('raw', 'N/A'),
            "beta": key_stats.get('beta', 'N/A'),
            "book_value_per_share": key_stats.get('bookValue', 'N/A'),
            "next_earnings_date": calendar_events.get('earnings', {}).get('earningsDate', [{}])[0].get('fmt',
                                                                                                       'N/A') if calendar_events.get(
                'earnings') else 'N/A'
        }


class MarketContextAnalyzer:
    """市场环境分析器"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def _fetch_index_data(self, symbol, period="1mo"):
        """获取指数数据"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={period}&interval=1d"
            response = requests.get(url, headers=self.headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if 'chart' in data and 'result' in data['chart']:
                    result = data['chart']['result'][0]
                    quotes = result['indicators']['quote'][0]
                    if 'close' in quotes and len(quotes['close']) > 1:
                        prices = quotes['close']
                        start_price = prices[0]
                        end_price = prices[-1]
                        change_pct = ((end_price - start_price) / start_price) * 100
                        return change_pct
        except:
            pass
        return "N/A"

    def get_market_context(self) -> Dict[str, Any]:
        """获取市场上下文数据"""
        indices = {
            "^GSPC": "S&P 500",
            "^DJI": "Dow Jones",
            "^IXIC": "NASDAQ",
            "^RUT": "Russell 2000"
        }

        context = {}
        for symbol, name in indices.items():
            change_pct = self._fetch_index_data(symbol)
            context[f"{name.lower().replace(' ', '_')}_change"] = change_pct

        context["date_range"] = f"{datetime.now() - timedelta(days=30):%Y-%m-%d} to {datetime.now():%Y-%m-%d}"

        return context