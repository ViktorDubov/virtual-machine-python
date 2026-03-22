"""
Type definitions for the virtual machine.
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import Union, Optional


class OperandType(Enum):
    """Types of operands in instructions."""
    REGISTER = auto()      # R1, R2, R3, R4
    ADDRESS = auto()       # [15] - memory address
    CONSTANT = auto()      # 42, named_constant


class RegisterName(Enum):
    """Valid register names."""
    R1 = 0
    R2 = 1
    R3 = 2
    R4 = 3


@dataclass
class Operand:
    """Represents an instruction operand."""
    type: OperandType
    value: int
    name: Optional[str] = None  # For named constants or register names
    
    def __post_init__(self):
        """Validate operand value is in valid range."""
        if self.value < 0 or self.value > 255:
            from .exceptions import InvalidValueError
            raise InvalidValueError(self.value)


@dataclass
class Instruction:
    """Represents a parsed instruction."""
    opcode: str           # MOV, ADD, SUB, etc.
    operands: list[Operand]
    line: int = 0         # Source line number for error reporting
    
    @property
    def operand_count(self) -> int:
        """Return the number of operands."""
        return len(self.operands)
    
    def get_operand(self, index: int) -> Optional[Operand]:
        """Get operand at index, or None if out of bounds."""
        if 0 <= index < len(self.operands):
            return self.operands[index]
        return None


class ComparisonFlag(Enum):
    """Flags for comparison results."""
    EQUAL = 0
    LESS = 1
    GREATER = 2
    NONE = 3  # No comparison made yet


# Type alias for values
Value = Union[int, 'RegisterName']


# Constants for the VM
MEMORY_SIZE = 256        # 256 bytes of RAM
REGISTER_COUNT = 4       # 4 general-purpose registers
REGISTER_SIZE = 8        # 8-bit registers
MAX_VALUE = 255          # Maximum value for 8-bit
MIN_VALUE = 0            # Minimum value