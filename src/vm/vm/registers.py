"""
Register management for the virtual machine.
"""

from typing import Dict
from ..common import (
    RegisterName,
    MAX_VALUE,
    MIN_VALUE,
    InvalidRegisterError,
    ComparisonFlag,
)
from .stack import Stack  # For STACK_END constant


class Registers:
    """
    Manages the virtual machine's registers.
    
    General-purpose registers: R1, R2, R3, R4 (8-bit each)
    Special registers:
        - IP (Instruction Pointer): points to next instruction
        - SP (Stack Pointer): points to top of stack
        - FLAGS: comparison result flags
    """
    
    VALID_REGISTERS = ['R1', 'R2', 'R3', 'R4']
    
    def __init__(self):
        """Initialize all registers to 0."""
        self._registers: Dict[str, int] = {
            'R1': 0, 'R2': 0, 'R3': 0, 'R4': 0,
        }
        self._ip: int = 0
        self._sp: int = Stack.STACK_EMPTY  # SP starts at 0x00 (empty stack marker)
        self._flags: ComparisonFlag = ComparisonFlag.NONE
    
    def get(self, name: str) -> int:
        """Get the value of a register."""
        name = name.upper()
        if name not in self.VALID_REGISTERS:
            raise InvalidRegisterError(name)
        return self._registers[name]
    
    def set(self, name: str, value: int) -> None:
        """Set the value of a register (8-bit wrap)."""
        name = name.upper()
        if name not in self.VALID_REGISTERS:
            raise InvalidRegisterError(name)
        self._registers[name] = value & 0xFF
    
    @property
    def ip(self) -> int:
        return self._ip
    
    @ip.setter
    def ip(self, value: int) -> None:
        self._ip = value & 0xFF
    
    @property
    def sp(self) -> int:
        return self._sp
    
    @sp.setter
    def sp(self, value: int) -> None:
        self._sp = value & 0xFF
    
    @property
    def flags(self) -> ComparisonFlag:
        return self._flags
    
    @flags.setter
    def flags(self, value: ComparisonFlag) -> None:
        self._flags = value
    
    def set_comparison(self, value1: int, value2: int) -> None:
        """Compare two values and set flags accordingly."""
        if value1 == value2:
            self._flags = ComparisonFlag.EQUAL
        elif value1 < value2:
            self._flags = ComparisonFlag.LESS
        else:
            self._flags = ComparisonFlag.GREATER
    
    def reset(self) -> None:
        """Reset all registers to initial state."""
        for reg in self._registers:
            self._registers[reg] = 0
        self._ip = 0
        self._sp = Stack.STACK_EMPTY  # SP starts at 0x00 (empty stack marker)
        self._flags = ComparisonFlag.NONE
    
    def get_all(self) -> Dict[str, int]:
        """Get all general-purpose register values."""
        return dict(self._registers)
    
    def __repr__(self) -> str:
        regs = ' '.join(f"{k}={v}" for k, v in self._registers.items())
        return f"Registers({regs} IP={self._ip} SP={self._sp} FLAGS={self._flags.name})"
    
    def __str__(self) -> str:
        lines = ["Registers:"]
        for name, value in self._registers.items():
            lines.append(f"  {name}: {value} (0x{value:02X})")
        lines.append(f"  IP: {self._ip} (0x{self._ip:02X})")
        lines.append(f"  SP: {self._sp} (0x{self._sp:02X})")
        lines.append(f"  FLAGS: {self._flags.name}")
        return '\n'.join(lines)