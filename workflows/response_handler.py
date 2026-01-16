"""Response Handler - Handle email replies"""
import logging
logger = logging.getLogger(__name__)

class ResponseHandler:
    def __init__(self, config):
        self.config = config
        logger.info("Response handler initialized")
    
    def handle_reply(self, email: str, reply: str) -> None:
        """Handle an email reply"""
        logger.info(f"Reply received from {email}")

