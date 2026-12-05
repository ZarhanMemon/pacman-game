# Pac-Man

A Pac-Man-style maze game made with Pygame Zero.

## Reference

The project reference site is [Pygame Zero Pac-Man](https://pygamezero-pacman.readthedocs.io/en/latest/index.html).

## Run from source

Requires Python 3.13.

```powershell
python -m pip install -r requirements.txt
pgzrun main.py
```

Use the arrow keys to move.

## Build a Windows release

From the project directory, install the build dependencies and run the build script:

```powershell
python -m pip install -r requirements-build.txt
.\build_windows.ps1
```

The distributable archive is created at `dist\Pacman-Windows.zip`. Extract it and run `Pacman.exe`.

The release build includes the game, image assets, and level files. Test the extracted archive on a clean Windows machine before publishing.
