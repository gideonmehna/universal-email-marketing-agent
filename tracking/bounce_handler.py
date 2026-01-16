"""Bounce Handler - Handles bounced emails"""
import logging
logger = logging.getLogger(__name__)

class BounceHandler:
    def __init__(self, config):
        self.config = config
        logger.info("Bounce handler initialized")
    
    def handle_bounce(self, email: str, reason: str) -> None:
        """Handle a bounced email"""
        logger.warning(f"Email bounced: {email} - {reason}")

