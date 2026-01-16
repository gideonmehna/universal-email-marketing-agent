"""CLI Interface - Command-line interaction"""
import logging
logger = logging.getLogger(__name__)

class CLIInterface:
    def __init__(self, config):
        self.config = config
        logger.info("CLI interface initialized")
    
    def show_menu(self) -> str:
        """Show main menu"""
        return input("Select option: ")

