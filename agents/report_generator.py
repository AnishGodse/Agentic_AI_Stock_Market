from datetime import datetime

class ReportGeneratorAgent:
    def __init__(self):
        self.name = "Report Generator Agent"
    
    def _calculate_change(self, current, previous):
        """Calculate percentage change"""
        try:
            change = ((float(current) - float(previous)) / float(previous)) * 100
            return change
        except:
            return None
    
    def _format_large_number(self, num):
        """Format large numbers (market cap, volume)"""
        try:
            num = float(num)
            if num >= 1e12:
                return f"₹{num/1e12:.2f}T"
            elif num >= 1e9:
                return f"₹{num/1e9:.2f}B"
            elif num >= 1e7:
                return f"₹{num/1e7:.2f}Cr"
            else:
                return f"₹{num:,.0f}"
        except:
            return "N/A"
    
    def _get_recommendation_badge(self, ticker, analysis):
        """Extract recommendation from analysis"""
        analysis_lower = analysis.lower()
        ticker_clean = ticker.replace('.NS', '').lower()
        
        # Look for recommendation in analysis
        if ticker_clean in analysis_lower or ticker.lower() in analysis_lower:
            relevant_section = analysis_lower
            if "buy" in relevant_section and ticker_clean in relevant_section.split("buy")[0][-50:]:
                return ("BUY", "#27ae60", "🚀")
            elif "buy" in relevant_section:
                # Check if buy appears near this ticker
                ticker_pos = relevant_section.find(ticker_clean)
                buy_pos = relevant_section.find("buy", ticker_pos)
                if buy_pos != -1 and buy_pos - ticker_pos < 200:
                    return ("BUY", "#27ae60", "🚀")
            
            if "hold" in relevant_section:
                ticker_pos = relevant_section.find(ticker_clean)
                hold_pos = relevant_section.find("hold", ticker_pos)
                if hold_pos != -1 and hold_pos - ticker_pos < 200:
                    return ("HOLD", "#f39c12", "⏸️")
            
            if "sell" in relevant_section:
                ticker_pos = relevant_section.find(ticker_clean)
                sell_pos = relevant_section.find("sell", ticker_pos)
                if sell_pos != -1 and sell_pos - ticker_pos < 200:
                    return ("SELL", "#e74c3c", "⚠️")
        
        return ("HOLD", "#95a5a6", "⏸️")
    
    def generate_html_report(self, analysis, market_data, user_query):
        """Generate enhanced HTML report with visuals and charts"""
        
        # Build enhanced stock cards
        stock_cards = ""
        for ticker, data in market_data.items():
            stock_info = data.get("stock_data", {})
            news = data.get("news", [])
            chart_path = data.get("chart_path", None)  # Get chart path
            
            current_price = stock_info.get("current_price", "N/A")
            prev_close = stock_info.get("previous_close", "N/A")
            day_high = stock_info.get("day_high", "N/A")
            day_low = stock_info.get("day_low", "N/A")
            volume = stock_info.get("volume", "N/A")
            market_cap = stock_info.get("market_cap", "N/A")
            company_name = stock_info.get("company_name", ticker)
            
            # Calculate change
            change = self._calculate_change(current_price, prev_close)
            if change is not None:
                change_str = f"{change:+.2f}%"
                change_color = "#27ae60" if change > 0 else "#e74c3c"
                arrow = "▲" if change > 0 else "▼"
            else:
                change_str = "N/A"
                change_color = "#95a5a6"
                arrow = ""
            
            # Get recommendation
            rec, rec_color, rec_icon = self._get_recommendation_badge(ticker, analysis)
            
            # Format numbers
            volume_fmt = self._format_large_number(volume)
            mcap_fmt = self._format_large_number(market_cap)
            
            # Build chart section using Content-ID reference
            chart_section = ""
            if chart_path:
                chart_section = f'''
                <div style="background: white; padding: 15px; border-radius: 0 0 15px 15px;">
                    <h4 style="margin: 0 0 10px 0; color: #2c3e50; font-size: 16px; font-weight: 600;">📈 7-Day Price & Volume</h4>
                    <img src="cid:{ticker}_chart" 
                        style="width: 100%; max-width: 800px; height: auto; border-radius: 8px; display: block; margin: 0 auto;"
                        alt="{ticker} Price Chart"
                        border="0">
                </div>
                '''
            
            # Build news section (same as before)
            news_html = ""
            if news and len(news) > 0:
                for i, n in enumerate(news[:3], 1):
                    title = n.get("title", "No title available")
                    link = n.get("link", "")
                    date = n.get("date", "")
                    
                    if "unable" in title.lower() or "no recent news" in title.lower() or "error" in title.lower():
                        continue
                    
                    if len(title) > 80:
                        title = title[:77] + "..."
                    
                    news_html += f'''
                    <li style="margin-bottom: 10px; font-size: 13px; color: #fff; background: rgba(255,255,255,0.1); padding: 8px; border-radius: 6px;">
                        <div style="display: flex; align-items: start;">
                            <span style="font-size: 16px; margin-right: 8px;">📰</span>
                            <div style="flex: 1;">
                                {f'<a href="{link}" style="color: #fff; text-decoration: none; font-weight: 500;" target="_blank">{title}</a>' if link else f'<span style="font-weight: 500;">{title}</span>'}
                                {f'<div style="font-size: 11px; opacity: 0.7; margin-top: 3px;">📅 {date}</div>' if date else ''}
                            </div>
                        </div>
                    </li>
                    '''
            
            if news_html:
                news_section = f'''
                <div style="background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; margin-top: 10px;">
                    <p style="margin: 0 0 10px 0; font-size: 14px; font-weight: 600;">📰 Latest News</p>
                    <ul style="margin: 0; padding: 0; list-style: none;">
                        {news_html}
                    </ul>
                </div>
                '''
            else:
                news_section = '''
                <div style="background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; margin-top: 10px;">
                    <p style="margin: 0; font-size: 13px; opacity: 0.8;">📰 No recent news available</p>
                </div>
                '''
            
            stock_cards += f"""
            <div style="background: white; border-radius: 15px; padding: 0; margin-bottom: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.15); overflow: hidden;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; color: white;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                        <div>
                            <h3 style="margin: 0; font-size: 24px; font-weight: 700;">{ticker}</h3>
                            <p style="margin: 5px 0 0 0; font-size: 14px; opacity: 0.9;">{company_name}</p>
                        </div>
                        <div style="background: {rec_color}; padding: 8px 16px; border-radius: 20px; font-weight: bold; font-size: 14px;">
                            {rec_icon} {rec}
                        </div>
                    </div>
                    
                    <div style="background: rgba(255,255,255,0.15); border-radius: 10px; padding: 15px; margin-bottom: 15px;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <p style="margin: 0; font-size: 14px; opacity: 0.8;">Current Price</p>
                                <p style="margin: 5px 0 0 0; font-size: 32px; font-weight: 700;">₹{current_price}</p>
                            </div>
                            <div style="text-align: right;">
                                <p style="margin: 0; font-size: 14px; opacity: 0.8;">Change</p>
                                <p style="margin: 5px 0 0 0; font-size: 24px; font-weight: 700; color: {change_color};">
                                    {arrow} {change_str}
                                </p>
                            </div>
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px;">
                        <div style="background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px;">
                            <p style="margin: 0; font-size: 12px; opacity: 0.8;">Day High</p>
                            <p style="margin: 5px 0 0 0; font-size: 16px; font-weight: 600;">₹{day_high}</p>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px;">
                            <p style="margin: 0; font-size: 12px; opacity: 0.8;">Day Low</p>
                            <p style="margin: 5px 0 0 0; font-size: 16px; font-weight: 600;">₹{day_low}</p>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px;">
                            <p style="margin: 0; font-size: 12px; opacity: 0.8;">Volume</p>
                            <p style="margin: 5px 0 0 0; font-size: 16px; font-weight: 600;">{volume_fmt}</p>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px;">
                            <p style="margin: 0; font-size: 12px; opacity: 0.8;">Market Cap</p>
                            <p style="margin: 5px 0 0 0; font-size: 16px; font-weight: 600;">{mcap_fmt}</p>
                        </div>
                    </div>
                    
                    {news_section}
                </div>
                
                {chart_section}
            </div>
            """
        
        # Rest of the function remains the same (analysis formatting and HTML template)
        analysis_sections = analysis.split('\n\n')
        formatted_analysis = ""
        for section in analysis_sections:
            if section.strip():
                if section.strip().startswith('#'):
                    header_text = section.strip('#').strip()
                    formatted_analysis += f'<h3 style="color: #2c3e50; margin-top: 25px; margin-bottom: 15px; border-left: 4px solid #3498db; padding-left: 10px; font-size: 20px;">{header_text}</h3>'
                elif section.strip().startswith(('1.', '2.', '3.', '4.', '5.', '6.')):
                    formatted_analysis += f'<h4 style="color: #34495e; margin-top: 20px; margin-bottom: 10px; font-size: 16px; font-weight: 600;">{section.strip()}</h4>'
                else:
                    lines = section.split('\n')
                    for line in lines:
                        line = line.strip()
                        if line.startswith('-') or line.startswith('*'):
                            formatted_analysis += f'<p style="line-height: 1.8; color: #555; margin: 8px 0 8px 20px;">• {line[1:].strip()}</p>'
                        elif line:
                            formatted_analysis += f'<p style="line-height: 1.8; color: #555; margin: 10px 0;">{line}</p>'
        
        html_report = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }}
                .container {{ max-width: 900px; margin: auto; background: white; border-radius: 20px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px 30px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 36px; font-weight: 700; text-shadow: 2px 2px 4px rgba(0,0,0,0.2); }}
                .header p {{ margin: 10px 0 0 0; font-size: 16px; opacity: 0.9; }}
                .content {{ padding: 30px; background: #f8f9fa; }}
                .query-box {{ background: white; border-left: 4px solid #3498db; padding: 15px 20px; margin-bottom: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .section-title {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; margin-bottom: 20px; font-size: 24px; font-weight: 700; }}
                .analysis {{ background: white; padding: 25px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-top: 30px; }}
                .footer {{ background: #2c3e50; color: white; text-align: center; padding: 25px; font-size: 12px; }}
                .disclaimer {{ background: #f39c12; color: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; font-weight: 600; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 Market Intelligence Report</h1>
                    <p>🕒 Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p IST")}</p>
                </div>
                <div class="content">
                    <div class="query-box">
                        <strong style="color: #2c3e50; font-size: 14px;">📌 Analysis Query:</strong>
                        <p style="margin: 5px 0 0 0; color: #555; font-size: 15px;">{user_query}</p>
                    </div>
                    <h2 class="section-title">📈 Stock Overview & Analytics</h2>
                    {stock_cards}
                    <h2 class="section-title" style="margin-top: 40px;">🔍 AI-Powered Analysis</h2>
                    <div class="analysis">{formatted_analysis}</div>
                </div>
                <div class="footer">
                    <div class="disclaimer">
                        <p style="margin: 0;"><strong>⚠️ DISCLAIMER:</strong> This report is generated by AI for informational purposes only.</p>
                    </div>
                    <p style="margin: 10px 0;">This is not financial advice. Always consult a qualified financial advisor before making investment decisions.</p>
                    <p style="margin: 15px 0 0 0; opacity: 0.8;">Powered by <strong>Groq AI</strong> • Data from <strong>Yahoo Finance</strong> • Charts by <strong>Matplotlib</strong></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_report