from __future__ import annotations

from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional

from .utils.formatter import Formatter, get_formatter
from .utils.reporter import Reporter, ReportType, ReportLevel, get_reporter


fmt: Formatter = get_formatter()
reporter: Reporter = get_reporter()


class TokenType(Enum):
    EQUAL = auto()
    COMMA = auto()
    LPAREN = auto()
    RPAREN = auto()
    LSQUARE = auto()
    RSQUARE = auto()
    LBRACE = auto()
    RBRACE = auto()
    LINK = auto()
    COMMENT = auto()
    STRING = auto()
    FLOAT = auto()
    INTEGER = auto()
    NULL = auto()
    BOOLEAN = auto()
    # PATH = auto()
    IDENTIFIER = auto()
    INVALID = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int

    def __repr__(self) -> str:
        return (
            f"Token({self.type.name}, {repr(self.value)}, "
            f"start_line={self.start_line}, end_line={self.end_line}, "
            f"start_column={self.start_column}, end_column={self.end_column})"
        )


class Lexer:
    def __init__(self, code: str, strict: bool = True) -> None:
        self.code: str = code
        self.strict = strict
        self.line: int = 1
        self.column: int = 1
        self.position: int = 0
        self.tokens: List[Token] = []

    def peek(self, offset: int = 0) -> Optional[str]:
        position: int = self.position + offset
        return None if position >= len(self.code) else self.code[position]

    def advance(self, steps: int = 1) -> Optional[str]:
        character: Optional[str] = None
        for _ in range(steps):
            if self.position >= len(self.code):
                return None
            character = self.code[self.position]
            self.position += 1
            if character == "\n":
                self.line += 1
                self.column = 1
            else:
                self.column += 1
        return character

    def emit(
        self,
        token_type: TokenType,
        value: str,
        start_line: int,
        start_column: int,
        end_line: int,
        end_column: int,
    ) -> None:
        self.tokens.append(
            Token(token_type, value, start_line, start_column, end_line, end_column)
        )

    def tokenize(self) -> List[Token]:
        self.tokens: List[Token] = []

        while (character := self.peek()) is not None:
            if character in " \t\r":
                self.advance()
                continue
            if character == "\n":
                self.advance()
                continue

            start_line, start_column = self.line, self.column

            if character == "=":
                self.advance()
                self.emit(
                    TokenType.EQUAL,
                    "=",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == ",":
                self.advance()
                self.emit(
                    TokenType.COMMA,
                    ",",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == "(":
                self.advance()
                self.emit(
                    TokenType.LPAREN,
                    "(",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == ")":
                self.advance()
                self.emit(
                    TokenType.RPAREN,
                    ")",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == "[":
                self.advance()
                self.emit(
                    TokenType.LSQUARE,
                    "[",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == "]":
                self.advance()
                self.emit(
                    TokenType.RSQUARE,
                    "]",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == "{":
                self.advance()
                self.emit(
                    TokenType.LBRACE,
                    "{",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == "}":
                self.advance()
                self.emit(
                    TokenType.RBRACE,
                    "}",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == ":" and self.peek(1) == ":":
                self.advance(2)
                self.emit(
                    TokenType.LINK,
                    "::",
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character == "#":
                self.advance()
                value_characters: List[str] = ["# "]
                while (current := self.peek()) not in (None, "\n"):
                    value_characters.append(current)
                    self.advance()
                if not self.strict:
                    self.emit(
                        TokenType.COMMENT,
                        "".join(value_characters),
                        start_line,
                        start_column,
                        self.line,
                        self.column - 1,
                    )
                continue
            if character in ('"', "'"):
                self.advance()
                value_characters: List[str] = []
                while True:
                    current_character: Optional[str] = self.peek()
                    if current_character is None:
                        if self.strict:
                            reporter.report(
                                ReportType.SYNTAX,
                                ReportLevel.ERROR,
                                "Unterminated string value",
                                start_line,
                                start_column,
                                self.line,
                                self.column,
                                None,
                                [f"An end of string character `{character}`"],
                                [
                                    f"Close the string with a `{character}`",
                                ],
                                [
                                    f"Strings could either be single or multi-lined, be careful were you terminate them",
                                ],
                            )
                            break
                        self.emit(
                            TokenType.INVALID,
                            f"{character}{"".join(value_characters)}",
                            start_line,
                            start_column,
                            self.line,
                            self.column - 1,
                        )
                        break
                    elif current_character == "\\":
                        self.advance()
                        escape_character: Optional[str] = self.peek()
                        escape_map = {
                            '"': '"',
                            "'": "'",
                            "n": "\n",
                            "t": "\t",
                            "r": "\r",
                            "\\": "\\",
                        }
                        if escape_character is None:
                            if self.strict:
                                reporter.report(
                                    ReportType.SYNTAX,
                                    ReportLevel.ERROR,
                                    "Unexpected EOF after escape character",
                                    self.line,
                                    self.column - 1,
                                    self.line,
                                    self.column,
                                    None,
                                    [
                                        f"A valid escape character: {', '.join(escape_map.keys())}"
                                    ],
                                    [
                                        "Use a valid escape character and end the string",
                                    ],
                                )
                            break
                        elif escape_character not in escape_map.keys():
                            if self.strict:
                                reporter.report(
                                    ReportType.SYNTAX,
                                    ReportLevel.WARNING,
                                    "Unsupported escape sequence in string value",
                                    self.line,
                                    self.column - 1,
                                    self.line,
                                    self.column,
                                    None,
                                    [
                                        f"A valid escape character: {', '.join(escape_map.keys())}",
                                    ],
                                    [
                                        "Use a valid escape character",
                                    ],
                                )
                                continue
                            value_characters.extend(["\\", escape_character])
                        else:
                            value_characters.append(
                                escape_map.get(escape_character, escape_character)
                            )
                        self.advance()
                    elif current_character == "\n":
                        self.advance()
                        continue
                    elif current_character == character:
                        self.advance()
                        self.emit(
                            TokenType.STRING,
                            "".join(value_characters),
                            start_line,
                            start_column,
                            self.line,
                            self.column - 1,
                        )
                        break
                    value_characters.append(current_character)
                    self.advance()
                continue
            if character.isdigit():
                value_characters: List[str] = []
                has_floating_point: bool = False
                while (current_character := self.peek()) is not None and (
                    current_character.isdigit() or current_character == "."
                ):
                    if current_character == ".":
                        if has_floating_point:
                            break
                        has_floating_point: bool = True
                    value_characters.append(current_character)
                    self.advance()
                value: str = "".join(value_characters)
                if has_floating_point:
                    if value_characters[-1] == ".":
                        value_characters.append("0")
                    self.emit(
                        TokenType.FLOAT,
                        value,
                        start_line,
                        start_column,
                        self.line,
                        self.column - 1,
                    )
                    break
                self.emit(
                    TokenType.INTEGER,
                    value,
                    start_line,
                    start_column,
                    self.line,
                    self.column - 1,
                )
                continue
            if character.isalpha() or character == "_":
                value_characters: List[str] = []
                while (current_character := self.peek()) is not None and (
                    current_character.isalnum() or current_character == "_"
                ):
                    value_characters.append(current_character)
                    self.advance()
                value: str = "".join(value_characters)
                if value == "null":
                    self.emit(
                        TokenType.NULL,
                        value,
                        start_line,
                        start_column,
                        self.line,
                        self.column - 1,
                    )
                elif value in ("true", "false"):
                    self.emit(
                        TokenType.BOOLEAN,
                        value,
                        start_line,
                        start_column,
                        self.line,
                        self.column - 1,
                    )
                else:
                    self.emit(
                        TokenType.IDENTIFIER,
                        value,
                        start_line,
                        start_column,
                        self.line,
                        self.column - 1,
                    )
                continue
            invalid_char = self.peek() or ""
            if self.strict:
                reporter.report(
                    ReportType.SYNTAX,
                    ReportLevel.ERROR,
                    f"Invalid character `invalid_char`",
                    start_line,
                    start_column,
                    self.line,
                    self.column,
                    None,
                    [],
                    ["Remove the character"],
                )
                break
            self.emit(
                TokenType.INVALID,
                invalid_char,
                start_line,
                start_column,
                self.line,
                self.column - 1,
            )
            continue
        self.emit(TokenType.EOF, "", self.line, self.column, self.line, self.column)
        return self.tokens
