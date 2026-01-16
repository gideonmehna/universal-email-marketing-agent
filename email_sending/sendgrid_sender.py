"""
SendGrid Sender
Sends emails via SendGrid API
"""

import os
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class SendGridSender:
    """
    Sends emails using SendGrid API
    """
    
    def __init__(self, sending_config: Dict[str, Any]):
        """
        Initialize SendGrid sender
        
        Args:
            sending_config: Sending configuration dictionary
        """
        self.config = sending_config.get('sendgrid', {})
        self.api_key = os.getenv('SENDGRID_API_KEY', self.config.get('api_key', ''))
        self.from_email = self.config.get('from_email', '')
        self.from_name = self.config.get('from_name', '')
        
        self.client = None
        self._initialize_sendgrid()
    
    def _initialize_sendgrid(self) -> None:
        """Initialize SendGrid client"""
        try:
            import sendgrid
            from sendgrid.helpers.mail import Mail
            
            if not self.api_key:
                logger.error("SendGrid API key not found")
                return
            
            self.client = sendgrid.SendGridAPIClient(api_key=self.api_key)
            logger.info("SendGrid client initialized successfully")
            
        except ImportError:
            logger.error("sendgrid library not installed")
        except Exception as e:
            logger.error(f"Failed to initialize SendGrid: {e}")
    
    def send(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_name: Optional[str] = None,
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send email via SendGrid API
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            from_name: Sender name (optional)
            from_email: Sender email (optional)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.client:
            logger.error("SendGrid client not initialized")
            return False
        
        try:
            from sendgrid.helpers.mail import Mail
            
            from_name = from_name or self.from_name
            from_email = from_email or self.from_email
            
            message = Mail(
                from_email=(from_email, from_name),
                to_emails=to_email,
                subject=subject,
                plain_text_content=body
            )
            
            response = self.client.send(message)
            
            if response.status_code in [200, 201, 202]:
                logger.info(f"Email sent via SendGrid to {to_email}")
                return True
            else:
                logger.error(f"SendGrid returned status {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send email via SendGrid to {to_email}: {e}")
            return False

