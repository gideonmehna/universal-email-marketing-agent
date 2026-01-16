"""
Contact Loader
Loads contacts from various sources (Google Sheets, CSV, etc.)
"""

import os
from typing import Dict, Any, List
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ContactLoader:
    """
    Loads contacts from configured data source
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize contact loader
        
        Args:
            config: Campaign configuration dictionary
        """
        self.config = config.get('contacts', {})
        self.source = self.config.get('source', 'csv')
        self.required_fields = self.config.get('required_fields', ['email'])
        self.optional_fields = self.config.get('optional_fields', [])
        self.filters = self.config.get('filters', [])
        
        logger.info(f"Contact loader initialized with source: {self.source}")
    
    def load(self) -> List[Dict[str, Any]]:
        """
        Load contacts from configured source
        
        Returns:
            List of contact dictionaries
        """
        try:
            if self.source == 'google_sheets':
                return self._load_from_google_sheets()
            elif self.source == 'csv':
                return self._load_from_csv()
            elif self.source == 'json':
                return self._load_from_json()
            else:
                logger.error(f"Unknown contact source: {self.source}")
                return []
        except Exception as e:
            logger.error(f"Failed to load contacts: {e}")
            return []
    
    def _load_from_google_sheets(self) -> List[Dict[str, Any]]:
        """Load contacts from Google Sheets"""
        try:
            import gspread
            from oauth2client.service_account import ServiceAccountCredentials
            
            sheet_id = self.config.get('sheet_id', '')
            sheet_name = self.config.get('sheet_name', 'Sheet1')
            
            if not sheet_id:
                logger.error("Google Sheets sheet_id not configured")
                return []
            
            # Authenticate
            scope = ['https://spreadsheets.google.com/feeds',
                    'https://www.googleapis.com/auth/drive']
            
            creds_file = self.config.get('credentials_file', 'credentials/google_sheets_credentials.json')
            if not os.path.exists(creds_file):
                logger.error(f"Google Sheets credentials not found: {creds_file}")
                return []
            
            creds = ServiceAccountCredentials.from_json_keyfile_name(creds_file, scope)
            client = gspread.authorize(creds)
            
            # Open sheet
            sheet = client.open_by_key(sheet_id).worksheet(sheet_name)
            records = sheet.get_all_records()
            
            # Convert to contact format
            contacts = []
            for record in records:
                contact = {}
                for field in self.required_fields + self.optional_fields:
                    contact[field] = record.get(field, '')
                contacts.append(contact)
            
            logger.info(f"Loaded {len(contacts)} contacts from Google Sheets")
            return self._apply_filters(contacts)
            
        except ImportError:
            logger.error("gspread not installed")
            return []
        except Exception as e:
            logger.error(f"Failed to load from Google Sheets: {e}")
            return []
    
    def _load_from_csv(self) -> List[Dict[str, Any]]:
        """Load contacts from CSV file"""
        try:
            import pandas as pd
            
            csv_path = self.config.get('csv_path', 'data/contacts/contacts.csv')
            csv_file = Path(csv_path)
            
            if not csv_file.exists():
                logger.error(f"CSV file not found: {csv_path}")
                return []
            
            df = pd.read_csv(csv_file)
            
            # Convert to contact format
            contacts = []
            for _, row in df.iterrows():
                contact = {}
                for field in self.required_fields + self.optional_fields:
                    contact[field] = row.get(field, '')
                contacts.append(contact)
            
            logger.info(f"Loaded {len(contacts)} contacts from CSV")
            return self._apply_filters(contacts)
            
        except ImportError:
            logger.error("pandas not installed")
            return []
        except Exception as e:
            logger.error(f"Failed to load from CSV: {e}")
            return []
    
    def _load_from_json(self) -> List[Dict[str, Any]]:
        """Load contacts from JSON file"""
        try:
            import json
            
            json_path = self.config.get('json_path', 'data/contacts/contacts.json')
            json_file = Path(json_path)
            
            if not json_file.exists():
                logger.error(f"JSON file not found: {json_path}")
                return []
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Assume data is a list of contact dicts
            if isinstance(data, list):
                contacts = data
            elif isinstance(data, dict) and 'contacts' in data:
                contacts = data['contacts']
            else:
                logger.error("Invalid JSON format")
                return []
            
            logger.info(f"Loaded {len(contacts)} contacts from JSON")
            return self._apply_filters(contacts)
            
        except Exception as e:
            logger.error(f"Failed to load from JSON: {e}")
            return []
    
    def _apply_filters(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply configured filters to contacts
        
        Args:
            contacts: List of contact dictionaries
            
        Returns:
            Filtered list of contacts
        """
        if not self.filters:
            return contacts
        
        filtered = []
        for contact in contacts:
            include = True
            
            for filter_expr in self.filters:
                if not self._evaluate_filter(filter_expr, contact):
                    include = False
                    break
            
            if include:
                filtered.append(contact)
        
        logger.info(f"Filtered {len(contacts)} contacts to {len(filtered)}")
        return filtered
    
    def _evaluate_filter(self, filter_expr: str, contact: Dict[str, Any]) -> bool:
        """
        Evaluate a filter expression
        
        Args:
            filter_expr: Filter expression string
            contact: Contact dictionary
            
        Returns:
            True if contact matches filter
        """
        # Simple filter evaluation
        # Supports: "field is not empty", "field = 'value'", "field != 'value'"
        
        if 'is not empty' in filter_expr:
            field = filter_expr.split(' is not empty')[0].strip()
            return bool(contact.get(field))
        
        elif '=' in filter_expr:
            parts = filter_expr.split('=')
            if len(parts) == 2:
                field = parts[0].strip()
                value = parts[1].strip().strip("'\"")
                return contact.get(field) == value
        
        elif '!=' in filter_expr:
            parts = filter_expr.split('!=')
            if len(parts) == 2:
                field = parts[0].strip()
                value = parts[1].strip().strip("'\"")
                return contact.get(field) != value
        
        # Default: include if we can't parse
        return True

