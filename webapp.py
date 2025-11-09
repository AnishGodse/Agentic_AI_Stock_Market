import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from tools.agentic_tools import TradingAgents
from tools.calendar_tools import create_calendar_event_text

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Smart Trading Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .stMetric {
        background: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .stock-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/statistics.png", width=80)
    st.title("📊 Trading Hub")
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        ["📈 Market Overview", "💼 Portfolio Tracker", "🤖 AI Analysis",
         "🎯 Smart Agents", "⚠️ Risk Monitor"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### Quick Add Stocks")
    
    # Indian stock tickers
    popular_stocks = {
        "Reliance": "RELIANCE.NS",
        "TCS": "TCS.NS",
        "Infosys": "INFY.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "ICICI Bank": "ICICIBANK.NS",
        "Wipro": "WIPRO.NS",
        "Bharti Airtel": "BHARTIARTL.NS",
        "ITC": "ITC.NS"
    }
    
    selected_stocks = st.multiselect(
        "Select stocks to track:",
        options=list(popular_stocks.keys()),
        default=["Reliance", "TCS", "Infosys"]
    )
    
    tickers = [popular_stocks[stock] for stock in selected_stocks]
    
    st.markdown("---")
    
    # Email for alerts
    st.markdown("### 📧 Alert Settings")
    alert_email = st.text_input("Email for alerts:", value=os.getenv("SENDER_EMAIL", ""))
    if alert_email:
        st.session_state['alert_email'] = alert_email
    
    # Phone for alerts
    st.markdown("### 📞 Call Settings")
    user_phone = st.text_input("Phone for alerts (+91...):", value=os.getenv("USER_PHONE_NUMBER", "+91"))
    if user_phone:
        st.session_state['user_phone'] = user_phone
    
    st.info("💡 Get instant **email + voice call** alerts!")

# Initialize session state
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = tickers

# Initialize portfolio with sample data
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = [
        {
            'ticker': 'RELIANCE.NS',
            'name': 'Reliance',
            'quantity': 10,
            'buy_price': 2450.00,
            'buy_date': '2025-10-15'
        },
        {
            'ticker': 'TCS.NS',
            'name': 'TCS',
            'quantity': 5,
            'buy_price': 3850.00,
            'buy_date': '2025-10-20'
        }
    ]

# Main content based on page selection
if page == "📈 Market Overview":
    st.title("📈 Market Overview Dashboard")
    st.markdown("### Real-time Market Insights")
    
    # Market indices
    col1, col2, col3, col4 = st.columns(4)
    
    indices = {
        "NIFTY 50": "^NSEI",
        "SENSEX": "^BSESN",
        "NIFTY BANK": "^NSEBANK",
        "NIFTY IT": "^CNXIT"
    }
    
    for idx, (col, (name, ticker)) in enumerate(zip([col1, col2, col3, col4], indices.items())):
        try:
            index_data = yf.Ticker(ticker)
            info = index_data.info
            current = info.get('regularMarketPrice', 0)
            prev_close = info.get('previousClose', 0)
            change = ((current - prev_close) / prev_close) * 100 if prev_close else 0
            
            with col:
                st.metric(
                    label=name,
                    value=f"₹{current:,.2f}",
                    delta=f"{change:+.2f}%"
                )
        except:
            with col:
                st.metric(label=name, value="N/A", delta="0.00%")
    
    st.markdown("---")
    
    # Watchlist stocks
    st.subheader("📋 Your Watchlist")
    
    if tickers:
        cols = st.columns(3)
        for idx, ticker in enumerate(tickers):
            with cols[idx % 3]:
                try:
                    stock = yf.Ticker(ticker)
                    info = stock.info
                    hist = stock.history(period="1d")
                    
                    current_price = info.get('currentPrice', hist['Close'].iloc[-1] if not hist.empty else 0)
                    prev_close = info.get('previousClose', 0)
                    change = ((current_price - prev_close) / prev_close) * 100 if prev_close else 0
                    volume = info.get('volume', 0)
                    market_cap = info.get('marketCap', 0)
                    
                    # Stock card
                    st.markdown(f"""
                    <div class="stock-card">
                        <h3>{ticker.replace('.NS', '')}</h3>
                        <h2>₹{current_price:.2f}</h2>
                        <p style="color: {'green' if change > 0 else 'red'}; font-size: 18px;">
                            {'+' if change > 0 else ''}{change:.2f}%
                        </p>
                        <p style="font-size: 12px; color: #666;">
                            Volume: {volume:,} | MCap: ₹{market_cap/1e9:.2f}B
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"Error loading {ticker}")
    else:
        st.info("👈 Select stocks from the sidebar to track")
    
    st.markdown("---")
    
    # Interactive chart for selected stock
    st.subheader("📊 Interactive Price Chart")
    
    if tickers:
        selected_ticker = st.selectbox("Select stock for detailed chart:", tickers)
        period = st.select_slider(
            "Time Period",
            options=["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y"],
            value="1mo"
        )
        
        try:
            stock = yf.Ticker(selected_ticker)
            hist = stock.history(period=period)
            
            if not hist.empty:
                # Create candlestick chart with volume
                fig = make_subplots(
                    rows=2, cols=1,
                    shared_xaxes=True,
                    vertical_spacing=0.03,
                    row_heights=[0.7, 0.3],
                    subplot_titles=(f'{selected_ticker} Price', 'Volume')
                )
                
                # Candlestick
                fig.add_trace(
                    go.Candlestick(
                        x=hist.index,
                        open=hist['Open'],
                        high=hist['High'],
                        low=hist['Low'],
                        close=hist['Close'],
                        name='Price'
                    ),
                    row=1, col=1
                )
                
                # Volume bars
                colors = ['red' if hist['Close'].iloc[i] < hist['Open'].iloc[i] else 'green' 
                         for i in range(len(hist))]
                fig.add_trace(
                    go.Bar(
                        x=hist.index,
                        y=hist['Volume'],
                        marker_color=colors,
                        name='Volume'
                    ),
                    row=2, col=1
                )
                
                fig.update_layout(
                    height=600,
                    xaxis_rangeslider_visible=False,
                    template='plotly_white',
                    showlegend=False
                )
                
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating chart: {str(e)}")

elif page == "💼 Portfolio Tracker":
    st.title("💼 Portfolio Tracker")
    st.markdown("### Track Your Investments with AI Insights")
    
    # Portfolio input
    st.subheader("📝 Add New Position")
    
    agents = TradingAgents()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        p_ticker = st.selectbox("Stock", options=list(popular_stocks.keys()))
    with col2:
        quantity = st.number_input("Quantity", min_value=1, value=10)
    with col3:
        buy_price = st.number_input("Buy Price (₹)", min_value=0.0, value=1000.0)
    with col4:
        st.markdown("<br>", unsafe_allow_html=True)
        add_button = st.button("➕ Add & Analyze", type="primary")
    
    if add_button:
        ticker = popular_stocks[p_ticker]
        
        with st.spinner("🤖 AI analyzing your entry..."):
            # Get AI analysis
            analysis_result = agents.portfolio_entry_analysis(ticker, buy_price)
            
            if 'error' not in analysis_result:
                # Add to portfolio
                new_holding = {
                    'ticker': ticker,
                    'name': p_ticker,
                    'quantity': quantity,
                    'buy_price': buy_price,
                    'buy_date': datetime.now().strftime("%Y-%m-%d")
                }
                st.session_state.portfolio.append(new_holding)
                
                st.success(f"✅ Added {p_ticker} to portfolio!")
                
                # Show AI analysis
                st.markdown("---")
                st.subheader("🤖 AI Entry Analysis")
                st.markdown(analysis_result['analysis'])
                
                # Generate calendar event
                st.markdown("---")
                st.subheader("📅 Add to Google Calendar")
                
                # Extract suggested targets from analysis (simplified)
                target = buy_price * 1.15  # 15% profit target
                stop_loss = buy_price * 0.95  # 5% stop loss
                
                calendar_data = create_calendar_event_text(
                    p_ticker, ticker, buy_price, target, stop_loss
                )
                
                st.markdown(f"**Review Date:** {calendar_data['review_date']}")
                st.markdown(f"[📅 Add to Google Calendar]({calendar_data['calendar_link']})")
                
                st.code(calendar_data['event_text'], language=None)
            else:
                st.error(f"Error: {analysis_result['error']}")
    
    # Display portfolio
    if st.session_state.portfolio:
        st.markdown("---")
        st.subheader("📊 Your Portfolio")
        
        portfolio_data = []
        total_invested = 0
        total_current = 0
        
        for holding in st.session_state.portfolio:
            try:
                stock = yf.Ticker(holding['ticker'])
                info = stock.info
                current_price = info.get('currentPrice', 0)
                
                if current_price == 0:
                    hist = stock.history(period="1d")
                    if not hist.empty:
                        current_price = hist['Close'].iloc[-1]
                
                invested = holding['quantity'] * holding['buy_price']
                current_value = holding['quantity'] * current_price
                pnl = current_value - invested
                pnl_pct = (pnl / invested) * 100 if invested else 0
                
                # Determine action
                action = "🟢 HOLD"
                if pnl_pct > 15:
                    action = "🔵 TAKE PROFIT"
                elif pnl_pct < -5:
                    action = "🔴 STOP LOSS"
                
                portfolio_data.append({
                    'Stock': holding['name'],
                    'Qty': holding['quantity'],
                    'Buy Price': f"₹{holding['buy_price']:.2f}",
                    'Current': f"₹{current_price:.2f}",
                    'Invested': f"₹{invested:,.2f}",
                    'Value': f"₹{current_value:,.2f}",
                    'P&L': f"₹{pnl:,.2f}",
                    'P&L %': f"{pnl_pct:+.2f}%",
                    'Action': action,
                    'Buy Date': holding.get('buy_date', 'N/A')
                })
                
                total_invested += invested
                total_current += current_value
            except Exception as e:
                st.error(f"Error loading {holding['name']}: {str(e)}")
                continue
        
        if portfolio_data:
            df = pd.DataFrame(portfolio_data)
            st.dataframe(df, use_container_width=True)
            
            # Portfolio summary
            st.markdown("---")
            col1, col2, col3, col4 = st.columns(4)
            
            total_pnl = total_current - total_invested
            total_pnl_pct = (total_pnl / total_invested) * 100 if total_invested else 0
            
            with col1:
                st.metric("Total Invested", f"₹{total_invested:,.2f}")
            with col2:
                st.metric("Current Value", f"₹{total_current:,.2f}")
            with col3:
                st.metric("Total P&L", f"₹{total_pnl:,.2f}", delta=f"{total_pnl_pct:+.2f}%")
            with col4:
                st.metric("Return %", f"{total_pnl_pct:+.2f}%")
            
            # Portfolio analysis
            st.markdown("---")
            st.subheader("🎯 Portfolio Actions")
            
            if st.button("📧 Get Sell/Hold Analysis via Email"):
                with st.spinner("Generating analysis..."):
                    from tools.market_tools import fetch_stock_data
                    from agents.analyzer import AnalyzerAgent
                    
                    analyzer = AnalyzerAgent()
                    market_data = {}
                    
                    for holding in st.session_state.portfolio:
                        stock_data = fetch_stock_data(holding['ticker'])
                        market_data[holding['ticker']] = {"stock_data": stock_data, "news": []}
                    
                    analysis = analyzer.analyze_data(
                        market_data,
                        "Provide sell/hold recommendations for these portfolio stocks"
                    )
                    
                    # Send email
                    if 'alert_email' in st.session_state:
                        from tools.email_tools import send_email
                        
                        html = f"""
                        <html>
                        <body style="font-family: Arial; padding: 20px;">
                            <h2>Portfolio Analysis Report</h2>
                            <div style="background: #f0f0f0; padding: 20px; border-radius: 10px;">
                                <pre style="white-space: pre-wrap;">{analysis}</pre>
                            </div>
                        </body>
                        </html>
                        """
                        
                        send_email(
                            st.session_state['alert_email'],
                            "Portfolio Sell/Hold Analysis",
                            html
                        )
                        st.success("✅ Analysis sent to your email!")
                    else:
                        st.warning("Please set your email in the sidebar")

elif page == "🤖 AI Analysis":
    st.title("🤖 AI-Powered Analysis")
    st.markdown("### Get intelligent insights from AI")
    
    from agents.analyzer import AnalyzerAgent
    from tools.market_tools import fetch_stock_data, fetch_news
    
    analyzer = AnalyzerAgent()
    
    st.subheader("📊 Select Stocks for Analysis")
    
    analysis_stocks = st.multiselect(
        "Choose stocks:",
        options=list(popular_stocks.keys()),
        default=["Reliance", "TCS"]
    )
    
    user_query = st.text_area(
        "What would you like to know?",
        value="Analyze these stocks for short-term trading opportunities",
        height=100
    )
    
    if st.button("🔍 Generate AI Analysis", type="primary"):
        if analysis_stocks:
            with st.spinner("🤖 AI is analyzing the data..."):
                # Fetch data
                market_data = {}
                for stock_name in analysis_stocks:
                    ticker = popular_stocks[stock_name]
                    stock_data = fetch_stock_data(ticker)
                    news_data = fetch_news(f"{stock_name} stock India", ticker)
                    
                    market_data[ticker] = {
                        "stock_data": stock_data,
                        "news": news_data
                    }
                
                # Analyze
                analysis = analyzer.analyze_data(market_data, user_query)
                
                st.success("✅ Analysis Complete!")
                st.markdown("---")
                st.markdown("### 📝 AI Analysis Report")
                st.markdown(analysis)
        else:
            st.warning("Please select at least one stock")

elif page == "🎯 Smart Agents":
    st.title("🎯 Smart Trading Agents")
    st.markdown("### Autonomous AI Agents for Trading")
    
    agents = TradingAgents()
    
    tab1, tab2, tab3, tab4 = st.tabs(["📍 Price Alerts", "🎲 Risk Assessment", "💰 Buy/Sell Signals", "📰 Sentiment Analysis"])
    
    with tab1:
        st.subheader("📍 Price Alert Agent with Email & Call")
        st.markdown("Set intelligent price alerts and get **email + voice call** notifications")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            alert_stock = st.selectbox("Select Stock", list(popular_stocks.keys()), key="alert_stock")
        with col2:
            target_price = st.number_input("Target Price (₹)", min_value=0.0, value=1500.0, step=10.0)
        with col3:
            alert_type = st.selectbox("Alert Type", ["above", "below"])
        
        col1, col2 = st.columns(2)
        with col1:
            enable_email = st.checkbox("📧 Send Email Alert", value=True)
        with col2:
            enable_call = st.checkbox("📞 Make Voice Call", value=True)
        
        if st.button("🔔 Set Alert & Check", type="primary"):
            with st.spinner("Agent checking price..."):
                ticker = popular_stocks[alert_stock]
                email = st.session_state.get('alert_email', None) if enable_email else None
                phone = st.session_state.get('user_phone', None) if enable_call else None
                
                result = agents.price_alert_agent_with_email(ticker, target_price, alert_type, email, phone)
                
                if result.get("triggered"):
                    st.success(f"🚨 ALERT TRIGGERED! Current Price: ₹{result['current_price']:.2f}")
                    
                    # Show notification status
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if result.get('email_sent'):
                            st.success("✅ Email Sent")
                        else:
                            st.info("📧 Email Skipped")
                    with col2:
                        if result.get('call_made'):
                            st.success("✅ Call Made")
                        else:
                            st.info("📞 Call Skipped")
                    with col3:
                        if result.get('sms_sent'):
                            st.success("✅ SMS Sent")
                        else:
                            st.info("📱 SMS Skipped")
                    
                    st.markdown("---")
                    st.info("**Agent Recommendation:**")
                    st.markdown(result['recommendation'])
                else:
                    st.info(f"ℹ️ {result.get('recommendation', 'Alert not triggered')}")
                    st.metric("Current Price", f"₹{result['current_price']:.2f}")
    
    with tab2:
        st.subheader("🎲 Risk Assessment Agent")
        st.markdown("Get AI-powered risk analysis for any stock")
        
        risk_stock = st.selectbox("Select Stock for Risk Analysis", list(popular_stocks.keys()), key="risk_stock")
        
        if st.button("🔍 Analyze Risk", type="primary"):
            with st.spinner("Agent analyzing risk profile..."):
                ticker = popular_stocks[risk_stock]
                result = agents.risk_assessment_agent(ticker)
                
                if 'error' not in result:
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.metric("Volatility (3mo)", result.get('volatility', 'N/A'))
                    with col2:
                        st.markdown("**Risk Assessment:**")
                        st.markdown(result['assessment'])
                else:
                    st.error(f"Error: {result['error']}")
    
    with tab3:
        st.subheader("💰 Buy/Sell Signal Agent")
        st.markdown("Get autonomous trading signals based on technical analysis")
        
        signal_stock = st.selectbox("Select Stock", list(popular_stocks.keys()), key="signal_stock")
        
        if st.button("📊 Generate Signal", type="primary"):
            with st.spinner("Agent analyzing technical indicators..."):
                ticker = popular_stocks[signal_stock]
                result = agents.buy_sell_signal_agent(ticker)
                
                if 'error' not in result:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Current Price", f"₹{result['current_price']:.2f}")
                    with col2:
                        st.metric("RSI", f"{result['rsi']:.2f}")
                    
                    st.markdown("**Trading Signal:**")
                    st.markdown(result['signal'])
                else:
                    st.error(f"Error: {result['error']}")
    
    with tab4:
        st.subheader("📰 Sentiment Analysis Agent")
        st.markdown("AI agent analyzes news sentiment and market mood")
        
        sentiment_stock = st.selectbox("Select Stock", list(popular_stocks.keys()), key="sentiment_stock")
        
        if st.button("📈 Analyze Sentiment", type="primary"):
            with st.spinner("Agent analyzing market sentiment..."):
                from tools.market_tools import fetch_news
                ticker = popular_stocks[sentiment_stock]
                news = fetch_news(f"{sentiment_stock} stock India", ticker)
                
                result = agents.market_sentiment_agent(ticker, news)
                
                if 'error' not in result:
                    st.markdown("**Sentiment Analysis:**")
                    st.markdown(result['analysis'])
                    
                    st.markdown("---")
                    st.markdown("**News Headlines:**")
                    for i, n in enumerate(news[:5], 1):
                        st.markdown(f"{i}. {n.get('title', 'N/A')}")
                else:
                    st.error(f"Error: {result['error']}")

elif page == "⚠️ Risk Monitor":
    st.title("⚠️ Portfolio Risk Monitor")
    st.markdown("### AI-powered risk monitoring and portfolio optimization")
    
    agents = TradingAgents()
    
    tab1, tab2 = st.tabs(["📊 Portfolio Risk", "🔧 Optimization"])
    
    with tab1:
        st.subheader("Portfolio Risk Analysis")
        
        if st.session_state.portfolio:
            if st.button("🔍 Analyze Portfolio Risk", type="primary"):
                progress_bar = st.progress(0)
                risk_data = []
                
                for idx, holding in enumerate(st.session_state.portfolio):
                    ticker = holding['ticker']
                    result = agents.risk_assessment_agent(ticker)
                    
                    if 'error' not in result:
                        risk_data.append({
                            'stock': holding['name'],
                            'ticker': ticker,
                            'volatility': result.get('volatility', 'N/A'),
                            'assessment': result['assessment']
                        })
                    
                    progress_bar.progress((idx + 1) / len(st.session_state.portfolio))
                
                st.success("✅ Risk Analysis Complete!")
                
                # Display risk cards
                for risk in risk_data:
                    with st.expander(f"📊 {risk['stock']} - Volatility: {risk['volatility']}"):
                        st.markdown(risk['assessment'])
        else:
            st.info("👆 Add stocks to your portfolio first (Portfolio Tracker page)")
    
    with tab2:
        st.subheader("Portfolio Optimization Suggestions")
        
        if st.session_state.portfolio:
            if st.button("🎯 Get Optimization Suggestions", type="primary"):
                with st.spinner("Agent analyzing portfolio..."):
                    result = agents.portfolio_optimization_agent(st.session_state.portfolio)
                    
                    if 'error' not in result:
                        st.markdown("### 💡 AI Recommendations:")
                        st.markdown(result['recommendations'])
                    else:
                        st.error(f"Error: {result['error']}")
        else:
            st.info("👆 Add stocks to your portfolio first (Portfolio Tracker page)")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>📊 Smart Trading Dashboard | Powered by Groq AI & Yahoo Finance</p>
    <p style='font-size: 12px;'>⚠️ This is for informational purposes only. Not financial advice.</p>
</div>
""", unsafe_allow_html=True)
