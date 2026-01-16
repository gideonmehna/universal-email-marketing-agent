"""
Human Input Handler
Legacy module - functionality moved to core/human_loop.py
This module exists for backward compatibility
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# Import from core module
try:
    from core.human_loop import HumanLoopHandler
except ImportError:
    HumanLoopHandler = None
    logger.warning("HumanLoopHandler not available")


class HumanInputHandler:
    """
    Wrapper for HumanLoopHandler (for backward compatibility)
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize human input handler
        
        Args:
            config: Campaign configuration
        """
        if HumanLoopHandler:
            self.handler = HumanLoopHandler(config)
        else:
            self.handler = None
            logger.warning("Human input handler not available")
    
    def request_input(self, contact: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Request human input for email generation
        
        Args:
            contact: Contact information
            context: Request context
            
        Returns:
            Email dict or None
        """
        if self.handler:
            return self.handler.request_email_generation(contact, context)
        return None

