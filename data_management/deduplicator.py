"""
Deduplicator
Removes duplicate contacts
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class Deduplicator:
    """
    Removes duplicate contacts based on email address
    """
    
    def __init__(self):
        """Initialize deduplicator"""
        logger.info("Deduplicator initialized")
    
    def deduplicate(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate contacts
        
        Args:
            contacts: List of contact dictionaries
            
        Returns:
            Deduplicated list of contacts
        """
        seen_emails = set()
        unique_contacts = []
        
        for contact in contacts:
            email = contact.get('email', '').lower().strip()
            
            if email and email not in seen_emails:
                seen_emails.add(email)
                unique_contacts.append(contact)
            else:
                logger.debug(f"Duplicate contact removed: {email}")
        
        removed_count = len(contacts) - len(unique_contacts)
        if removed_count > 0:
            logger.info(f"Removed {removed_count} duplicate contacts")
        
        return unique_contacts
    
    def deduplicate_by_field(
        self,
        contacts: List[Dict[str, Any]],
        field: str
    ) -> List[Dict[str, Any]]:
        """
        Remove duplicates based on a specific field
        
        Args:
            contacts: List of contact dictionaries
            field: Field name to check for duplicates
            
        Returns:
            Deduplicated list of contacts
        """
        seen_values = set()
        unique_contacts = []
        
        for contact in contacts:
            value = str(contact.get(field, '')).lower().strip()
            
            if value and value not in seen_values:
                seen_values.add(value)
                unique_contacts.append(contact)
        
        return unique_contacts

