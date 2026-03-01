"""
Sticker PDF Generator - Main CLI entry point.
"""

import sys
from pathlib import Path
from config_schema import ConfigSchema
from layout import Label
from pdf_writer import StickerPDFWriter, generate_output_filename


def main():
    """Main CLI entry point."""
    
    # Parse arguments
    if len(sys.argv) < 2:
        print("Usage: sticker-generator.exe <labels.txt> [config.json]")
        print()
        print("Example:")
        print("  sticker-generator.exe labels.txt")
        print("  sticker-generator.exe labels.txt custom_config.json")
        return 1
    
    labels_path = Path(sys.argv[1])
    
    # Determine config path
    if len(sys.argv) > 2:
        config_path = Path(sys.argv[2])
    else:
        # Look for config.json in same directory as labels file
        config_path = labels_path.parent / "config.json"
        
        # Fall back to config.json in current directory
        if not config_path.exists():
            config_path = Path("config.json")
    
    # Validate inputs
    if not labels_path.exists():
        print(f"Error: Labels file not found: {labels_path}")
        return 1
    
    try:
        # Load configuration
        if config_path.exists():
            print(f"Loading config from: {config_path}")
            config = ConfigSchema.load_from_file(config_path)
        else:
            print("Using default configuration")
            config = ConfigSchema()
        
        # Read labels
        print(f"Reading labels from: {labels_path}")
        with open(labels_path, 'r', encoding='utf-8') as f:
            labels_text = [line.strip() for line in f if line.strip()]
        
        if not labels_text:
            print("Error: No labels found in file")
            return 1
        
        print(f"Found {len(labels_text)} labels")
        
        # Generate PDF
        pdf_writer = StickerPDFWriter(config)
        output_filename = generate_output_filename()
        output_path = labels_path.parent / output_filename
        
        print(f"Generating PDF...")
        pdf_writer.generate(labels_text, output_path)
        
        print(f"✓ Success! PDF saved to: {output_path}")
        print(f"  Paper size: {config['paperSize']}")
        print(f"  Square size: {config['squareSize_mm']} mm")
        print(f"  Font size: {config['fontSize_pt']} pt")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return 1
    except ValueError as e:
        print(f"Configuration error: {e}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
