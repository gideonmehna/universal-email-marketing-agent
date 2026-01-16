"""Opens Tracker - Tracks email opens using tracking pixels"""
import logging
logger = logging.getLogger(__name__)

class OpensTracker:
    def __init__(self, config):
        self.config = config.get('tracking', {})
        self.pixel_enabled = self.config.get('pixel', {}).get('enabled', False)
        logger.info("Opens tracker initialized")
    
    def generate_tracking_pixel(self, email_id: str) -> str:
        """Generate tracking pixel URL"""
        if not self.pixel_enabled:
            return ""
        domain = self.config.get('pixel', {}).get('domain', '')
        return f"https://{domain}/track/open/{email_id}"
    
    def record_open(self, email_id: str) -> None:
        """Record email open"""
        logger.info(f"Email opened: {email_id}")

