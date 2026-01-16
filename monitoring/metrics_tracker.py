"""
Metrics Tracker
Tracks campaign success and failure metrics
"""

import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MetricsTracker:
    """
    Tracks campaign metrics
    """
    
    def __init__(self, campaign_id: str):
        """
        Initialize metrics tracker
        
        Args:
            campaign_id: Campaign identifier
        """
        self.campaign_id = campaign_id
        self.metrics_file = Path(f"logs/campaigns/{campaign_id}_metrics.json")
        self.metrics_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.metrics = self._load_metrics()
        logger.info(f"Metrics tracker initialized for campaign: {campaign_id}")
    
    def _load_metrics(self) -> Dict[str, Any]:
        """Load metrics from file"""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load metrics: {e}")
        
        return {
            'campaign_id': self.campaign_id,
            'started_at': None,
            'emails_sent': 0,
            'emails_failed': 0,
            'emails_opened': 0,
            'emails_clicked': 0,
            'replies_received': 0,
            'bounces': 0,
            'successes': [],
            'failures': []
        }
    
    def _save_metrics(self) -> None:
        """Save metrics to file"""
        try:
            with open(self.metrics_file, 'w', encoding='utf-8') as f:
                json.dump(self.metrics, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save metrics: {e}")
    
    def log_success(self, step: int, details: Dict[str, Any]) -> None:
        """
        Log a successful operation
        
        Args:
            step: Step number
            details: Success details
        """
        self.metrics['successes'].append({
            'step': step,
            'timestamp': datetime.now().isoformat(),
            'details': details
        })
        self._save_metrics()
    
    def log_failure(self, step: int, error: str, details: Dict[str, Any] = None) -> None:
        """
        Log a failed operation
        
        Args:
            step: Step number
            error: Error message
            details: Optional failure details
        """
        self.metrics['failures'].append({
            'step': step,
            'timestamp': datetime.now().isoformat(),
            'error': error,
            'details': details or {}
        })
        self._save_metrics()
    
    def record_email_sent(self) -> None:
        """Record that an email was sent"""
        self.metrics['emails_sent'] += 1
        self._save_metrics()
    
    def record_email_failed(self) -> None:
        """Record that an email failed"""
        self.metrics['emails_failed'] += 1
        self._save_metrics()
    
    def record_email_opened(self) -> None:
        """Record that an email was opened"""
        self.metrics['emails_opened'] += 1
        self._save_metrics()
    
    def record_email_clicked(self) -> None:
        """Record that a link was clicked"""
        self.metrics['emails_clicked'] += 1
        self._save_metrics()
    
    def record_reply(self) -> None:
        """Record that a reply was received"""
        self.metrics['replies_received'] += 1
        self._save_metrics()
    
    def record_bounce(self) -> None:
        """Record that an email bounced"""
        self.metrics['bounces'] += 1
        self._save_metrics()
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get current metrics
        
        Returns:
            Metrics dictionary
        """
        return self.metrics.copy()
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get metrics summary
        
        Returns:
            Summary dictionary
        """
        total = self.metrics['emails_sent'] + self.metrics['emails_failed']
        success_rate = (
            self.metrics['emails_sent'] / total
            if total > 0 else 0
        )
        
        open_rate = (
            self.metrics['emails_opened'] / self.metrics['emails_sent']
            if self.metrics['emails_sent'] > 0 else 0
        )
        
        click_rate = (
            self.metrics['emails_clicked'] / self.metrics['emails_sent']
            if self.metrics['emails_sent'] > 0 else 0
        )
        
        bounce_rate = (
            self.metrics['bounces'] / self.metrics['emails_sent']
            if self.metrics['emails_sent'] > 0 else 0
        )
        
        return {
            'total_attempted': total,
            'emails_sent': self.metrics['emails_sent'],
            'emails_failed': self.metrics['emails_failed'],
            'success_rate': success_rate,
            'open_rate': open_rate,
            'click_rate': click_rate,
            'reply_rate': self.metrics['replies_received'] / self.metrics['emails_sent'] if self.metrics['emails_sent'] > 0 else 0,
            'bounce_rate': bounce_rate
        }

