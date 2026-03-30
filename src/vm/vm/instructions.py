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
# 
# 0-operand instructions (1 byte):
#   [OPCODE]
#
# 1-operand instructions (3 bytes):
#   [OPCODE] [TYPE1] [VALUE1]
#
# 2-operand instructions (5 bytes):
#   [OPCODE] [TYPE1] [VALUE1] [TYPE2] [VALUE2]
#
# Operand type encoding (1 byte):
#   0x00 = register (R1-R4, value is register number 0-3)
#   0x01 = memory address (0-255)
#   0x02 = constant (0-255)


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
    - 0 operands: [OPCODE] (1 byte)
    - 1 operand:  [OPCODE] [TYPE1] [VALUE1] (3 bytes)
    - 2 operands: [OPCODE] [TYPE1] [VALUE1] [TYPE2] [VALUE2] (5 bytes)
    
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
        result.append(op1_type)        # Type byte
        result.append(op1.value)       # Value byte (full 8 bits, 0-255)
        
        # Second operand
        if len(instruction.operands) > 1:
            op2 = instruction.operands[1]
            op2_type = encode_operand_type(op2.type)
            result.append(op2_type)    # Type byte
            result.append(op2.value)   # Value byte (full 8 bits, 0-255)
    
    return bytes(result)


def decode_instruction(memory: bytes, address: int = 0) -> DecodedInstruction:
    """
    Decode an instruction from memory bytes.
    
    Format:
    - 0 operands: [OPCODE] (1 byte)
    - 1 operand:  [OPCODE] [TYPE1] [VALUE1] (3 bytes)
    - 2 operands: [OPCODE] [TYPE1] [VALUE1] [TYPE2] [VALUE2] (5 bytes)
    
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
        size = 3  # 1 byte opcode + 1 byte type + 1 byte value
    else:
        size = 5  # 1 byte opcode + 2 * (1 byte type + 1 byte value)
    
    # Decode operands
    operand1_type = None
    operand1_value = None
    operand2_type = None
    operand2_value = None
    
    # First operand: type at address+1, value at address+2
    if size >= 3 and address + 2 < len(memory):
        operand1_type = decode_operand_type(memory[address + 1])
        operand1_value = memory[address + 2]
    
    # Second operand: type at address+3, value at address+4
    if size >= 5 and address + 4 < len(memory):
        operand2_type = decode_operand_type(memory[address + 3])
        operand2_value = memory[address + 4]
    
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