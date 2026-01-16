"""
Warmup Manager
Gradually increases sending volume for new email accounts
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class WarmupManager:
    """
    Manages gradual warmup schedule for email accounts
    """
    
    def __init__(self, warmup_config: Dict[str, Any]):
        """
        Initialize warmup manager
        
        Args:
            warmup_config: Warmup configuration dictionary
        """
        self.enabled = warmup_config.get('enabled', False)
        self.schedule = {
            'day_1': warmup_config.get('day_1', 20),
            'day_2': warmup_config.get('day_2', 30),
            'day_3': warmup_config.get('day_3', 40),
            'day_4': warmup_config.get('day_4', 50),
            'day_5_onwards': warmup_config.get('day_5_onwards', 50)
        }
        
        self.start_date: Optional[datetime] = None
        
        logger.info(f"Warmup manager initialized (enabled: {self.enabled})")
    
    def start(self) -> None:
        """Start warmup period"""
        if self.enabled:
            self.start_date = datetime.now()
            logger.info("Warmup period started")
    
    def get_daily_limit(self) -> int:
        """
        Get daily sending limit based on warmup schedule
        
        Returns:
            Maximum emails allowed today
        """
        if not self.enabled or not self.start_date:
            return self.schedule['day_5_onwards']
        
        days_elapsed = (datetime.now().date() - self.start_date.date()).days
        
        if days_elapsed == 0:
            return self.schedule['day_1']
        elif days_elapsed == 1:
            return self.schedule['day_2']
        elif days_elapsed == 2:
            return self.schedule['day_3']
        elif days_elapsed == 3:
            return self.schedule['day_4']
        else:
            return self.schedule['day_5_onwards']
    
    def is_warmup_active(self) -> bool:
        """
        Check if warmup period is still active
        
        Returns:
            True if still in warmup, False if complete
        """
        if not self.enabled or not self.start_date:
            return False
        
        days_elapsed = (datetime.now().date() - self.start_date.date()).days
        return days_elapsed < 5

