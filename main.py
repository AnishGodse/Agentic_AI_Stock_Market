from dotenv import load_dotenv
from agents.data_fetcher import DataFetcherAgent
from agents.analyzer import AnalyzerAgent
from agents.report_generator import ReportGeneratorAgent
from agents.email_sender import EmailSenderAgent

load_dotenv()

class MarketMonitoringSystem:
    def __init__(self):
        self.data_fetcher = DataFetcherAgent()
        self.analyzer = AnalyzerAgent()
        self.report_generator = ReportGeneratorAgent()
        self.email_sender = EmailSenderAgent()
    
    def run(self, user_query, tickers, recipient_email):
        """Main workflow orchestration"""
        print("\n🚀 Starting Market Monitoring System...\n")
        
        # Step 1: Fetch Data
        print("📊 Step 1: Fetching market data...")
        market_data = self.data_fetcher.fetch_market_data(tickers)
        print("✅ Data fetched successfully!\n")
        
        # Step 2: Analyze Data
        print("🔍 Step 2: Analyzing data with AI...")
        analysis = self.analyzer.analyze_data(market_data, user_query)
        print("✅ Analysis completed!\n")
        
        # Step 3: Generate Report
        print("📝 Step 3: Generating report...")
        report_html = self.report_generator.generate_html_report(
            analysis, market_data, user_query
        )
        print("✅ Report generated!\n")
        
        # Step 4: Collect chart files
        chart_files = {}
        for ticker, data in market_data.items():
            chart_path = data.get("chart_path")
            if chart_path:
                chart_files[ticker] = chart_path
        
        print(f"📊 Collected {len(chart_files)} chart files")
        
        # Step 5: Send Email
        print("📧 Step 5: Sending email with charts...")
        email_result = self.email_sender.send_report(
            recipient_email, report_html, chart_files
        )
        
        if email_result["status"] == "success":
            print("✅ Email sent successfully with embedded charts!\n")
        else:
            print(f"❌ Email failed: {email_result['message']}\n")
        
        print("🎉 Market Monitoring System completed!\n")
        
        return {
            "market_data": market_data,
            "analysis": analysis,
            "email_status": email_result
        }

if __name__ == "__main__":
    system = MarketMonitoringSystem()
    
    user_query = "Analyze these Indian stocks for short-term investment opportunities"
    tickers = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    recipient_email = "memymyselfanish@gmail.com"
    
    result = system.run(user_query, tickers, recipient_email)
