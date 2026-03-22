"""
Instruction representation and decoding for the virtual machine.
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple
from ..common import (
    Opcode,
    OperandType,
    Operand,
    Instruction as InstructionData,
    REGISTER_ENCODING,
    OPERAND_TYPE_ENCODING,
    InvalidOperationError,
)


# Binary instruction format:
# Byte 0: Opcode
# Byte 1: Operand 1 type (2 bits) + value (6 bits)
# Byte 2: Operand 2 type (2 bits) + value (6 bits)
# 
# Operand type encoding:
# 00 = register (R1-R4 encoded in lower 2 bits of value)
# 01 = memory address
# 10 = constant


@dataclass
class DecodedInstruction:
    """Represents a decoded instruction ready for execution."""
    opcode: Opcode
    operand1_type: Optional[OperandType]
    operand1_value: Optional[int]
    operand2_type: Optional[OperandType]
    operand2_value: Optional[int]
    size: int  # Size in bytes
    
    @property
    def operand_count(self) -> int:
        """Return the number of operands."""
        count = 0
        if self.operand1_type is not None:
            count += 1
        if self.operand2_type is not None:
            count += 1
        return count


def encode_operand_type(operand_type: OperandType) -> int:
    """Encode operand type to 2-bit value."""
    type_map = {
        OperandType.REGISTER: 0x00,
        OperandType.ADDRESS: 0x01,
        OperandType.CONSTANT: 0x02,
    }
    return type_map.get(operand_type, 0x02)


def decode_operand_type(encoded: int) -> OperandType:
    """Decode 2-bit value to operand type."""
    type_map = {
        0x00: OperandType.REGISTER,
        0x01: OperandType.ADDRESS,
        0x02: OperandType.CONSTANT,
    }
    return type_map.get(encoded, OperandType.CONSTANT)


def encode_instruction(instruction: InstructionData) -> bytes:
    """
    Encode an instruction to bytes.
    
    Format:
    - Byte 0: Opcode
    - Byte 1: Operand 1 (type: 2 bits, value: 6 bits)
    - Byte 2: Operand 2 (type: 2 bits, value: 6 bits) [optional]
    
    Args:
        instruction: The instruction to encode
        
    Returns:
        Encoded bytes
    """
    opcode = Opcode[instruction.opcode.upper()] if isinstance(instruction.opcode, str) else instruction.opcode
    
    # Opcode byte
    result = [opcode.value]
    
    # First operand
    if instruction.operands:
        op1 = instruction.operands[0]
        op1_type = encode_operand_type(op1.type)
        op1_value = op1.value & 0x3F  # 6 bits
        result.append((op1_type << 6) | op1_value)
        
        # Second operand
        if len(instruction.operands) > 1:
            op2 = instruction.operands[1]
            op2_type = encode_operand_type(op2.type)
            op2_value = op2.value & 0x3F  # 6 bits
            result.append((op2_type << 6) | op2_value)
        else:
            result.append(0)  # No second operand
    else:
        result.append(0)  # No operands
        result.append(0)
    
    return bytes(result)


def decode_instruction(memory: bytes, address: int = 0) -> DecodedInstruction:
    """
    Decode an instruction from memory bytes.
    
    Args:
        memory: Memory bytes
        address: Starting address
        
    Returns:
        Decoded instruction
        
    Raises:
        InvalidOperationError: If opcode is invalid
    """
    if address >= len(memory):
        raise InvalidOperationError(message=f"Instruction address {address} out of bounds")
    
    # Decode opcode
    opcode_byte = memory[address]
    try:
        opcode = Opcode(opcode_byte)
    except ValueError:
        raise InvalidOperationError(operation=f"opcode 0x{opcode_byte:02X}")
    
    # Determine instruction size based on opcode
    from ..common import ZERO_OPERAND_OPS, ONE_OPERAND_OPS, TWO_OPERAND_OPS
    
    if opcode in ZERO_OPERAND_OPS:
        size = 1
    elif opcode in ONE_OPERAND_OPS:
        size = 2
    else:
        size = 3
    
    # Decode operands
    operand1_type = None
    operand1_value = None
    operand2_type = None
    operand2_value = None
    
    if size >= 2 and address + 1 < len(memory):
        op1_byte = memory[address + 1]
        operand1_type = decode_operand_type((op1_byte >> 6) & 0x03)
        operand1_value = op1_byte & 0x3F
        
        # For registers, the value is the register number
        if operand1_type == OperandType.REGISTER:
            operand1_value = operand1_value & 0x03  # Only lower 2 bits for register
    
    if size >= 3 and address + 2 < len(memory):
        op2_byte = memory[address + 2]
        operand2_type = decode_operand_type((op2_byte >> 6) & 0x03)
        operand2_value = op2_byte & 0x3F
        
        if operand2_type == OperandType.REGISTER:
            operand2_value = operand2_value & 0x03
    
    return DecodedInstruction(
        opcode=opcode,
        operand1_type=operand1_type,
        operand1_value=operand1_value,
        operand2_type=operand2_type,
        operand2_value=operand2_value,
        size=size
    )


def get_register_name(value: int) -> str:
    """Convert register number to name."""
    register_names = ['R1', 'R2', 'R3', 'R4']
    if 0 <= value < len(register_names):
        return register_names[value]
    raise InvalidOperationError(operation=f"invalid register number {value}")