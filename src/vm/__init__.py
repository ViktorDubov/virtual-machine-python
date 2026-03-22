"""
Virtual Machine Package.

A toy virtual machine simulator with assembly compiler.
"""

from .common import (
    # Exceptions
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
    # Types
    OperandType,
    RegisterName,
    Operand,
    Instruction,
    ComparisonFlag,
    # Constants
    MEMORY_SIZE,
    REGISTER_COUNT,
    MAX_VALUE,
    MIN_VALUE,
    # Opcodes
    Opcode,
    get_opcode,
    is_valid_opcode,
)

from .vm import (
    Registers,
    Memory,
    Stack,
    DecodedInstruction,
    encode_instruction,
    decode_instruction,
    Executor,
    VirtualMachine,
    run_bytecode,
)

__version__ = '0.1.0'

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
    # Constants
    'MEMORY_SIZE',
    'REGISTER_COUNT',
    'MAX_VALUE',
    'MIN_VALUE',
    # Opcodes
    'Opcode',
    'get_opcode',
    'is_valid_opcode',
    # VM Components
    'Registers',
    'Memory',
    'Stack',
    'DecodedInstruction',
    'encode_instruction',
    'decode_instruction',
    'Executor',
    'VirtualMachine',
    'run_bytecode',
]