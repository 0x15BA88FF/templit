import re


class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, line={self.line}, col={self.column})"


class Lexer:
    TOKEN_SPEC = (
        ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
        ("INTEGER", r"\b\d(?:_?\d)*\b"),
        ("FLOAT", r"(?<![A-Za-z0-9_])\d(?:_?\d)*\.(?:\d(?:_?\d)*)(?![A-Za-z0-9_])"),
        (
            "STRING",
            r'(?:"""(?:[^"\\]|\\.|"(?!"")|""(?!""))*"""|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')',
        ),
        ("BOOLEAN", r"\b(?:true|false)\b"),
        ("HOOK", r"::"),
        ("LPAREN", r"\("),
        ("RPAREN", r"\)"),
        ("LBRACE", r"\{"),
        ("RBRACE", r"\}"),
        ("COMMA", r","),
        ("SEMICOLON", r";"),
        ("NEWLINE", r"\n"),
        ("COMMENT", r"#.*"),
    )

    def __init__(self, code):
        self.code = code
        self.tokens = []
        self.line = 1
        self.column = 1

        self.master_re = re.compile(
            "|".join(f"(?P<{name}>{pattern})" for name, pattern in self.TOKEN_SPEC)
        )

    def tokenize(self):
        for match in self.master_re.finditer(self.code):
            kind = match.lastgroup
            value = match.group()
            column = match.start() - self.code.rfind("\n", 0, match.start())

            if kind == "INTEGER":
                value = int(value.replace("_", ""))
            elif kind == "FLOAT":
                value = float(value.replace("_", ""))
            elif kind == "STRING":
                value = str(value)
            elif kind == "NEWLINE":
                self.line += 1
                self.column = 1
                continue
            elif kind == "COMMENT":
                continue

            token = Token(kind, value, self.line, column)
            self.tokens.append(token)

        self.tokens.append(Token("EOF", "", self.line, self.column))
        return self.tokens
