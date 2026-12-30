"""Small, strict BibTeX reader shared by the formatter and validator.

Keep the original expression as well as its literal value; never substitute
expanded strings back into the bibliography. Non-entry pieces are verbatim.
"""
import re
from dataclasses import dataclass
from typing import NoReturn


@dataclass
class Entry:
    kind: str
    key: str
    fields: dict[str, str]                 # original BibTeX expressions
    values: dict[str, str | None]          # None: unknown macro, not a literal


# Conservative identifier subset. Refuse unsupported syntax instead of skipping it.
NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_.:+/-]*')
KEY = re.compile(r'''[^\s,{}()"=#%@]+''')
COMMENT = re.compile(r'%[^\r\n]*')
MONTHS: dict[str, str] = dict(zip('jan feb mar apr may jun jul aug sep oct nov dec'.split(),
                  'January February March April May June July August September October November December'.split()))


def citation_key_identity(key: str) -> str:
    """Match standard BibTeX's ASCII case-insensitive citation keys."""
    return key.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'))


class ParseError(ValueError):
    def __init__(self, message, complete):
        super().__init__(message)
        self.complete = complete


class Reader:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.macros = MONTHS.copy()
        self.count = 0

    def fail(self, message) -> NoReturn:
        line = self.text.count('\n', 0, self.pos) + 1
        raise ParseError(f'line {line}, column {self.pos - self.text.rfind(chr(10), 0, self.pos)}: {message}',
                         self.count)

    def peek(self):
        return self.text[self.pos:self.pos + 1]

    def skip(self, comments=False):
        while self.peek():
            if self.peek().isspace():
                self.pos += 1
            elif comments and self.peek() == '%':
                self.token(COMMENT, 'comment')
            else:
                break

    def take(self, char):
        if self.peek() != char:
            self.fail(f'expected {char!r}, got {self.peek()!r}')
        self.pos += 1

    def token(self, pattern, label):
        match = pattern.match(self.text, self.pos)
        if match is None:
            self.fail(f'expected {label}')
        self.pos = match.end()
        return match.group()

    def delimited(self, opening, closing):
        self.take(opening)
        start = self.pos
        depth = parens = 0
        while self.peek():
            ch = self.peek()
            self.pos += 1
            if ch == closing and not depth and not parens:
                return self.text[start:self.pos - 1]
            # Braces balance even inside a quoted BibTeX string. Quotes inside
            # a brace group (e.g. an umlaut) never close the outer string.
            if ch == '{':
                depth += 1
            elif ch == '}':
                if not depth:
                    self.fail('unmatched closing brace')
                depth -= 1
            elif opening == '(' and not depth and ch == '(':
                parens += 1
            elif opening == '(' and not depth and ch == ')' and parens:
                parens -= 1
            # BibTeX does not treat backslash as an escape for its delimiters.
            # TeX accents with quotes must be brace-protected (e.g. {\"O}).
        self.fail(f'unterminated {opening!r} value or directive')

    def expr(self):
        self.skip()
        start = self.pos
        parts = []
        while True:
            ch = self.peek()
            if ch == '"' or ch == '{':
                parts.append(self.delimited(ch, '}' if ch == '{' else '"'))
            elif ch.isascii() and ch.isdigit():
                parts.append(self.token(re.compile('[0-9]+'), 'number'))
            else:
                parts.append(self.macros.get(self.token(NAME, 'value or string name').lower()))
            end = self.pos
            self.skip()
            if self.peek() != '#':
                return self.text[start:end], None if None in parts else ''.join(parts)
            self.pos += 1
            self.skip()

    def record(self):
        start = self.pos
        self.take('@')
        kind = self.token(NAME, 'entry type').lower()
        self.skip()
        opening = self.peek()
        if opening not in ('{', '('):
            self.fail('expected { or ( after entry type')
        closing = '}' if opening == '{' else ')'
        if kind == 'comment':
            self.delimited(opening, closing)
            return self.text[start:self.pos]
        self.pos += 1
        self.skip()
        if kind in ('string', 'preamble'):
            name: str | None = None
            if kind == 'string':
                name = self.token(NAME, 'string name').lower()
                self.skip()
                self.take('=')
            _, value = self.expr()
            if value is None:
                self.fail(f'undefined string in @{kind} directive')
            if name is not None:
                self.macros[name] = value
            self.take(closing)
            return self.text[start:self.pos]
        key = self.token(KEY, 'citation key')
        self.skip()
        self.take(',')
        self.skip()
        fields, values = {}, {}
        while self.peek() != closing:
            field = self.token(NAME, 'field name').lower()
            if field in fields:
                self.fail(f'duplicate field {field!r} in {key!r}')
            self.skip()
            self.take('=')
            fields[field], values[field] = self.expr()
            if self.peek() != closing:
                self.take(',')
                self.skip()
        self.take(closing)
        self.count += 1
        return Entry(kind, key, fields, values)


def parse(text):
    reader = Reader(text)
    pieces = []
    while reader.peek():
        start = reader.pos
        reader.skip(comments=True)
        if reader.pos > start:
            pieces.append(text[start:reader.pos])
        if reader.peek():
            pieces.append(reader.record())
    return pieces
