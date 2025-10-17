#!/usr/bin/env python3
"""
Simple script to create a game icon from ASCII art
"""

try:
    from PIL import Image, ImageDraw, ImageFont

    # Create a 256x256 image with black background
    size = 256
    img = Image.new('RGB', (size, size), color='black')
    draw = ImageDraw.Draw(img)

    # Draw a simple dungeon/character icon
    # Draw walls (blue)
    wall_color = (100, 149, 237)  # Cornflower blue
    draw.rectangle([10, 10, 246, 50], fill=wall_color)
    draw.rectangle([10, 206, 246, 246], fill=wall_color)
    draw.rectangle([10, 10, 50, 246], fill=wall_color)
    draw.rectangle([206, 10, 246, 246], fill=wall_color)

    # Draw player character @ in yellow
    player_color = (255, 215, 0)  # Gold
    try:
        # Try to use a larger font
        font = ImageFont.truetype("arial.ttf", 120)
    except:
        font = ImageFont.load_default()

    # Draw @ symbol
    text = "@"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = ((size - text_width) // 2, (size - text_height) // 2 - 20)
    draw.text(position, text, fill=player_color, font=font)

    # Draw treasure $ in yellow
    treasure_pos = (180, 160)
    draw.text(treasure_pos, "$", fill=(255, 255, 0), font=ImageFont.load_default())

    # Save as ICO
    img.save('game_icon.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])

    # Also save as PNG for Steam
    img.save('game_icon.png', format='PNG')

    print("Icon created successfully!")
    print("- game_icon.ico (for Windows executable)")
    print("- game_icon.png (for Steam)")

except ImportError:
    print("Pillow not installed. Creating a simple text-based placeholder...")
    print("Install Pillow with: pip install Pillow")
    print("For now, you can use any .ico file as game_icon.ico")
