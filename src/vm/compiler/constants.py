"""
Constants and labels management for the compiler.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass

from ..common import (
    ConstantError,
    LabelError,
    MAX_VALUE,
    InvalidValueError,
)


@dataclass
class Label:
    """Represents a label definition."""
    name: str
    address: int  # Instruction address (byte offset)
    line: int


@dataclass
class Constant:
    """Represents a named constant definition."""
    name: str
    value: int
    line: int


class SymbolTable:
    """
    Symbol table for managing labels and constants.
    
    Handles:
    - Named constants (DB directive)
    - Labels (jump targets)
    - Address resolution
    """
    
    def __init__(self):
        """Initialize empty symbol table."""
        self._constants: Dict[str, Constant] = {}
        self._labels: Dict[str, Label] = {}
        self._unresolved: List[Tuple[str, int, int]] = []  # (name, address, line)
    
    def define_constant(self, name: str, value: int, line: int) -> None:
        """
        Define a named constant.
        
        Args:
            name: Constant name
            value: Constant value
            line: Source line number
            
        Raises:
            ConstantError: If constant already defined or value out of range
        """
        if name in self._constants:
            raise ConstantError(name, f"Constant '{name}' already defined at line {self._constants[name].line}")
        
        if value < 0 or value > MAX_VALUE:
            raise InvalidValueError(value)
        
        self._constants[name] = Constant(name, value, line)
    
    def define_label(self, name: str, address: int, line: int) -> None:
        """
        Define a label at the given address.
        
        Args:
            name: Label name
            address: Byte address in memory
            line: Source line number
            
        Raises:
            LabelError: If label already defined
        """
        if name in self._labels:
            raise LabelError(name, f"Label '{name}' already defined at line {self._labels[name].line}")
        
        self._labels[name] = Label(name, address, line)
    
    def get_constant(self, name: str) -> int:
        """
        Get constant value by name.
        
        Args:
            name: Constant name
            
        Returns:
            Constant value
            
        Raises:
            ConstantError: If constant not found
        """
        if name not in self._constants:
            raise ConstantError(name, f"Undefined constant: {name}")
        return self._constants[name].value
    
    def get_label(self, name: str) -> int:
        """
        Get label address by name.
        
        Args:
            name: Label name
            
        Returns:
            Label address
            
        Raises:
            LabelError: If label not found
        """
        if name not in self._labels:
            raise LabelError(name, f"Undefined label: {name}")
        return self._labels[name].address
    
    def add_unresolved(self, name: str, address: int, line: int) -> None:
        """
        Add an unresolved label reference.
        
        Args:
            name: Label name
            address: Address where reference occurs
            line: Source line number
        """
        self._unresolved.append((name, address, line))
    
    def resolve_all(self) -> List[Tuple[str, int, int]]:
        """
        Return list of unresolved references.
        
        Returns:
            List of (name, address, line) tuples for unresolved labels
        """
        unresolved = []
        for name, address, line in self._unresolved:
            if name not in self._labels:
                unresolved.append((name, address, line))
        return unresolved
    
    def has_constant(self, name: str) -> bool:
        """Check if constant exists."""
        return name in self._constants
    
    def has_label(self, name: str) -> bool:
        """Check if label exists."""
        return name in self._labels
    
    @property
    def constants(self) -> Dict[str, Constant]:
        """Get all constants."""
        return dict(self._constants)
    
    @property
    def labels(self) -> Dict[str, Label]:
        """Get all labels."""
        return dict(self._labels)
    
    def clear(self) -> None:
        """Clear all symbols."""
        self._constants.clear()
        self._labels.clear()
        self._unresolved.clear()
    
    def __repr__(self) -> str:
        return f"SymbolTable(constants={len(self._constants)}, labels={len(self._labels)})"


def resolve_value(value: str, symbols: SymbolTable) -> int:
    """
    Resolve a value string to an integer.
    
    Handles:
    - Decimal numbers
    - Hex numbers (0x...)
    - Binary numbers (0b...)
    - Named constants
    
    Args:
        value: Value string
        symbols: Symbol table
        
    Returns:
        Integer value
    """
    value = value.strip()
    
    # Check for named constant
    if symbols.has_constant(value):
        return symbols.get_constant(value)
    
    # Parse number
    if value.startswith('0x') or value.startswith('0X'):
        return int(value, 16)
    elif value.startswith('0b') or value.startswith('0B'):
        return int(value, 2)
    else:
        try:
            return int(value)
        except ValueError:
            raise ConstantError(value, f"Unknown constant or invalid number: {value}")