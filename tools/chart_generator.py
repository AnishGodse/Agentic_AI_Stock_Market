import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import yfinance as yf
from datetime import datetime, timedelta
import os
import base64
from io import BytesIO

class ChartGenerator:
    def __init__(self):
        self.output_dir = 'charts'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_stock_chart(self, ticker, period="7d"):
        """Generate a professional stock price chart"""
        try:
            # Fetch historical data
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            
            if hist.empty:
                return None
            
            # Create figure with two subplots
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), 
                                           gridspec_kw={'height_ratios': [3, 1]},
                                           sharex=True)
            
            # Set style
            plt.style.use('seaborn-v0_8-darkgrid')
            fig.patch.set_facecolor('#f8f9fa')
            
            # Plot closing price
            ax1.plot(hist.index, hist['Close'], color='#667eea', linewidth=2.5, label='Close Price')
            ax1.fill_between(hist.index, hist['Close'], alpha=0.3, color='#667eea')
            
            # Customize price chart
            ax1.set_ylabel('Price (₹)', fontsize=12, fontweight='bold', color='#2c3e50')
            ax1.set_title(f'{ticker} - Price & Volume ({period})', 
                         fontsize=14, fontweight='bold', color='#2c3e50', pad=20)
            ax1.grid(True, alpha=0.3, linestyle='--')
            ax1.spines['top'].set_visible(False)
            ax1.spines['right'].set_visible(False)
            ax1.tick_params(colors='#555')
            
            # Add min/max markers
            max_price = hist['Close'].max()
            min_price = hist['Close'].min()
            max_idx = hist['Close'].idxmax()
            min_idx = hist['Close'].idxmin()
            
            ax1.scatter([max_idx], [max_price], color='#27ae60', s=100, zorder=5, marker='^')
            ax1.scatter([min_idx], [min_price], color='#e74c3c', s=100, zorder=5, marker='v')
            ax1.text(max_idx, max_price, f'  High: ₹{max_price:.2f}', 
                    fontsize=9, color='#27ae60', fontweight='bold', va='bottom')
            ax1.text(min_idx, min_price, f'  Low: ₹{min_price:.2f}', 
                    fontsize=9, color='#e74c3c', fontweight='bold', va='top')
            
            # Plot volume
            colors = ['#27ae60' if hist['Close'].iloc[i] >= hist['Open'].iloc[i] 
                     else '#e74c3c' for i in range(len(hist))]
            ax2.bar(hist.index, hist['Volume'], color=colors, alpha=0.6, width=0.8)
            
            # Customize volume chart
            ax2.set_ylabel('Volume', fontsize=11, fontweight='bold', color='#2c3e50')
            ax2.set_xlabel('Date', fontsize=11, fontweight='bold', color='#2c3e50')
            ax2.grid(True, alpha=0.3, linestyle='--')
            ax2.spines['top'].set_visible(False)
            ax2.spines['right'].set_visible(False)
            ax2.tick_params(colors='#555')
            
            # Format volume in millions
            def millions(x, pos):
                return f'{x*1e-6:.1f}M'
            ax2.yaxis.set_major_formatter(plt.FuncFormatter(millions))
            
            # Format dates
            ax2.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
            ax2.xaxis.set_major_locator(mdates.DayLocator(interval=1))
            plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
            
            # Adjust layout
            plt.tight_layout()
            
            # Save to file
            filename = os.path.join(self.output_dir, f'{ticker}_chart.png')
            plt.savefig(filename, dpi=100, bbox_inches='tight', facecolor='#f8f9fa')
            plt.close()
            
            print(f"✓ Chart saved: {filename}")
            return filename
        
        except Exception as e:
            print(f"Error generating chart for {ticker}: {str(e)}")
            return None
    
    def chart_to_base64(self, filepath):
        """Convert chart image to base64 for embedding in email"""
        try:
            with open(filepath, 'rb') as img_file:
                return base64.b64encode(img_file.read()).decode('utf-8')
        except Exception as e:
            print(f"Error converting chart to base64: {str(e)}")
            return None
    
    def generate_all_charts(self, tickers, period="7d"):
        """Generate charts for all tickers and return file paths"""
        chart_data = {}
        for ticker in tickers:
            print(f"Generating chart for {ticker}...")
            filepath = self.generate_stock_chart(ticker, period)
            if filepath:
                chart_data[ticker] = filepath  # Return filepath instead of base64
        return chart_data

