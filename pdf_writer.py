"""
PDF generation for sticker sheets.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib import colors
from config_schema import ConfigSchema
from layout import Label, GridLayout


class StickerPDFWriter:
    """Generates print-ready sticker PDF."""
    
    PAPER_SIZES_REPORTLAB = {
        "A4": A4,
        "Letter": LETTER,
    }
    
    def __init__(self, config: ConfigSchema):
        """
        Initialize PDF writer.
        
        Args:
            config: Configuration object
        """
        self.config = config
    
    def generate(
        self, 
        labels_text: List[str], 
        output_path: Path
    ) -> Path:
        """
        Generate sticker PDF from label texts.
        
        Args:
            labels_text: List of label text strings
            output_path: Path where PDF will be saved
            
        Returns:
            Path to generated PDF
        """
        if not labels_text:
            raise ValueError("No labels provided")
        
        # Create Label objects
        labels = [Label(text, self.config) for text in labels_text]
        
        # Calculate layout
        layout = GridLayout(labels, self.config)
        
        # Get page size
        paper_size = self.config["paperSize"]
        page_size = self.PAPER_SIZES_REPORTLAB[paper_size]
        
        # Create canvas
        c = canvas.Canvas(str(output_path), pagesize=page_size)
        
        # Set up font
        try:
            c.setFont(self.config["fontName"], self.config["fontSize_pt"])
        except:
            # Fallback to Helvetica if font not available
            c.setFont("Helvetica", self.config["fontSize_pt"])
        
        # Draw all labels
        self._draw_labels(c, layout)
        
        # Save
        c.save()
        return output_path
    
    def _draw_labels(self, c: canvas.Canvas, layout: GridLayout):
        """
        Draw all positioned labels on canvas.

        Args:
            c: ReportLab canvas object
            layout: GridLayout with positioned labels
        """
        square_size = self.config["squareSize_mm"]
        h_gap = self.config["horizontalGap_mm"]
        draw_cut_lines = self.config["drawCutLines"]
        
        # Convert mm to points for all measurements
        square_size_pt = square_size * ConfigSchema.MM_TO_PT
        h_gap_pt = h_gap * ConfigSchema.MM_TO_PT
        
        for position in layout.get_positions():
            label = position["label"]
            x_mm = position["x_mm"]
            y_mm = position["y_mm"]
            
            # Convert to points
            # Note: ReportLab uses bottom-left origin, so we need to flip Y
            page_height_pt = c._pagesize[1]
            x_pt = x_mm * ConfigSchema.MM_TO_PT
            y_pt = page_height_pt - (y_mm + square_size) * ConfigSchema.MM_TO_PT
            
            # Draw rectangle for this label
            c.setLineWidth(0.5)
            c.setStrokeColor(colors.black)
            
            if label.square_count == 1:
                # Single square: draw as a square
                c.rect(x_pt, y_pt, square_size_pt, square_size_pt)
            else:
                # Multiple squares: draw as a single continuous rectangle
                # Rectangle width = num_squares * square_size + (num_squares - 1) * gap
                rect_width_pt = (
                    label.square_count * square_size_pt + 
                    (label.square_count - 1) * h_gap_pt
                )
                c.rect(x_pt, y_pt, rect_width_pt, square_size_pt)
            
            # Draw text centered in the label area
            self._draw_label_text(c, label, x_mm, y_mm, page_height_pt)
    
    def _draw_label_text(
        self, 
        c: canvas.Canvas, 
        label: Label, 
        x_mm: float, 
        y_mm: float, 
        page_height_pt: float
    ):
        """
        Draw wrapped text inside label area, centered both horizontally and vertically.
        
        Args:
            c: ReportLab canvas
            label: Label object with text
            x_mm: Left edge in mm
            y_mm: Top edge in mm
            page_height_pt: Page height in points (for Y coordinate flip)
        """
        square_size = self.config["squareSize_mm"]
        h_gap = self.config["horizontalGap_mm"]
        font_size_pt = self.config["fontSize_pt"]
        
        # Get wrapped lines
        lines, _ = label.get_wrapped_lines()
        
        # Calculate label dimensions
        label_width_mm = (
            label.square_count * square_size + 
            (label.square_count - 1) * h_gap
        )
        
        # Convert to points
        label_width_pt = label_width_mm * ConfigSchema.MM_TO_PT
        square_size_pt = square_size * ConfigSchema.MM_TO_PT
        x_pt = x_mm * ConfigSchema.MM_TO_PT
        
        # Calculate square center in ReportLab coordinates (bottom-left origin)
        # y_mm is the top edge, so center Y is at y_mm + square_size / 2
        square_center_y_mm = y_mm + square_size / 2
        square_center_y_pt = page_height_pt - square_center_y_mm * ConfigSchema.MM_TO_PT
        
        # Calculate text vertical spacing (line height)
        line_height_pt = font_size_pt * 1.2
        total_text_height_pt = len(lines) * line_height_pt - (line_height_pt - font_size_pt)
        
        # Calculate starting Y position for first line (positioned to center the block)
        # In ReportLab, drawString positions the baseline of text
        # Typical ascender height is ~0.75 * font_size, so baseline is ~0.25 below the top
        ascender_height_pt = font_size_pt * 0.75
        start_y_pt = square_center_y_pt + total_text_height_pt / 2 - ascender_height_pt
        
        # Set font color
        c.setFillColor(colors.black)
        
        # Draw each line
        for i, line in enumerate(lines):
            # Position each line below the previous one
            line_y_pt = start_y_pt - i * line_height_pt
            
            # Calculate text width to center horizontally
            try:
                from reportlab.pdfbase import pdfmetrics
                text_width_pt = pdfmetrics.stringWidth(
                    line,
                    self.config["fontName"],
                    font_size_pt
                )
            except:
                text_width_pt = len(line) * font_size_pt * 0.6
            
            # Center text horizontally
            text_x_pt = x_pt + (label_width_pt - text_width_pt) / 2
            c.drawString(text_x_pt, line_y_pt, line)


def generate_output_filename() -> str:
    """Generate timestamped output filename."""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M")
    return f"labels_{timestamp}.pdf"
