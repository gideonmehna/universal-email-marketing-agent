"""A/B Testing - Test email variations"""
import logging
logger = logging.getLogger(__name__)

class ABTesting:
    def __init__(self, config):
        self.config = config
        logger.info("A/B testing initialized")
    
    def select_variant(self, contact: dict) -> str:
        """Select A/B test variant"""
        return 'A'

