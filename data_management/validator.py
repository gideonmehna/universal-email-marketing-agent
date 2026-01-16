"""
Email Validator
Validates email addresses
"""

import re
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class EmailValidator:
    """
    Validates email addresses
    """
    
    # Basic email regex pattern
    EMAIL_PATTERN = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    
    def __init__(self):
        """Initialize email validator"""
        logger.info("Email validator initialized")
    
    def validate(self, email: str) -> bool:
        """
        Validate an email address
        
        Args:
            email: Email address string
            
        Returns:
            True if valid, False otherwise
        """
        if not email or not isinstance(email, str):
            return False
        
        email = email.strip().lower()
        
        # Basic regex check
        if not self.EMAIL_PATTERN.match(email):
            return False
        
        # Additional checks
        if email.startswith('.') or email.startswith('@'):
            return False
        
        if '..' in email:
            return False
        
        # Check for common invalid patterns
        invalid_patterns = [
            'test@test.com',
            'example@example.com',
            'invalid@invalid',
            '@',
            ' ',
        ]
        
        for pattern in invalid_patterns:
            if pattern in email.lower():
                if pattern == '@' and email.count('@') != 1:
                    return False
                if pattern == ' ':
                    return False
        
        return True
    
    def validate_batch(self, emails: list[str]) -> list[str]:
        """
        Validate multiple email addresses
        
        Args:
            emails: List of email addresses
            
        Returns:
            List of valid email addresses
        """
        valid = []
        for email in emails:
            if self.validate(email):
                valid.append(email)
            else:
                logger.debug(f"Invalid email: {email}")
        
        return valid

