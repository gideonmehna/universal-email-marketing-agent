"""
SMTP Sender
Sends emails via generic SMTP server
"""

import os
from typing import Dict, Any, Optional
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib

logger = logging.getLogger(__name__)


class SMTPSender:
    """
    Sends emails using SMTP
    """
    
    def __init__(self, sending_config: Dict[str, Any]):
        """
        Initialize SMTP sender
        
        Args:
            sending_config: Sending configuration dictionary
        """
        self.config = sending_config.get('smtp', {})
        self.host = self.config.get('host', '')
        self.port = self.config.get('port', 587)
        self.use_tls = self.config.get('use_tls', True)
        self.username = self._resolve_env_var(self.config.get('username', ''))
        self.password = self._resolve_env_var(self.config.get('password', ''))
        self.from_email = self.config.get('from_email', self.username)
        self.from_name = self.config.get('from_name', '')
        
        logger.info(f"SMTP sender initialized: {self.host}:{self.port}")
    
    def _resolve_env_var(self, value: str) -> str:
        """
        Resolve environment variable references like ${ENV:VAR_NAME}
        
        Args:
            value: String that may contain ${ENV:VAR_NAME}
            
        Returns:
            Resolved value
        """
        if value.startswith('${ENV:') and value.endswith('}'):
            var_name = value[7:-1]  # Extract variable name
            return os.getenv(var_name, '')
        return value
    
    def send(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_name: Optional[str] = None,
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send email via SMTP
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            from_name: Sender name (optional)
            from_email: Sender email (optional)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.host or not self.username or not self.password:
            logger.error("SMTP configuration incomplete")
            return False
        
        try:
            from_name = from_name or self.from_name
            from_email = from_email or self.from_email
            
            # Create message
            message = MIMEMultipart()
            message['To'] = to_email
            message['From'] = f"{from_name} <{from_email}>" if from_name else from_email
            message['Subject'] = subject
            
            # Add body
            message.attach(MIMEText(body, 'plain'))
            
            # Connect and send
            with smtplib.SMTP(self.host, self.port) as server:
                if self.use_tls:
                    server.starttls()
                
                server.login(self.username, self.password)
                server.send_message(message)
            
            logger.info(f"Email sent via SMTP to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email via SMTP to {to_email}: {e}")
            return False

