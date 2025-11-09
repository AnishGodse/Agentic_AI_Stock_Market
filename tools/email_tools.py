import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import os

def send_email_with_charts(recipient_email, subject, html_content, chart_files):
    """Send email via Gmail SMTP with embedded chart images"""
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    
    # Create message container - use 'related' for inline images
    msg = MIMEMultipart("related")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = recipient_email
    
    # Create alternative part for HTML
    msg_alternative = MIMEMultipart("alternative")
    msg.attach(msg_alternative)
    
    # Attach HTML content
    html_part = MIMEText(html_content, "html", "utf-8")
    msg_alternative.attach(html_part)
    
    # Attach chart images with Content-ID
    for ticker, filepath in chart_files.items():
        try:
            if os.path.exists(filepath):
                with open(filepath, 'rb') as img_file:
                    img_data = img_file.read()
                    img = MIMEImage(img_data, name=f'{ticker}_chart.png')
                    img.add_header('Content-ID', f'<{ticker}_chart>')
                    img.add_header('Content-Disposition', 'inline', filename=f'{ticker}_chart.png')
                    msg.attach(img)
                    print(f"✓ Attached chart for {ticker}")
            else:
                print(f"✗ Chart file not found: {filepath}")
        except Exception as e:
            print(f"✗ Error attaching chart for {ticker}: {str(e)}")
    
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        return {"status": "success", "message": "Email sent successfully with charts"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def send_email(recipient_email, subject, html_content):
    """Send simple email via Gmail SMTP (backward compatibility)"""
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = recipient_email
    
    html_part = MIMEText(html_content, "html")
    msg.attach(html_part)
    
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        return {"status": "success", "message": "Email sent successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
