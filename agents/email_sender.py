from tools.email_tools import send_email_with_charts

class EmailSenderAgent:
    def __init__(self):
        self.name = "Email Sender Agent"
    
    def send_report(self, recipient_email, report_html, chart_files, subject="Market Monitoring Report"):
        """Send the generated report via email with embedded charts"""
        print(f"Sending report to {recipient_email}...")
        result = send_email_with_charts(recipient_email, subject, report_html, chart_files)
        return result
