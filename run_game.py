import sys
from pathlib import Path
from types import ModuleType

from pgzero.runner import prepare_mod, run_mod


def main():
    if getattr(sys, "frozen", False):
        game_dir = Path(sys._MEIPASS)
    else:
        game_dir = Path(__file__).resolve().parent

    game_file = game_dir / "main.py"
    game_module = ModuleType("main")
    game_module.__file__ = str(game_file)
    sys.modules[game_module.__name__] = game_module

    prepare_mod(game_module)
    code = compile(game_file.read_bytes(), str(game_file), "exec")
    exec(code, game_module.__dict__)
    run_mod(game_module)


if __name__ == "__main__":
    main()
