"""
SMS Service for Gatebite - OTP and notifications
Supports multiple providers: Twilio, MSG91, etc.
"""
import os
import logging
import random
import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SMSService:
    """SMS service with multiple provider support for OTP"""
    
    def __init__(self, app=None):
        self.app = app
        self.provider = os.getenv('SMS_PROVIDER', 'twilio').lower()
        
        # Twilio settings
        self.twilio_account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_phone_number = os.getenv('TWILIO_PHONE_NUMBER')
        
        # MSG91 settings
        self.msg91_auth_key = os.getenv('MSG91_AUTH_KEY')
        self.msg91_sender_id = os.getenv('MSG91_SENDER_ID', 'GBTBTE')
        self.msg91_template_id = os.getenv('MSG91_TEMPLATE_ID')
        
        # Rate limiting (in-memory, use Redis in production)
        self._rate_limits: Dict[str, list] = {}
        self.max_otp_per_hour = 5
        self.max_otp_per_day = 10
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        self.app = app
        if not hasattr(app, 'extensions'):
            app.extensions = {}
        app.extensions['sms_service'] = self
    
    def _check_rate_limit(self, phone: str) -> tuple[bool, str]:
        """Check if phone number has exceeded rate limits"""
        now = datetime.now()
        hour_ago = now - timedelta(hours=1)
        day_ago = now - timedelta(days=1)
        
        if phone not in self._rate_limits:
            self._rate_limits[phone] = []
        
        # Clean old entries
        self._rate_limits[phone] = [
            ts for ts in self._rate_limits[phone] 
            if ts > day_ago
        ]
        
        recent_hour = [ts for ts in self._rate_limits[phone] if ts > hour_ago]
        
        if len(recent_hour) >= self.max_otp_per_hour:
            return False, f"Too many OTP requests. Try again in an hour."
        if len(self._rate_limits[phone]) >= self.max_otp_per_day:
            return False, f"Daily OTP limit reached. Try again tomorrow."
        
        return True, ""
    
    def _record_otp_sent(self, phone: str):
        """Record OTP sent for rate limiting"""
        if phone not in self._rate_limits:
            self._rate_limits[phone] = []
        self._rate_limits[phone].append(datetime.now())
    
    def generate_otp(self, length: int = 6) -> str:
        """Generate a numeric OTP"""
        return ''.join(str(random.randint(0, 9)) for _ in range(length))
    
    def _send_twilio(self, to_phone: str, message: str) -> bool:
        """Send SMS via Twilio"""
        try:
            from twilio.rest import Client
            
            client = Client(self.twilio_account_sid, self.twilio_auth_token)
            message = client.messages.create(
                body=message,
                from_=self.twilio_phone_number,
                to=to_phone
            )
            logger.info(f"SMS sent via Twilio to {to_phone}: {message.sid}")
            return True
        except Exception as e:
            logger.error(f"Twilio SMS failed: {e}")
            return False
    
    def _send_msg91(self, to_phone: str, message: str) -> bool:
        """Send SMS via MSG91"""
        try:
            import requests
            
            # Format phone for MSG91 (91XXXXXXXXXX)
            if not to_phone.startswith('91'):
                to_phone = '91' + to_phone[-10:]
            
            url = "https://control.msg91.com/api/v5/flow/"
            headers = {
                "authkey": self.msg91_auth_key,
                "content-type": "application/json"
            }
            
            # Extract OTP from message if using template
            otp = ''.join(filter(str.isdigit, message))[-6:]
            
            payload = {
                "template_id": self.msg91_template_id,
                "short_url": "0",
                "realTimeResponse": "1",
                "recipients": [{
                    "mobiles": to_phone,
                    "var1": otp,
                    "var2": "gatebite"
                }]
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"SMS sent via MSG91 to {to_phone}")
                return True
            else:
                logger.error(f"MSG91 error: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            logger.error(f"MSG91 SMS failed: {e}")
            return False
    
    def _send_console(self, to_phone: str, message: str) -> bool:
        """Log SMS in development mode"""
        if self.app and self.app.debug:
            logger.info(f"[DEV MODE] SMS to {to_phone}: {message}")
        return True
    
    def send(self, to_phone: str, message: str) -> bool:
        """Send SMS using configured provider"""
        if self.provider == 'twilio' and self.twilio_account_sid and self.twilio_auth_token:
            return self._send_twilio(to_phone, message)
        elif self.provider == 'msg91' and self.msg91_auth_key:
            return self._send_msg91(to_phone, message)
        else:
            return self._send_console(to_phone, message)
    
    def send_otp(self, phone: str, otp: str = None) -> tuple[bool, str, str]:
        """
        Send OTP to phone number
        Returns: (success, message, otp)
        """
        # Normalize phone
        phone_digits = ''.join(ch for ch in str(phone) if ch.isdigit())
        if len(phone_digits) == 12 and phone_digits.startswith('91'):
            phone_digits = phone_digits[2:]
        elif len(phone_digits) == 11 and phone_digits.startswith('0'):
            phone_digits = phone_digits[1:]
        
        if len(phone_digits) != 10:
            return False, "Invalid phone number. Please enter a valid 10-digit number.", ""
        
        # Check rate limit
        allowed, msg = self._check_rate_limit(phone_digits)
        if not allowed:
            return False, msg, ""
        
        # Generate OTP if not provided
        if not otp:
            otp = self.generate_otp()
        
        # Format phone for sending (with country code)
        formatted_phone = f"+91{phone_digits}"
        
        message = f"Your gatebite verification code is: {otp}. Valid for 10 minutes. Do not share with anyone."
        
        success = self.send(formatted_phone, message)
        
        if success:
            self._record_otp_sent(phone_digits)
            return True, "OTP sent successfully", otp
        else:
            return False, "Failed to send OTP. Please try again.", ""
    
    def verify_otp(self, phone: str, otp: str, stored_otp: str, expires_at: datetime) -> tuple[bool, str]:
        """
        Verify OTP
        Returns: (success, message)
        """
        if not otp or not stored_otp:
            return False, "Invalid OTP"
        
        if datetime.now() > expires_at:
            return False, "OTP has expired. Please request a new one."
        
        if otp != stored_otp:
            return False, "Invalid OTP. Please try again."
        
        return True, "OTP verified successfully"


# Global instance
sms_service = SMSService()


def get_sms_service() -> SMSService:
    return sms_service