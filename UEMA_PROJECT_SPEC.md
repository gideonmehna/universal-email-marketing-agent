Universal Email Marketing Agent - Complete Project Specification
A modular, self-monitoring email marketing agent that works with OR without API access

🎯 Core Philosophy
The agent adapts to available resources:

✅ Full API mode: Completely automated (Gemini/Claude generates emails)
✅ Hybrid mode: AI generates templates, human approves/edits
✅ Manual mode: Human writes templates, AI personalizes variables
✅ Graceful degradation: Works even if API fails mid-campaign

Key Innovation: Human-in-the-Loop by Design

📁 Project Structure
universal-email-agent/
├── config/
│   ├── campaigns/
│   │   ├── revine_easter_2026.yaml          ← Campaign config
│   │   ├── template_campaign.yaml           ← Copy for new campaigns
│   │   └── examples/                        ← Example campaigns
│   ├── email_providers/
│   │   ├── gmail.yaml
│   │   ├── smtp.yaml
│   │   └── sendgrid.yaml
│   └── settings.yaml                         ← Global settings
│
├── core/
│   ├── agent.py                              ← Main orchestrator
│   ├── campaign_manager.py                   ← Manages campaign state
│   ├── human_loop.py                         ← Human interaction handler ✨
│   ├── llm_brain.py                          ← LLM integration (optional)
│   └── state_machine.py                      ← Tracks campaign progress
│
├── email_generation/
│   ├── ai_generator.py                       ← AI-powered generation
│   ├── template_engine.py                    ← Variable substitution
│   ├── human_input_handler.py                ← Get human input ✨
│   └── personalization.py                    ← Smart personalization
│
├── email_sending/
│   ├── gmail_sender.py                       ← Gmail API
│   ├── smtp_sender.py                        ← Generic SMTP
│   ├── sendgrid_sender.py                    ← SendGrid API
│   ├── rate_limiter.py                       ← Respect sending limits
│   └── warmup_manager.py                     ← Gradual sending increase
│
├── data_management/
│   ├── contact_loader.py                     ← Load contacts from various sources
│   ├── deduplicator.py                       ← Remove duplicates
│   ├── validator.py                          ← Validate emails
│   └── segmenter.py                          ← Segment contacts
│
├── tracking/
│   ├── opens_tracker.py                      ← Track email opens
│   ├── clicks_tracker.py                     ← Track link clicks
│   ├── replies_tracker.py                    ← Monitor replies
│   └── bounce_handler.py                     ← Handle bounces
│
├── monitoring/
│   ├── health_monitor.py                     ← Overall health
│   ├── metrics_tracker.py                    ← Success/failure tracking
│   ├── progress_reporter.py                  ← Real-time progress
│   ├── self_corrector.py                     ← Auto-fix issues
│   └── delivery_monitor.py                   ← Email deliverability
│
├── workflows/
│   ├── drip_campaign.py                      ← Multi-email sequences
│   ├── follow_up_handler.py                  ← Auto follow-ups
│   ├── ab_testing.py                         ← A/B test emails
│   └── response_handler.py                   ← Handle replies
│
├── human_interface/
│   ├── cli_interface.py                      ← Command-line interaction ✨
│   ├── web_interface.py                      ← Simple web UI (Flask) ✨
│   ├── review_queue.py                       ← Queue for human review ✨
│   └── approval_system.py                    ← Approve before sending ✨
│
├── outputs/
│   ├── campaign_report.py                    ← Generate reports
│   ├── google_sheets_logger.py               ← Log to Sheets
│   └── csv_exporter.py                       ← Export data
│
├── templates/
│   ├── drafts/                               ← Human-written drafts
│   ├── approved/                             ← Approved templates
│   └── variables/                            ← Variable definitions
│
├── credentials/
│   ├── gmail_oauth.json
│   ├── smtp_config.yaml
│   └── api_keys.yaml
│
├── logs/
│   ├── campaigns/                            ← Per-campaign logs
│   ├── emails_sent/                          ← Individual email logs
│   ├── errors/                               ← Error tracking
│   ├── health/                               ← Health reports
│   └── human_inputs/                         ← Human interaction log ✨
│
├── data/
│   ├── contacts/                             ← Contact lists
│   ├── sent/                                 ← Sent email records
│   ├── responses/                            ← Reply tracking
│   └── analytics/                            ← Campaign analytics
│
├── tests/
│   ├── test_email_generation.py
│   ├── test_sending.py
│   └── test_human_loop.py
│
├── requirements.txt
├── README.md
└── main.py                                    ← Run campaigns

🔧 Campaign Configuration Example
config/campaigns/revine_easter_2026.yaml
yaml# Campaign Configuration
campaign:
  name: "ReVine TV - Easter 2026 Outreach"
  description: "Reach Adventist churches for Easter content"
  start_date: "2026-02-15"
  end_date: "2026-03-31"
  timezone: "America/Toronto"

# Operating mode (critical choice)
mode:
  type: "hybrid"  # Options: "full_auto" | "hybrid" | "manual_templates"
  
  # Full auto: AI generates everything
  full_auto:
    enabled: false
    llm_provider: "gemini"
    generate_on_the_fly: true
    human_approval_required: false
  
  # Hybrid: AI generates, human approves
  hybrid:
    enabled: true
    llm_provider: "gemini"
    generate_batch_size: 10         # Generate 10 at a time
    require_approval: true           # Human must approve
    fallback_to_manual: true         # If AI fails, ask human
  
  # Manual: Human writes templates
  manual_templates:
    enabled: false
    template_dir: "templates/drafts/"
    use_ai_for_variables: true      # AI fills in variables

# Contact data source
contacts:
  source: "google_sheets"
  sheet_id: "abc123xyz"              # From scraper agent
  sheet_name: "ReVine Church Database"
  
  required_fields:
    - email
    - church_name
  
  optional_fields:
    - pastor_name
    - city
    - state
    - website
  
  filters:
    - "email is not empty"
    - "country = 'USA' OR country = 'Canada'"
  
  segmentation:
    enabled: true
    segments:
      - name: "has_pastor_name"
        condition: "pastor_name is not empty"
      - name: "no_pastor_name"
        condition: "pastor_name is empty"

# Email generation settings
email_generation:
  # AI-powered generation (if available)
  ai:
    provider: "gemini"               # or "claude", "openai", "none"
    model: "gemini-1.5-pro"
    temperature: 0.7
    max_tokens: 1000
    
    prompts:
      base_prompt: |
        You are writing an email to a Seventh-day Adventist church pastor.
        The email is about ReVine TV, a faith-based streaming service.
        
        Context:
        - Church: {church_name}
        - Pastor: {pastor_name}
        - Location: {city}, {state}
        
        Write a warm, personal email (2-3 paragraphs) that:
        1. Introduces ReVine TV's Easter content
        2. Offers free access for their congregation
        3. Makes it easy to get started
        
        Tone: Friendly, respectful, not salesy
        Length: 150-200 words
      
      personalization_instructions: |
        Personalize based on:
        - If we know pastor's name, address them directly
        - Reference their city/state naturally
        - If church website mentions Easter plans, reference it
  
  # Template-based generation (fallback/manual mode)
  templates:
    directory: "templates/drafts/"
    
    variables:
      - name: "church_name"
        required: true
      - name: "pastor_name"
        required: false
        fallback: "Pastor"
      - name: "city"
        required: false
      - name: "state"
        required: false
      - name: "personal_note"
        required: false
        default: ""
    
    subject_templates:
      - "Free Easter Content for {church_name}"
      - "{pastor_name}, Easter Streaming for Your Congregation"
      - "Blessed Easter Season to {church_name}"
    
    body_template: |
      Dear {pastor_name},
      
      I hope this email finds you well as you prepare for Easter season at {church_name}.
      
      I wanted to share something that might bless your congregation: ReVine TV, a faith-based streaming platform with beautiful Easter content - movies, music, and family-friendly programming.
      
      We're offering free access to all Adventist churches during Easter season. It's a simple way to provide your members with uplifting content they can enjoy with their families.
      
      Would you be interested in learning more? I'd be happy to set up access for {church_name}.
      
      {personal_note}
      
      Blessings,
      [Your Name]
      ReVine TV

# Human-in-the-Loop settings (CRITICAL)
human_loop:
  enabled: true
  
  # When to ask for human input
  triggers:
    - "ai_generation_fails"
    - "before_first_send"           # Always review first batch
    - "low_confidence"              # AI unsure about email
    - "api_unavailable"
  
  # How to get human input
  interface: "cli"                   # Options: "cli" | "web" | "file"
  
  # CLI interface (terminal-based)
  cli:
    show_preview: true
    allow_edit: true
    batch_review: true               # Review 10 at once
  
  # Web interface (browser-based)
  web:
    enabled: false
    port: 5000
    auto_open_browser: true
  
  # File-based (for async work)
  file:
    enabled: true
    review_dir: "data/review_queue/"
    watch_interval: 60               # Check every 60 seconds
  
  # Approval workflow
  approval:
    required_before_send: true
    batch_size: 10                   # Approve 10 emails at once
    timeout_hours: 24                # If no approval, pause campaign
    
  # AI confidence threshold
  confidence:
    require_review_below: 0.7        # If AI confidence < 70%, ask human

# Email sending configuration
sending:
  provider: "gmail"                  # or "smtp", "sendgrid"
  
  # Gmail settings
  gmail:
    credentials_file: "credentials/gmail_oauth.json"
    from_email: "hello@revinedigital.com"
    from_name: "ReVine TV Team"
  
  # SMTP settings (fallback)
  smtp:
    host: "smtp.example.com"
    port: 587
    use_tls: true
    username: "${ENV:SMTP_USER}"
    password: "${ENV:SMTP_PASS}"
  
  # Rate limiting (critical for deliverability)
  rate_limits:
    emails_per_day: 50               # Start low
    emails_per_hour: 10
    delay_between_emails: 30         # 30 seconds
    
    # Warmup schedule (gradually increase)
    warmup:
      enabled: true
      day_1: 20
      day_2: 30
      day_3: 40
      day_4: 50
      day_5_onwards: 50
  
  # Sending schedule
  schedule:
    days: ["Monday", "Tuesday", "Wednesday", "Thursday"]
    hours: "9:00-17:00"              # Business hours in recipient timezone
    timezone: "recipient"            # Use recipient's timezone if known
  
  # Retry logic
  retry:
    max_attempts: 3
    backoff_minutes: [5, 15, 60]     # Retry after 5min, 15min, 1hr
    
  # Testing mode
  test_mode:
    enabled: true                    # Start in test mode
    send_to: "your-test@email.com"
    max_test_sends: 5

# Follow-up sequence
follow_up:
  enabled: true
  
  sequences:
    - name: "no_response"
      trigger: "no_reply_after_days"
      days: 3
      template: "follow_up_1.txt"
      
    - name: "opened_but_no_reply"
      trigger: "opened_but_no_response"
      days: 5
      template: "follow_up_engaged.txt"
  
  max_follow_ups: 2

# Tracking and analytics
tracking:
  opens: true
  clicks: true
  replies: true
  bounces: true
  
  # Tracking pixel
  pixel:
    enabled: true
    domain: "revinedigital.com"
  
  # Link tracking
  links:
    track_all: true
    shorten: false

# Campaign monitoring
monitoring:
  # Health checks
  health:
    check_interval_minutes: 30
    alerts:
      - type: "high_bounce_rate"
        threshold: 0.05              # Alert if >5% bounce
      - type: "low_open_rate"
        threshold: 0.15              # Alert if <15% open
      - type: "sending_stopped"
        threshold_hours: 4           # Alert if no sends in 4h
  
  # Progress reporting
  progress:
    report_interval_minutes: 60
    milestones: [10, 50, 100, 250, 500]  # Report at these counts
  
  # Success metrics
  goals:
    target_sends: 500
    target_open_rate: 0.25           # 25%
    target_reply_rate: 0.05          # 5%
    target_signup_rate: 0.10         # 10%

# Output and reporting
output:
  # Real-time logging
  log_to_sheets: true
  sheet_name: "ReVine Email Campaign Tracking"
  
  # Daily reports
  daily_report:
    enabled: true
    send_to: "your-email@example.com"
    format: "html"
  
  # Final report
  final_report:
    generate: true
    include_analytics: true
    export_csv: true

# Error handling
error_handling:
  # When emails fail to send
  on_send_failure:
    action: "pause_and_alert"        # or "skip", "retry"
    pause_duration_minutes: 30
  
  # When AI generation fails
  on_generation_failure:
    action: "request_human_input"    # Fallback to human
  
  # When API unavailable
  on_api_unavailable:
    action: "switch_to_templates"    # Use manual templates
    notify: true

# Safety and compliance
safety:
  # Unsubscribe handling
  unsubscribe:
    enabled: true
    link_text: "Unsubscribe"
    auto_process: true
  
  # Spam prevention
  spam_prevention:
    check_spam_score: true
    max_spam_score: 5
    avoid_spam_words: true
  
  # Legal compliance
  compliance:
    include_physical_address: true
    address: "123 Main St, Toronto, ON, Canada"
    include_company_name: true

🧠 Human-in-the-Loop System
core/human_loop.py
python"""
Human-in-the-Loop Handler
Manages interaction with humans when AI isn't available or needs help
"""

import json
import time
from pathlib import Path
from datetime import datetime
from enum import Enum

class InputMethod(Enum):
    CLI = "cli"
    WEB = "web"
    FILE = "file"

class HumanLoopHandler:
    """
    Handles getting input from humans when needed
    """
    
    def __init__(self, config):
        self.config = config
        self.human_loop_config = config.get('human_loop', {})
        self.interface_type = self.human_loop_config.get('interface', 'cli')
        
        # Create directories
        self.review_dir = Path('data/review_queue')
        self.approved_dir = Path('data/approved')
        self.review_dir.mkdir(parents=True, exist_ok=True)
        self.approved_dir.mkdir(parents=True, exist_ok=True)
    
    def should_request_human_input(self, trigger, context=None):
        """
        Decide if we should ask for human input
        """
        triggers = self.human_loop_config.get('triggers', [])
        
        if trigger in triggers:
            return True
        
        # Check AI confidence
        if trigger == "low_confidence" and context:
            threshold = self.human_loop_config.get('confidence', {}).get('require_review_below', 0.7)
            if context.get('confidence', 1.0) < threshold:
                return True
        
        return False
    
    def request_email_generation(self, contact, context):
        """
        Ask human to write/edit an email
        
        Returns: email_content dict or None
        """
        print("\n" + "="*70)
        print("🙋 HUMAN INPUT REQUIRED: Email Generation")
        print("="*70)
        
        print(f"\nRecipient: {contact.get('email')}")
        print(f"Church: {contact.get('church_name', 'Unknown')}")
        print(f"Pastor: {contact.get('pastor_name', 'Unknown')}")
        print(f"\nContext: {context.get('reason', 'AI generation unavailable')}")
        
        if self.interface_type == 'cli':
            return self._cli_email_input(contact, context)
        elif self.interface_type == 'file':
            return self._file_email_input(contact, context)
        else:
            print("⚠️  Web interface not implemented yet, falling back to CLI")
            return self._cli_email_input(contact, context)
    
    def _cli_email_input(self, contact, context):
        """
        Get email input via command line
        """
        print("\n📝 Options:")
        print("  1. Write email now (opens text editor)")
        print("  2. Use template with variables")
        print("  3. Skip this contact")
        print("  4. Pause campaign (resume later)")
        
        choice = input("\nYour choice (1-4): ").strip()
        
        if choice == '1':
            return self._write_email_interactively(contact)
        
        elif choice == '2':
            return self._fill_template(contact)
        
        elif choice == '3':
            print("⏭️  Skipping this contact")
            return None
        
        elif choice == '4':
            print("⏸️  Campaign paused. Run again to resume.")
            raise PauseCampaignException("User requested pause")
        
        else:
            print("❌ Invalid choice, skipping contact")
            return None
    
    def _write_email_interactively(self, contact):
        """
        Let human write email in terminal
        """
        print("\n✍️  Write your email:")
        print("   (Type your email line by line, enter 'DONE' on a new line to finish)")
        print("-" * 70)
        
        subject = input("Subject: ")
        print("\nBody:")
        
        body_lines = []
        while True:
            line = input()
            if line.strip().upper() == 'DONE':
                break
            body_lines.append(line)
        
        body = '\n'.join(body_lines)
        
        # Preview
        print("\n" + "="*70)
        print("PREVIEW")
        print("="*70)
        print(f"To: {contact['email']}")
        print(f"Subject: {subject}")
        print(f"\n{body}")
        print("="*70)
        
        confirm = input("\nSend this email? (yes/no/edit): ").strip().lower()
        
        if confirm == 'yes':
            return {'subject': subject, 'body': body, 'source': 'human_cli'}
        elif confirm == 'edit':
            return self._write_email_interactively(contact)  # Recursive
        else:
            return None
    
    def _fill_template(self, contact):
        """
        Use template with variable substitution
        """
        templates_dir = Path('templates/drafts')
        templates = list(templates_dir.glob('*.txt'))
        
        if not templates:
            print("❌ No templates found in templates/drafts/")
            return self._write_email_interactively(contact)
        
        print("\n📄 Available templates:")
        for i, template in enumerate(templates, 1):
            print(f"  {i}. {template.name}")
        
        choice = input("\nSelect template (number): ").strip()
        
        try:
            template_path = templates[int(choice) - 1]
            with open(template_path) as f:
                template_content = f.read()
            
            # Parse subject and body
            lines = template_content.split('\n')
            subject_line = lines[0].replace('Subject:', '').strip()
            body = '\n'.join(lines[1:]).strip()
            
            # Fill variables
            filled_subject = self._fill_variables(subject_line, contact)
            filled_body = self._fill_variables(body, contact)
            
            # Show preview
            print("\n" + "="*70)
            print("PREVIEW (with variables filled)")
            print("="*70)
            print(f"To: {contact['email']}")
            print(f"Subject: {filled_subject}")
            print(f"\n{filled_body}")
            print("="*70)
            
            confirm = input("\nSend this email? (yes/no): ").strip().lower()
            
            if confirm == 'yes':
                return {
                    'subject': filled_subject,
                    'body': filled_body,
                    'source': f'template_{template_path.name}'
                }
        
        except (IndexError, ValueError):
            print("❌ Invalid selection")
        
        return None
    
    def _fill_variables(self, text, contact):
        """
        Replace variables like {church_name} with actual data
        """
        for key, value in contact.items():
            placeholder = '{' + key + '}'
            if placeholder in text:
                text = text.replace(placeholder, str(value or ''))
        
        # Handle common missing variables
        if '{pastor_name}' in text and not contact.get('pastor_name'):
            text = text.replace('{pastor_name}', 'Pastor')
        
        return text
    
    def _file_email_input(self, contact, context):
        """
        File-based input for async human work
        
        Creates a file with contact info, waits for human to fill it out
        """
        # Create review file
        review_id = f"{int(time.time())}_{contact['email'].replace('@', '_at_')}"
        review_file = self.review_dir / f"{review_id}.json"
        
        review_data = {
            'contact': contact,
            'context': context,
            'timestamp': datetime.now().isoformat(),
            'status': 'pending',
            'instructions': """
Fill in the email below, then change status to 'approved'.
If you want to skip this contact, change status to 'skip'.
            """,
            'email': {
                'subject': '',
                'body': ''
            }
        }
        
        with open(review_file, 'w') as f:
            json.dump(review_data, f, indent=2)
        
        print(f"\n📁 Review file created: {review_file}")
        print("   Edit the file and change status to 'approved' when ready")
        
        # Wait for human to complete review
        return self._wait_for_file_approval(review_file)
    
    def _wait_for_file_approval(self, review_file):
        """
        Wait for human to approve the email via file
        """
        watch_interval = self.human_loop_config.get('file', {}).get('watch_interval', 60)
        timeout_hours = self.human_loop_config.get('approval', {}).get('timeout_hours', 24)
        timeout_seconds = timeout_hours * 3600
        
        start_time = time.time()
        
        print(f"⏳ Waiting for approval (timeout: {timeout_hours}h)...")
        
        while True:
            if not review_file.exists():
                print("❌ Review file deleted, skipping contact")
                return None
            
            with open(review_file) as f:
                review_data = json.load(f)
            
            status = review_data.get('status')
            
            if status == 'approved':
                print("✅ Email approved!")
                
                # Move to approved folder
                approved_file = self.approved_dir / review_file.name
                review_file.rename(approved_file)
                
                return review_data['email']
            
            elif status == 'skip':
                print("⏭️  Contact skipped by human")
                review_file.unlink()
                return None
            
            # Check timeout
            if time.time() - start_time > timeout_seconds:
                print(f"⏰ Timeout reached ({timeout_hours}h), pausing campaign")
                raise PauseCampaignException("Human approval timeout")
            
            # Wait before checking again
            time.sleep(watch_interval)
    
    def batch_review(self, emails_to_review):
        """
        Review multiple emails at once
        """
        print("\n" + "="*70)
        print(f"📬 BATCH REVIEW: {len(emails_to_review)} emails")
        print("="*70)
        
        approved = []
        
        for i, email_data in enumerate(emails_to_review, 1):
            print(f"\n--- Email {i}/{len(emails_to_review)} ---")
            print(f"To: {email_data['contact']['email']}")
            print(f"Subject: {email_data['email']['subject']}")
            print(f"Body:\n{email_data['email']['body'][:200]}...")
            
            choice = input("\nApprove? (y/n/edit/quit): ").strip().lower()
            
            if choice == 'y':
                approved.append(email_data)
                print("✅ Approved")
            
            elif choice == 'edit':
                edited = self._write_email_interactively(email_data['contact'])
                if edited:
                    email_data['email'] = edited
                    approved.append(email_data)
                    print("✅ Edited and approved")
            
            elif choice == 'quit':
                print("🛑 Batch review stopped")
                break
            
            else:
                print("❌ Skipped")
        
        return approved


class PauseCampaignException(Exception):
    """Raised when campaign should be paused for human intervention"""
    pass

💡 Usage Examples
Scenario 1: Full AI Mode (When API Available)
bash# Run with AI generating everything
python main.py config/campaigns/revine_easter_2026.yaml --mode full_auto
What happens:

✅ AI generates all emails
✅ Sends automatically (within rate limits)
✅ No human input needed
✅ Monitors and self-corrects


Scenario 2: Hybrid Mode (AI + Human Approval)
bash# Run with human approval required
python main.py config/campaigns/revine_easter_2026.yaml --mode hybrid
What happens:

✅ AI generates batch of 10 emails
🙋 Shows them to you for approval
✅ You approve/edit/reject
✅ Sends approved emails
🔄 Repeats


Scenario 3: Manual Templates Mode (No AI)
bash# Run with pre-written templates
python main.py config/campaigns/revine_easter_2026.yaml --mode manual_templates
What happens:

✅ Uses templates from templates/drafts/
✅ Fills in variables ({church_name}, etc.)
🙋 Shows preview
✅ Sends after approval


Scenario 4: AI Fails Mid-Campaign
What happens automatically:

🔴 AI API returns error
🤖 Agent detects failure
🔄 Switches to manual mode
🙋 Asks you: "AI unavailable, provide template?"
✅ You provide template
✅ Campaign continues with templates

No campaign interruption!

🎯 Modern Coding Practices Included
1. Type Hints (Python 3.10+)
pythonfrom typing import Optional, Dict, List
from dataclasses import dataclass

@dataclass
class Email:
    subject: str
    body: str
    recipient: str
    metadata: Dict[str, any]
    
def generate_email(contact: Dict[str, str], config: Dict) -> Optional[Email]:
    ...
2. Async/Await for Concurrent Operations
pythonimport asyncio

async def send_emails_concurrent(emails: List[Email], max_concurrent: int = 5):
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def send_one(email):
        async with semaphore:
            return await email_sender.send_async(email)
    
    results = await asyncio.gather(*[send_one(e) for e in emails])
    return results
3. Pydantic for Config Validation
pythonfrom pydantic import BaseModel, EmailStr, Field

class CampaignConfig(BaseModel):
    name: str
    contacts_min: int = Field(gt=0)
    emails_per_day: int = Field(gt=0, le=500)
    from_email: EmailStr
4. Dependency Injection
pythonclass EmailAgent:
    def __init__(
        self,
        email_sender: EmailSender,
        contact_loader: ContactLoader,
        metrics_tracker: MetricsTracker
    ):
        self.sender = email_sender
        self.loader = contact_loader
        self.metrics = metrics_tracker
5. State Machine for Campaign Progress
pythonfrom enum import Enum

class CampaignState(Enum):
    INITIALIZED = "initialized"
    GENERATING_EMAILS = "generating"
    AWAITING_APPROVAL = "awaiting_approval"
    SENDING = "sending"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
6. Proper Logging
pythonimport logging
import structlog

logger = structlog.get_logger()

logger.info(
    "email_sent",
    recipient=email.recipient,
    campaign_id=campaign.id,
    timestamp=datetime.now()
)
7. Environment Variables
pythonfrom pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str
    smtp_password: str
    
    class Config:
        env_file = ".env"
8. Testing
pythonimport pytest
from unittest.mock import Mock

@pytest.fixture
def mock_llm():
    llm = Mock()
    llm.generate.return_value = "Test email content"
    return llm

def test_email_generation(mock_llm):
    generator = EmailGenerator(llm=mock_llm)
    result = generator.generate(contact={"email": "test@example.com"})
    assert result is not None

📊 Is This Possible?
YES, absolutely possible!
The Hybrid Approach Works Because:

Graceful Degradation

AI available → Use it
AI fails → Fallback to templates
Templates fail → Ask human


State Persistence

Campaign progress saved to disk
Can pause/resume anytime
No data loss on crashes


Multiple Input Methods

CLI (fast for tech users)
File-based (async, flexible)
Web UI (user-friendly) - optional


Cost Control

No AI → No API costs
With AI → Only pay for what you use
Hybrid → Best of both worlds