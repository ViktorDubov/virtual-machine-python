"""
Stack management for the virtual machine.
"""

from typing import TYPE_CHECKING
from ..common import (
    StackOverflowError,
    StackUnderflowError,
)

if TYPE_CHECKING:
    from .memory import Memory


class Stack:
    """
    Manages the virtual machine's stack.
    
    The stack is stored in main memory at addresses 0xE0-0xFF (32 bytes).
    The stack grows downward (SP decrements on PUSH, increments on POP).
    Stack Pointer (SP) points to the last pushed value.
    When stack is empty, SP = 0x00 (STACK_END + 1 mod 256).
    When stack is full, SP = STACK_START (0xE0).
    """
    
    STACK_START = 0xE0  # Stack starts at address 224
    STACK_END = 0xFF    # Stack ends at address 255 (inclusive)
    STACK_SIZE = 32     # 32 bytes for stack
    STACK_EMPTY = 0x00  # Empty stack marker (STACK_END + 1 mod 256)
    
    def __init__(self, memory: 'Memory'):
        """
        Initialize stack with memory reference.
        
        Args:
            memory: The VM's memory object
        """
        self._memory = memory
    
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
        if sp == self.STACK_EMPTY:
            # Empty stack: first push goes to STACK_END
            new_sp = self.STACK_END
        else:
            if sp <= self.STACK_START:
                raise StackOverflowError()
            new_sp = sp - 1
        
        self._memory.write(new_sp, value & 0xFF)
        return new_sp
    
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
        if sp == self.STACK_EMPTY or sp > self.STACK_END:
            raise StackUnderflowError()
        
        value = self._memory.read(sp)
        new_sp = sp + 1
        if new_sp > self.STACK_END:
            new_sp = self.STACK_EMPTY
        return value, new_sp
    
    def peek(self, sp: int) -> int:
        """
        Peek at the top value without popping.
        
        Args:
            sp: Current stack pointer value
            
        Returns:
            Top value of stack
            
        Raises:
            StackUnderflowError: If stack is empty
        """
        if sp == self.STACK_EMPTY or sp > self.STACK_END:
            raise StackUnderflowError()
        return self._memory.read(sp)
    
    def reset(self) -> int:
        """
        Reset stack to empty state.
        Clears the stack memory region and returns initial SP.
        
        Returns:
            Initial SP value (STACK_EMPTY = 0x00)
        """
        for addr in range(self.STACK_START, self.STACK_END + 1):
            self._memory.write(addr, 0)
        return self.STACK_EMPTY
    
    def size(self, sp: int) -> int:
        """
        Calculate current stack size.
        
        Args:
            sp: Current stack pointer value
            
        Returns:
            Number of elements on stack
        """
        if sp == self.STACK_EMPTY:
            return 0
        return self.STACK_END - sp + 1
    
    def is_empty(self, sp: int) -> bool:
        """
        Check if stack is empty.
        
        Args:
            sp: Current stack pointer value
            
        Returns:
            True if stack is empty
        """
        return sp == self.STACK_EMPTY or sp > self.STACK_END
    
    def is_full(self, sp: int) -> bool:
        """
        Check if stack is full.
        
        Args:
            sp: Current stack pointer value
            
        Returns:
            True if stack is full
        """
        return sp == self.STACK_START
    
    def __repr__(self) -> str:
        return f"Stack(memory region 0x{self.STACK_START:02X}-0x{self.STACK_END:02X})"
    
    def __str__(self, sp: int = None) -> str:
        """
        Human-readable representation of stack contents.
        
        Args:
            sp: Current stack pointer (optional, for showing actual content)
        
        Returns:
            String representation
        """
        lines = ["Stack:"]
        if sp is None or sp == self.STACK_EMPTY or sp > self.STACK_END:
            lines.append("  (empty)")
        else:
            for i, addr in enumerate(range(sp, self.STACK_END + 1)):
                val = self._memory.read(addr)
                marker = " <- TOP" if addr == sp else ""
                lines.append(f"  [{i}] @0x{addr:02X} = {val:3d} (0x{val:02X}){marker}")
        return '\n'.join(lines)