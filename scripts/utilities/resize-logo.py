#!/usr/bin/env python3

"""
LightCHAT Logo Resizer
Resize the LightCHAT logo to be square while maintaining aspect ratio
"""

import os
import sys
from PIL import Image, ImageOps

def resize_logo_to_square(input_path, output_path=None, size=512):
    """
    Resize an image to be square by adding padding if needed
    
    Args:
        input_path: Path to input image
        output_path: Path for output image (optional)
        size: Target size for square image (default: 512x512)
    """
    try:
        # Open the image
        with Image.open(input_path) as img:
            print(f"Original image size: {img.size}")
            
            # Convert to RGBA if not already (to support transparency)
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # Calculate the size needed to make it square
            max_dimension = max(img.size)
            
            # Create a new square image with transparent background
            square_img = Image.new('RGBA', (max_dimension, max_dimension), (0, 0, 0, 0))
            
            # Calculate position to center the original image
            x = (max_dimension - img.width) // 2
            y = (max_dimension - img.height) // 2
            
            # Paste the original image onto the square canvas
            square_img.paste(img, (x, y), img if img.mode == 'RGBA' else None)
            
            # Resize to target size if different
            if max_dimension != size:
                square_img = square_img.resize((size, size), Image.Resampling.LANCZOS)
            
            # Determine output path
            if output_path is None:
                name, ext = os.path.splitext(input_path)
                output_path = f"{name}_square{ext}"
            
            # Save the result
            square_img.save(output_path, 'PNG', optimize=True)
            print(f"Square logo saved as: {output_path}")
            print(f"New size: {size}x{size}")
            
            return output_path
            
    except Exception as e:
        print(f"Error processing image: {e}")
        return None

def main():
    """Main function to handle command line usage"""
    
    # Default paths
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    possible_paths = [
        os.path.join(project_dir, "assets", "logo.png"),
        os.path.join(project_dir, "icons", "lightchat.png"),
        os.path.join(project_dir, "logo.png"),
        os.path.join(project_dir, "lightchat_logo.png")
    ]
    
    input_path = None
    
    # Check command line arguments
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
    else:
        # Try to find the logo automatically
        for path in possible_paths:
            if os.path.exists(path):
                input_path = path
                break
    
    if not input_path or not os.path.exists(input_path):
        print("Usage: python resize-logo.py [input_image_path]")
        print("\nSearched for logo in these locations:")
        for path in possible_paths:
            status = "✓ Found" if os.path.exists(path) else "✗ Not found"
            print(f"  {status}: {path}")
        return 1
    
    print(f"Processing logo: {input_path}")
    
    # Create output path in assets directory
    assets_dir = os.path.join(project_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    output_path = os.path.join(assets_dir, "logo_512x512.png")
    
    # Resize the logo
    result = resize_logo_to_square(input_path, output_path, 512)
    
    if result:
        print(f"\n✓ Successfully created square logo!")
        print(f"  Original: {input_path}")
        print(f"  Square:   {result}")
        
        # Also create smaller versions for different uses
        sizes = [64, 128, 256]
        for size in sizes:
            small_output = os.path.join(assets_dir, f"logo_{size}x{size}.png")
            resize_logo_to_square(input_path, small_output, size)
            print(f"  {size}x{size}:    {small_output}")
        
        return 0
    else:
        print("✗ Failed to create square logo")
        return 1

if __name__ == "__main__":
    sys.exit(main())