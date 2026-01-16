"""
Main orchestrator for Universal Email Marketing Agent

Coordinates all components to execute email campaigns based on
YAML configuration files. Handles initialization, email generation,
sending, monitoring, and graceful degradation.
"""

import logging
import os
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
import yaml

from core.campaign_manager import CampaignManager
from core.human_loop import HumanLoopHandler, PauseCampaignException
from core.llm_brain import LLMBrain
from core.state_machine import CampaignState, StateMachine

# Import modules (will be created)
try:
    from data_management.contact_loader import ContactLoader
    from data_management.validator import EmailValidator
    from data_management.segmenter import ContactSegmenter
    from email_generation.ai_generator import AIGenerator
    from email_generation.template_engine import TemplateEngine
    from email_generation.personalization import PersonalizationEngine
    from email_sending.gmail_sender import GmailSender
    from email_sending.smtp_sender import SMTPSender
    from email_sending.sendgrid_sender import SendGridSender
    from email_sending.rate_limiter import RateLimiter
    from monitoring.health_monitor import HealthMonitor
    from monitoring.metrics_tracker import MetricsTracker
    from monitoring.progress_reporter import ProgressReporter
except ImportError as e:
    # Modules not yet created, will handle gracefully
    logging.warning(f"Some modules not yet available: {e}")


class EmailMarketingAgent:
    """
    Main orchestrator for Universal Email Marketing Agent
    
    Coordinates all components to execute email campaigns based on
    YAML configuration files. Handles initialization, execution,
    error recovery, and graceful degradation.
    
    Attributes:
        campaign_manager: Manages campaign state and configuration
        human_loop: Handles human-in-the-loop interactions
        llm_brain: LLM integration for email generation
        state_machine: Tracks campaign progress states
        contact_loader: Loads contacts from various sources
        email_validator: Validates email addresses
        segmenter: Segments contacts into groups
        ai_generator: AI-powered email generation
        template_engine: Template-based email generation
        personalization: Personalization engine
        email_sender: Email sending service
        rate_limiter: Manages sending rate limits
        health_monitor: Tracks system health
        metrics_tracker: Logs successes and failures
        progress_reporter: Displays real-time progress
        logger: Logger instance
    """
    
    def __init__(self, campaign_config_path: Path) -> None:
        """
        Initialize the Email Marketing Agent
        
        Args:
            campaign_config_path: Path to campaign configuration YAML file
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If config file is invalid YAML
            ValueError: If required config sections are missing
        """
        self.campaign_config_path = Path(campaign_config_path)
        self.logger = self._setup_logging()
        
        try:
            # Initialize campaign manager
            self.campaign_manager = CampaignManager(self.campaign_config_path)
            self.config = self.campaign_manager.get_config()
            
            # Initialize state machine
            self.state_machine = StateMachine(
                self.campaign_manager.campaign_id
            )
            
            # Initialize core components
            self._initialize_components()
            
            self.logger.info(
                f"Email Marketing Agent initialized: {self.campaign_manager.campaign_id}"
            )
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agent: {e}", exc_info=True)
            raise
    
    def _setup_logging(self) -> logging.Logger:
        """
        Set up logging configuration
        
        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        # Avoid duplicate handlers
        if not logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
            
            # File handler
            log_dir = Path('logs/campaigns')
            log_dir.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(
                log_dir / 'agent.log',
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger
    
    def _initialize_components(self) -> None:
        """Initialize all agent components"""
        try:
            # Human loop handler
            self.human_loop = HumanLoopHandler(self.config)
            
            # LLM brain (optional, may not be available)
            try:
                self.llm_brain = LLMBrain(self.config)
            except Exception as e:
                self.logger.warning(f"LLM brain not available: {e}")
                self.llm_brain = None
            
            # Data management
            try:
                self.contact_loader = ContactLoader(self.config)
                self.email_validator = EmailValidator()
                self.segmenter = ContactSegmenter(self.config)
            except NameError:
                # Modules not yet created, use placeholders
                self.contact_loader = None
                self.email_validator = None
                self.segmenter = None
                self.logger.warning("Data management modules not available")
            
            # Email generation
            try:
                self.ai_generator = AIGenerator(self.llm_brain, self.config)
                self.template_engine = TemplateEngine(self.config)
                self.personalization = PersonalizationEngine(self.config)
            except NameError:
                self.ai_generator = None
                self.template_engine = None
                self.personalization = None
                self.logger.warning("Email generation modules not available")
            
            # Email sending
            try:
                sending_config = self.config.get('sending', {})
                provider = sending_config.get('provider', 'smtp')
                
                if provider == 'gmail':
                    self.email_sender = GmailSender(sending_config)
                elif provider == 'sendgrid':
                    self.email_sender = SendGridSender(sending_config)
                else:
                    self.email_sender = SMTPSender(sending_config)
                
                self.rate_limiter = RateLimiter(sending_config.get('rate_limits', {}))
            except NameError:
                self.email_sender = None
                self.rate_limiter = None
                self.logger.warning("Email sending modules not available")
            
            # Monitoring
            try:
                self.health_monitor = HealthMonitor(self.config)
                self.metrics_tracker = MetricsTracker(self.campaign_manager.campaign_id)
                self.progress_reporter = ProgressReporter(self.campaign_manager.campaign_id)
            except NameError:
                self.health_monitor = None
                self.metrics_tracker = None
                self.progress_reporter = None
                self.logger.warning("Monitoring modules not available")
            
            self.logger.info("Components initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}", exc_info=True)
            raise
    
    def run(self) -> Dict[str, Any]:
        """
        Execute the email campaign
        
        Returns:
            Dictionary with campaign results and statistics
        """
        self.logger.info("Starting email campaign execution")
        
        try:
            # Transition to loading contacts state
            self.state_machine.transition_to(
                CampaignState.LOADING_CONTACTS,
                reason="Starting campaign"
            )
            self.campaign_manager.start_campaign()
            
            # Load contacts
            contacts = self._load_contacts()
            if not contacts:
                raise ValueError("No contacts loaded")
            
            self.campaign_manager.update_contacts_loaded(len(contacts))
            self.logger.info(f"Loaded {len(contacts)} contacts")
            
            # Validate and segment contacts
            contacts = self._validate_contacts(contacts)
            segments = self._segment_contacts(contacts)
            
            # Determine operating mode
            mode_config = self.campaign_manager.get_mode_config()
            mode_type = self.config.get('mode', {}).get('type', 'manual_templates')
            
            # Transition to generating emails
            self.state_machine.transition_to(
                CampaignState.GENERATING_EMAILS,
                reason=f"Mode: {mode_type}"
            )
            
            # Generate and send emails based on mode
            if mode_type == 'full_auto':
                results = self._run_full_auto_mode(contacts, mode_config)
            elif mode_type == 'hybrid':
                results = self._run_hybrid_mode(contacts, mode_config)
            elif mode_type == 'manual_templates':
                results = self._run_manual_mode(contacts, mode_config)
            else:
                raise ValueError(f"Unknown mode type: {mode_type}")
            
            # Complete campaign
            self.state_machine.transition_to(
                CampaignState.COMPLETED,
                reason="Campaign finished successfully"
            )
            self.campaign_manager.complete_campaign()
            
            return {
                'status': 'completed',
                'campaign_id': self.campaign_manager.campaign_id,
                'contacts_loaded': len(contacts),
                'emails_sent': self.campaign_manager.state['emails_sent'],
                'emails_failed': self.campaign_manager.state['emails_failed'],
                'results': results
            }
            
        except PauseCampaignException as e:
            self.logger.info(f"Campaign paused: {e}")
            self.state_machine.transition_to(
                CampaignState.PAUSED,
                reason=str(e)
            )
            self.campaign_manager.pause_campaign(str(e))
            return {
                'status': 'paused',
                'campaign_id': self.campaign_manager.campaign_id,
                'reason': str(e)
            }
            
        except KeyboardInterrupt:
            self.logger.info("Campaign interrupted by user")
            self.state_machine.transition_to(
                CampaignState.PAUSED,
                reason="User interruption"
            )
            self.campaign_manager.pause_campaign("User interruption")
            return {
                'status': 'paused',
                'campaign_id': self.campaign_manager.campaign_id,
                'reason': 'User interruption'
            }
            
        except Exception as e:
            self.logger.error(f"Campaign failed: {e}", exc_info=True)
            self.state_machine.transition_to(
                CampaignState.FAILED,
                reason=str(e)
            )
            self.campaign_manager.fail_campaign(str(e))
            return {
                'status': 'failed',
                'campaign_id': self.campaign_manager.campaign_id,
                'error': str(e)
            }
    
    def _load_contacts(self) -> List[Dict[str, Any]]:
        """Load contacts from configured source"""
        if not self.contact_loader:
            # Fallback: create simple contact loader
            self.logger.warning("Contact loader not available, using fallback")
            return []
        
        try:
            contacts = self.contact_loader.load()
            self.logger.info(f"Loaded {len(contacts)} contacts")
            return contacts
        except Exception as e:
            self.logger.error(f"Failed to load contacts: {e}")
            raise
    
    def _validate_contacts(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate email addresses"""
        if not self.email_validator:
            self.logger.warning("Email validator not available, skipping validation")
            return contacts
        
        validated = []
        for contact in contacts:
            email = contact.get('email', '')
            if email and self.email_validator.validate(email):
                validated.append(contact)
            else:
                self.logger.warning(f"Invalid email skipped: {email}")
        
        return validated
    
    def _segment_contacts(self, contacts: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Segment contacts into groups"""
        if not self.segmenter:
            return {'default': contacts}
        
        try:
            segments = self.segmenter.segment(contacts)
            return segments
        except Exception as e:
            self.logger.warning(f"Segmentation failed: {e}, using all contacts")
            return {'default': contacts}
    
    def _run_full_auto_mode(
        self,
        contacts: List[Dict[str, Any]],
        mode_config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Run campaign in full auto mode (AI generates everything)"""
        self.logger.info("Running in FULL AUTO mode")
        
        if not self.llm_brain or not self.llm_brain.is_available():
            self.logger.warning("LLM not available, falling back to hybrid mode")
            return self._run_hybrid_mode(contacts, mode_config)
        
        results = []
        email_config = self.config.get('email_generation', {})
        prompt_template = email_config.get('ai', {}).get('prompts', {}).get('base_prompt', '')
        
        for contact in contacts:
            try:
                # Generate email with AI
                email_data = self.llm_brain.generate_email(
                    contact,
                    prompt_template,
                    email_config.get('ai', {}).get('prompts', {}).get('personalization_instructions')
                )
                
                if email_data:
                    # Send email
                    sent = self._send_email(contact, email_data)
                    if sent:
                        results.append({'contact': contact, 'status': 'sent'})
                    else:
                        results.append({'contact': contact, 'status': 'failed'})
                else:
                    # AI generation failed, request human input
                    if self.human_loop.should_request_human_input('ai_generation_fails'):
                        email_data = self.human_loop.request_email_generation(
                            contact,
                            {'reason': 'AI generation failed'}
                        )
                        if email_data:
                            sent = self._send_email(contact, email_data)
                            if sent:
                                results.append({'contact': contact, 'status': 'sent'})
                
                # Rate limiting
                if self.rate_limiter:
                    self.rate_limiter.wait_if_needed()
                    
            except Exception as e:
                self.logger.error(f"Error processing contact {contact.get('email')}: {e}")
                results.append({'contact': contact, 'status': 'error', 'error': str(e)})
        
        return results
    
    def _run_hybrid_mode(
        self,
        contacts: List[Dict[str, Any]],
        mode_config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Run campaign in hybrid mode (AI generates, human approves)"""
        self.logger.info("Running in HYBRID mode")
        
        batch_size = mode_config.get('generate_batch_size', 10)
        require_approval = mode_config.get('require_approval', True)
        
        results = []
        email_config = self.config.get('email_generation', {})
        prompt_template = email_config.get('ai', {}).get('prompts', {}).get('base_prompt', '')
        
        # Process in batches
        for i in range(0, len(contacts), batch_size):
            batch = contacts[i:i + batch_size]
            self.logger.info(f"Processing batch {i//batch_size + 1} ({len(batch)} contacts)")
            
            # Generate emails for batch
            emails_to_review = []
            for contact in batch:
                email_data = None
                
                # Try AI generation
                if self.llm_brain and self.llm_brain.is_available():
                    email_data = self.llm_brain.generate_email(
                        contact,
                        prompt_template,
                        email_config.get('ai', {}).get('prompts', {}).get('personalization_instructions')
                    )
                
                # If AI failed and fallback enabled, request human input
                if not email_data and mode_config.get('fallback_to_manual', True):
                    if self.human_loop.should_request_human_input('ai_generation_fails'):
                        email_data = self.human_loop.request_email_generation(
                            contact,
                            {'reason': 'AI generation failed or unavailable'}
                        )
                
                if email_data:
                    emails_to_review.append({
                        'contact': contact,
                        'email': email_data
                    })
            
            # Human approval
            if require_approval and emails_to_review:
                self.state_machine.transition_to(
                    CampaignState.AWAITING_APPROVAL,
                    reason=f"Batch {i//batch_size + 1} ready for review"
                )
                
                approved = self.human_loop.batch_review(emails_to_review)
                
                # Send approved emails
                self.state_machine.transition_to(
                    CampaignState.SENDING,
                    reason=f"Sending batch {i//batch_size + 1}"
                )
                
                for email_data in approved:
                    contact = email_data['contact']
                    email = email_data['email']
                    sent = self._send_email(contact, email)
                    if sent:
                        results.append({'contact': contact, 'status': 'sent'})
                    else:
                        results.append({'contact': contact, 'status': 'failed'})
                    
                    if self.rate_limiter:
                        self.rate_limiter.wait_if_needed()
            
            # Transition back to generating
            self.state_machine.transition_to(
                CampaignState.GENERATING_EMAILS,
                reason="Preparing next batch"
            )
        
        return results
    
    def _run_manual_mode(
        self,
        contacts: List[Dict[str, Any]],
        mode_config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Run campaign in manual mode (human-written templates)"""
        self.logger.info("Running in MANUAL TEMPLATES mode")
        
        if not self.template_engine:
            raise ValueError("Template engine not available")
        
        results = []
        
        for contact in contacts:
            try:
                # Generate email from template
                email_data = self.template_engine.generate(contact)
                
                if email_data:
                    # Optional: Use AI for variable personalization
                    if mode_config.get('use_ai_for_variables', False) and self.personalization:
                        email_data = self.personalization.enhance(email_data, contact)
                    
                    # Send email
                    sent = self._send_email(contact, email_data)
                    if sent:
                        results.append({'contact': contact, 'status': 'sent'})
                    else:
                        results.append({'contact': contact, 'status': 'failed'})
                else:
                    self.logger.warning(f"Failed to generate email for {contact.get('email')}")
                
                # Rate limiting
                if self.rate_limiter:
                    self.rate_limiter.wait_if_needed()
                    
            except Exception as e:
                self.logger.error(f"Error processing contact {contact.get('email')}: {e}")
                results.append({'contact': contact, 'status': 'error', 'error': str(e)})
        
        return results
    
    def _send_email(
        self,
        contact: Dict[str, Any],
        email_data: Dict[str, Any]
    ) -> bool:
        """
        Send email to contact
        
        Args:
            contact: Contact information
            email_data: Email content with 'subject' and 'body'
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.email_sender:
            self.logger.error("Email sender not available")
            return False
        
        # Check test mode
        if self.campaign_manager.is_test_mode():
            recipient = self.campaign_manager.get_test_recipient()
            if recipient:
                self.logger.info(f"TEST MODE: Sending to {recipient} instead of {contact.get('email')}")
                contact = contact.copy()
                contact['email'] = recipient
        
        try:
            # Send email
            result = self.email_sender.send(
                to_email=contact['email'],
                subject=email_data['subject'],
                body=email_data['body'],
                from_name=self.config.get('sending', {}).get('gmail', {}).get('from_name', ''),
                from_email=self.config.get('sending', {}).get('gmail', {}).get('from_email', '')
            )
            
            if result:
                self.campaign_manager.record_email_sent(contact['email'])
                self.logger.info(f"Email sent to {contact['email']}")
                return True
            else:
                self.campaign_manager.record_email_failed(contact['email'], "Send returned False")
                return False
                
        except Exception as e:
            error_msg = str(e)
            self.campaign_manager.record_email_failed(contact['email'], error_msg)
            self.logger.error(f"Failed to send email to {contact['email']}: {e}")
            return False

