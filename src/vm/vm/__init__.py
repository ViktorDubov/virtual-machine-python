"""
Virtual machine components.
"""

from .registers import Registers
from .memory import Memory
from .stack import Stack
from .instructions import (
    DecodedInstruction,
    encode_instruction,
    decode_instruction,
    get_register_name,
)
from .executor import Executor
from .machine import VirtualMachine, run_bytecode

__all__ = [
    'Registers',
    'Memory',
    'Stack',
    'DecodedInstruction',
    'encode_instruction',
    'decode_instruction',
    'get_register_name',
    'Executor',
    'VirtualMachine',
    'run_bytecode',
]