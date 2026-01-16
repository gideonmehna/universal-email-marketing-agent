"""Google Sheets Logger - Log to Sheets"""
import logging
logger = logging.getLogger(__name__)

class GoogleSheetsLogger:
    def __init__(self, config):
        self.config = config
        logger.info("Google Sheets logger initialized")
    
    def log_email(self, email_data: dict) -> None:
        """Log email to Google Sheets"""
        pass

