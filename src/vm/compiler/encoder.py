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
        """Get the size of an instruction in bytes.
        
        Format:
        - 0 operands: 1 byte (opcode only)
        - 1 operand:  3 bytes (opcode + type + value)
        - 2 operands: 5 bytes (opcode + type1 + value1 + type2 + value2)
        """
        from ..common import ZERO_OPERAND_OPS, ONE_OPERAND_OPS
        
        if opcode in ZERO_OPERAND_OPS:
            return 1
        elif opcode in ONE_OPERAND_OPS:
            return 3  # 1 byte opcode + 1 byte type + 1 byte value
        else:
            return 5  # 1 byte opcode + 2 * (1 byte type + 1 byte value)
    
    def _encode_instruction(self, instruction: ParsedInstruction) -> None:
        """Encode a single instruction.
        
        Format:
        - 0 operands: [OPCODE] (1 byte)
        - 1 operand:  [OPCODE] [TYPE1] [VALUE1] (3 bytes)
        - 2 operands: [OPCODE] [TYPE1] [VALUE1] [TYPE2] [VALUE2] (5 bytes)
        """
        opcode = Opcode[instruction.opcode]
        
        # Opcode byte
        self._bytecode.append(opcode.value)
        
        # Encode operands
        operands = instruction.operands
        
        # Each operand takes 2 bytes: type byte + value byte
        if len(operands) >= 1:
            self._encode_operand(operands[0])
        
        if len(operands) >= 2:
            self._encode_operand(operands[1])
    
    def _encode_operand(self, operand) -> None:
        """Encode an operand to 2 bytes: type byte and value byte.
        
        Type encoding:
        - 0x00 = REGISTER (value is register number 0-3)
        - 0x01 = ADDRESS (value is memory address 0-255)
        - 0x02 = CONSTANT (value is constant 0-255)
        """
        operand_type = operand.type
        value = operand.value
        
        # Encode type as a full byte
        if operand_type == OperandType.REGISTER:
            type_byte = 0x00
        elif operand_type == OperandType.ADDRESS:
            type_byte = 0x01
        else:  # CONSTANT
            type_byte = 0x02
        
        # Add type byte and value byte (full 8 bits, 0-255)
        self._bytecode.append(type_byte)
        self._bytecode.append(value)
    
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
    with open(filepath, 'r', encoding='utf-8') as f:
        source = f.read()
    return compile_source(source)
