@echo off
echo ========================================
echo Building Dungeon Crawler Executable
echo ========================================
echo.

REM Clean previous builds
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build

echo Cleaning previous builds...
echo.

REM Build the executable
echo Building standalone executable...
python -m PyInstaller dungeon_crawler.spec --clean

echo.
if exist "dist\DungeonCrawler.exe" (
    echo ========================================
    echo BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Executable created at: dist\DungeonCrawler.exe
    echo.
    echo You can now distribute the entire 'dist' folder
    echo or just the DungeonCrawler.exe file.
    echo.
) else (
    echo ========================================
    echo BUILD FAILED!
    echo ========================================
    echo Please check the error messages above.
)

pause
