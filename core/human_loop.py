"""
Human-in-the-Loop Handler
Manages interaction with humans when AI isn't available or needs help
"""

import json
import time
from pathlib import Path
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class InputMethod(Enum):
    """Input method types"""
    CLI = "cli"
    WEB = "web"
    FILE = "file"


class PauseCampaignException(Exception):
    """Raised when campaign should be paused for human intervention"""
    pass


class HumanLoopHandler:
    """
    Handles getting input from humans when needed
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize human loop handler
        
        Args:
            config: Campaign configuration dictionary
        """
        self.config = config
        self.human_loop_config = config.get('human_loop', {})
        self.interface_type = self.human_loop_config.get('interface', 'cli')
        
        # Create directories
        self.review_dir = Path('data/review_queue')
        self.approved_dir = Path('data/approved')
        self.review_dir.mkdir(parents=True, exist_ok=True)
        self.approved_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Human loop handler initialized with interface: {self.interface_type}")
    
    def should_request_human_input(self, trigger: str, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Decide if we should ask for human input
        
        Args:
            trigger: Reason for requesting input (e.g., "ai_generation_fails")
            context: Optional context dictionary with additional info
            
        Returns:
            True if human input should be requested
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
    
    def request_email_generation(self, contact: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Ask human to write/edit an email
        
        Args:
            contact: Contact information dictionary
            context: Context about why human input is needed
            
        Returns:
            email_content dict with 'subject' and 'body' keys, or None if skipped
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
    
    def _cli_email_input(self, contact: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Get email input via command line
        
        Args:
            contact: Contact information
            context: Request context
            
        Returns:
            Email dict or None
        """
        print("\n📝 Options:")
        print("  1. Write email now (interactive)")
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
    
    def _write_email_interactively(self, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Let human write email in terminal
        
        Args:
            contact: Contact information
            
        Returns:
            Email dict or None
        """
        print("\n✍️  Write your email:")
        print("   (Type your email line by line, enter 'DONE' on a new line to finish)")
        print("-" * 70)
        
        subject = input("Subject: ")
        print("\nBody:")
        
        body_lines = []
        while True:
            try:
                line = input()
                if line.strip().upper() == 'DONE':
                    break
                body_lines.append(line)
            except (EOFError, KeyboardInterrupt):
                print("\n⚠️  Input cancelled")
                return None
        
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
    
    def _fill_template(self, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Use template with variable substitution
        
        Args:
            contact: Contact information
            
        Returns:
            Email dict or None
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
            with open(template_path, 'r', encoding='utf-8') as f:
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
        
        except (IndexError, ValueError) as e:
            logger.warning(f"Invalid template selection: {e}")
            print("❌ Invalid selection")
        
        return None
    
    def _fill_variables(self, text: str, contact: Dict[str, Any]) -> str:
        """
        Replace variables like {church_name} with actual data
        
        Args:
            text: Template text with placeholders
            contact: Contact data dictionary
            
        Returns:
            Text with variables filled in
        """
        for key, value in contact.items():
            placeholder = '{' + key + '}'
            if placeholder in text:
                text = text.replace(placeholder, str(value or ''))
        
        # Handle common missing variables
        if '{pastor_name}' in text and not contact.get('pastor_name'):
            text = text.replace('{pastor_name}', 'Pastor')
        
        return text
    
    def _file_email_input(self, contact: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        File-based input for async human work
        
        Creates a file with contact info, waits for human to fill it out
        
        Args:
            contact: Contact information
            context: Request context
            
        Returns:
            Email dict or None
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
        
        try:
            with open(review_file, 'w', encoding='utf-8') as f:
                json.dump(review_data, f, indent=2)
            
            print(f"\n📁 Review file created: {review_file}")
            print("   Edit the file and change status to 'approved' when ready")
            
            # Wait for human to complete review
            return self._wait_for_file_approval(review_file)
        except Exception as e:
            logger.error(f"Failed to create review file: {e}")
            print(f"❌ Error creating review file: {e}")
            return None
    
    def _wait_for_file_approval(self, review_file: Path) -> Optional[Dict[str, Any]]:
        """
        Wait for human to approve the email via file
        
        Args:
            review_file: Path to review file
            
        Returns:
            Email dict or None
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
            
            try:
                with open(review_file, 'r', encoding='utf-8') as f:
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
            except json.JSONDecodeError as e:
                logger.warning(f"Invalid JSON in review file: {e}, waiting...")
                time.sleep(watch_interval)
            except Exception as e:
                logger.error(f"Error reading review file: {e}")
                time.sleep(watch_interval)
    
    def batch_review(self, emails_to_review: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Review multiple emails at once
        
        Args:
            emails_to_review: List of email dicts with 'contact' and 'email' keys
            
        Returns:
            List of approved emails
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
            
            try:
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
            except (EOFError, KeyboardInterrupt):
                print("\n⚠️  Review interrupted")
                break
        
        return approved

