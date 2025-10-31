from __future__ import annotations

from enum import Enum
from typing import Optional, Iterable


class Foreground(Enum):
    BLACK = 30
    RED = 31
    GREEN = 32
    YELLOW = 33
    BLUE = 34
    MAGENTA = 35
    CYAN = 36
    WHITE = 37
    BRIGHT_BLACK = 90
    BRIGHT_RED = 91
    BRIGHT_GREEN = 92
    BRIGHT_YELLOW = 93
    BRIGHT_BLUE = 94
    BRIGHT_MAGENTA = 95
    BRIGHT_CYAN = 96
    BRIGHT_WHITE = 97


class Background(Enum):
    BLACK = 40
    RED = 41
    GREEN = 42
    YELLOW = 43
    BLUE = 44
    MAGENTA = 45
    CYAN = 46
    WHITE = 47
    BRIGHT_BLACK = 100
    BRIGHT_RED = 101
    BRIGHT_GREEN = 102
    BRIGHT_YELLOW = 103
    BRIGHT_BLUE = 104
    BRIGHT_MAGENTA = 105
    BRIGHT_CYAN = 106
    BRIGHT_WHITE = 107


class Style(Enum):
    BOLD = 1
    ITALIC = 3
    UNDERLINE = 4
    STRIKETHROUGH = 9


class Formatter:
    def __init__(self, enable_color: bool = True):
        self.enable_color = enable_color

    def format(
        self,
        text: str,
        fg: Optional[Foreground] = None,
        bg: Optional[Background] = None,
        styles: Optional[Iterable[Style]] = None,
    ) -> str:
        if not self.enable_color:
            return text

        codes: list[str] = []
        if fg:
            codes.append(str(fg.value))
        if bg:
            codes.append(str(bg.value))
        if styles:
            codes.extend(str(s.value) for s in styles)
        if not codes:
            return text
        return f"\033[{';'.join(codes)}m{text}\033[0m"


_global_formatter: Optional[Formatter] = None


def get_formatter() -> Formatter:
    global _global_formatter
    if _global_formatter is None:
        _global_formatter = Formatter(enable_color=True)
    return _global_formatter
