"""
LLM Brain - Integration with various LLM providers
Supports Gemini, Claude, OpenAI with graceful fallback
"""

import os
from typing import Optional, Dict, Any, List
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class LLMProvider(Enum):
    """Supported LLM providers"""
    GEMINI = "gemini"
    CLAUDE = "claude"
    OPENAI = "openai"
    NONE = "none"


class LLMBrain:
    """
    Handles LLM integration with multiple providers
    Gracefully degrades when API is unavailable
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize LLM brain
        
        Args:
            config: Email generation config with AI settings
        """
        self.config = config.get('email_generation', {}).get('ai', {})
        self.provider_name = self.config.get('provider', 'none').lower()
        self.provider = LLMProvider(self.provider_name)
        self.model = self.config.get('model', '')
        self.temperature = self.config.get('temperature', 0.7)
        self.max_tokens = self.config.get('max_tokens', 1000)
        
        # Initialize provider-specific clients
        self.client = None
        self.available = False
        
        self._initialize_provider()
    
    def _initialize_provider(self) -> None:
        """Initialize the selected LLM provider"""
        try:
            if self.provider == LLMProvider.GEMINI:
                self._init_gemini()
            elif self.provider == LLMProvider.CLAUDE:
                self._init_claude()
            elif self.provider == LLMProvider.OPENAI:
                self._init_openai()
            elif self.provider == LLMProvider.NONE:
                logger.info("LLM provider set to 'none', AI generation disabled")
                self.available = False
            else:
                logger.warning(f"Unknown provider: {self.provider_name}")
                self.available = False
        except Exception as e:
            logger.error(f"Failed to initialize LLM provider {self.provider_name}: {e}")
            self.available = False
    
    def _init_gemini(self) -> None:
        """Initialize Google Gemini"""
        try:
            import google.generativeai as genai
            
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                logger.warning("GEMINI_API_KEY not found in environment")
                self.available = False
                return
            
            genai.configure(api_key=api_key)
            self.client = genai.GenerativeModel(self.model or 'gemini-1.5-pro')
            self.available = True
            logger.info(f"Gemini initialized with model: {self.model}")
        except ImportError:
            logger.error("google-generativeai not installed")
            self.available = False
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            self.available = False
    
    def _init_claude(self) -> None:
        """Initialize Anthropic Claude"""
        try:
            from anthropic import Anthropic
            
            api_key = os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                logger.warning("ANTHROPIC_API_KEY not found in environment")
                self.available = False
                return
            
            self.client = Anthropic(api_key=api_key)
            self.available = True
            logger.info(f"Claude initialized with model: {self.model or 'claude-3-opus-20240229'}")
        except ImportError:
            logger.error("anthropic not installed")
            self.available = False
        except Exception as e:
            logger.error(f"Failed to initialize Claude: {e}")
            self.available = False
    
    def _init_openai(self) -> None:
        """Initialize OpenAI"""
        try:
            from openai import OpenAI
            
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                logger.warning("OPENAI_API_KEY not found in environment")
                self.available = False
                return
            
            self.client = OpenAI(api_key=api_key)
            self.available = True
            logger.info(f"OpenAI initialized with model: {self.model or 'gpt-4'}")
        except ImportError:
            logger.error("openai not installed")
            self.available = False
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI: {e}")
            self.available = False
    
    def is_available(self) -> bool:
        """Check if LLM is available"""
        return self.available and self.client is not None
    
    def generate_email(
        self,
        contact: Dict[str, Any],
        prompt_template: str,
        personalization_instructions: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Generate email using LLM
        
        Args:
            contact: Contact information dictionary
            prompt_template: Base prompt template with placeholders
            personalization_instructions: Optional instructions for personalization
            
        Returns:
            Dict with 'subject', 'body', 'confidence' keys, or None if generation fails
        """
        if not self.is_available():
            logger.warning("LLM not available, cannot generate email")
            return None
        
        try:
            # Fill in prompt template with contact data
            prompt = self._fill_prompt_template(prompt_template, contact)
            
            if personalization_instructions:
                prompt += f"\n\n{personalization_instructions}"
            
            # Generate based on provider
            if self.provider == LLMProvider.GEMINI:
                return self._generate_gemini(prompt, contact)
            elif self.provider == LLMProvider.CLAUDE:
                return self._generate_claude(prompt, contact)
            elif self.provider == LLMProvider.OPENAI:
                return self._generate_openai(prompt, contact)
            else:
                return None
        except Exception as e:
            logger.error(f"Email generation failed: {e}")
            return None
    
    def _fill_prompt_template(self, template: str, contact: Dict[str, Any]) -> str:
        """Fill prompt template with contact data"""
        for key, value in contact.items():
            placeholder = '{' + key + '}'
            if placeholder in template:
                template = template.replace(placeholder, str(value or ''))
        return template
    
    def _generate_gemini(self, prompt: str, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate email using Gemini"""
        try:
            response = self.client.generate_content(
                prompt,
                generation_config={
                    'temperature': self.temperature,
                    'max_output_tokens': self.max_tokens,
                }
            )
            
            content = response.text
            
            # Parse subject and body (assuming format: Subject: ...\n\nBody: ...)
            subject, body = self._parse_email_content(content)
            
            return {
                'subject': subject,
                'body': body,
                'confidence': 0.85,  # Gemini doesn't provide confidence, use default
                'source': 'gemini',
                'raw_response': content
            }
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            return None
    
    def _generate_claude(self, prompt: str, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate email using Claude"""
        try:
            model_name = self.model or 'claude-3-opus-20240229'
            
            message = self.client.messages.create(
                model=model_name,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            content = message.content[0].text
            
            # Parse subject and body
            subject, body = self._parse_email_content(content)
            
            return {
                'subject': subject,
                'body': body,
                'confidence': 0.90,  # Claude typically high quality
                'source': 'claude',
                'raw_response': content
            }
        except Exception as e:
            logger.error(f"Claude generation error: {e}")
            return None
    
    def _generate_openai(self, prompt: str, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate email using OpenAI"""
        try:
            model_name = self.model or 'gpt-4'
            
            response = self.client.chat.completions.create(
                model=model_name,
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            content = response.choices[0].message.content
            
            # Parse subject and body
            subject, body = self._parse_email_content(content)
            
            return {
                'subject': subject,
                'body': body,
                'confidence': 0.88,
                'source': 'openai',
                'raw_response': content
            }
        except Exception as e:
            logger.error(f"OpenAI generation error: {e}")
            return None
    
    def _parse_email_content(self, content: str) -> tuple[str, str]:
        """
        Parse generated content into subject and body
        
        Args:
            content: Raw generated content
            
        Returns:
            Tuple of (subject, body)
        """
        # Try to find subject line
        lines = content.split('\n')
        subject = "Email from ReVine TV"
        body_start = 0
        
        for i, line in enumerate(lines):
            if line.lower().startswith('subject:'):
                subject = line.replace('Subject:', '').replace('subject:', '').strip()
                body_start = i + 1
                break
        
        # Body is everything after subject, or entire content if no subject found
        body = '\n'.join(lines[body_start:]).strip()
        
        if not body:
            # If no body found, use entire content as body
            body = content.strip()
        
        return subject, body
    
    def generate_batch(
        self,
        contacts: List[Dict[str, Any]],
        prompt_template: str,
        personalization_instructions: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate emails for multiple contacts
        
        Args:
            contacts: List of contact dictionaries
            prompt_template: Base prompt template
            personalization_instructions: Optional personalization instructions
            
        Returns:
            List of generated email dicts (may be shorter than input if some fail)
        """
        results = []
        
        for contact in contacts:
            email = self.generate_email(contact, prompt_template, personalization_instructions)
            if email:
                email['contact'] = contact
                results.append(email)
            else:
                logger.warning(f"Failed to generate email for {contact.get('email', 'unknown')}")
        
        return results

