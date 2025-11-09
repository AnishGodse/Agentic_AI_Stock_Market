from groq import Groq
import os
import json
import pandas as pd

class AnalyzerAgent:
    def __init__(self):
        self.name = "Analyzer Agent"
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = "meta-llama/llama-4-scout-17b-16e-instruct"
    
    def _prepare_context(self, market_data):
        """Convert market data to JSON-serializable format"""
        clean_data = {}
        
        for ticker, data in market_data.items():
            clean_data[ticker] = {
                "stock_data": {},
                "news": data.get("news", [])
            }
            
            stock_data = data.get("stock_data", {})
            
            # Copy non-history fields
            for key, value in stock_data.items():
                if key != "history":
                    clean_data[ticker]["stock_data"][key] = value
            
            # Convert history DataFrame timestamps to strings
            if "history" in stock_data and stock_data["history"]:
                history_dict = stock_data["history"]
                clean_history = {}
                
                for key, values in history_dict.items():
                    clean_history[key] = {}
                    for timestamp, value in values.items():
                        # Convert pandas Timestamp to string
                        if isinstance(timestamp, pd.Timestamp):
                            date_str = timestamp.strftime("%Y-%m-%d")
                        else:
                            date_str = str(timestamp)
                        clean_history[key][date_str] = float(value) if pd.notna(value) else None
                
                clean_data[ticker]["stock_data"]["history"] = clean_history
        
        return clean_data
    
    def analyze_data(self, market_data, user_query):
        """Analyze market data using Groq LLM"""
        # Prepare clean context from market data
        clean_data = self._prepare_context(market_data)
        context = json.dumps(clean_data, indent=2, default=str)
        
        prompt = f"""You are a financial analyst. Analyze the following market data and provide insights based on the user's query.

User Query: {user_query}

Market Data:
{context}

Provide a detailed analysis including:
1. Price trends and movements
2. Volume analysis
3. News sentiment
4. Key insights
5. Risk factors
6. Recommendation (Buy/Hold/Sell)

Format your response in a clear, structured manner."""

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are an expert financial analyst providing market insights."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                temperature=0.3,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"Analysis error: {str(e)}"
