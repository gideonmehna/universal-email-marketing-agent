"""
Health Monitor
Monitors overall system health and campaign health
"""

from typing import Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class HealthMonitor:
    """
    Monitors campaign and system health
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize health monitor
        
        Args:
            config: Campaign configuration
        """
        self.config = config.get('monitoring', {}).get('health', {})
        self.check_interval = self.config.get('check_interval_minutes', 30)
        self.alerts = self.config.get('alerts', [])
        
        self.last_check = datetime.now()
        self.health_status = 'healthy'
        self.issues = []
        
        logger.info("Health monitor initialized")
    
    def should_continue(self) -> bool:
        """
        Check if campaign should continue
        
        Returns:
            True if healthy, False if should stop
        """
        self._check_health()
        return self.health_status == 'healthy'
    
    def _check_health(self) -> None:
        """Perform health check"""
        self.issues = []
        
        # Check various health indicators
        # This is a simplified version - can be enhanced
        
        self.health_status = 'healthy'
        self.last_check = datetime.now()
    
    def checkpoint(self, metrics: Dict[str, Any]) -> None:
        """
        Record a health checkpoint
        
        Args:
            metrics: Current campaign metrics
        """
        # Check for alert conditions
        for alert in self.alerts:
            alert_type = alert.get('type', '')
            threshold = alert.get('threshold', 0)
            
            if alert_type == 'high_bounce_rate':
                bounce_rate = metrics.get('bounce_rate', 0)
                if bounce_rate > threshold:
                    self.issues.append(f"High bounce rate: {bounce_rate:.2%}")
            
            elif alert_type == 'low_open_rate':
                open_rate = metrics.get('open_rate', 1.0)
                if open_rate < threshold:
                    self.issues.append(f"Low open rate: {open_rate:.2%}")
            
            elif alert_type == 'sending_stopped':
                hours_since_last = metrics.get('hours_since_last_send', 0)
                if hours_since_last > threshold:
                    self.issues.append(f"No sends in {hours_since_last} hours")
        
        if self.issues:
            self.health_status = 'degraded'
            logger.warning(f"Health issues detected: {self.issues}")
        else:
            self.health_status = 'healthy'
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current health status
        
        Returns:
            Health status dictionary
        """
        return {
            'status': self.health_status,
            'issues': self.issues,
            'last_check': self.last_check.isoformat()
        }

