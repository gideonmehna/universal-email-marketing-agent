"""Review Queue - Queue for human review"""
import logging
logger = logging.getLogger(__name__)

class ReviewQueue:
    def __init__(self, config):
        self.config = config
        logger.info("Review queue initialized")
    
    def add_to_queue(self, email: dict) -> None:
        """Add email to review queue"""
        pass

