"""Web Interface - Simple web UI (Flask)"""
import logging
logger = logging.getLogger(__name__)

class WebInterface:
    def __init__(self, config):
        self.config = config
        logger.info("Web interface initialized")
    
    def start_server(self, port: int = 5000) -> None:
        """Start web server"""
        logger.info(f"Web interface would start on port {port}")

