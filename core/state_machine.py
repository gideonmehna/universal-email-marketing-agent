"""
State Machine for Campaign Progress Tracking
Manages campaign lifecycle states and transitions
"""

from enum import Enum
from typing import Optional, Dict, Any
from datetime import datetime
import json
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class CampaignState(Enum):
    """Campaign lifecycle states"""
    INITIALIZED = "initialized"
    LOADING_CONTACTS = "loading_contacts"
    GENERATING_EMAILS = "generating"
    AWAITING_APPROVAL = "awaiting_approval"
    SENDING = "sending"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StateMachine:
    """
    Manages campaign state transitions and persistence
    """
    
    # Valid state transitions
    VALID_TRANSITIONS = {
        CampaignState.INITIALIZED: [
            CampaignState.LOADING_CONTACTS,
            CampaignState.FAILED,
            CampaignState.CANCELLED
        ],
        CampaignState.LOADING_CONTACTS: [
            CampaignState.GENERATING_EMAILS,
            CampaignState.FAILED,
            CampaignState.PAUSED,
            CampaignState.CANCELLED
        ],
        CampaignState.GENERATING_EMAILS: [
            CampaignState.AWAITING_APPROVAL,
            CampaignState.SENDING,
            CampaignState.PAUSED,
            CampaignState.FAILED,
            CampaignState.CANCELLED
        ],
        CampaignState.AWAITING_APPROVAL: [
            CampaignState.SENDING,
            CampaignState.GENERATING_EMAILS,
            CampaignState.PAUSED,
            CampaignState.CANCELLED
        ],
        CampaignState.SENDING: [
            CampaignState.GENERATING_EMAILS,
            CampaignState.COMPLETED,
            CampaignState.PAUSED,
            CampaignState.FAILED,
            CampaignState.CANCELLED
        ],
        CampaignState.PAUSED: [
            CampaignState.GENERATING_EMAILS,
            CampaignState.SENDING,
            CampaignState.CANCELLED
        ],
        CampaignState.FAILED: [
            CampaignState.INITIALIZED,
            CampaignState.CANCELLED
        ],
        CampaignState.COMPLETED: [],
        CampaignState.CANCELLED: []
    }
    
    def __init__(self, campaign_id: str, state_file: Optional[Path] = None):
        """
        Initialize state machine
        
        Args:
            campaign_id: Unique identifier for the campaign
            state_file: Optional path to persist state
        """
        self.campaign_id = campaign_id
        self.current_state = CampaignState.INITIALIZED
        self.state_history: list[Dict[str, Any]] = []
        self.state_file = state_file or Path(f"logs/campaigns/{campaign_id}_state.json")
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing state if available
        self._load_state()
    
    def _load_state(self) -> None:
        """Load state from file if it exists"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    data = json.load(f)
                    self.current_state = CampaignState(data['current_state'])
                    self.state_history = data.get('state_history', [])
                    logger.info(f"Loaded state for campaign {self.campaign_id}: {self.current_state.value}")
            except Exception as e:
                logger.warning(f"Failed to load state: {e}, starting fresh")
    
    def _save_state(self) -> None:
        """Save current state to file"""
        try:
            data = {
                'campaign_id': self.campaign_id,
                'current_state': self.current_state.value,
                'state_history': self.state_history,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.state_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
    
    def transition_to(self, new_state: CampaignState, reason: Optional[str] = None) -> bool:
        """
        Transition to a new state if valid
        
        Args:
            new_state: Target state
            reason: Optional reason for transition
            
        Returns:
            True if transition was successful, False otherwise
        """
        if new_state not in self.VALID_TRANSITIONS.get(self.current_state, []):
            logger.warning(
                f"Invalid transition from {self.current_state.value} to {new_state.value}"
            )
            return False
        
        old_state = self.current_state
        self.current_state = new_state
        
        # Record transition in history
        transition_record = {
            'from_state': old_state.value,
            'to_state': new_state.value,
            'timestamp': datetime.now().isoformat(),
            'reason': reason
        }
        self.state_history.append(transition_record)
        
        logger.info(
            f"Campaign {self.campaign_id} transitioned: {old_state.value} -> {new_state.value}"
            + (f" (Reason: {reason})" if reason else "")
        )
        
        self._save_state()
        return True
    
    def get_state(self) -> CampaignState:
        """Get current state"""
        return self.current_state
    
    def get_history(self) -> list[Dict[str, Any]]:
        """Get state transition history"""
        return self.state_history.copy()
    
    def can_transition_to(self, state: CampaignState) -> bool:
        """Check if transition to state is valid"""
        return state in self.VALID_TRANSITIONS.get(self.current_state, [])
    
    def reset(self) -> None:
        """Reset to initialized state"""
        self.current_state = CampaignState.INITIALIZED
        self.state_history = []
        self._save_state()
        logger.info(f"Campaign {self.campaign_id} state reset")

