from groq import Groq
import os
import json
import yfinance as yf
from datetime import datetime, timedelta

class TradingAgents:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = "llama-3.3-70b-versatile"
    
    def price_alert_agent(self, ticker, target_price, alert_type="above"):
        """Agent that monitors price and suggests action"""
        try:
            stock = yf.Ticker(ticker)
            current_price = stock.info.get('currentPrice', 0)
            
            triggered = False
            if alert_type == "above" and current_price >= target_price:
                triggered = True
            elif alert_type == "below" and current_price <= target_price:
                triggered = True
            
            if triggered:
                prompt = f"""You are a trading alert agent. The stock {ticker} has reached the target price.
                
Current Price: ₹{current_price}
Target Price: ₹{target_price}
Alert Type: {alert_type}

Provide a brief 2-3 sentence recommendation on what action to take."""

                response = self.client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=self.model,
                    temperature=0.3,
                    max_tokens=200
                )
                
                return {
                    "triggered": True,
                    "current_price": current_price,
                    "recommendation": response.choices[0].message.content
                }
            else:
                return {
                    "triggered": False,
                    "current_price": current_price,
                    "recommendation": f"Price is ₹{current_price}. Alert will trigger when price is {alert_type} ₹{target_price}"
                }
        except Exception as e:
            return {"triggered": False, "error": str(e)}
    
    def price_alert_agent_with_email(self, ticker, target_price, alert_type="above", recipient_email=None, phone_number=None):
        """Agent that monitors price and sends email + voice call alert when triggered"""
        try:
            stock = yf.Ticker(ticker)
            current_price = stock.info.get('currentPrice', 0)
            
            if current_price == 0:
                hist = stock.history(period="1d")
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
            
            triggered = False
            if alert_type == "above" and current_price >= target_price:
                triggered = True
            elif alert_type == "below" and current_price <= target_price:
                triggered = True
            
            if triggered:
                prompt = f"""You are a trading alert agent. The stock {ticker} has reached the target price.
                
    Current Price: ₹{current_price}
    Target Price: ₹{target_price}
    Alert Type: {alert_type}

    Provide a brief 2-3 sentence recommendation on what action to take."""

                response = self.client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=self.model,
                    temperature=0.3,
                    max_tokens=200
                )
                
                recommendation = response.choices[0].message.content
                
                email_sent = False
                call_made = False
                sms_sent = False
                
                # Send email alert
                if recipient_email:
                    from tools.email_tools import send_email
                    
                    html_content = f"""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <style>
                            body {{ font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
                            .container {{ max-width: 600px; margin: auto; background: white; border-radius: 10px; padding: 30px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }}
                            .header {{ text-align: center; color: #e74c3c; margin-bottom: 20px; }}
                            .alert-box {{ background: #fff3cd; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ffc107; }}
                            .recommendation-box {{ background: #d4edda; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #28a745; }}
                            .price {{ font-size: 32px; margin: 10px 0; color: #333; font-weight: bold; }}
                            .footer {{ text-align: center; color: #999; font-size: 12px; margin-top: 30px; }}
                        </style>
                    </head>
                    <body>
                        <div class="container">
                            <h1 class="header">🚨 Price Alert Triggered!</h1>
                            <div class="alert-box">
                                <h2 style="margin: 0; color: #856404;">{ticker}</h2>
                                <p class="price">₹{current_price:.2f}</p>
                                <p style="color: #666; margin: 0;">Target: ₹{target_price} ({alert_type})</p>
                                <p style="color: #666; margin: 5px 0 0 0;">Triggered at: {datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")}</p>
                            </div>
                            <div class="recommendation-box">
                                <h3 style="color: #155724; margin-top: 0;">🤖 AI Recommendation:</h3>
                                <p style="color: #155724; line-height: 1.6; margin: 0;">{recommendation}</p>
                            </div>
                            <p class="footer">
                                Smart Trading Dashboard Alert System<br>
                                📧 Email | 📞 Voice Call | 📱 SMS<br>
                                Powered by Groq AI
                            </p>
                        </div>
                    </body>
                    </html>
                    """
                    
                    email_result = send_email(recipient_email, f"🚨 Price Alert: {ticker} - ₹{current_price:.2f}", html_content)
                    email_sent = email_result.get('status') == 'success'
                
                # Make voice call alert
                if phone_number:
                    from tools.call_tools import make_alert_call, send_sms_alert
                    
                    call_result = make_alert_call(ticker, current_price, target_price, alert_type, phone_number)
                    call_made = call_result.get('status') == 'success'
                    
                    # Send SMS as backup/confirmation
                    sms_result = send_sms_alert(ticker, current_price, target_price, phone_number)
                    sms_sent = sms_result.get('status') == 'success'
                
                return {
                    "triggered": True,
                    "current_price": current_price,
                    "recommendation": recommendation,
                    "email_sent": email_sent,
                    "call_made": call_made,
                    "sms_sent": sms_sent
                }
            else:
                return {
                    "triggered": False,
                    "current_price": current_price,
                    "recommendation": f"Price is ₹{current_price}. Alert will trigger when price is {alert_type} ₹{target_price}"
                }
        except Exception as e:
            return {"triggered": False, "error": str(e)}

    
    def risk_assessment_agent(self, ticker):
        """Agent that assesses risk level of a stock"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="3mo")
            
            if hist.empty:
                return {"error": "No historical data available"}
            
            # Calculate volatility
            returns = hist['Close'].pct_change()
            volatility = returns.std() * 100
            
            # Get fundamental data
            pe_ratio = info.get('trailingPE', 'N/A')
            debt_to_equity = info.get('debtToEquity', 'N/A')
            beta = info.get('beta', 'N/A')
            
            prompt = f"""You are a risk assessment agent. Analyze the risk profile of {ticker}.

Volatility (3mo): {volatility:.2f}%
P/E Ratio: {pe_ratio}
Debt-to-Equity: {debt_to_equity}
Beta: {beta}

Provide:
1. Risk Level (Low/Medium/High)
2. Key risk factors (2-3 points)
3. Risk mitigation suggestions (2-3 points)

Keep it concise and actionable."""

            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.3,
                max_tokens=400
            )
            
            return {
                "ticker": ticker,
                "volatility": f"{volatility:.2f}%",
                "assessment": response.choices[0].message.content
            }
        except Exception as e:
            return {"error": str(e)}
    
    def buy_sell_signal_agent(self, ticker):
        """Agent that generates buy/sell signals based on technical indicators"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1mo")
            
            if hist.empty:
                return {"error": "No historical data available"}
            
            # Calculate simple indicators
            current_price = hist['Close'].iloc[-1]
            sma_5 = hist['Close'].rolling(window=5).mean().iloc[-1] if len(hist) >= 5 else current_price
            sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1] if len(hist) >= 20 else current_price
            
            volume_avg = hist['Volume'].rolling(window=10).mean().iloc[-1] if len(hist) >= 10 else hist['Volume'].iloc[-1]
            current_volume = hist['Volume'].iloc[-1]
            
            rsi = self._calculate_rsi(hist['Close'])
            
            prompt = f"""You are a trading signal agent. Analyze {ticker} and provide a clear signal.

Current Price: ₹{current_price:.2f}
5-day SMA: ₹{sma_5:.2f}
20-day SMA: ₹{sma_20:.2f}
RSI: {rsi:.2f}
Volume vs Average: {(current_volume/volume_avg)*100:.0f}%

Based on these indicators, provide:
1. Signal: BUY / SELL / HOLD
2. Confidence Level: High/Medium/Low
3. Reasoning (2-3 points)
4. Entry/Exit suggestion

Keep it concise and actionable."""

            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.3,
                max_tokens=400
            )
            
            return {
                "ticker": ticker,
                "current_price": current_price,
                "rsi": rsi,
                "signal": response.choices[0].message.content
            }
        except Exception as e:
            return {"error": str(e)}
    
    def market_sentiment_agent(self, ticker, news_list):
        """Agent that analyzes market sentiment from news"""
        try:
            news_text = "\n".join([f"- {n.get('title', '')}" for n in news_list[:5]])
            
            if not news_text.strip():
                news_text = "No recent news available"
            
            prompt = f"""You are a sentiment analysis agent. Analyze the market sentiment for {ticker} based on recent news.

Recent News Headlines:
{news_text}

Provide:
1. Overall Sentiment: Bullish/Neutral/Bearish
2. Sentiment Score: 0-100
3. Key themes (2-3 points)
4. Potential impact on stock price

Keep it concise."""

            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.3,
                max_tokens=400
            )
            
            return {
                "ticker": ticker,
                "analysis": response.choices[0].message.content
            }
        except Exception as e:
            return {"error": str(e)}
    
    def portfolio_optimization_agent(self, portfolio_holdings):
        """Agent that suggests portfolio optimization"""
        try:
            portfolio_summary = "\n".join([
                f"- {h['name']}: {h['quantity']} shares @ ₹{h['buy_price']}"
                for h in portfolio_holdings
            ])
            
            prompt = f"""You are a portfolio optimization agent. Analyze this portfolio and suggest improvements.

Current Holdings:
{portfolio_summary}

Provide:
1. Diversification Assessment (1-5 stars)
2. Sector allocation concerns
3. 3 actionable optimization suggestions
4. Risk-adjusted recommendations

Keep it concise and specific."""

            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.3,
                max_tokens=500
            )
            
            return {
                "recommendations": response.choices[0].message.content
            }
        except Exception as e:
            return {"error": str(e)}
    
    def portfolio_entry_analysis(self, ticker, buy_price):
        """Agent that analyzes a new portfolio entry and provides insights"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="3mo")
            
            if hist.empty:
                return {"error": "No historical data available"}
            
            current_price = info.get('currentPrice', 0)
            if current_price == 0:
                current_price = hist['Close'].iloc[-1]
            
            day_high = info.get('dayHigh', hist['High'].iloc[-1])
            day_low = info.get('dayLow', hist['Low'].iloc[-1])
            
            # Calculate technical indicators
            sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1] if len(hist) >= 20 else current_price
            sma_50 = hist['Close'].rolling(window=50).mean().iloc[-1] if len(hist) >= 50 else current_price
            rsi = self._calculate_rsi(hist['Close'])
            
            prompt = f"""You are a portfolio management agent. A trader has just added {ticker} to their portfolio.

Buy Price: ₹{buy_price}
Current Price: ₹{current_price}
Day Range: ₹{day_low} - ₹{day_high}
20-day SMA: ₹{sma_20:.2f}
50-day SMA: ₹{sma_50:.2f}
RSI: {rsi:.2f}

Provide:
1. Entry Timing Assessment (Good/Average/Poor timing)
2. Suggested Stop-Loss Price (₹)
3. Target Profit Levels - T1 (conservative), T2 (aggressive)
4. Key monitoring points
5. Exit Strategy - When to consider selling

Keep it concise, specific with actual price levels, and actionable."""

            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.3,
                max_tokens=500
            )
            
            return {
                "ticker": ticker,
                "analysis": response.choices[0].message.content,
                "current_price": current_price,
                "rsi": rsi
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _calculate_rsi(self, prices, period=14):
        """Calculate Relative Strength Index"""
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            
            # Avoid division by zero
            rs = gain / loss.replace(0, 0.0001)
            rsi = 100 - (100 / (1 + rs))
            
            return rsi.iloc[-1] if not rsi.empty else 50.0
        except Exception as e:
            return 50.0  # Return neutral RSI on error
