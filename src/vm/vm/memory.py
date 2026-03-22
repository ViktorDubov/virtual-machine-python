"""
Memory management for the virtual machine.
"""

from typing import List
from ..common import (
    MEMORY_SIZE,
    MAX_VALUE,
    MIN_VALUE,
    MemoryOutOfBoundsError,
)


class Memory:
    """
    Manages the virtual machine's RAM (256 bytes).
    
    Memory is byte-addressable (0-255).
    Each byte can hold a value from 0 to 255.
    """
    
    def __init__(self):
        """Initialize memory to all zeros."""
        self._memory: List[int] = [0] * MEMORY_SIZE
    
    def read(self, address: int) -> int:
        """
        Read a byte from memory.
        
        Args:
            address: Memory address (0-255)
            
        Returns:
            The byte value at the address
            
        Raises:
            MemoryOutOfBoundsError: If address is out of range
        """
        self._validate_address(address)
        return self._memory[address]
    
    def write(self, address: int, value: int) -> None:
        """
        Write a byte to memory.
        
        Args:
            address: Memory address (0-255)
            value: Value to write (0-255)
            
        Raises:
            MemoryOutOfBoundsError: If address is out of range
        """
        self._validate_address(address)
        self._memory[address] = value & 0xFF
    
    def _validate_address(self, address: int) -> None:
        """Validate that address is within bounds."""
        if not isinstance(address, int) or address < 0 or address >= MEMORY_SIZE:
            raise MemoryOutOfBoundsError(address)
    
    def reset(self) -> None:
        """Reset all memory to zeros."""
        self._memory = [0] * MEMORY_SIZE
    
    def load_program(self, program: bytes, start: int = 0) -> None:
        """
        Load a program into memory.
        
        Args:
            program: Program bytes to load
            start: Starting address (default 0)
            
        Raises:
            MemoryOutOfBoundsError: If program doesn't fit in memory
        """
        if start < 0 or start >= MEMORY_SIZE:
            raise MemoryOutOfBoundsError(start)
        if start + len(program) > MEMORY_SIZE:
            raise MemoryOutOfBoundsError(start + len(program))
        
        for i, byte in enumerate(program):
            self._memory[start + i] = byte
    
    def dump(self, start: int = 0, length: int = MEMORY_SIZE) -> bytes:
        """
        Dump memory contents as bytes.
        
        Args:
            start: Starting address
            length: Number of bytes to dump
            
        Returns:
            Bytes from memory
        """
        end = min(start + length, MEMORY_SIZE)
        return bytes(self._memory[start:end])
    
    def __getitem__(self, address: int) -> int:
        """Allow bracket access for reading."""
        return self.read(address)
    
    def __setitem__(self, address: int, value: int) -> None:
        """Allow bracket access for writing."""
        self.write(address, value)
    
    def __len__(self) -> int:
        """Return memory size."""
        return MEMORY_SIZE
    
    def __repr__(self) -> str:
        return f"Memory({MEMORY_SIZE} bytes)"
    
    def __str__(self) -> str:
        """Human-readable hex dump of non-zero memory."""
        lines = ["Memory (non-zero bytes):"]
        for i, val in enumerate(self._memory):
            if val != 0:
                lines.append(f"  [{i:3d}] = {val:3d} (0x{val:02X})")
        if len(lines) == 1:
            lines.append("  (all zeros)")
        return '\n'.join(lines)