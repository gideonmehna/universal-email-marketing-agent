"""
Main entry point for Universal Email Marketing Agent

Usage:
    python main.py config/campaigns/revine_easter_2026.yaml
    python main.py config/campaigns/revine_easter_2026.yaml --mode hybrid
"""

import sys
import argparse
from pathlib import Path
import logging

from core.agent import EmailMarketingAgent


def setup_logging(verbose: bool = False) -> None:
    """Set up logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/agent.log', encoding='utf-8')
        ]
    )


def main() -> None:
    """Main function to run the email marketing agent"""
    parser = argparse.ArgumentParser(
        description='Universal Email Marketing Agent - Autonomous email campaigns'
    )
    parser.add_argument(
        'config',
        type=str,
        help='Path to campaign configuration YAML file'
    )
    parser.add_argument(
        '--mode',
        type=str,
        choices=['full_auto', 'hybrid', 'manual_templates'],
        help='Override operating mode (optional)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set up logging
    setup_logging(args.verbose)
    
    # Validate config file exists
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Configuration file not found: {args.config}")
        sys.exit(1)
    
    try:
        # Create and run agent
        agent = EmailMarketingAgent(config_path)
        
        # Override mode if specified
        if args.mode:
            agent.config['mode']['type'] = args.mode
            logging.info(f"Mode overridden to: {args.mode}")
        
        # Run campaign
        results = agent.run()
        
        # Print summary
        print("\n" + "="*70)
        print("CAMPAIGN SUMMARY")
        print("="*70)
        print(f"Status: {results.get('status', 'unknown')}")
        print(f"Campaign ID: {results.get('campaign_id', 'unknown')}")
        
        if 'contacts_loaded' in results:
            print(f"Contacts loaded: {results['contacts_loaded']}")
        if 'emails_sent' in results:
            print(f"Emails sent: {results['emails_sent']}")
        if 'emails_failed' in results:
            print(f"Emails failed: {results['emails_failed']}")
        
        print("="*70)
        print("\n✓ Campaign execution completed!")
        print(f"✓ Check logs/campaigns/ for detailed logs")
        
        sys.exit(0)
        
    except KeyboardInterrupt:
        print("\n\n⚠ Campaign interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logging.exception("Campaign execution failed")
        sys.exit(1)


if __name__ == '__main__':
    main()

