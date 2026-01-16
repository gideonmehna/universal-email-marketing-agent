"""
Gmail Sender
Sends emails via Gmail API
"""

import os
from typing import Dict, Any, Optional
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64

logger = logging.getLogger(__name__)


class GmailSender:
    """
    Sends emails using Gmail API
    """
    
    def __init__(self, sending_config: Dict[str, Any]):
        """
        Initialize Gmail sender
        
        Args:
            sending_config: Sending configuration dictionary
        """
        self.config = sending_config.get('gmail', {})
        self.credentials_file = self.config.get('credentials_file', 'credentials/gmail_oauth.json')
        self.from_email = self.config.get('from_email', '')
        self.from_name = self.config.get('from_name', '')
        
        self.service = None
        self._initialize_gmail()
    
    def _initialize_gmail(self) -> None:
        """Initialize Gmail API service"""
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            import pickle
            
            SCOPES = ['https://www.googleapis.com/auth/gmail.send']
            
            creds = None
            token_file = 'credentials/gmail_token.pickle'
            
            # Load existing token
            if os.path.exists(token_file):
                with open(token_file, 'rb') as token:
                    creds = pickle.load(token)
            
            # If no valid credentials, get new ones
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_file):
                        logger.error(f"Gmail credentials file not found: {self.credentials_file}")
                        return
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                
                # Save credentials
                os.makedirs('credentials', exist_ok=True)
                with open(token_file, 'wb') as token:
                    pickle.dump(creds, token)
            
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info("Gmail API initialized successfully")
            
        except ImportError:
            logger.error("Google API libraries not installed")
        except Exception as e:
            logger.error(f"Failed to initialize Gmail API: {e}")
    
    def send(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_name: Optional[str] = None,
        from_email: Optional[str] = None
    ) -> bool:
        """
        Send email via Gmail API
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            from_name: Sender name (optional)
            from_email: Sender email (optional)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.service:
            logger.error("Gmail service not initialized")
            return False
        
        try:
            from_name = from_name or self.from_name
            from_email = from_email or self.from_email
            
            # Create message
            message = MIMEMultipart()
            message['to'] = to_email
            message['from'] = f"{from_name} <{from_email}>"
            message['subject'] = subject
            
            # Add body
            message.attach(MIMEText(body, 'plain'))
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(
                message.as_bytes()
            ).decode('utf-8')
            
            # Send message
            send_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            logger.info(f"Email sent via Gmail to {to_email}, message ID: {send_message.get('id')}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email via Gmail to {to_email}: {e}")
            return False

