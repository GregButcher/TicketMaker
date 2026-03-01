"""
Configuration schema validation for sticker generator.
"""

import json
from pathlib import Path
from typing import Dict, Any


class ConfigSchema:
    """Validates and manages sticker generator configuration."""
    
    DEFAULTS = {
        "paperSize": "A4",
        "squareSize_mm": 18,
        "fontName": "Helvetica",
        "fontSize_pt": 7,
        "margin_mm": 10,
        "horizontalGap_mm": 2,
        "verticalGap_mm": 2,
        "maxSquaresPerRow": 12,
        "drawCutLines": True
    }
    
    PAPER_SIZES = {
        "A4": (210, 297),      # mm
        "Letter": (216, 279),   # mm
    }
    
    # Conversion constant
    MM_TO_PT = 2.83464567
    
    def __init__(self, config_dict: Dict[str, Any] = None):
        """Initialize with optional config dictionary."""
        self.config = self.DEFAULTS.copy()
        if config_dict:
            self.config.update(config_dict)
        self._validate()
    
    def _validate(self):
        """Validate configuration values."""
        if self.config["paperSize"] not in self.PAPER_SIZES:
            raise ValueError(
                f"Invalid paperSize. Must be one of: {list(self.PAPER_SIZES.keys())}"
            )
        
        if self.config["squareSize_mm"] <= 0:
            raise ValueError("squareSize_mm must be positive")
        
        if self.config["fontSize_pt"] <= 0:
            raise ValueError("fontSize_pt must be positive")
        
        if self.config["margin_mm"] < 0:
            raise ValueError("margin_mm cannot be negative")
        
        if self.config["horizontalGap_mm"] < 0:
            raise ValueError("horizontalGap_mm cannot be negative")
        
        if self.config["verticalGap_mm"] < 0:
            raise ValueError("verticalGap_mm cannot be negative")
        
        if self.config["maxSquaresPerRow"] <= 0:
            raise ValueError("maxSquaresPerRow must be positive")
    
    @staticmethod
    def load_from_file(config_path: Path) -> "ConfigSchema":
        """Load configuration from JSON file."""
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {e}")
        
        return ConfigSchema(data)
    
    def get(self, key: str, default=None):
        """Get config value."""
        return self.config.get(key, default)
    
    def __getitem__(self, key: str):
        """Dictionary-style access."""
        return self.config[key]
    
    def __repr__(self):
        return f"ConfigSchema({self.config})"
