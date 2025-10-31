from __future__ import annotations

import sys
import traceback
from enum import Enum, auto
from typing import Dict, List, Optional

from .formatter import Formatter, Foreground, Style, get_formatter


fmt: Formatter = get_formatter()


class ReportLevel(Enum):
    DEBUG = auto()
    ERROR = auto()
    WARNING = auto()
    INFORMATION = auto()


class ReportType(Enum):
    SYNTAX = auto()


class Reporter:
    def __init__(self, code: str, debug: bool = False, trace_limit: int = 5) -> None:
        self.code = code
        self.debug = debug
        self.trace_limit = trace_limit

    def trace_report(self) -> str:
        return ""

    def report(
        self,
        type: ReportType,
        level: ReportLevel,
        message: str,
        start_line: int,
        start_column: int,
        end_line: int,
        end_column: int,
        source: Optional[str] = None,
        expectations: List[str] = [],
        hints: List[str] = [],
        cautions: List[str] = [],
    ) -> None:
        output: List[str] = []

        line_range_string: str = ""
        if end_line - start_line > 0:
            line_range_string: str = repr(start_line) + ":" + repr(end_line)
        else:
            line_range_string: str = repr(start_line)

        column_range = end_column - start_column
        column_range_string: str = ""
        if column_range > 0:
            column_range_string: str = repr(start_column) + ":" + repr(end_column)
        else:
            column_range_string: str = repr(start_column)

        code_lines: List[str] = self.code.split("\n")[start_line - 1 : end_line]

        context: List[str] = []
        for index, line in enumerate(code_lines):
            level_color: Dict[ReportLevel, Foreground] = {
                ReportLevel.DEBUG: Foreground.WHITE,
                ReportLevel.ERROR: Foreground.RED,
                ReportLevel.WARNING: Foreground.YELLOW,
                ReportLevel.INFORMATION: Foreground.BLUE,
            }

            trail_length = 0
            if index == 0:
                trail_length = start_column - 1

            pointer_length = 0
            if index == 0 and len(code_lines) > 1:
                pointer_length = len(line) - trail_length
            elif index > 0 and len(code_lines) > 1:
                pointer_length = len(line)
            elif index == len(code_lines) - 1 and len(code_lines) > 1:
                pointer_length = end_column
            else:
                pointer_length = column_range + 1

            context.append(
                f"\n {index + start_line} | {fmt.format(line, fg=Foreground.YELLOW)}"
                f"\n{'   | ' + fmt.format('~' * trail_length + '^' * pointer_length, fg=level_color[level])}"
            )

        expectation_values: List[str] = []
        if len(expectations) > 0:
            expectation_values.append(
                f"\n{fmt.format('Expected:', fg=Foreground.BLUE)}"
            )
        for expectation in expectations:
            expectation_values.append(
                f"\n  {fmt.format('- ' + expectation, fg=Foreground.BLUE)}"
            )

        hint_values: List[str] = []
        if len(hints) > 0:
            hint_values.append(f"\n{fmt.format('Hint:', fg=Foreground.CYAN)}")
        for hint in hints:
            hint_values.append(f"\n  {fmt.format('- ' + hint, fg=Foreground.CYAN)}")

        caution_values: List[str] = []
        if len(cautions) > 0:
            caution_values.append(f"\n{fmt.format('Caution:', fg=Foreground.YELLOW)}")
        for caution in cautions:
            caution_values.append(
                f"\n  {fmt.format('- ' + caution, fg=Foreground.YELLOW)}"
            )

        output.append(self.trace_report())
        output.append(
            f"\n{fmt.format(type.name.title() + level.name.title(), fg=Foreground.MAGENTA)} in {fmt.format(source or '<input>', fg=Foreground.MAGENTA, styles=[Style.BOLD])} "
            f"at line {fmt.format(line_range_string, fg=Foreground.MAGENTA, styles=[Style.BOLD])}, column {fmt.format(column_range_string, fg=Foreground.MAGENTA, styles=[Style.BOLD])}:"
            f"\n{message}"
            f"\n   | {"".join(context)}"
            f"{"".join(expectation_values)}"
            f"{"".join(hint_values)}"
            f"{"".join(caution_values)}"
        )

        if self.debug:
            traceback.print_stack(file=sys.stderr)
            output.insert(
                0, "".join(traceback.format_stack(limit=self.trace_limit)) + "\n"
            )

        print("".join(output), file=sys.stderr)
        if level == ReportLevel.ERROR:
            sys.exit(1)


_global_reporter: Optional[Reporter] = None


def get_reporter() -> Reporter:
    global _global_reporter
    if _global_reporter is None:
        _global_reporter = Reporter(code="", debug=False, trace_limit=5)
    return _global_reporter
