from tools.market_tools import fetch_stock_data, fetch_news
from tools.chart_generator import ChartGenerator
import json

class DataFetcherAgent:
    def __init__(self):
        self.name = "Data Fetcher Agent"
        self.chart_generator = ChartGenerator()
    
    def fetch_market_data(self, tickers):
        """Fetch data for multiple tickers"""
        results = {}
        
        # Generate charts for all tickers
        print("\n📊 Generating stock charts...")
        charts = self.chart_generator.generate_all_charts(tickers, period="7d")
        
        for ticker in tickers:
            print(f"Fetching data for {ticker}...")
            stock_data = fetch_stock_data(ticker)
            
            # Get company name for better news search
            company_name = stock_data.get('company_name', ticker.replace('.NS', ''))
            
            # Fetch news with both company name and ticker
            print(f"Fetching news for {company_name}...")
            news_query = f"{company_name} stock India"
            news_data = fetch_news(news_query, ticker)
            
            results[ticker] = {
                "stock_data": stock_data,
                "news": news_data,
                "chart": charts.get(ticker, None)
            }
            
            print(f"✓ Fetched {len(news_data)} news articles for {ticker}")
        
        return results
