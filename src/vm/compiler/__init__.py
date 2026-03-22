"""
Compiler components for assembly to bytecode compilation.
"""

from .lexer import (
    TokenType,
    Token,
    Lexer,
    tokenize,
    parse_number,
)

from .constants import (
    Label,
    Constant,
    SymbolTable,
    resolve_value,
)

from .parser import (
    ParsedInstruction,
    Parser,
    parse_source,
)

from .encoder import (
    Encoder,
    compile_source,
    compile_file,
)

__all__ = [
    # Lexer
    'TokenType',
    'Token',
    'Lexer',
    'tokenize',
    'parse_number',
    # Constants
    'Label',
    'Constant',
    'SymbolTable',
    'resolve_value',
    # Parser
    'ParsedInstruction',
    'Parser',
    'parse_source',
    # Encoder
    'Encoder',
    'compile_source',
    'compile_file',
]