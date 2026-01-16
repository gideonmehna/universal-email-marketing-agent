"""Clicks Tracker - Tracks link clicks"""
import logging
logger = logging.getLogger(__name__)

class ClicksTracker:
    def __init__(self, config):
        self.config = config.get('tracking', {})
        logger.info("Clicks tracker initialized")
    
    def track_link(self, original_url: str, email_id: str) -> str:
        """Generate tracked link URL"""
        domain = self.config.get('links', {}).get('domain', '')
        return f"https://{domain}/track/click/{email_id}?url={original_url}"
    
    def record_click(self, email_id: str, url: str) -> None:
        """Record link click"""
        logger.info(f"Link clicked: {url} in email {email_id}")

