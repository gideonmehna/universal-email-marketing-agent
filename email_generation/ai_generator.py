"""
AI-powered Email Generator
Uses LLM to generate personalized emails
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class AIGenerator:
    """
    Generates emails using AI/LLM
    """
    
    def __init__(self, llm_brain: Optional[Any], config: Dict[str, Any]):
        """
        Initialize AI generator
        
        Args:
            llm_brain: LLMBrain instance (can be None)
            config: Email generation configuration
        """
        self.llm_brain = llm_brain
        self.config = config.get('email_generation', {}).get('ai', {})
        self.prompts = self.config.get('prompts', {})
        
        logger.info(f"AI Generator initialized (LLM available: {llm_brain.is_available() if llm_brain else False})")
    
    def generate(self, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Generate email for contact using AI
        
        Args:
            contact: Contact information dictionary
            
        Returns:
            Email dict with 'subject', 'body', 'confidence', 'source' or None if failed
        """
        if not self.llm_brain or not self.llm_brain.is_available():
            logger.warning("LLM not available for email generation")
            return None
        
        try:
            prompt_template = self.prompts.get('base_prompt', '')
            personalization = self.prompts.get('personalization_instructions', '')
            
            email_data = self.llm_brain.generate_email(
                contact,
                prompt_template,
                personalization
            )
            
            if email_data:
                logger.info(f"Generated email for {contact.get('email')} using {email_data.get('source', 'ai')}")
            
            return email_data
            
        except Exception as e:
            logger.error(f"AI generation failed for {contact.get('email')}: {e}")
            return None
    
    def generate_batch(self, contacts: list[Dict[str, Any]]) -> list[Dict[str, Any]]:
        """
        Generate emails for multiple contacts
        
        Args:
            contacts: List of contact dictionaries
            
        Returns:
            List of email dicts (may be shorter than input if some fail)
        """
        results = []
        
        for contact in contacts:
            email = self.generate(contact)
            if email:
                email['contact'] = contact
                results.append(email)
        
        return results

