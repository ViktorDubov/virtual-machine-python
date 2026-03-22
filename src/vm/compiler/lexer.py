"""
Lexer for assembly source code.
Tokenizes source code into a stream of tokens.
"""

from dataclasses import dataclass
from typing import List, Optional, Iterator
from enum import Enum, auto
import re

from ..common import (
    is_valid_opcode,
    SyntaxError,
)


class TokenType(Enum):
    """Types of tokens in assembly source."""
    OPCODE = auto()
    DIRECTIVE = auto()   # DB
    REGISTER = auto()    # R1, R2, R3, R4
    NUMBER = auto()      # 42, 0xFF, 0b1010
    ADDRESS = auto()     # [15], [0xFF]
    IDENTIFIER = auto()  # label_name, constant_name
    COMMA = auto()       # ,
    LABEL = auto()       # label:
    NEWLINE = auto()     # End of line
    EOF = auto()         # End of file
    COMMENT = auto()     # ; comment


@dataclass
class Token:
    """Represents a single token."""
    type: TokenType
    value: str
    line: int
    column: int
    
    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:C{self.column})"


class Lexer:
    """Lexer for assembly source code."""
    
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self._tokens: List[Token] = []
    
    def tokenize(self) -> List[Token]:
        """Tokenize the entire source code."""
        self._tokens = []
        self.pos = 0
        self.line = 1
        self.column = 1
        
        while self.pos < len(self.source):
            self._skip_whitespace()
            
            if self.pos >= len(self.source):
                break
            
            token = self._next_token()
            if token:
                self._tokens.append(token)
        
        self._tokens.append(Token(TokenType.EOF, '', self.line, self.column))
        return self._tokens
    
    def _skip_whitespace(self) -> None:
        """Skip whitespace (not newlines)."""
        while self.pos < len(self.source) and self.source[self.pos] in ' \t':
            self._advance()
    
    def _advance(self, count: int = 1) -> None:
        """Advance position by count characters."""
        for _ in range(count):
            if self.pos < len(self.source):
                if self.source[self.pos] == '\n':
                    self.line += 1
                    self.column = 1
                else:
                    self.column += 1
                self.pos += 1
    
    def _next_token(self) -> Optional[Token]:
        """Extract the next token from source."""
        if self.pos >= len(self.source):
            return None
        
        char = self.source[self.pos]
        start_line = self.line
        start_col = self.column
        
        # Newline
        if char == '\n':
            self._advance()
            return Token(TokenType.NEWLINE, '\\n', start_line, start_col)
        
        # Comment
        if char == ';':
            match = re.match(r';[^\n]*', self.source[self.pos:])
            if match:
                value = match.group()
                self._advance(len(value))
                return Token(TokenType.COMMENT, value, start_line, start_col)
        
        # Comma
        if char == ',':
            self._advance()
            return Token(TokenType.COMMA, ',', start_line, start_col)
        
        # Address [value]
        if char == '[':
            match = re.match(r'\[([^\]]+)\]', self.source[self.pos:])
            if match:
                value = match.group()
                self._advance(len(value))
                return Token(TokenType.ADDRESS, value[1:-1], start_line, start_col)
            raise SyntaxError(line=start_line, message="Unterminated address bracket")
        
        # Label
        match = re.match(r'[a-zA-Z_][a-zA-Z0-9_]*:', self.source[self.pos:])
        if match:
            value = match.group()
            self._advance(len(value))
            return Token(TokenType.LABEL, value[:-1], start_line, start_col)
        
        # Register
        match = re.match(r'[rR]([1-4])\b', self.source[self.pos:])
        if match:
            value = match.group()
            self._advance(len(value))
            return Token(TokenType.REGISTER, value.upper(), start_line, start_col)
        
        # Number (hex)
        match = re.match(r'0[xX]([0-9a-fA-F]+)', self.source[self.pos:])
        if match:
            value = match.group()
            self._advance(len(value))
            return Token(TokenType.NUMBER, value, start_line, start_col)
        
        # Number (binary)
        match = re.match(r'0[bB]([01]+)', self.source[self.pos:])
        if match:
            value = match.group()
            self._advance(len(value))
            return Token(TokenType.NUMBER, value, start_line, start_col)
        
        # Number (decimal)
        match = re.match(r'(\d+)', self.source[self.pos:])
        if match:
            value = match.group()
            self._advance(len(value))
            return Token(TokenType.NUMBER, value, start_line, start_col)
        
        # Identifier or opcode
        match = re.match(r'[a-zA-Z_][a-zA-Z0-9_]*', self.source[self.pos:])
        if match:
            value = match.group()
            self._advance(len(value))
            
            if is_valid_opcode(value):
                if value.upper() == 'DB':
                    return Token(TokenType.DIRECTIVE, value.upper(), start_line, start_col)
                return Token(TokenType.OPCODE, value.upper(), start_line, start_col)
            
            return Token(TokenType.IDENTIFIER, value, start_line, start_col)
        
        raise SyntaxError(line=start_line, message=f"Unexpected character: {char!r}")


def tokenize(source: str) -> List[Token]:
    """Convenience function to tokenize source code."""
    lexer = Lexer(source)
    return lexer.tokenize()


def parse_number(value: str) -> int:
    """Parse a number token value to integer."""
    value = value.strip()
    
    if value.startswith('0x') or value.startswith('0X'):
        return int(value, 16)
    elif value.startswith('0b') or value.startswith('0B'):
        return int(value, 2)
    else:
        return int(value)