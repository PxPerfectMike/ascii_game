#!/bin/bash

echo "========================================"
echo "Building Dungeon Crawler Executable"
echo "========================================"
echo ""

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist build
echo ""

# Build the executable
echo "Building standalone executable..."
python -m PyInstaller dungeon_crawler.spec --clean

echo ""
if [ -f "dist/DungeonCrawler" ]; then
    echo "========================================"
    echo "BUILD SUCCESSFUL!"
    echo "========================================"
    echo ""
    echo "Executable created at: dist/DungeonCrawler"
    echo ""
    echo "You can now distribute the entire 'dist' folder"
    echo "or just the DungeonCrawler executable."
    echo ""
else
    echo "========================================"
    echo "BUILD FAILED!"
    echo "========================================"
    echo "Please check the error messages above."
fi
