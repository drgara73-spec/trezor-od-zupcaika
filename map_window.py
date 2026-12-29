import json
import os
import shutil
import sys
import time

from i18n import t
from style import enable_windows_vt

enable_windows_vt()

from map_view import render_panel


def _setup_console():
    if os.name != "nt":
        return
    import ctypes
    kernel32 = ctypes.windll.kernel32
    kernel32.SetConsoleTitleW(sys.argv[2] if len(sys.argv) > 2 else t("map_title"))
    handle = kernel32.GetStdHandle(-11)
    mode = ctypes.c_uint()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    os.system("mode con: cols=56 lines=36")
    if len(sys.argv) >= 7:
        x, y, width, height = map(int, sys.argv[3:7])
        ctypes.windll.user32.SetWindowPos(kernel32.GetConsoleWindow(), 0, x, y, width, height, 0x0004)


def main():
    state_path = sys.argv[1]
    _setup_console()
    title = sys.argv[2] if len(sys.argv) > 2 else t("map_title")
    sys.stdout.write(f"\x1b]0;{title}\x07\x1b[?25l")
    sys.stdout.flush()
    last = None
    try:
        while True:
            try:
                with open(state_path, encoding="utf-8") as f:
                    state = json.load(f)
            except (OSError, json.JSONDecodeError):
                state = None
            size = shutil.get_terminal_size((56, 36))
            lines = render_panel(state, size.columns, size.lines)
            if lines != last:
                sys.stdout.write("\x1b[H\x1b[2J" + "\n".join(lines) + "\n")
                sys.stdout.flush()
                last = lines
            time.sleep(0.15)
    finally:
        sys.stdout.write("\x1b[?25h")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
