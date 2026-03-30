"""
Parser for assembly source code.
Converts tokens into parsed instructions.
"""

from typing import List, Optional, Tuple
from dataclasses import dataclass

from .lexer import Token, TokenType, tokenize, parse_number
from .constants import SymbolTable, resolve_value
from ..common import (
    Opcode,
    OperandType,
    Operand,
    Instruction,
    SyntaxError,
    InvalidValueError,
    LabelError,
    ONE_OPERAND_OPS,
    TWO_OPERAND_OPS,
    ZERO_OPERAND_OPS,
)


@dataclass
class ParsedInstruction:
    """Represents a parsed instruction with metadata."""
    opcode: str
    operands: List[Operand]
    line: int
    byte_address: int = 0  # Set during encoding
    
    def to_instruction(self) -> Instruction:
        """Convert to Instruction dataclass."""
        return Instruction(
            opcode=self.opcode,
            operands=self.operands,
            line=self.line
        )


class Parser:
    """
    Parser for assembly source code.
    
    Converts a stream of tokens into parsed instructions,
    handling labels, constants, and operand resolution.
    """
    
    def __init__(self, tokens: List[Token]):
        """
        Initialize parser with tokens.
        
        Args:
            tokens: List of tokens from lexer
        """
        self.tokens = tokens
        self.pos = 0
        self.symbols = SymbolTable()
        self._instructions: List[ParsedInstruction] = []
        self._current_line = 1
    
    def parse(self) -> List[ParsedInstruction]:
        """
        Parse all tokens into instructions.
        
        Returns:
            List of parsed instructions
            
        Raises:
            SyntaxError: If syntax is invalid
            LabelError: If label is undefined
            ConstantError: If constant is undefined
        """
        self._instructions = []
        self.pos = 0
        
        # First pass: collect labels and constants
        self._first_pass()
        
        # Second pass: parse instructions
        self.pos = 0
        self._second_pass()
        
        return self._instructions
    
    def _first_pass(self) -> None:
        """First pass: collect labels and DB constants."""
        byte_address = 0
        
        while not self._at_end():
            token = self._current()
            
            if token.type == TokenType.LABEL:
                # Define label at current byte address
                self.symbols.define_label(token.value, byte_address, token.line)
                self._advance()
            
            elif token.type == TokenType.DIRECTIVE:
                # DB directive: define constant
                self._advance()  # Skip DB
                if self._current().type == TokenType.IDENTIFIER:
                    name = self._current().value
                    self._advance()
                    if self._current().type == TokenType.COMMA:
                        self._advance()
                    if self._current().type in (TokenType.NUMBER, TokenType.IDENTIFIER):
                        value = self._resolve_value(self._current().value)
                        self.symbols.define_constant(name, value, token.line)
                        self._advance()
            
            elif token.type == TokenType.OPCODE:
                # Calculate instruction size (new format)
                # 0 operands: 1 byte (opcode only)
                # 1 operand:  3 bytes (opcode + type + value)
                # 2 operands: 5 bytes (opcode + type1 + value1 + type2 + value2)
                opcode = Opcode[token.value]
                if opcode in ZERO_OPERAND_OPS:
                    byte_address += 1
                elif opcode in ONE_OPERAND_OPS:
                    byte_address += 3
                else:
                    byte_address += 5
                self._advance()
            
            elif token.type == TokenType.NEWLINE:
                self._advance()
            
            else:
                self._advance()
    
    def _second_pass(self) -> None:
        """Second pass: parse all instructions."""
        while not self._at_end():
            token = self._current()
            
            if token.type == TokenType.LABEL:
                self._advance()
            
            elif token.type == TokenType.DIRECTIVE:
                # Skip DB directives in second pass
                self._skip_db_directive()
            
            elif token.type == TokenType.OPCODE:
                instruction = self._parse_instruction()
                if instruction:
                    self._instructions.append(instruction)
            
            elif token.type == TokenType.NEWLINE:
                self._current_line = token.line
                self._advance()
            
            elif token.type == TokenType.COMMENT:
                self._advance()
            
            elif token.type == TokenType.EOF:
                break
            
            else:
                self._advance()
    
    def _skip_db_directive(self) -> None:
        """Skip a DB directive."""
        self._advance()  # Skip DB
        if self._current().type == TokenType.IDENTIFIER:
            self._advance()  # Skip name
        if self._current().type == TokenType.COMMA:
            self._advance()  # Skip comma
        if self._current().type in (TokenType.NUMBER, TokenType.IDENTIFIER):
            self._advance()  # Skip value
    
    def _parse_instruction(self) -> Optional[ParsedInstruction]:
        """Parse a single instruction."""
        opcode_token = self._current()
        opcode = opcode_token.value
        self._advance()
        
        operands = []
        
        # Skip newlines before operands
        while self._current().type == TokenType.NEWLINE:
            self._advance()
        
        # Parse operands
        if not self._at_end() and self._current().type not in (TokenType.NEWLINE, TokenType.COMMENT, TokenType.EOF, TokenType.OPCODE, TokenType.LABEL):
            operand = self._parse_operand()
            if operand:
                operands.append(operand)
        
        # Skip comma and parse second operand
        if self._current().type == TokenType.COMMA:
            self._advance()
            operand = self._parse_operand()
            if operand:
                operands.append(operand)
        
        # Validate operand count
        self._validate_instruction(opcode, operands, opcode_token.line)
        
        return ParsedInstruction(
            opcode=opcode,
            operands=operands,
            line=opcode_token.line
        )
    
    def _parse_operand(self) -> Optional[Operand]:
        """Parse a single operand."""
        token = self._current()
        
        if token.type == TokenType.REGISTER:
            self._advance()
            reg_num = int(token.value[1]) - 1  # R1 -> 0, R2 -> 1, etc.
            return Operand(OperandType.REGISTER, reg_num, token.value)
        
        elif token.type == TokenType.ADDRESS:
            self._advance()
            address = self._resolve_value(token.value)
            return Operand(OperandType.ADDRESS, address, token.value)
        
        elif token.type == TokenType.NUMBER:
            self._advance()
            value = parse_number(token.value)
            return Operand(OperandType.CONSTANT, value, token.value)
        
        elif token.type == TokenType.IDENTIFIER:
            self._advance()
            # Could be a constant or a label
            value = self._resolve_value(token.value)
            return Operand(OperandType.CONSTANT, value, token.value)
        
        return None
    
    def _resolve_value(self, value: str) -> int:
        """Resolve a value string to integer."""
        # First check if it's a label
        if self.symbols.has_label(value):
            return self.symbols.get_label(value)
        
        # Then try constants and numbers
        try:
            return resolve_value(value, self.symbols)
        except Exception:
            # Try parsing as number if not a constant
            try:
                return parse_number(value)
            except:
                raise InvalidValueError(0, message=f"Cannot resolve value: {value}")
    
    def _validate_instruction(self, opcode: str, operands: List[Operand], line: int) -> None:
        """Validate instruction has correct number of operands."""
        try:
            op = Opcode[opcode]
        except KeyError:
            raise SyntaxError(line=line, message=f"Unknown opcode: {opcode}")
        
        expected = 0
        if op in ZERO_OPERAND_OPS:
            expected = 0
        elif op in ONE_OPERAND_OPS:
            expected = 1
        elif op in TWO_OPERAND_OPS:
            expected = 2
        
        if len(operands) != expected:
            raise SyntaxError(
                line=line,
                message=f"{opcode} expects {expected} operand(s), got {len(operands)}"
            )
    
    def _current(self) -> Token:
        """Get current token."""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, '', 0, 0)
    
    def _advance(self) -> Token:
        """Advance to next token and return current."""
        token = self._current()
        self.pos += 1
        return token
    
    def _at_end(self) -> bool:
        """Check if at end of tokens."""
        return self.pos >= len(self.tokens) or self.tokens[self.pos].type == TokenType.EOF


def parse_source(source: str) -> Tuple[List[ParsedInstruction], SymbolTable]:
    """
    Parse assembly source code.
    
    Args:
        source: Assembly source code
        
    Returns:
        Tuple of (instructions, symbol_table)
    """
    tokens = tokenize(source)
    parser = Parser(tokens)
    instructions = parser.parse()
    return instructions, parser.symbols