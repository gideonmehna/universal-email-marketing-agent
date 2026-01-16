"""
Progress Reporter
Reports real-time campaign progress
"""

from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ProgressReporter:
    """
    Reports campaign progress in real-time
    """
    
    def __init__(self, campaign_id: str):
        """
        Initialize progress reporter
        
        Args:
            campaign_id: Campaign identifier
        """
        self.campaign_id = campaign_id
        self.milestones = [10, 50, 100, 250, 500, 1000]
        self.reached_milestones = set()
        
        logger.info(f"Progress reporter initialized for campaign: {campaign_id}")
    
    def report(
        self,
        current: int,
        total: int,
        action: str = "Processing",
        records: Optional[int] = None
    ) -> None:
        """
        Report progress
        
        Args:
            current: Current step/item number
            total: Total steps/items
            action: Current action description
            records: Optional number of records processed
        """
        percentage = (current / total * 100) if total > 0 else 0
        
        # Check for milestones
        if records is not None:
            for milestone in self.milestones:
                if records >= milestone and milestone not in self.reached_milestones:
                    self.reached_milestones.add(milestone)
                    logger.info(f"🎯 Milestone reached: {milestone} records processed")
        
        # Report progress
        message = f"{action}: {current}/{total} ({percentage:.1f}%)"
        if records is not None:
            message += f" | {records} records"
        
        logger.info(message)
    
    def report_email_progress(
        self,
        sent: int,
        total: int,
        failed: int = 0
    ) -> None:
        """
        Report email sending progress
        
        Args:
            sent: Number of emails sent
            total: Total emails to send
            failed: Number of failed sends
        """
        percentage = (sent / total * 100) if total > 0 else 0
        message = f"Emails: {sent}/{total} sent ({percentage:.1f}%)"
        
        if failed > 0:
            message += f", {failed} failed"
        
        logger.info(message)

