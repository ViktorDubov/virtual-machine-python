"""
Tests for the executor.
"""

import pytest
from vm.vm import Executor, Registers, Memory, Stack
from vm.vm.instructions import DecodedInstruction
from vm.common import (
    Opcode,
    OperandType,
    ComparisonFlag,
    DivisionByZeroError,
    InvalidOperationError,
)


class TestExecutor:
    """Test executor functionality."""
    
    @pytest.fixture
    def executor(self):
        """Create an executor instance."""
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_init(self, executor):
        """Test executor initialization."""
        assert not executor.halted
    
    def test_hlt(self, executor):
        """Test HLT instruction."""
        instruction = DecodedInstruction(
            opcode=Opcode.HLT,
            operand1_type=None,
            operand1_value=None,
            operand2_type=None,
            operand2_value=None,
            size=1
        )
        
        executor.execute(instruction)
        assert executor.halted


class TestMovInstruction:
    """Test MOV instruction."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_mov_constant_to_register(self, executor):
        """Test MOV constant to register."""
        instruction = DecodedInstruction(
            opcode=Opcode.MOV,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,  # R1
            operand2_type=OperandType.CONSTANT,
            operand2_value=42,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 42
    
    def test_mov_register_to_register(self, executor):
        """Test MOV register to register."""
        executor.registers.set('R2', 100)
        
        instruction = DecodedInstruction(
            opcode=Opcode.MOV,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,  # R1
            operand2_type=OperandType.REGISTER,
            operand2_value=1,  # R2
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 100


class TestArithmeticInstructions:
    """Test arithmetic instructions."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_add(self, executor):
        """Test ADD instruction."""
        executor.registers.set('R1', 10)
        executor.registers.set('R2', 20)
        
        instruction = DecodedInstruction(
            opcode=Opcode.ADD,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,  # R1
            operand2_type=OperandType.REGISTER,
            operand2_value=1,  # R2
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 30
    
    def test_add_with_constant(self, executor):
        """Test ADD with constant."""
        executor.registers.set('R1', 10)
        
        instruction = DecodedInstruction(
            opcode=Opcode.ADD,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=5,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 15
    
    def test_sub(self, executor):
        """Test SUB instruction."""
        executor.registers.set('R1', 30)
        executor.registers.set('R2', 10)
        
        instruction = DecodedInstruction(
            opcode=Opcode.SUB,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.REGISTER,
            operand2_value=1,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 20
    
    def test_mul(self, executor):
        """Test MUL instruction."""
        executor.registers.set('R1', 5)
        
        instruction = DecodedInstruction(
            opcode=Opcode.MUL,
            operand1_type=OperandType.CONSTANT,
            operand1_value=6,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 30
    
    def test_div(self, executor):
        """Test DIV instruction."""
        executor.registers.set('R1', 20)
        
        instruction = DecodedInstruction(
            opcode=Opcode.DIV,
            operand1_type=OperandType.CONSTANT,
            operand1_value=4,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 5
    
    def test_div_by_zero(self, executor):
        """Test DIV by zero raises error."""
        executor.registers.set('R1', 10)
        
        instruction = DecodedInstruction(
            opcode=Opcode.DIV,
            operand1_type=OperandType.CONSTANT,
            operand1_value=0,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        with pytest.raises(DivisionByZeroError):
            executor.execute(instruction)


class TestBitwiseInstructions:
    """Test bitwise instructions."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_and(self, executor):
        """Test AND instruction."""
        executor.registers.set('R1', 0b1100)
        executor.registers.set('R2', 0b1010)
        
        instruction = DecodedInstruction(
            opcode=Opcode.AND,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.REGISTER,
            operand2_value=1,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 0b1000
    
    def test_or(self, executor):
        """Test OR instruction."""
        executor.registers.set('R1', 0b1100)
        executor.registers.set('R2', 0b0011)
        
        instruction = DecodedInstruction(
            opcode=Opcode.OR,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.REGISTER,
            operand2_value=1,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 0b1111
    
    def test_xor(self, executor):
        """Test XOR instruction."""
        executor.registers.set('R1', 0b1100)
        executor.registers.set('R2', 0b1010)
        
        instruction = DecodedInstruction(
            opcode=Opcode.XOR,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.REGISTER,
            operand2_value=1,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 0b0110
    
    def test_not(self, executor):
        """Test NOT instruction."""
        executor.registers.set('R1', 0b00001111)
        
        instruction = DecodedInstruction(
            opcode=Opcode.NOT,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 0b11110000


class TestShiftInstructions:
    """Test shift instructions."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_shl(self, executor):
        """Test SHL instruction."""
        executor.registers.set('R1', 0b00000001)
        
        instruction = DecodedInstruction(
            opcode=Opcode.SHL,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=2,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 0b00000100
    
    def test_shr(self, executor):
        """Test SHR instruction."""
        executor.registers.set('R1', 0b00001000)
        
        instruction = DecodedInstruction(
            opcode=Opcode.SHR,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=2,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 0b00000010


class TestComparisonInstruction:
    """Test CMP instruction."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_cmp_equal(self, executor):
        """Test CMP equal values."""
        executor.registers.set('R1', 10)
        
        instruction = DecodedInstruction(
            opcode=Opcode.CMP,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=10,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.flags == ComparisonFlag.EQUAL
    
    def test_cmp_less(self, executor):
        """Test CMP less than."""
        executor.registers.set('R1', 5)
        
        instruction = DecodedInstruction(
            opcode=Opcode.CMP,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=10,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.flags == ComparisonFlag.LESS
    
    def test_cmp_greater(self, executor):
        """Test CMP greater than."""
        executor.registers.set('R1', 15)
        
        instruction = DecodedInstruction(
            opcode=Opcode.CMP,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=10,
            size=3
        )
        
        executor.execute(instruction)
        assert executor.registers.flags == ComparisonFlag.GREATER


class TestJumpInstructions:
    """Test jump instructions."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        return Executor(registers, memory, stack)
    
    def test_jmp(self, executor):
        """Test JMP instruction."""
        instruction = DecodedInstruction(
            opcode=Opcode.JMP,
            operand1_type=OperandType.CONSTANT,
            operand1_value=50,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.ip == 50
    
    def test_je_when_equal(self, executor):
        """Test JE when equal."""
        executor.registers.flags = ComparisonFlag.EQUAL
        
        instruction = DecodedInstruction(
            opcode=Opcode.JE,
            operand1_type=OperandType.CONSTANT,
            operand1_value=20,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.ip == 20
    
    def test_je_when_not_equal(self, executor):
        """Test JE when not equal."""
        executor.registers.flags = ComparisonFlag.LESS
        executor.registers.ip = 5
        
        instruction = DecodedInstruction(
            opcode=Opcode.JE,
            operand1_type=OperandType.CONSTANT,
            operand1_value=20,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.ip == 5  # Unchanged


class TestStackInstructions:
    """Test stack instructions."""
    
    @pytest.fixture
    def executor(self):
        registers = Registers()
        memory = Memory()
        stack = Stack(memory)
        sp = stack.reset()
        executor = Executor(registers, memory, stack)
        executor.registers.sp = sp
        return executor
    
    def test_push(self, executor):
        """Test PUSH instruction."""
        executor.registers.set('R1', 42)
        
        instruction = DecodedInstruction(
            opcode=Opcode.PUSH,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.stack.size(executor.registers.sp) == 1
        assert executor.stack.peek(executor.registers.sp) == 42
    
    def test_pop(self, executor):
        """Test POP instruction."""
        executor.registers.sp = executor.stack.push(100, executor.registers.sp)
        
        instruction = DecodedInstruction(
            opcode=Opcode.POP,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        executor.execute(instruction)
        assert executor.registers.get('R1') == 100
        assert executor.stack.is_empty(executor.registers.sp)
