"""
Rate Limiter
Manages email sending rate limits to respect provider limits
"""

import time
from datetime import datetime, timedelta
from typing import Dict, Any
import logging
from collections import deque

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Manages rate limits for email sending
    """
    
    def __init__(self, rate_limits_config: Dict[str, Any]):
        """
        Initialize rate limiter
        
        Args:
            rate_limits_config: Rate limits configuration dictionary
        """
        self.emails_per_day = rate_limits_config.get('emails_per_day', 50)
        self.emails_per_hour = rate_limits_config.get('emails_per_hour', 10)
        self.delay_between_emails = rate_limits_config.get('delay_between_emails', 30)  # seconds
        
        # Track sent emails
        self.sent_times: deque = deque()
        self.daily_count = 0
        self.last_reset = datetime.now().date()
        
        logger.info(
            f"Rate limiter initialized: {self.emails_per_day}/day, "
            f"{self.emails_per_hour}/hour, {self.delay_between_emails}s delay"
        )
    
    def can_send(self) -> bool:
        """
        Check if we can send an email now
        
        Returns:
            True if we can send, False if rate limit reached
        """
        now = datetime.now()
        
        # Reset daily count if new day
        if now.date() > self.last_reset:
            self.daily_count = 0
            self.last_reset = now.date()
        
        # Check daily limit
        if self.daily_count >= self.emails_per_day:
            logger.warning(f"Daily limit reached: {self.emails_per_day} emails")
            return False
        
        # Check hourly limit
        hour_ago = now - timedelta(hours=1)
        recent_sends = [t for t in self.sent_times if t > hour_ago]
        if len(recent_sends) >= self.emails_per_hour:
            logger.warning(f"Hourly limit reached: {self.emails_per_hour} emails")
            return False
        
        return True
    
    def wait_if_needed(self) -> None:
        """
        Wait if necessary to respect rate limits
        """
        # Check delay between emails
        if self.sent_times:
            last_send = self.sent_times[-1]
            elapsed = (datetime.now() - last_send).total_seconds()
            
            if elapsed < self.delay_between_emails:
                wait_time = self.delay_between_emails - elapsed
                logger.info(f"Rate limiting: waiting {wait_time:.1f} seconds")
                time.sleep(wait_time)
    
    def record_send(self) -> None:
        """
        Record that an email was sent
        """
        now = datetime.now()
        self.sent_times.append(now)
        self.daily_count += 1
        
        # Clean up old timestamps (older than 24 hours)
        day_ago = now - timedelta(hours=24)
        while self.sent_times and self.sent_times[0] < day_ago:
            self.sent_times.popleft()
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current rate limiter status
        
        Returns:
            Dictionary with current status
        """
        now = datetime.now()
        hour_ago = now - timedelta(hours=1)
        recent_sends = [t for t in self.sent_times if t > hour_ago]
        
        return {
            'daily_count': self.daily_count,
            'daily_limit': self.emails_per_day,
            'hourly_count': len(recent_sends),
            'hourly_limit': self.emails_per_hour,
            'can_send': self.can_send()
        }

