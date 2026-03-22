"""
Stack management for the virtual machine.
"""

from typing import List
from ..common import (
    MEMORY_SIZE,
    StackOverflowError,
    StackUnderflowError,
)


class Stack:
    """
    Manages the virtual machine's stack.
    
    The stack grows upward in memory.
    Stack Pointer (SP) points to the next free position.
    Stack operations: PUSH and POP.
    """
    
    STACK_START = 0xE0  # Stack starts at address 224
    STACK_END = 0xFF    # Stack ends at address 255 (32 bytes)
    STACK_SIZE = 32     # 32 bytes for stack
    
    def __init__(self):
        """Initialize empty stack."""
        self._stack: List[int] = []
    
    def push(self, value: int, sp: int) -> int:
        """
        Push a value onto the stack.
        
        Args:
            value: Value to push (0-255)
            sp: Current stack pointer value
            
        Returns:
            New stack pointer value
            
        Raises:
            StackOverflowError: If stack is full
        """
        if len(self._stack) >= self.STACK_SIZE:
            raise StackOverflowError()
        self._stack.append(value & 0xFF)
        return sp + 1
    
    def pop(self, sp: int) -> tuple:
        """
        Pop a value from the stack.
        
        Args:
            sp: Current stack pointer value
            
        Returns:
            Tuple of (value, new_sp)
            
        Raises:
            StackUnderflowError: If stack is empty
        """
        if not self._stack:
            raise StackUnderflowError()
        value = self._stack.pop()
        return value, sp - 1
    
    def peek(self) -> int:
        """
        Peek at the top value without popping.
        
        Returns:
            Top value of stack
            
        Raises:
            StackUnderflowError: If stack is empty
        """
        if not self._stack:
            raise StackUnderflowError()
        return self._stack[-1]
    
    def reset(self) -> None:
        """Reset stack to empty state."""
        self._stack = []
    
    @property
    def size(self) -> int:
        """Return current stack size."""
        return len(self._stack)
    
    @property
    def is_empty(self) -> bool:
        """Check if stack is empty."""
        return len(self._stack) == 0
    
    @property
    def is_full(self) -> bool:
        """Check if stack is full."""
        return len(self._stack) >= self.STACK_SIZE
    
    def __len__(self) -> int:
        """Return stack size."""
        return len(self._stack)
    
    def __repr__(self) -> str:
        return f"Stack({self._stack})"
    
    def __str__(self) -> str:
        lines = ["Stack:"]
        if not self._stack:
            lines.append("  (empty)")
        else:
            for i, val in enumerate(reversed(self._stack)):
                marker = " <- TOP" if i == 0 else ""
                lines.append(f"  [{i}] = {val:3d} (0x{val:02X}){marker}")
        return '\n'.join(lines)