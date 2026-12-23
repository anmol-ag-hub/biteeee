"""
Email Service for Gatebite
Simplified: SendGrid (production) + Console logging (dev)
Original SMTP/Twilio code preserved below (commented) for future use
"""
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class EmailService:
    """Email service - SendGrid (prod) + Console (dev)"""

    def __init__(self, app=None):
        self.app = app
        self.from_email = os.getenv('EMAIL_FROM', 'noreply@gatebite.com')
        self.from_name = os.getenv('EMAIL_FROM_NAME', 'gatebite')
        
        # SendGrid (production)
        self.sendgrid_api_key = os.getenv('SENDGRID_API_KEY')
        self.sendgrid_from_email = os.getenv('SENDGRID_FROM_EMAIL', self.from_email)
        
        # Dev mode detection
        self.is_dev = not self.sendgrid_api_key or os.getenv('FORCE_HTTPS', 'false').lower() not in ('1', 'true', 'yes')
        
        if app:
            self.init_app(app)

    def init_app(self, app):
        self.app = app
        if not hasattr(app, 'extensions'):
            app.extensions = {}
        app.extensions['email_service'] = self

    def _send_sendgrid(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
        """Send email via SendGrid"""
        try:
            import sendgrid
            from sendgrid.helpers.mail import Mail, Email, To, Content
            
            sg = sendgrid.SendGridAPIClient(api_key=self.sendgrid_api_key)
            
            from_email = Email(self.sendgrid_from_email, self.from_name)
            to_email_obj = To(to_email)
            content = Content("text/html", html_content)
            
            mail = Mail(from_email, to_email_obj, subject, content)
            if text_content:
                mail.add_content(Content("text/plain", text_content))
            
            response = sg.client.mail.send.post(request_body=mail.get())
            
            if 200 <= response.status_code < 300:
                logger.info(f"Email sent via SendGrid to {to_email}")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code} - {response.body}")
                return False
        except Exception as e:
            logger.error(f"SendGrid email failed: {e}")
            return False

    def _log_console(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
        """Log email to console (dev mode)"""
        logger.info(f"\n{'='*60}")
        logger.info(f"[DEV MODE] EMAIL SENT")
        logger.info(f"To: {to_email}")
        logger.info(f"Subject: {subject}")
        logger.info(f"Text: {text_content[:200] if text_content else 'N/A'}...")
        logger.info(f"HTML: {html_content[:200]}...")
        logger.info(f"{'='*60}\n")
        return True

    def send(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
        """Send email using best available method"""
        if self.is_dev:
            return self._log_console(to_email, subject, html_content, text_content)
        
        if self.sendgrid_api_key:
            return self._send_sendgrid(to_email, subject, html_content, text_content)
        
        # Fallback to console if somehow no provider configured
        logger.warning("No email provider configured, falling back to console")
        return self._log_console(to_email, subject, html_content, text_content)

    # ==================== TEMPLATE METHODS ====================

    def send_verification_email(self, user, verification_url: str) -> bool:
        """Send email verification link"""
        subject = "Verify your gatebite account"
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
        </head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Display', Inter, system-ui, sans-serif; background: #F5F5F7; margin: 0; padding: 20px;">
            <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.08);">
                <div style="background: linear-gradient(135deg, #E23744 0%, #C82A36 100%); padding: 32px 24px; text-align: center;">
                    <div style="width: 56px; height: 56px; margin: 0 auto 16px; background: white; border-radius: 14px; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 16px rgba(0,0,0,0.15);">
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#E23744" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                            <path d="m16 2-2.3 2.3a3 3 0 0 0 0 4.2l1.8 1.8a3 3 0 0 0 4.2 0L22 8"/>
                            <path d="M15 15 3.3 3.3a4.2 4.2 0 0 0 0 6l7.3 7.3c.7.7 2 .7 2.8 0L15 15Zm0 0 7 7"/>
                            <path d="m2.1 21.8 6.4-6.3"/><path d="m19 5-7 7"/>
                        </svg>
                    </div>
                    <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 800; font-style: italic;">gatebite</h1>
                </div>
                <div style="padding: 32px 24px;">
                    <h2 style="color: #1D1D1F; margin: 0 0 12px; font-size: 22px; font-weight: 700;">Verify your email</h2>
                    <p style="color: #6E6E73; margin: 0 0 24px; font-size: 15px; line-height: 1.6;">Hi {user.name},</p>
                    <p style="color: #6E6E73; margin: 0 0 24px; font-size: 15px; line-height: 1.6;">Thanks for signing up! Please verify your email address to activate your account and start ordering.</p>
                    <div style="text-align: center; margin: 32px 0;">
                        <a href="{verification_url}" style="display: inline-block; background: linear-gradient(180deg, #E83F4C 0%, #DA2E3B 100%); color: white; padding: 14px 32px; border-radius: 12px; text-decoration: none; font-weight: 600; font-size: 16px; box-shadow: 0 4px 16px rgba(226,55,68,0.3);">Verify Email</a>
                    </div>
                    <p style="color: #98989D; font-size: 13px; line-height: 1.5; margin: 0;">This link expires in 24 hours. If you didn't create an account, you can safely ignore this email.</p>
                    <hr style="border: none; border-top: 1px solid #E8E8E8; margin: 24px 0;">
                    <p style="color: #98989D; font-size: 12px; margin: 0;">If the button doesn't work, copy this link:<br><a href="{verification_url}" style="color: #E23744; word-break: break-all;">{verification_url}</a></p>
                </div>
                <div style="background: #F5F5F7; padding: 16px 24px; text-align: center; border-top: 1px solid #E8E8E8;">
                    <p style="color: #98989D; font-size: 12px; margin: 0;">© 2026 gatebite. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        text = f"""
        Hi {user.name},
        
        Thanks for signing up for gatebite! Please verify your email address to activate your account.
        
        Verification link: {verification_url}
        
        This link expires in 24 hours.
        
        If you didn't create an account, you can safely ignore this email.
        
        © 2026 gatebite
        """
        return self.send(user.identifier, subject, html, text)

    def send_password_reset_email(self, user, reset_url: str) -> bool:
        """Send password reset link"""
        subject = "Reset your gatebite password"
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
        </head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Display', Inter, system-ui, sans-serif; background: #F5F5F7; margin: 0; padding: 20px;">
            <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.08);">
                <div style="background: linear-gradient(135deg, #E23744 0%, #C82A36 100%); padding: 32px 24px; text-align: center;">
                    <div style="width: 56px; height: 56px; margin: 0 auto 16px; background: white; border-radius: 14px; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 16px rgba(0,0,0,0.15);">
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#E23744" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                            <path d="m16 2-2.3 2.3a3 3 0 0 0 0 4.2l1.8 1.8a3 3 0 0 0 4.2 0L22 8"/>
                            <path d="M15 15 3.3 3.3a4.2 4.2 0 0 0 0 6l7.3 7.3c.7.7 2 .7 2.8 0L15 15Zm0 0 7 7"/>
                            <path d="m2.1 21.8 6.4-6.3"/><path d="m19 5-7 7"/>
                        </svg>
                    </div>
                    <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 800; font-style: italic;">gatebite</h1>
                </div>
                <div style="padding: 32px 24px;">
                    <h2 style="color: #1D1D1F; margin: 0 0 12px; font-size: 22px; font-weight: 700;">Reset your password</h2>
                    <p style="color: #6E6E73; margin: 0 0 24px; font-size: 15px; line-height: 1.6;">Hi {user.name},</p>
                    <p style="color: #6E6E73; margin: 0 0 24px; font-size: 15px; line-height: 1.6;">You requested to reset your password. Click the button below to create a new password.</p>
                    <div style="text-align: center; margin: 32px 0;">
                        <a href="{reset_url}" style="display: inline-block; background: linear-gradient(180deg, #E83F4C 0%, #DA2E3B 100%); color: white; padding: 14px 32px; border-radius: 12px; text-decoration: none; font-weight: 600; font-size: 16px; box-shadow: 0 4px 16px rgba(226,55,68,0.3);">Reset Password</a>
                    </div>
                    <p style="color: #98989D; font-size: 13px; line-height: 1.5; margin: 0;">This link expires in 1 hour. If you didn't request this, please ignore this email and your password will remain unchanged.</p>
                    <hr style="border: none; border-top: 1px solid #E8E8E8; margin: 24px 0;">
                    <p style="color: #98989D; font-size: 12px; margin: 0;">If the button doesn't work, copy this link:<br><a href="{reset_url}" style="color: #E23744; word-break: break-all;">{reset_url}</a></p>
                </div>
                <div style="background: #F5F5F7; padding: 16px 24px; text-align: center; border-top: 1px solid #E8E8E8;">
                    <p style="color: #98989D; font-size: 12px; margin: 0;">© 2026 gatebite. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        text = f"""
        Hi {user.name},
        
        You requested to reset your gatebite password. Click the link below to create a new password:
        
        Reset link: {reset_url}
        
        This link expires in 1 hour. If you didn't request this, please ignore this email.
        
        © 2026 gatebite
        """
        return self.send(user.identifier, subject, html, text)

    def send_order_confirmation_email(self, user, order) -> bool:
        """Send order confirmation email"""
        subject = f"Order confirmed - {order.order_number}"
        items_html = ""
        for item in order.items:
            items_html += f"""
            <tr style="border-bottom: 1px solid #E8E8E8;">
                <td style="padding: 12px 8px; color: #1D1D1F; font-size: 14px;">{item.name}</td>
                <td style="padding: 12px 8px; color: #6E6E73; font-size: 14px; text-align: center;">{item.qty}</td>
                <td style="padding: 12px 8px; color: #6E6E73; font-size: 14px; text-align: right;">₹{item.price}</td>
                <td style="padding: 12px 8px; color: #1D1D1F; font-size: 14px; font-weight: 600; text-align: right;">₹{item.price * item.qty}</td>
            </tr>
            """
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
        </head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Display', Inter, system-ui, sans-serif; background: #F5F5F7; margin: 0; padding: 20px;">
            <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.08);">
                <div style="background: linear-gradient(135deg, #E23744 0%, #C82A36 100%); padding: 32px 24px; text-align: center;">
                    <div style="width: 56px; height: 56px; margin: 0 auto 16px; background: white; border-radius: 14px; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 16px rgba(0,0,0,0.15);">
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#E23744" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                            <path d="m16 2-2.3 2.3a3 3 0 0 0 0 4.2l1.8 1.8a3 3 0 0 0 4.2 0L22 8"/>
                            <path d="M15 15 3.3 3.3a4.2 4.2 0 0 0 0 6l7.3 7.3c.7.7 2 .7 2.8 0L15 15Zm0 0 7 7"/>
                            <path d="m2.1 21.8 6.4-6.3"/><path d="m19 5-7 7"/>
                        </svg>
                    </div>
                    <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 800; font-style: italic;">gatebite</h1>
                </div>
                <div style="padding: 32px 24px;">
                    <div style="background: #EDF7F0; border-radius: 12px; padding: 16px; text-align: center; margin-bottom: 24px;">
                        <div style="width: 40px; height: 40px; margin: 0 auto 8px; background: #1F7A3E; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M20 6 9 17l-5-5"/>
                            </svg>
                        </div>
                        <h2 style="color: #1F7A3E; margin: 0; font-size: 20px; font-weight: 700;">Order Confirmed!</h2>
                    </div>
                    <p style="color: #6E6E73; margin: 0 0 8px; font-size: 15px;">Hi {user.name},</p>
                    <p style="color: #6E6E73; margin: 0 0 24px; font-size: 15px; line-height: 1.6;">Your order has been placed successfully. The shop will review and accept it shortly.</p>
                    
                    <div style="background: #F5F5F7; border-radius: 12px; padding: 16px; margin-bottom: 24px;">
                        <p style="color: #6E6E73; margin: 0 0 4px; font-size: 13px;"><strong>Order:</strong> {order.order_number}</p>
                        <p style="color: #6E6E73; margin: 0 0 4px; font-size: 13px;"><strong>Shop:</strong> {order.shop.name if order.shop else 'Food Shop'}</p>
                        <p style="color: #6E6E73; margin: 0 0 4px; font-size: 13px;"><strong>Date:</strong> {order.created_at.strftime('%d %b %Y, %I:%M %p')}</p>
                        <p style="color: #6E6E73; margin: 0; font-size: 13px;"><strong>Status:</strong> <span style="color: #E23744; font-weight: 600;">{order.status}</span></p>
                    </div>
                    
                    <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px;">
                        <thead>
                            <tr style="border-bottom: 2px solid #E8E8E8;">
                                <th style="padding: 12px 8px; color: #6E6E73; font-size: 12px; font-weight: 600; text-align: left;">Item</th>
                                <th style="padding: 12px 8px; color: #6E6E73; font-size: 12px; font-weight: 600; text-align: center;">Qty</th>
                                <th style="padding: 12px 8px; color: #6E6E73; font-size: 12px; font-weight: 600; text-align: right;">Rate</th>
                                <th style="padding: 12px 8px; color: #6E6E73; font-size: 12px; font-weight: 600; text-align: right;">Amount</th>
                            </tr>
                        </thead>
                        <tbody>
                            {items_html}
                        </tbody>
                    </table>
                    
                    <div style="border-top: 1px solid #E8E8E8; padding-top: 16px;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                            <span style="color: #6E6E73; font-size: 14px;">Subtotal</span>
                            <span style="color: #1D1D1F; font-size: 14px; font-weight: 600;">₹{order.subtotal}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                            <span style="color: #6E6E73; font-size: 14px;">Delivery</span>
                            <span style="color: {'#1F7A3E' if order.delivery_fee == 0 else '#1D1D1F'}; font-size: 14px; font-weight: 600;">{'Free' if order.delivery_fee == 0 else '₹' + str(order.delivery_fee)}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; border-top: 1px solid #E8E8E8; padding-top: 12px; margin-top: 8px;">
                            <span style="color: #1D1D1F; font-size: 16px; font-weight: 700;">Total</span>
                            <span style="color: #1D1D1F; font-size: 16px; font-weight: 700;">₹{order.total}</span>
                        </div>
                    </div>
                    
                    <p style="color: #98989D; font-size: 13px; line-height: 1.5; margin: 24px 0 0;">Payment: Pay directly via <strong style="color: #1D1D1F;">UPI or Cash</strong> upon delivery.</p>
                </div>
                <div style="background: #F5F5F7; padding: 16px 24px; text-align: center; border-top: 1px solid #E8E8E8;">
                    <p style="color: #98989D; font-size: 12px; margin: 0;">Track your order in the gatebite app</p>
                </div>
            </div>
        </body>
        </html>
        """
        text = f"""
        Hi {user.name},
        
        Your order {order.order_number} has been confirmed!
        
        Shop: {order.shop.name if order.shop else 'Food Shop'}
        Date: {order.created_at.strftime('%d %b %Y, %I:%M %p')}
        Status: {order.status}
        Total: ₹{order.total}
        
        Payment: Pay directly via UPI or Cash upon delivery.
        
        Track your order in the gatebite app.
        
        © 2026 gatebite
        """
        return self.send(user.identifier, subject, html, text)


# Global instance
email_service = EmailService()


def get_email_service() -> EmailService:
    return email_service


# =============================================================================
# ======================= PRESERVED: ORIGINAL SMTP/TWILIO CODE ==================
# =============================================================================
# The original multi-provider EmailService and SMSService classes are preserved
# below for future use. Uncomment and configure EMAIL_PROVIDER/TWILIO env vars
# to re-enable. Currently using simplified SendGrid + Console approach above.
#
# =============================================================================
# """
# Email Service for Gatebite
# Supports multiple providers: SMTP, SendGrid, etc.
# """
# import os
# import smtplib
# import logging
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# from typing import Optional, Dict, Any
# from datetime import datetime
#
# logger = logging.getLogger(__name__)
#
#
# class EmailService:
#     """Email service with multiple provider support"""
#     
#     def __init__(self, app=None):
#         self.app = app
#         self.provider = os.getenv('EMAIL_PROVIDER', 'smtp').lower()
#         self.from_email = os.getenv('EMAIL_FROM', 'noreply@gatebite.com')
#         self.from_name = os.getenv('EMAIL_FROM_NAME', 'gatebite')
#         
#         # SMTP settings
#         self.smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
#         self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
#         self.smtp_user = os.getenv('SMTP_USER')
#         self.smtp_password = os.getenv('SMTP_PASSWORD')
#         self.smtp_use_tls = os.getenv('SMTP_USE_TLS', 'true').lower() in ('1', 'true', 'yes')
#         
#         # SendGrid settings
#         self.sendgrid_api_key = os.getenv('SENDGRID_API_KEY')
#         self.sendgrid_from_email = os.getenv('SENDGRID_FROM_EMAIL', self.from_email)
#         
#         if app:
#             self.init_app(app)
#     
#     def init_app(self, app):
#         self.app = app
#         if not hasattr(app, 'extensions'):
#             app.extensions = {}
#         app.extensions['email_service'] = self
#     
#     def _send_smtp(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
#         """Send email via SMTP"""
#         try:
#             msg = MIMEMultipart('alternative')
#             msg['From'] = f"{self.from_name} <{self.from_email}>"
#             msg['To'] = to_email
#             msg['Subject'] = subject
#             
#             if text_content:
#                 msg.attach(MIMEText(text_content, 'plain'))
#             msg.attach(MIMEText(html_content, 'html'))
#             
#             with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
#                 if self.smtp_use_tls:
#                     server.starttls()
#                 if self.smtp_user and self.smtp_password:
#                     server.login(self.smtp_user, self.smtp_password)
#                 server.send_message(msg)
#             
#             logger.info(f"Email sent via SMTP to {to_email}")
#             return True
#         except Exception as e:
#             logger.error(f"SMTP email failed: {e}")
#             return False
#     
#     def _send_sendgrid(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
#         """Send email via SendGrid"""
#         try:
#             import sendgrid
#             from sendgrid.helpers.mail import Mail, Email, To, Content
#             
#             sg = sendgrid.SendGridAPIClient(api_key=self.sendgrid_api_key)
#             
#             from_email = Email(self.sendgrid_from_email, self.from_name)
#             to_email_obj = To(to_email)
#             content = Content("text/html", html_content)
#             
#             mail = Mail(from_email, to_email_obj, subject, content)
#             if text_content:
#                 mail.add_content(Content("text/plain", text_content))
#             
#             response = sg.client.mail.send.post(request_body=mail.get())
#             
#             if 200 <= response.status_code < 300:
#                 logger.info(f"Email sent via SendGrid to {to_email}")
#                 return True
#             else:
#                 logger.error(f"SendGrid error: {response.status_code} - {response.body}")
#                 return False
#         except Exception as e:
#             logger.error(f"SendGrid email failed: {e}")
#             return False
#     
#     def _send_console(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
#         """Log email in development mode"""
#         if self.app and self.app.debug:
#             logger.info(f"[DEV MODE] Email to {to_email}: {subject}")
#             logger.info(f"HTML: {html_content[:200]}...")
#         return True
#     
#     def send(self, to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
#         """Send email using configured provider"""
#         if self.provider == 'sendgrid' and self.sendgrid_api_key:
#             return self._send_sendgrid(to_email, subject, html_content, text_content)
#         elif self.provider == 'smtp' and self.smtp_user and self.smtp_password:
#             return self._send_smtp(to_email, subject, html_content, text_content)
#         else:
#             return self._send_console(to_email, subject, html_content, text_content)
#     
#     # Template methods...
# 
#
# # SMS Service (Twilio/MSG91)
# class SMSService:
#     ...
#
#
# # Global instances
# email_service = EmailService()
# sms_service = SMSService()
# 
# def get_email_service() -> EmailService:
#     return email_service
# 
# def get_sms_service() -> SMSService:
#     return sms_service
# """