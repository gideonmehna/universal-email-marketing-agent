"""
Delivery Monitor
Monitors email deliverability
"""

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class DeliveryMonitor:
    """
    Monitors email deliverability metrics
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize delivery monitor
        
        Args:
            config: Campaign configuration
        """
        self.config = config
        self.delivery_stats = {
            'delivered': 0,
            'bounced': 0,
            'deferred': 0,
            'failed': 0
        }
        
        logger.info("Delivery monitor initialized")
    
    def record_delivery(self, status: str) -> None:
        """
        Record delivery status
        
        Args:
            status: Delivery status ('delivered', 'bounced', 'deferred', 'failed')
        """
        if status in self.delivery_stats:
            self.delivery_stats[status] += 1
            logger.debug(f"Delivery status recorded: {status}")
    
    def get_deliverability_rate(self) -> float:
        """
        Calculate deliverability rate
        
        Returns:
            Deliverability rate (0.0 to 1.0)
        """
        total = sum(self.delivery_stats.values())
        if total == 0:
            return 0.0
        
        delivered = self.delivery_stats['delivered']
        return delivered / total
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get delivery statistics
        
        Returns:
            Statistics dictionary
        """
        total = sum(self.delivery_stats.values())
        return {
            'total': total,
            'delivered': self.delivery_stats['delivered'],
            'bounced': self.delivery_stats['bounced'],
            'deferred': self.delivery_stats['deferred'],
            'failed': self.delivery_stats['failed'],
            'deliverability_rate': self.get_deliverability_rate()
        }

