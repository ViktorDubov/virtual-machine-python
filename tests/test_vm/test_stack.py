"""
Tests for the stack.
"""

import pytest
from vm.vm import Stack, Memory
from vm.common import StackOverflowError, StackUnderflowError


class TestStack:
    """Test stack functionality."""
    
    def test_init(self):
        """Test stack initialization."""
        memory = Memory()
        stack = Stack(memory)
        
        # Stack requires SP to check size/empty/full
        sp = stack.reset()
        assert sp == Stack.STACK_EMPTY
        assert stack.is_empty(sp)
        assert not stack.is_full(sp)
    
    def test_push(self):
        """Test pushing values onto stack."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        sp = stack.push(42, sp)
        assert sp == Stack.STACK_END  # First push goes to 0xFF
        assert stack.size(sp) == 1
        assert not stack.is_empty(sp)
        
        # Verify value is in memory
        assert memory.read(sp) == 42
    
    def test_pop(self):
        """Test popping values from stack."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        sp = stack.push(42, sp)
        value, sp = stack.pop(sp)
        
        assert value == 42
        assert sp == Stack.STACK_EMPTY
        assert stack.is_empty(sp)
    
    def test_push_pop_sequence(self):
        """Test push/pop sequence."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        sp = stack.push(10, sp)
        sp = stack.push(20, sp)
        sp = stack.push(30, sp)
        
        assert stack.size(sp) == 3
        
        value, sp = stack.pop(sp)
        assert value == 30
        
        value, sp = stack.pop(sp)
        assert value == 20
        
        value, sp = stack.pop(sp)
        assert value == 10
        
        assert stack.is_empty(sp)
    
    def test_peek(self):
        """Test peeking at top value."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        sp = stack.push(42, sp)
        assert stack.peek(sp) == 42
        
        # Peek shouldn't remove value
        assert stack.size(sp) == 1
    
    def test_peek_empty(self):
        """Test peeking empty stack."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        with pytest.raises(StackUnderflowError):
            stack.peek(sp)
    
    def test_pop_empty(self):
        """Test popping empty stack."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        with pytest.raises(StackUnderflowError):
            stack.pop(sp)
    
    def test_stack_overflow(self):
        """Test stack overflow."""
        memory = Memory()
        stack = Stack(memory)
        sp = stack.reset()
        
        # Fill stack (32 elements)
        for i in range(stack.STACK_SIZE):
            sp = stack.push(i, sp)
        
        assert stack.is_full(sp)
        assert sp == Stack.STACK_START
        
        # Try to push one more
        with pytest.raises(StackOverflowError):
            stack.push(100, sp)
    
    def test_reset(self):
        """Test resetting stack."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        for i in range(10):
            sp = stack.push(i, sp)
        
        sp = stack.reset()
        
        assert stack.is_empty(sp)
        assert sp == Stack.STACK_EMPTY
    
    def test_value_wrapping(self):
        """Test that values are wrapped to 8 bits."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        sp = stack.push(256, sp)  # 256 -> 0
        value, sp = stack.pop(sp)
        assert value == 0
        
        sp = stack.push(257, sp)  # 257 -> 1
        value, sp = stack.pop(sp)
        assert value == 1
        
        sp = stack.push(-1, sp)  # -1 -> 255
        value, sp = stack.pop(sp)
        assert value == 255
    
    def test_stack_size(self):
        """Test stack size constant."""
        memory = Memory()
        stack = Stack(memory)
        assert stack.STACK_SIZE == 32
    
    def test_multiple_pushes(self):
        """Test multiple consecutive pushes."""
        memory = Memory()
        stack = Stack(memory)
        sp = stack.reset()
        
        for i in range(20):
            sp = stack.push(i, sp)
        
        assert stack.size(sp) == 20
        
        # Pop all
        for i in range(19, -1, -1):
            value, sp = stack.pop(sp)
            assert value == i
    
    def test_stack_in_memory(self):
        """Test that stack data is stored in memory at correct addresses."""
        memory = Memory()
        stack = Stack(memory)
        
        sp = stack.reset()
        
        # Push values and verify they're in memory at expected addresses
        sp = stack.push(0xAA, sp)
        assert memory.read(Stack.STACK_END) == 0xAA
        
        sp = stack.push(0xBB, sp)
        assert memory.read(Stack.STACK_END - 1) == 0xBB
        
        sp = stack.push(0xCC, sp)
        assert memory.read(Stack.STACK_END - 2) == 0xCC


class TestStackRepresentation:
    """Test string representation of stack."""
    
    def test_repr(self):
        """Test repr."""
        memory = Memory()
        stack = Stack(memory)
        s = repr(stack)
        assert 'Stack' in s
        assert '0xE0' in s or 'e0' in s.lower()
        assert '0xFF' in s or 'ff' in s.lower()


class TestStackLIFO:
    """Test LIFO behavior."""
    
    def test_lifo_order(self):
        """Test that stack is LIFO."""
        memory = Memory()
        stack = Stack(memory)
        sp = stack.reset()
        
        # Push 1, 2, 3
        sp = stack.push(1, sp)
        sp = stack.push(2, sp)
        sp = stack.push(3, sp)
        
        # Pop should return 3, 2, 1
        value, sp = stack.pop(sp)
        assert value == 3
        
        value, sp = stack.pop(sp)
        assert value == 2
        
        value, sp = stack.pop(sp)
        assert value == 1