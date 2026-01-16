"""
Template Engine
Generates emails from templates with variable substitution
"""

import random
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class TemplateEngine:
    """
    Generates emails from templates with variable substitution
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize template engine
        
        Args:
            config: Email generation configuration
        """
        self.config = config.get('email_generation', {}).get('templates', {})
        self.template_dir = Path(self.config.get('directory', 'templates/drafts'))
        self.variables = self.config.get('variables', [])
        self.subject_templates = self.config.get('subject_templates', [])
        self.body_template = self.config.get('body_template', '')
        
        logger.info(f"Template engine initialized with directory: {self.template_dir}")
    
    def generate(self, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Generate email from template for contact
        
        Args:
            contact: Contact information dictionary
            
        Returns:
            Email dict with 'subject' and 'body' or None if failed
        """
        try:
            # Get subject
            if self.subject_templates:
                subject_template = random.choice(self.subject_templates)
                subject = self._fill_variables(subject_template, contact)
            else:
                subject = "Email from ReVine TV"
            
            # Get body
            if self.body_template:
                body = self._fill_variables(self.body_template, contact)
            else:
                # Try to load from file
                body = self._load_template_from_file(contact)
                if not body:
                    logger.warning("No body template available")
                    return None
            
            return {
                'subject': subject,
                'body': body,
                'source': 'template'
            }
            
        except Exception as e:
            logger.error(f"Template generation failed for {contact.get('email')}: {e}")
            return None
    
    def _fill_variables(self, text: str, contact: Dict[str, Any]) -> str:
        """
        Fill template variables with contact data
        
        Args:
            text: Template text with placeholders
            contact: Contact data dictionary
            
        Returns:
            Text with variables filled
        """
        # Fill from contact data
        for key, value in contact.items():
            placeholder = '{' + key + '}'
            if placeholder in text:
                text = text.replace(placeholder, str(value or ''))
        
        # Handle variable definitions with fallbacks
        for var_def in self.variables:
            var_name = var_def.get('name', '')
            placeholder = '{' + var_name + '}'
            
            if placeholder in text:
                # Get value from contact
                value = contact.get(var_name, '')
                
                # Use fallback if value is empty
                if not value:
                    value = var_def.get('fallback', var_def.get('default', ''))
                
                text = text.replace(placeholder, str(value))
        
        # Clean up any remaining placeholders
        # This is a simple approach - could be enhanced
        import re
        text = re.sub(r'\{[^}]+\}', '', text)
        
        return text
    
    def _load_template_from_file(self, contact: Dict[str, Any]) -> Optional[str]:
        """
        Load template from file if available
        
        Args:
            contact: Contact data (for context)
            
        Returns:
            Template body text or None
        """
        if not self.template_dir.exists():
            return None
        
        # Look for template files
        template_files = list(self.template_dir.glob('*.txt'))
        if not template_files:
            return None
        
        # Use first template found (could be enhanced to select based on criteria)
        try:
            with open(template_files[0], 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse template (assume format: Subject: ...\n\nBody: ...)
            lines = content.split('\n')
            body_start = 0
            
            for i, line in enumerate(lines):
                if line.lower().startswith('subject:'):
                    body_start = i + 1
                    break
            
            body = '\n'.join(lines[body_start:]).strip()
            return body
            
        except Exception as e:
            logger.error(f"Failed to load template file: {e}")
            return None

