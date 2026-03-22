"""
Common components for the virtual machine.
"""

from .exceptions import (
    VMError,
    DivisionByZeroError,
    MemoryOutOfBoundsError,
    InvalidOperationError,
    InvalidRegisterError,
    InvalidValueError,
    SyntaxError,
    LabelError,
    ConstantError,
    StackOverflowError,
    StackUnderflowError,
)

from .types import (
    OperandType,
    RegisterName,
    Operand,
    Instruction,
    ComparisonFlag,
    Value,
    MEMORY_SIZE,
    REGISTER_COUNT,
    REGISTER_SIZE,
    MAX_VALUE,
    MIN_VALUE,
)

from .opcodes import (
    Opcode,
    OPCODE_MAP,
    get_opcode,
    is_valid_opcode,
    ARITHMETIC_OPS,
    BITWISE_OPS,
    SHIFT_OPS,
    JUMP_OPS,
    STACK_OPS,
    SUBROUTINE_OPS,
    TWO_OPERAND_OPS,
    ONE_OPERAND_OPS,
    ZERO_OPERAND_OPS,
    REGISTER_ENCODING,
    OPERAND_TYPE_ENCODING,
)

__all__ = [
    # Exceptions
    'VMError',
    'DivisionByZeroError',
    'MemoryOutOfBoundsError',
    'InvalidOperationError',
    'InvalidRegisterError',
    'InvalidValueError',
    'SyntaxError',
    'LabelError',
    'ConstantError',
    'StackOverflowError',
    'StackUnderflowError',
    # Types
    'OperandType',
    'RegisterName',
    'Operand',
    'Instruction',
    'ComparisonFlag',
    'Value',
    # Constants
    'MEMORY_SIZE',
    'REGISTER_COUNT',
    'REGISTER_SIZE',
    'MAX_VALUE',
    'MIN_VALUE',
    # Opcodes
    'Opcode',
    'OPCODE_MAP',
    'get_opcode',
    'is_valid_opcode',
    'ARITHMETIC_OPS',
    'BITWISE_OPS',
    'SHIFT_OPS',
    'JUMP_OPS',
    'STACK_OPS',
    'SUBROUTINE_OPS',
    'TWO_OPERAND_OPS',
    'ONE_OPERAND_OPS',
    'ZERO_OPERAND_OPS',
    'REGISTER_ENCODING',
    'OPERAND_TYPE_ENCODING',
]