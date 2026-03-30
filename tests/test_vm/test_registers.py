"""
Tests for the registers.
"""

import pytest
from vm.vm import Registers
from vm.common import ComparisonFlag, InvalidRegisterError


class TestRegisters:
    """Test register functionality."""
    
    def test_init(self):
        """Test registers initialization."""
        regs = Registers()
        
        assert regs.get('R1') == 0
        assert regs.get('R2') == 0
        assert regs.get('R3') == 0
        assert regs.get('R4') == 0
    
    def test_set_and_get(self):
        """Test setting and getting register values."""
        regs = Registers()
        
        regs.set('R1', 42)
        assert regs.get('R1') == 42
        
        regs.set('R2', 255)
        assert regs.get('R2') == 255
    
    def test_set_wraps_at_256(self):
        """Test that values wrap at 256."""
        regs = Registers()
        
        regs.set('R1', 256)
        assert regs.get('R1') == 0
        
        regs.set('R2', 257)
        assert regs.get('R2') == 1
        
        regs.set('R3', 300)
        assert regs.get('R3') == 300 % 256
    
    def test_set_negative_wraps(self):
        """Test that negative values wrap."""
        regs = Registers()
        
        regs.set('R1', -1)
        assert regs.get('R1') == 255
        
        regs.set('R2', -256)
        assert regs.get('R2') == 0
    
    def test_all_registers(self):
        """Test all four registers."""
        regs = Registers()
        
        for i, name in enumerate(['R1', 'R2', 'R3', 'R4']):
            regs.set(name, (i + 1) * 10)
            assert regs.get(name) == (i + 1) * 10
    
    def test_ip_register(self):
        """Test instruction pointer."""
        regs = Registers()
        
        assert regs.ip == 0
        
        regs.ip = 10
        assert regs.ip == 10
    
    def test_sp_register(self):
        """Test stack pointer."""
        regs = Registers()
        
        assert regs.sp == 0x00  # Initial SP is STACK_EMPTY marker (0x00)
        
        regs.sp = 32
        assert regs.sp == 32
    
    def test_flags_register(self):
        """Test comparison flags."""
        regs = Registers()
        
        assert regs.flags == ComparisonFlag.NONE
        
        regs.set_comparison(5, 10)
        assert regs.flags == ComparisonFlag.LESS
        
        regs.set_comparison(10, 5)
        assert regs.flags == ComparisonFlag.GREATER
        
        regs.set_comparison(10, 10)
        assert regs.flags == ComparisonFlag.EQUAL
    
    def test_get_all(self):
        """Test getting all register values."""
        regs = Registers()
        regs.set('R1', 10)
        regs.set('R2', 20)
        regs.set('R3', 30)
        regs.set('R4', 40)
        
        all_values = regs.get_all()
        
        assert all_values['R1'] == 10
        assert all_values['R2'] == 20
        assert all_values['R3'] == 30
        assert all_values['R4'] == 40
    
    def test_reset(self):
        """Test resetting registers."""
        regs = Registers()
        
        regs.set('R1', 100)
        regs.set('R2', 200)
        regs.ip = 50
        regs.sp = 10
        
        regs.reset()
        
        assert regs.get('R1') == 0
        assert regs.get('R2') == 0
        assert regs.ip == 0
        assert regs.sp == 0x00  # SP resets to STACK_EMPTY marker
        assert regs.flags == ComparisonFlag.NONE
    
    def test_invalid_register(self):
        """Test accessing invalid register."""
        regs = Registers()
        
        with pytest.raises(InvalidRegisterError):
            regs.get('R5')
        
        with pytest.raises(InvalidRegisterError):
            regs.set('R5', 10)
    
    def test_register_names_case_insensitive(self):
        """Test that register names are case insensitive."""
        regs = Registers()
        
        regs.set('r1', 42)
        assert regs.get('R1') == 42
        
        regs.set('R2', 100)
        assert regs.get('r2') == 100


class TestComparisonFlag:
    """Test comparison flag functionality."""
    
    def test_flag_values(self):
        """Test comparison flag values."""
        assert ComparisonFlag.EQUAL.value == 0
        assert ComparisonFlag.LESS.value == 1
        assert ComparisonFlag.GREATER.value == 2
        assert ComparisonFlag.NONE.value == 3
    
    def test_flag_comparison(self):
        """Test comparing flags."""
        assert ComparisonFlag.EQUAL == ComparisonFlag.EQUAL
        assert ComparisonFlag.LESS != ComparisonFlag.GREATER


class TestRegistersRepresentation:
    """Test string representation of registers."""
    
    def test_str(self):
        """Test string representation."""
        regs = Registers()
        regs.set('R1', 42)
        
        s = str(regs)
        assert 'R1' in s
        assert '42' in s
    
    def test_repr(self):
        """Test repr."""
        regs = Registers()
        s = repr(regs)
        assert 'Registers' in s