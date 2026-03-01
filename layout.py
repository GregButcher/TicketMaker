"""
Layout engine for sticker placement and text fitting.
"""

from typing import List, Tuple
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4, LETTER
from config_schema import ConfigSchema


class TextWrapper:
    """Wraps text to fit within available width."""
    
    def __init__(self, font_name: str, font_size_pt: float):
        """Initialize with font info."""
        self.font_name = font_name
        self.font_size_pt = font_size_pt
    
    def wrap_text(self, text: str, width_mm: float) -> Tuple[List[str], float, bool]:
        """
        Wrap text to fit within width_mm.
        
        Args:
            text: Text to wrap
            width_mm: Available width in millimeters
            
        Returns:
            Tuple of (lines, height_mm, fits) where:
            - lines is list of wrapped lines
            - height_mm is the total height needed in mm
            - fits is True if all words fit within the width, False if any word exceeds it
        """
        width_pt = width_mm * ConfigSchema.MM_TO_PT
        
        # Split into words
        words = text.split()
        lines = []
        current_line = []
        fits = True  # Track if all words fit
        
        for word in words:
            # Measure the single word
            try:
                word_width_pt = pdfmetrics.stringWidth(
                    word, 
                    self.font_name, 
                    self.font_size_pt
                )
            except:
                # Fallback if font not available
                word_width_pt = len(word) * self.font_size_pt * 0.6
            
            # If a single word exceeds width, mark as not fitting
            if word_width_pt > width_pt:
                fits = False
            
            test_line = current_line + [word]
            test_text = " ".join(test_line)
            
            try:
                line_width_pt = pdfmetrics.stringWidth(
                    test_text, 
                    self.font_name, 
                    self.font_size_pt
                )
            except:
                # Fallback if font not available
                line_width_pt = len(test_text) * self.font_size_pt * 0.6
            
            if line_width_pt <= width_pt:
                current_line = test_line
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(" ".join(current_line))
        
        # Calculate height: line spacing is typically 1.2x font size
        line_height_pt = self.font_size_pt * 1.2
        line_height_mm = line_height_pt / ConfigSchema.MM_TO_PT
        height_mm = len(lines) * line_height_mm
        
        return lines, height_mm, fits


class Label:
    """Represents a single label with its sticker allocation."""
    
    def __init__(self, text: str, config: ConfigSchema):
        """
        Initialize label and determine required squares.
        
        Args:
            text: Label text
            config: Configuration object
        """
        self.text = text.strip()
        self.config = config
        self.square_count = self._determine_square_count()
    
    def _determine_square_count(self) -> int:
        """
        Determine minimum number of squares needed for text.
        Expands horizontally in integer multiples of square size until text fits.
        """
        if not self.text:
            return 1
        
        square_size = self.config["squareSize_mm"]
        h_gap = self.config["horizontalGap_mm"]
        padding = 1.5  # mm on each side
        usable_height = square_size - 2 * padding
        
        wrapper = TextWrapper(
            self.config["fontName"],
            self.config["fontSize_pt"]
        )
        
        # Try progressively more squares
        for num_squares in range(1, self.config["maxSquaresPerRow"] + 1):
            # Calculate actual total width for num_squares
            # Width = num_squares * square_size + (num_squares - 1) * gap - padding on edges
            total_width = num_squares * square_size + (num_squares - 1) * h_gap
            available_width = total_width - 2 * padding
            
            lines, height_mm, fits = wrapper.wrap_text(self.text, available_width)
            
            # Check if it fits both vertically AND all words fit horizontally
            if fits and height_mm <= usable_height:
                return num_squares
        
        # If it doesn't fit even at max squares, still use max to ensure text displays
        # (it will wrap across multiple lines if necessary)
        return self.config["maxSquaresPerRow"]
    
    def get_wrapped_lines(self) -> Tuple[List[str], float]:
        """Get wrapped text lines for this label."""
        square_size = self.config["squareSize_mm"]
        h_gap = self.config["horizontalGap_mm"]
        padding = 1.5
        
        # Calculate actual total width for allocated squares
        total_width = self.square_count * square_size + (self.square_count - 1) * h_gap
        available_width = total_width - 2 * padding
        
        wrapper = TextWrapper(
            self.config["fontName"],
            self.config["fontSize_pt"]
        )
        
        lines, height, _ = wrapper.wrap_text(self.text, available_width)
        return lines, height


class GridLayout:
    """Calculates grid layout for all labels on the page."""
    
    def __init__(self, labels: List[Label], config: ConfigSchema):
        """
        Initialize grid layout.
        
        Args:
            labels: List of Label objects
            config: Configuration object
        """
        self.labels = labels
        self.config = config
        self.positioned_labels = []
        self._calculate_layout()
    
    def _calculate_layout(self):
        """Calculate positions for all labels."""
        paper_series = self.config["paperSize"]
        paper_width_mm, paper_height_mm = ConfigSchema.PAPER_SIZES[paper_series]
        
        margin = self.config["margin_mm"]
        square_size = self.config["squareSize_mm"]
        h_gap = self.config["horizontalGap_mm"]
        v_gap = self.config["verticalGap_mm"]
        
        printable_width = paper_width_mm - 2 * margin
        printable_height = paper_height_mm - 2 * margin
        
        cursor_x = margin
        cursor_y = margin
        
        for label in self.labels:
            label_width = label.square_count * square_size + (label.square_count - 1) * h_gap
            
            # Check if we need to move to next row
            if cursor_x + label_width > margin + printable_width:
                # Move to next row
                cursor_x = margin
                cursor_y += square_size + v_gap
                
                # Check if we've run out of space
                if cursor_y + square_size > margin + printable_height:
                    raise ValueError(
                        f"Label '{label.text}' does not fit on page. "
                        "Consider reducing font size or square size."
                    )
            
            self.positioned_labels.append({
                "label": label,
                "x_mm": cursor_x,
                "y_mm": cursor_y,
            })
            
            cursor_x += label_width + h_gap
    
    def get_positions(self):
        """Get list of positioned labels."""
        return self.positioned_labels
