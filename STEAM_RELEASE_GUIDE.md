# Steam Release Guide for Dungeon Crawler

This guide will help you prepare and release your ASCII Dungeon Crawler game on Steam.

## Building the Executable

### Windows
Run the build script:
```bash
build_executable.bat
```

Or manually:
```bash
python -m PyInstaller dungeon_crawler.spec --clean
```

### Linux/macOS
Run the build script:
```bash
chmod +x build_executable.sh
./build_executable.sh
```

The executable will be created in the `dist` folder as `DungeonCrawler.exe` (Windows) or `DungeonCrawler` (Linux/macOS).

## Steam Integration Requirements

### 1. Steamworks SDK Integration (Optional for Basic Release)

For a basic release, you can ship the standalone executable without Steam integration. However, for achievements, cloud saves, and other Steam features, you'll need to integrate the Steamworks SDK.

### 2. Required Files for Steam

Create a folder structure like this:
```
steam_build/
├── DungeonCrawler.exe (or DungeonCrawler on Linux/macOS)
├── steam_appid.txt (contains your Steam App ID)
└── (any other assets)
```

### 3. Create steam_appid.txt

After you get your Steam App ID from Steamworks, create a file called `steam_appid.txt` with just your app ID number:
```
480
```
(Replace 480 with your actual App ID)

## Steam Store Assets

You'll need to create these assets for your Steam store page:

### Required Images

1. **Capsule Images**
   - Header Capsule: 460x215 pixels
   - Small Capsule: 231x87 pixels
   - Main Capsule: 616x353 pixels
   - Vertical Capsule: 374x448 pixels

2. **Hero Image** (Optional but recommended)
   - Hero Capsule: 1920x620 pixels

3. **Screenshots**
   - Minimum 5 screenshots
   - Recommended size: 1920x1080 pixels
   - Can show the game in action (dungeon exploration, combat, etc.)

4. **Game Icon**
   - Use the generated `game_icon.png` (256x256)

### Store Description

Here's a template for your Steam store description:

---

**ASCII Dungeon Crawler**

Explore procedurally generated dungeons in this classic ASCII roguelike adventure!

**About This Game**

ASCII Dungeon Crawler is a tribute to classic terminal-based roguelike games. Navigate dangerous dungeons rendered entirely in ASCII art, fight monsters, collect treasure, and level up your character.

**Features**
- Procedurally generated dungeons - every playthrough is unique
- Turn-based tactical combat against 4 types of enemies
- Character progression system with leveling and stat improvements
- Beautiful ASCII art graphics with full color support
- Classic roguelike gameplay
- Simple controls - easy to learn, challenging to master

**Enemies**
- Goblins - Weak but numerous
- Skeletons - Undead warriors
- Orcs - Strong and aggressive
- Dragons - Legendary bosses with massive rewards

**Controls**
- WASD or Arrow Keys - Movement
- A - Attack in combat
- R - Run from combat
- P - Use health potion
- Q - Quit

**System Requirements**

Minimum:
- OS: Windows 7/8/10/11, macOS 10.12+, or Linux
- Processor: 1 GHz
- Memory: 512 MB RAM
- Graphics: Any
- Storage: 50 MB available space

Recommended:
- OS: Windows 10/11, macOS 10.15+, or Linux
- Terminal with ANSI color support
- Processor: 2 GHz
- Memory: 1 GB RAM

---

## Steam Build Configuration

### Creating App Build (VDF) Files

Create `app_build.vdf`:
```vdf
"appbuild"
{
    "appid" "YOUR_APP_ID"
    "desc" "Dungeon Crawler Build"
    "buildoutput" "..\output\"
    "contentroot" "..\steam_build\"
    "setlive" ""
    "preview" "0"
    "local" ""

    "depots"
    {
        "YOUR_DEPOT_ID"
        {
            "FileMapping"
            {
                "LocalPath" "*"
                "DepotPath" "."
                "recursive" "1"
            }
            "FileExclusion" "*.pdb"
        }
    }
}
```

Create `depot_build.vdf`:
```vdf
"DepotBuildConfig"
{
    "DepotID" "YOUR_DEPOT_ID"
    "ContentRoot" "..\steam_build\"
    "FileMapping"
    {
        "LocalPath" "*"
        "DepotPath" "."
        "recursive" "1"
    }
    "FileExclusion" "*.pdb"
}
```

Replace `YOUR_APP_ID` and `YOUR_DEPOT_ID` with the IDs from your Steamworks partner page.

## Uploading to Steam

1. **Download Steamworks SDK** from the Steamworks partner site
2. **Extract** the SDK to a folder
3. **Place your build files** in the appropriate folder
4. **Run the SteamPipe builder**:
   ```bash
   steamcmd.exe +login YOUR_STEAM_USERNAME +run_app_build ..\scripts\app_build.vdf +quit
   ```
5. **Set your build live** in the Steamworks partner portal

## Steam Achievements (Optional Enhancement)

To add achievements, you'll need to:
1. Define achievements in Steamworks portal
2. Integrate Steamworks SDK into the Python code
3. Trigger achievements for milestones like:
   - First monster defeated
   - Reach level 5, 10, 15
   - Collect 1000 gold
   - Clear 10, 25, 50 rooms
   - Defeat a Dragon

## Testing Before Release

1. **Test the executable** on a clean machine without Python installed
2. **Verify all features work** (movement, combat, saving, etc.)
3. **Check terminal compatibility** on different systems
4. **Run through complete playthroughs** to find bugs
5. **Test on Steam** using the beta branch before going live

## Pricing Recommendations

Based on similar ASCII/roguelike games on Steam:
- $4.99 - $9.99 USD (standard indie game price)
- Consider a 10-20% launch discount

## Marketing Tips

1. **Create GIFs** of gameplay showing combat and exploration
2. **Post on r/roguelikes** and r/gamedev
3. **Share ASCII art** screenshots on Twitter/X
4. **Stream gameplay** on Twitch or YouTube
5. **Join roguelike communities** and forums
6. **Create a presskit** with screenshots and description

## Legal Requirements

1. **Create a Privacy Policy** (even for offline games)
2. **Add credits** in the game or description
3. **Ensure all assets** are your own or properly licensed
4. **Review Steam's content guidelines**

## Post-Release

Consider adding:
- Daily challenge seeds
- Leaderboards (requires Steamworks integration)
- More monster types
- Special items and equipment
- Save/load game feature
- Difficulty levels
- New room types and biomes

## Additional Resources

- Steamworks Documentation: https://partner.steamgames.com/doc/home
- Steam Direct FAQ: https://partner.steamgames.com/doc/gettingstarted
- PyInstaller Documentation: https://pyinstaller.readthedocs.io/

## Contact

For questions about the game or build process, refer to the main README.md file.

Good luck with your Steam release!
