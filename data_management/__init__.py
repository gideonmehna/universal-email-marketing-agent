"""
Data management module
"""

from .contact_loader import ContactLoader
from .deduplicator import Deduplicator
from .validator import EmailValidator
from .segmenter import ContactSegmenter

__all__ = [
    'ContactLoader',
    'Deduplicator',
    'EmailValidator',
    'ContactSegmenter',
]
