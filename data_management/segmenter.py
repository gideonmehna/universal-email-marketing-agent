"""
Contact Segmenter
Segments contacts into groups based on criteria
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class ContactSegmenter:
    """
    Segments contacts into groups based on configured criteria
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize contact segmenter
        
        Args:
            config: Campaign configuration dictionary
        """
        self.config = config.get('contacts', {}).get('segmentation', {})
        self.enabled = self.config.get('enabled', False)
        self.segments = self.config.get('segments', [])
        
        logger.info(f"Contact segmenter initialized (enabled: {self.enabled})")
    
    def segment(self, contacts: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Segment contacts into groups
        
        Args:
            contacts: List of contact dictionaries
            
        Returns:
            Dictionary mapping segment names to contact lists
        """
        if not self.enabled:
            return {'default': contacts}
        
        segmented = {}
        
        # Initialize segments
        for segment_def in self.segments:
            segment_name = segment_def.get('name', 'unknown')
            segmented[segment_name] = []
        
        # Assign contacts to segments
        for contact in contacts:
            assigned = False
            
            for segment_def in self.segments:
                segment_name = segment_def.get('name', 'unknown')
                condition = segment_def.get('condition', '')
                
                if self._evaluate_condition(condition, contact):
                    segmented[segment_name].append(contact)
                    assigned = True
                    break
            
            # If no segment matched, add to default
            if not assigned:
                if 'default' not in segmented:
                    segmented['default'] = []
                segmented['default'].append(contact)
        
        # Log segmentation results
        for segment_name, segment_contacts in segmented.items():
            logger.info(f"Segment '{segment_name}': {len(segment_contacts)} contacts")
        
        return segmented
    
    def _evaluate_condition(self, condition: str, contact: Dict[str, Any]) -> bool:
        """
        Evaluate a segmentation condition
        
        Args:
            condition: Condition expression string
            contact: Contact dictionary
            
        Returns:
            True if condition matches
        """
        # Simple condition evaluation
        # Supports: "field is not empty", "field = 'value'", "field != 'value'"
        
        if 'is not empty' in condition:
            field = condition.split(' is not empty')[0].strip()
            return bool(contact.get(field))
        
        elif '=' in condition:
            parts = condition.split('=')
            if len(parts) == 2:
                field = parts[0].strip()
                value = parts[1].strip().strip("'\"")
                return contact.get(field) == value
        
        elif '!=' in condition:
            parts = condition.split('!=')
            if len(parts) == 2:
                field = parts[0].strip()
                value = parts[1].strip().strip("'\"")
                return contact.get(field) != value
        
        elif ' OR ' in condition.upper():
            # Handle OR conditions
            parts = condition.split(' OR ')
            return any(self._evaluate_condition(p.strip(), contact) for p in parts)
        
        elif ' AND ' in condition.upper():
            # Handle AND conditions
            parts = condition.split(' AND ')
            return all(self._evaluate_condition(p.strip(), contact) for p in parts)
        
        # Default: don't match if we can't parse
        return False

