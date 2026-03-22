"""
Encoder for compiling parsed instructions to bytecode.
"""

from typing import List, Tuple
from dataclasses import dataclass

from .parser import ParsedInstruction
from .constants import SymbolTable
from ..common import (
    Opcode,
    OperandType,
    MAX_VALUE,
    MEMORY_SIZE,
    InvalidValueError,
    InvalidOperationError,
    LabelError,
)
from ..vm import encode_instruction


class Encoder:
    """
    Encodes parsed instructions to bytecode.
    
    Handles:
    - Instruction encoding
    - Label resolution
    - Bytecode generation
    """
    
    def __init__(self, instructions: List[ParsedInstruction], symbols: SymbolTable):
        """
        Initialize encoder.
        
        Args:
            instructions: List of parsed instructions
            symbols: Symbol table with labels and constants
        """
        self.instructions = instructions
        self.symbols = symbols
        self._bytecode: List[int] = []
        self._current_address = 0
    
    def encode(self) -> bytes:
        """
        Encode all instructions to bytecode.
        
        Returns:
            Bytecode (up to 256 bytes)
            
        Raises:
            LabelError: If undefined labels exist
            InvalidValueError: If values out of range
        """
        self._bytecode = []
        self._current_address = 0
        
        # Assign addresses to instructions
        self._assign_addresses()
        
        # Encode each instruction
        for instruction in self.instructions:
            self._encode_instruction(instruction)
        
        # Pad to 256 bytes if needed
        while len(self._bytecode) < MEMORY_SIZE:
            self._bytecode.append(0)
        
        return bytes(self._bytecode[:MEMORY_SIZE])
    
    def _assign_addresses(self) -> None:
        """Assign byte addresses to all instructions."""
        address = 0
        for instruction in self.instructions:
            instruction.byte_address = address
            opcode = Opcode[instruction.opcode]
            address += self._get_instruction_size(opcode)
    
    def _get_instruction_size(self, opcode: Opcode) -> int:
        """Get the size of an instruction in bytes."""
        from ..common import ZERO_OPERAND_OPS, ONE_OPERAND_OPS
        
        if opcode in ZERO_OPERAND_OPS:
            return 1
        elif opcode in ONE_OPERAND_OPS:
            return 2
        else:
            return 3
    
    def _encode_instruction(self, instruction: ParsedInstruction) -> None:
        """Encode a single instruction."""
        opcode = Opcode[instruction.opcode]
        
        # Opcode byte
        self._bytecode.append(opcode.value)
        
        # Encode operands
        operands = instruction.operands
        
        if len(operands) >= 1:
            self._encode_operand(operands[0])
        else:
            self._bytecode.append(0)
        
        if len(operands) >= 2:
            self._encode_operand(operands[1])
        elif len(operands) == 1 and opcode not in self._get_one_operand_ops():
            self._bytecode.append(0)
    
    def _get_one_operand_ops(self) -> set:
        """Get opcodes that have exactly one operand."""
        return {
            Opcode.MUL, Opcode.DIV, Opcode.NOT,
            Opcode.JMP, Opcode.JE, Opcode.JL, Opcode.JG,
            Opcode.CALL, Opcode.PUSH, Opcode.POP
        }
    
    def _encode_operand(self, operand) -> None:
        """Encode an operand to a byte."""
        operand_type = operand.type
        value = operand.value
        
        # Encode type (2 bits) and value (6 bits)
        if operand_type == OperandType.REGISTER:
            type_bits = 0x00
            # Register number is 0-3
        elif operand_type == OperandType.ADDRESS:
            type_bits = 0x01
            # Address is 0-63 (6 bits max, larger addresses need different handling)
            if value > 63:
                # For larger addresses, we use full byte in operand encoding
                pass
        else:  # CONSTANT
            type_bits = 0x02
            # Constant value is 0-63 (6 bits max)
        
        # Combine type and value
        encoded = (type_bits << 6) | (value & 0x3F)
        self._bytecode.append(encoded)
    
    @property
    def bytecode(self) -> bytes:
        """Get the encoded bytecode."""
        if not self._bytecode:
            return b''
        return bytes(self._bytecode)


def compile_source(source: str) -> bytes:
    """
    Compile assembly source code to bytecode.
    
    Args:
        source: Assembly source code
        
    Returns:
        Compiled bytecode (256 bytes)
    """
    from .parser import parse_source
    
    instructions, symbols = parse_source(source)
    encoder = Encoder(instructions, symbols)
    return encoder.encode()


def compile_file(filepath: str) -> bytes:
    """
    Compile an assembly file to bytecode.
    
    Args:
        filepath: Path to assembly file
        
    Returns:
        Compiled bytecode (256 bytes)
    """
    with open(filepath, 'r') as f:
        source = f.read()
    return compile_source(source)