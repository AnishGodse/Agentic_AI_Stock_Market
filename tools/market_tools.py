import yfinance as yf
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import time

def fetch_stock_data(ticker, period="7d"):
    """Fetch stock price data from Yahoo Finance"""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        info = stock.info
        
        return {
            "ticker": ticker,
            "current_price": info.get('currentPrice', 'N/A'),
            "previous_close": info.get('previousClose', 'N/A'),
            "day_high": info.get('dayHigh', 'N/A'),
            "day_low": info.get('dayLow', 'N/A'),
            "volume": info.get('volume', 'N/A'),
            "market_cap": info.get('marketCap', 'N/A'),
            "history": hist.to_dict(),
            "company_name": info.get('longName', ticker)
        }
    except Exception as e:
        return {"error": str(e), "ticker": ticker}

def fetch_news_google(query, num_results=3):
    """Fetch news from Google News"""
    try:
        # Format query for URL
        query_formatted = query.replace(" ", "+")
        url = f"https://news.google.com/rss/search?q={query_formatted}&hl=en-IN&gl=IN&ceid=IN:en"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'xml')
        
        items = soup.find_all('item', limit=num_results)
        news_list = []
        
        for item in items:
            title = item.find('title')
            link = item.find('link')
            pub_date = item.find('pubDate')
            
            if title:
                news_list.append({
                    "title": title.text.strip(),
                    "link": link.text.strip() if link else "",
                    "date": pub_date.text.strip() if pub_date else ""
                })
        
        return news_list if news_list else [{"title": "No recent news available", "link": "", "date": ""}]
    
    except Exception as e:
        print(f"Error fetching news for {query}: {str(e)}")
        return [{"title": "Unable to fetch news at this time", "link": "", "date": ""}]

def fetch_news_alternative(company_name, ticker):
    """Alternative news fetch using multiple sources"""
    try:
        # Try NewsAPI or other alternative
        # For now, using Yahoo Finance news
        stock = yf.Ticker(ticker)
        news = stock.news
        
        news_list = []
        for article in news[:3]:
            news_list.append({
                "title": article.get('title', 'No title'),
                "link": article.get('link', ''),
                "date": datetime.fromtimestamp(article.get('providerPublishTime', 0)).strftime('%Y-%m-%d') if article.get('providerPublishTime') else ''
            })
        
        return news_list if news_list else [{"title": "No recent news available", "link": "", "date": ""}]
    
    except Exception as e:
        print(f"Error fetching alternative news: {str(e)}")
        return [{"title": "No recent news available", "link": "", "date": ""}]

def fetch_news(query, ticker=None):
    """Main news fetching function with fallback"""
    # Try Google News RSS first
    news = fetch_news_google(query, num_results=3)
    
    # If Google News fails or returns empty, try Yahoo Finance
    if not news or (len(news) == 1 and "unable" in news[0]["title"].lower()):
        if ticker:
            print(f"Trying alternative news source for {ticker}...")
            news = fetch_news_alternative(query, ticker)
    
    # Ensure we always return at least one item
    if not news:
        news = [{"title": "No recent news available", "link": "", "date": ""}]
    
    return news
