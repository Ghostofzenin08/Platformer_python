# Mask Dude: Fire Run

Mask Dude: Fire Run is a side-scrolling platformer built with Python and Pygame.
Guide Mask Dude through six increasingly difficult levels, avoid fires and
moving saws, cross floor gaps, and reach the finish flag.

## Features

- Six levels with distinct layouts and backgrounds
- Double-jump movement
- Fire, moving saw, and falling hazards
- Three lives per level with respawning
- Keyboard-controlled pause and restart states
- Procedurally generated music and sound effects
- Camera scrolling on wider levels
- Windows executable packaging with PyInstaller

## Controls

| Key | Action |
| --- | --- |
| Left / Right arrows | Move |
| Space | Jump; press again to double-jump |
| P | Pause or resume |
| R | Restart the current level |
| Enter | Start, continue, or advance |
| Escape | Return to the title screen; quit from the title |

## Requirements

- Python 3.10 or newer
- Pygame 2.6.1

## Run from Source

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

On Windows PowerShell, an execution-policy restriction may prevent activation.
The virtual environment can also be run without activation:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

## Run Tests

```powershell
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
python -m unittest discover -s tests
```

## Build a Windows Release

Install the build dependencies and run the included PowerShell script:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\build_windows.ps1
```

The script creates a timestamped ZIP archive under `release\`.
Extract the complete folder and run `MaskDudeFireRun.exe` with its
`_internal` directory.

## Project Structure

- `main.py` - game loop, states, entities, level layouts, and rendering
- `assets\` - characters, terrain, hazards, backgrounds, and interface art
- `tests\test_gameplay.py` - gameplay and asset-loading unit tests
- `build_windows.ps1` - Windows PyInstaller build and release packaging
- `release\` - distribution notes and generated release archives

## Credits

Game code by Harshal / Ghostofzenin08. The code is licensed under the
[MIT License](LICENSE).

Visual assets are by Pixel Frog from
[Pixel Adventure](https://pixelfrog-assets.itch.io/pixel-adventure-1),
released under CC0 1.0 Universal.

Music and sound effects are synthesized by the game at runtime.
