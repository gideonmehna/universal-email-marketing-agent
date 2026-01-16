"""
Campaign Manager
Manages campaign state, progress, and persistence
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import logging
import yaml

logger = logging.getLogger(__name__)


class CampaignManager:
    """
    Manages campaign lifecycle, state, and data persistence
    """
    
    def __init__(self, campaign_config_path: Path):
        """
        Initialize campaign manager
        
        Args:
            campaign_config_path: Path to campaign YAML config file
        """
        self.config_path = campaign_config_path
        self.config = self._load_config()
        self.campaign_id = self._generate_campaign_id()
        
        # Campaign state
        self.state_file = Path(f"logs/campaigns/{self.campaign_id}_state.json")
        self.progress_file = Path(f"logs/campaigns/{self.campaign_id}_progress.json")
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing state if available
        self.state = self._load_state()
        self.progress = self._load_progress()
        
        logger.info(f"Campaign manager initialized: {self.campaign_id}")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load campaign configuration from YAML"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"Loaded campaign config: {config.get('campaign', {}).get('name', 'Unknown')}")
            return config
        except Exception as e:
            logger.error(f"Failed to load campaign config: {e}")
            raise
    
    def _generate_campaign_id(self) -> str:
        """Generate unique campaign ID"""
        campaign_name = self.config.get('campaign', {}).get('name', 'campaign')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        # Sanitize name for filesystem
        safe_name = "".join(c for c in campaign_name if c.isalnum() or c in (' ', '-', '_')).strip().replace(' ', '_')
        return f"{safe_name}_{timestamp}"
    
    def _load_state(self) -> Dict[str, Any]:
        """Load campaign state from file"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load state: {e}")
        
        # Default state
        return {
            'campaign_id': self.campaign_id,
            'status': 'initialized',
            'started_at': None,
            'completed_at': None,
            'total_contacts': 0,
            'contacts_processed': 0,
            'emails_generated': 0,
            'emails_sent': 0,
            'emails_failed': 0,
            'last_updated': datetime.now().isoformat()
        }
    
    def _load_progress(self) -> Dict[str, Any]:
        """Load campaign progress from file"""
        if self.progress_file.exists():
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load progress: {e}")
        
        return {
            'contacts_loaded': [],
            'emails_generated': [],
            'emails_sent': [],
            'emails_failed': [],
            'checkpoints': []
        }
    
    def _save_state(self) -> None:
        """Save current state to file"""
        try:
            self.state['last_updated'] = datetime.now().isoformat()
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
    
    def _save_progress(self) -> None:
        """Save progress to file"""
        try:
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(self.progress, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save progress: {e}")
    
    def start_campaign(self) -> None:
        """Mark campaign as started"""
        self.state['status'] = 'running'
        self.state['started_at'] = datetime.now().isoformat()
        self._save_state()
        logger.info(f"Campaign {self.campaign_id} started")
    
    def pause_campaign(self, reason: Optional[str] = None) -> None:
        """Pause campaign"""
        self.state['status'] = 'paused'
        self.state['pause_reason'] = reason
        self._save_state()
        logger.info(f"Campaign {self.campaign_id} paused: {reason}")
    
    def resume_campaign(self) -> None:
        """Resume paused campaign"""
        self.state['status'] = 'running'
        if 'pause_reason' in self.state:
            del self.state['pause_reason']
        self._save_state()
        logger.info(f"Campaign {self.campaign_id} resumed")
    
    def complete_campaign(self) -> None:
        """Mark campaign as completed"""
        self.state['status'] = 'completed'
        self.state['completed_at'] = datetime.now().isoformat()
        self._save_state()
        logger.info(f"Campaign {self.campaign_id} completed")
    
    def fail_campaign(self, reason: str) -> None:
        """Mark campaign as failed"""
        self.state['status'] = 'failed'
        self.state['failure_reason'] = reason
        self.state['completed_at'] = datetime.now().isoformat()
        self._save_state()
        logger.error(f"Campaign {self.campaign_id} failed: {reason}")
    
    def update_contacts_loaded(self, count: int) -> None:
        """Update number of contacts loaded"""
        self.state['total_contacts'] = count
        self._save_state()
    
    def record_email_generated(self, contact_email: str, email_data: Dict[str, Any]) -> None:
        """Record that an email was generated"""
        self.state['emails_generated'] += 1
        self.progress['emails_generated'].append({
            'contact_email': contact_email,
            'timestamp': datetime.now().isoformat(),
            'source': email_data.get('source', 'unknown')
        })
        self._save_state()
        self._save_progress()
    
    def record_email_sent(self, contact_email: str, email_id: Optional[str] = None) -> None:
        """Record that an email was sent"""
        self.state['emails_sent'] += 1
        self.progress['emails_sent'].append({
            'contact_email': contact_email,
            'email_id': email_id,
            'timestamp': datetime.now().isoformat()
        })
        self._save_state()
        self._save_progress()
    
    def record_email_failed(self, contact_email: str, error: str) -> None:
        """Record that an email failed to send"""
        self.state['emails_failed'] += 1
        self.progress['emails_failed'].append({
            'contact_email': contact_email,
            'error': error,
            'timestamp': datetime.now().isoformat()
        })
        self._save_state()
        self._save_progress()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current campaign status"""
        return self.state.copy()
    
    def get_progress(self) -> Dict[str, Any]:
        """Get campaign progress details"""
        return self.progress.copy()
    
    def get_config(self) -> Dict[str, Any]:
        """Get campaign configuration"""
        return self.config.copy()
    
    def get_mode_config(self) -> Dict[str, Any]:
        """Get operating mode configuration"""
        mode_config = self.config.get('mode', {})
        mode_type = mode_config.get('type', 'manual_templates')
        
        if mode_type == 'full_auto':
            return mode_config.get('full_auto', {})
        elif mode_type == 'hybrid':
            return mode_config.get('hybrid', {})
        elif mode_type == 'manual_templates':
            return mode_config.get('manual_templates', {})
        else:
            return {}
    
    def is_test_mode(self) -> bool:
        """Check if campaign is in test mode"""
        test_config = self.config.get('sending', {}).get('test_mode', {})
        return test_config.get('enabled', False)
    
    def get_test_recipient(self) -> Optional[str]:
        """Get test mode recipient email"""
        if self.is_test_mode():
            return self.config.get('sending', {}).get('test_mode', {}).get('send_to')
        return None

