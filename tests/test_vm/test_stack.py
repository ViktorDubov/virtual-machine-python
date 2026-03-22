"""
Tests for the stack.
"""

import pytest
from vm.vm import Stack
from vm.common import StackOverflowError, StackUnderflowError


class TestStack:
    """Test stack functionality."""
    
    def test_init(self):
        """Test stack initialization."""
        stack = Stack()
        
        assert stack.size == 0
        assert stack.is_empty
        assert not stack.is_full
    
    def test_push(self):
        """Test pushing values onto stack."""
        stack = Stack()
        
        sp = stack.push(42, 0)
        assert sp == 1
        assert stack.size == 1
        assert not stack.is_empty
    
    def test_pop(self):
        """Test popping values from stack."""
        stack = Stack()
        
        stack.push(42, 0)
        value, sp = stack.pop(1)
        
        assert value == 42
        assert sp == 0
        assert stack.is_empty
    
    def test_push_pop_sequence(self):
        """Test push/pop sequence."""
        stack = Stack()
        
        sp = 0
        sp = stack.push(10, sp)
        sp = stack.push(20, sp)
        sp = stack.push(30, sp)
        
        assert stack.size == 3
        
        value, sp = stack.pop(sp)
        assert value == 30
        
        value, sp = stack.pop(sp)
        assert value == 20
        
        value, sp = stack.pop(sp)
        assert value == 10
        
        assert stack.is_empty
    
    def test_peek(self):
        """Test peeking at top value."""
        stack = Stack()
        
        stack.push(42, 0)
        assert stack.peek() == 42
        
        # Peek shouldn't remove value
        assert stack.size == 1
    
    def test_peek_empty(self):
        """Test peeking empty stack."""
        stack = Stack()
        
        with pytest.raises(StackUnderflowError):
            stack.peek()
    
    def test_pop_empty(self):
        """Test popping empty stack."""
        stack = Stack()
        
        with pytest.raises(StackUnderflowError):
            stack.pop(0)
    
    def test_stack_overflow(self):
        """Test stack overflow."""
        stack = Stack()
        sp = 0
        
        # Fill stack
        for i in range(stack.STACK_SIZE):
            sp = stack.push(i, sp)
        
        assert stack.is_full
        
        # Try to push one more
        with pytest.raises(StackOverflowError):
            stack.push(100, sp)
    
    def test_reset(self):
        """Test resetting stack."""
        stack = Stack()
        
        sp = 0
        for i in range(10):
            sp = stack.push(i, sp)
        
        stack.reset()
        
        assert stack.is_empty
        assert stack.size == 0
    
    def test_value_wrapping(self):
        """Test that values are wrapped to 8 bits."""
        stack = Stack()
        
        sp = stack.push(256, 0)  # 256 -> 0
        value, _ = stack.pop(sp)
        assert value == 0
        
        sp = stack.push(257, 0)  # 257 -> 1
        value, _ = stack.pop(sp)
        assert value == 1
        
        sp = stack.push(-1, 0)  # -1 -> 255
        value, _ = stack.pop(sp)
        assert value == 255
    
    def test_stack_size(self):
        """Test stack size constant."""
        stack = Stack()
        assert stack.STACK_SIZE == 32
    
    def test_multiple_pushes(self):
        """Test multiple consecutive pushes."""
        stack = Stack()
        sp = 0
        
        for i in range(20):
            sp = stack.push(i, sp)
        
        assert stack.size == 20
        
        # Pop all
        for i in range(19, -1, -1):
            value, sp = stack.pop(sp)
            assert value == i


class TestStackRepresentation:
    """Test string representation of stack."""
    
    def test_str_empty(self):
        """Test string representation of empty stack."""
        stack = Stack()
        s = str(stack)
        
        assert 'empty' in s.lower()
    
    def test_str_with_values(self):
        """Test string representation with values."""
        stack = Stack()
        stack.push(42, 0)
        stack.push(100, 1)
        
        s = str(stack)
        assert '42' in s
        assert '100' in s
        assert 'TOP' in s
    
    def test_repr(self):
        """Test repr."""
        stack = Stack()
        s = repr(stack)
        assert 'Stack' in s


class TestStackLIFO:
    """Test LIFO behavior."""
    
    def test_lifo_order(self):
        """Test that stack is LIFO."""
        stack = Stack()
        sp = 0
        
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