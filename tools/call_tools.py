from twilio.rest import Client
import os

def make_alert_call(ticker, current_price, target_price, alert_type, phone_number=None):
    """Make a voice call alert using Twilio"""
    try:
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        twilio_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not all([account_sid, auth_token, twilio_number]):
            return {"status": "error", "message": "Twilio credentials not configured"}
        
        if not phone_number:
            phone_number = os.getenv("USER_PHONE_NUMBER")
        
        if not phone_number:
            return {"status": "error", "message": "Phone number not provided"}
        
        client = Client(account_sid, auth_token)
        
        # Create TwiML message for voice call
        message = f"""
        <Response>
            <Say voice="alice">
                Alert! Price alert triggered for {ticker}.
                Current price is {current_price} rupees.
                Your target was {target_price} rupees {alert_type}.
                Check your email for detailed analysis and recommendations.
            </Say>
            <Pause length="1"/>
            <Say voice="alice">
                This is an automated alert from your Smart Trading Dashboard.
            </Say>
        </Response>
        """
        
        # Make the call
        call = client.calls.create(
            twiml=message,
            to=phone_number,
            from_=twilio_number
        )
        
        return {
            "status": "success",
            "call_sid": call.sid,
            "message": f"Call initiated to {phone_number}"
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

def make_custom_call(phone_number, message_text):
    """Make a custom voice call with any message"""
    try:
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        twilio_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not all([account_sid, auth_token, twilio_number]):
            return {"status": "error", "message": "Twilio credentials not configured"}
        
        client = Client(account_sid, auth_token)
        
        twiml = f"""
        <Response>
            <Say voice="alice">{message_text}</Say>
        </Response>
        """
        
        call = client.calls.create(
            twiml=twiml,
            to=phone_number,
            from_=twilio_number
        )
        
        return {
            "status": "success",
            "call_sid": call.sid,
            "message": f"Call initiated to {phone_number}"
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

def send_sms_alert(ticker, current_price, target_price, phone_number=None):
    """Send SMS alert as backup"""
    try:
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        twilio_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not phone_number:
            phone_number = os.getenv("USER_PHONE_NUMBER")
        
        if not all([account_sid, auth_token, twilio_number, phone_number]):
            return {"status": "error", "message": "Configuration incomplete"}
        
        client = Client(account_sid, auth_token)
        
        message = client.messages.create(
            body=f"🚨 ALERT: {ticker} reached ₹{current_price:.2f} (Target: ₹{target_price}). Check email for details.",
            from_=twilio_number,
            to=phone_number
        )
        
        return {
            "status": "success",
            "message_sid": message.sid,
            "message": f"SMS sent to {phone_number}"
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
