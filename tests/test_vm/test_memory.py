"""
Tests for the memory.
"""

import pytest
from vm.vm import Memory
from vm.common import MEMORY_SIZE, MemoryOutOfBoundsError


class TestMemory:
    """Test memory functionality."""
    
    def test_init(self):
        """Test memory initialization."""
        mem = Memory()
        
        # All bytes should be 0
        for i in range(MEMORY_SIZE):
            assert mem.read(i) == 0
    
    def test_read_write(self):
        """Test reading and writing memory."""
        mem = Memory()
        
        mem.write(0, 42)
        assert mem.read(0) == 42
        
        mem.write(100, 255)
        assert mem.read(100) == 255
    
    def test_write_wraps_at_256(self):
        """Test that values wrap at 256."""
        mem = Memory()
        
        mem.write(0, 256)
        assert mem.read(0) == 0
        
        mem.write(1, 257)
        assert mem.read(1) == 1
        
        mem.write(2, 300)
        assert mem.read(2) == 300 % 256
    
    def test_write_negative_wraps(self):
        """Test that negative values wrap."""
        mem = Memory()
        
        mem.write(0, -1)
        assert mem.read(0) == 255
        
        mem.write(1, -256)
        assert mem.read(1) == 0
    
    def test_read_out_of_bounds(self):
        """Test reading out of bounds."""
        mem = Memory()
        
        with pytest.raises(MemoryOutOfBoundsError):
            mem.read(MEMORY_SIZE)
        
        with pytest.raises(MemoryOutOfBoundsError):
            mem.read(-1)
    
    def test_write_out_of_bounds(self):
        """Test writing out of bounds."""
        mem = Memory()
        
        with pytest.raises(MemoryOutOfBoundsError):
            mem.write(MEMORY_SIZE, 0)
        
        with pytest.raises(MemoryOutOfBoundsError):
            mem.write(-1, 0)
    
    def test_load_program(self):
        """Test loading a program."""
        mem = Memory()
        
        program = bytes([1, 2, 3, 4, 5])
        mem.load_program(program)
        
        assert mem.read(0) == 1
        assert mem.read(1) == 2
        assert mem.read(2) == 3
        assert mem.read(3) == 4
        assert mem.read(4) == 5
    
    def test_load_program_clears_memory(self):
        """Test that loading program clears previous content."""
        mem = Memory()
        
        # Write some data
        mem.write(0, 100)
        mem.write(10, 200)
        
        # Load small program
        program = bytes([42])
        mem.load_program(program)
        
        # First byte should be program
        assert mem.read(0) == 42
        # Rest should be cleared
        assert mem.read(10) == 0
    
    def test_reset(self):
        """Test resetting memory."""
        mem = Memory()
        
        # Write some data
        for i in range(10):
            mem.write(i, i * 10)
        
        mem.reset()
        
        # All should be 0
        for i in range(10):
            assert mem.read(i) == 0
    
    def test_dump(self):
        """Test memory dump."""
        mem = Memory()
        
        program = bytes([1, 2, 3, 4, 5, 6, 7, 8])
        mem.load_program(program)
        
        dump = mem.dump(0, 8)
        
        # dump returns lowercase hex
        assert '01' in dump
        assert '02' in dump
        assert '08' in dump
    
    def test_dump_range(self):
        """Test dumping specific range."""
        mem = Memory()
        
        for i in range(20):
            mem.write(i, i)
        
        dump = mem.dump(5, 10)
        
        # Should contain values 5-9 (lowercase hex)
        assert '05' in dump
    
    def test_memory_size(self):
        """Test memory size constant."""
        assert MEMORY_SIZE == 256
    
    def test_all_addresses(self):
        """Test all valid addresses."""
        mem = Memory()
        
        for i in range(MEMORY_SIZE):
            mem.write(i, i % 256)
        
        for i in range(MEMORY_SIZE):
            assert mem.read(i) == i % 256


class TestMemoryRepresentation:
    """Test string representation of memory."""
    
    def test_str(self):
        """Test string representation."""
        mem = Memory()
        mem.write(0, 42)
        
        s = str(mem)
        assert 'Memory' in s
    
    def test_repr(self):
        """Test repr."""
        mem = Memory()
        s = repr(mem)
        assert 'Memory' in s


class TestMemoryEdgeCases:
    """Test edge cases."""
    
    def test_first_address(self):
        """Test first address (0)."""
        mem = Memory()
        mem.write(0, 255)
        assert mem.read(0) == 255
    
    def test_last_address(self):
        """Test last address (255)."""
        mem = Memory()
        mem.write(255, 255)
        assert mem.read(255) == 255
    
    def test_boundary_values(self):
        """Test boundary values."""
        mem = Memory()
        
        # Min value
        mem.write(0, 0)
        assert mem.read(0) == 0
        
        # Max value
        mem.write(1, 255)
        assert mem.read(1) == 255