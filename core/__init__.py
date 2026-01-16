"""
Core module for Universal Email Marketing Agent
"""

from .agent import EmailMarketingAgent
from .campaign_manager import CampaignManager
from .human_loop import HumanLoopHandler, PauseCampaignException
from .llm_brain import LLMBrain
from .state_machine import CampaignState, StateMachine

__all__ = [
    'EmailMarketingAgent',
    'CampaignManager',
    'HumanLoopHandler',
    'PauseCampaignException',
    'LLMBrain',
    'CampaignState',
    'StateMachine',
]

