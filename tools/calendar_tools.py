from datetime import datetime, timedelta
import json
import os

def create_calendar_event_text(stock_name, ticker, buy_price, target_price, stop_loss):
    """Generate text for Google Calendar event"""
    review_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    event_text = f"""Stock Review: {stock_name} ({ticker})

📊 Entry Details:
• Buy Price: ₹{buy_price}
• Target: ₹{target_price}
• Stop Loss: ₹{stop_loss}

🔔 Action Items:
1. Check current price
2. Review news and market sentiment
3. Evaluate technical indicators
4. Decide: Hold/Sell/Add more

Added on: {datetime.now().strftime("%Y-%m-%d %H:%M")}
"""
    
    # Generate Google Calendar link
    calendar_link = generate_google_calendar_link(
        title=f"Review {stock_name} Position",
        description=event_text,
        start_date=review_date
    )
    
    return {
        "event_text": event_text,
        "calendar_link": calendar_link,
        "review_date": review_date
    }

def generate_google_calendar_link(title, description, start_date, duration_hours=1):
    """Generate Google Calendar event link"""
    from urllib.parse import quote
    
    # Format dates for Google Calendar
    start = datetime.strptime(start_date, "%Y-%m-%d").replace(hour=9, minute=0)
    end = start + timedelta(hours=duration_hours)
    
    start_str = start.strftime("%Y%m%dT%H%M%S")
    end_str = end.strftime("%Y%m%dT%H%M%S")
    
    base_url = "https://calendar.google.com/calendar/render"
    params = {
        "action": "TEMPLATE",
        "text": title,
        "details": description,
        "dates": f"{start_str}/{end_str}",
        "sf": "true",
        "output": "xml"
    }
    
    # Build URL
    param_string = "&".join([f"{k}={quote(str(v))}" for k, v in params.items()])
    return f"{base_url}?{param_string}"
