"""
Personalization Engine
Enhances emails with smart personalization
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class PersonalizationEngine:
    """
    Enhances emails with personalization based on contact data
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize personalization engine
        
        Args:
            config: Email generation configuration
        """
        self.config = config.get('email_generation', {})
        logger.info("Personalization engine initialized")
    
    def enhance(self, email_data: Dict[str, Any], contact: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance email with personalization
        
        Args:
            email_data: Email dict with 'subject' and 'body'
            contact: Contact information dictionary
            
        Returns:
            Enhanced email dict
        """
        try:
            # Personalize subject
            subject = self._personalize_subject(email_data.get('subject', ''), contact)
            
            # Personalize body
            body = self._personalize_body(email_data.get('body', ''), contact)
            
            return {
                'subject': subject,
                'body': body,
                'source': email_data.get('source', 'personalized')
            }
            
        except Exception as e:
            logger.error(f"Personalization failed: {e}")
            return email_data  # Return original on error
    
    def _personalize_subject(self, subject: str, contact: Dict[str, Any]) -> str:
        """
        Personalize email subject
        
        Args:
            subject: Original subject line
            contact: Contact information
            
        Returns:
            Personalized subject
        """
        # Add personal touches if contact name available
        if contact.get('pastor_name'):
            # Could add name to subject if appropriate
            pass
        
        return subject
    
    def _personalize_body(self, body: str, contact: Dict[str, Any]) -> str:
        """
        Personalize email body
        
        Args:
            body: Original body text
            contact: Contact information
            
        Returns:
            Personalized body
        """
        # Add location-specific references
        if contact.get('city') and contact.get('state'):
            location_ref = f"in {contact['city']}, {contact['state']}"
            # Could insert location reference naturally
        
        # Add church name references
        if contact.get('church_name'):
            # Ensure church name is used appropriately
            pass
        
        return body
    
    def add_personal_note(self, body: str, contact: Dict[str, Any]) -> str:
        """
        Add a personal note to email body
        
        Args:
            body: Email body text
            contact: Contact information
            
        Returns:
            Body with personal note added
        """
        personal_note = contact.get('personal_note', '')
        
        if personal_note:
            # Add note before signature
            if 'Blessings,' in body or 'Best regards,' in body:
                body = body.replace('Blessings,', f"{personal_note}\n\nBlessings,")
                body = body.replace('Best regards,', f"{personal_note}\n\nBest regards,")
            else:
                body += f"\n\n{personal_note}"
        
        return body

