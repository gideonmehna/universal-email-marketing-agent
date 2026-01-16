"""Follow-up Handler - Auto follow-ups"""
import logging
logger = logging.getLogger(__name__)

class FollowUpHandler:
    def __init__(self, config):
        self.config = config.get('follow_up', {})
        logger.info("Follow-up handler initialized")
    
    def should_send_followup(self, contact: dict) -> bool:
        """Check if follow-up should be sent"""
        return False

