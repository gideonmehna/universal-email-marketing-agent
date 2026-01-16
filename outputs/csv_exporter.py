"""CSV Exporter - Export data to CSV"""
import logging
logger = logging.getLogger(__name__)

class CSVExporter:
    def __init__(self):
        logger.info("CSV exporter initialized")
    
    def export(self, data: list, filename: str) -> None:
        """Export data to CSV"""
        import csv
        from pathlib import Path
        with open(Path(f"data/analytics/{filename}"), 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys() if data else [])
            writer.writeheader()
            writer.writerows(data)

