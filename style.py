import os
import sys

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM = "\x1b[2m"
RED = "\x1b[91m"
GREEN = "\x1b[92m"
YELLOW = "\x1b[93m"
CYAN = "\x1b[96m"
MAGENTA = "\x1b[95m"
WHITE = "\x1b[97m"
BG_DARK = "\x1b[48;5;234m"

ENABLED = os.environ.get("TERM") != "dumb" and sys.stdout.isatty()

PALETTE = [
    "",
    DIM,
    BOLD + CYAN,
    BOLD + GREEN,
    RED,
    YELLOW,
    WHITE,
    CYAN,
    BOLD + YELLOW,
    DIM + CYAN,
]


def enable_windows_vt():
    if os.name != "nt":
        return
    import ctypes
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(-11)
    mode = ctypes.c_uint()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)


def c(text, *codes):
    if not ENABLED or not codes:
        return text
    return "".join(codes) + text + RESET


def seq(style_id):
    if not ENABLED or style_id <= 0 or style_id >= len(PALETTE):
        return ""
    return PALETTE[style_id]


def bar(value, maximum, width=10, fill="█", empty="░"):
    n = max(0, min(width, int(round(value / max(1, maximum) * width))))
    return fill * n + empty * (width - n)
