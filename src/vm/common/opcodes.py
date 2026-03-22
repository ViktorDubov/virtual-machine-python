"""
Opcode definitions for the virtual machine.
"""

from enum import Enum, auto


class Opcode(Enum):
    """
    All supported opcodes for the virtual machine.
    
    Instruction groups:
    - Data movement: MOV, DB
    - Arithmetic: ADD, SUB, MUL, DIV
    - Bitwise: AND, OR, XOR, NOT
    - Shift: SHL, SHR
    - Comparison: CMP
    - Jumps: JMP, JE, JL, JG
    - Subroutines: CALL, RET
    - Stack: PUSH, POP
    - Control: HLT
    """
    
    # Data movement
    MOV = 0x01    # Copy a value
    DB = 0x02     # Define named constant (assembler directive)
    
    # Arithmetic operations
    ADD = 0x10    # Addition
    SUB = 0x11    # Subtraction
    MUL = 0x12    # Multiplication
    DIV = 0x13    # Division
    
    # Bitwise operations
    AND = 0x20    # Bitwise AND
    OR = 0x21     # Bitwise OR
    XOR = 0x22    # Bitwise XOR
    NOT = 0x23    # Bitwise NOT
    
    # Shift operations
    SHL = 0x30    # Shift left
    SHR = 0x31    # Shift right
    
    # Comparison
    CMP = 0x40    # Compare two values
    
    # Jumps
    JMP = 0x50    # Unconditional jump
    JE = 0x51     # Jump if equal
    JL = 0x52     # Jump if less
    JG = 0x53     # Jump if greater
    
    # Subroutines
    CALL = 0x60   # Function call
    RET = 0x61    # Return from subroutine
    
    # Stack operations
    PUSH = 0x70   # Push to stack
    POP = 0x71    # Pop from stack
    
    # Control
    HLT = 0xFF    # Halt execution


# Mapping from string to Opcode for parsing
OPCODE_MAP = {
    'MOV': Opcode.MOV,
    'DB': Opcode.DB,
    'ADD': Opcode.ADD,
    'SUB': Opcode.SUB,
    'MUL': Opcode.MUL,
    'DIV': Opcode.DIV,
    'AND': Opcode.AND,
    'OR': Opcode.OR,
    'XOR': Opcode.XOR,
    'NOT': Opcode.NOT,
    'SHL': Opcode.SHL,
    'SHR': Opcode.SHR,
    'CMP': Opcode.CMP,
    'JMP': Opcode.JMP,
    'JE': Opcode.JE,
    'JL': Opcode.JL,
    'JG': Opcode.JG,
    'CALL': Opcode.CALL,
    'RET': Opcode.RET,
    'PUSH': Opcode.PUSH,
    'POP': Opcode.POP,
    'HLT': Opcode.HLT,
}


def get_opcode(name: str) -> Opcode:
    """
    Get opcode by name.
    
    Args:
        name: The opcode name (case-insensitive)
        
    Returns:
        The corresponding Opcode enum value
        
    Raises:
        KeyError: If the opcode name is invalid
    """
    return OPCODE_MAP[name.upper()]


def is_valid_opcode(name: str) -> bool:
    """
    Check if a name is a valid opcode.
    
    Args:
        name: The opcode name to check
        
    Returns:
        True if valid, False otherwise
    """
    return name.upper() in OPCODE_MAP


# Instruction categories for validation
ARITHMETIC_OPS = {Opcode.ADD, Opcode.SUB, Opcode.MUL, Opcode.DIV}
BITWISE_OPS = {Opcode.AND, Opcode.OR, Opcode.XOR, Opcode.NOT}
SHIFT_OPS = {Opcode.SHL, Opcode.SHR}
JUMP_OPS = {Opcode.JMP, Opcode.JE, Opcode.JL, Opcode.JG}
STACK_OPS = {Opcode.PUSH, Opcode.POP}
SUBROUTINE_OPS = {Opcode.CALL, Opcode.RET}

# Instructions that require 2 operands
TWO_OPERAND_OPS = {
    Opcode.MOV, Opcode.ADD, Opcode.SUB, 
    Opcode.AND, Opcode.OR, Opcode.XOR,
    Opcode.SHL, Opcode.SHR, Opcode.CMP
}

# Instructions that require 1 operand
ONE_OPERAND_OPS = {
    Opcode.MUL, Opcode.DIV, Opcode.NOT,
    Opcode.JMP, Opcode.JE, Opcode.JL, Opcode.JG,
    Opcode.CALL, Opcode.PUSH, Opcode.POP
}

# Instructions that require 0 operands
ZERO_OPERAND_OPS = {Opcode.RET, Opcode.HLT}

# Register encoding for binary format
REGISTER_ENCODING = {
    'R1': 0x00,
    'R2': 0x01,
    'R3': 0x02,
    'R4': 0x03,
}

# Operand type encoding for binary format
OPERAND_TYPE_ENCODING = {
    'register': 0x00,
    'address': 0x01,
    'constant': 0x02,
}