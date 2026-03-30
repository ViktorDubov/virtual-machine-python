"""
Tests for the virtual machine.
"""

import pytest
from vm.vm import VirtualMachine, run_bytecode
from vm.common import Opcode, MEMORY_SIZE


class TestVirtualMachine:
    """Test virtual machine functionality."""
    
    def test_init(self):
        """Test VM initialization."""
        vm = VirtualMachine()
        
        assert vm.registers is not None
        assert vm.memory is not None
        assert vm.stack is not None
        assert not vm.running
        assert not vm.halted
    
    def test_load_program(self):
        """Test loading a program."""
        vm = VirtualMachine()
        
        program = bytes([Opcode.HLT.value, 0, 0])
        vm.load_program(program)
        
        assert vm.memory.read(0) == Opcode.HLT.value
    
    def test_run_simple_program(self):
        """Test running a simple program."""
        vm = VirtualMachine()
        
        # HLT
        program = bytes([Opcode.HLT.value])
        vm.load_program(program)
        vm.run()
        
        assert vm.halted
        assert vm.instruction_count == 1
    
    def test_run_mov_program(self):
        """Test running MOV program."""
        vm = VirtualMachine()
        
        # MOV R1, 42
        # HLT
        # New format: [opcode] [type1] [value1] [type2] [value2]
        program = bytes([
            Opcode.MOV.value,
            0x00,  # REGISTER type
            0,     # R1 value
            0x02,  # CONSTANT type
            42,    # value 42
            Opcode.HLT.value,
        ])
        vm.load_program(program)
        vm.run()
        
        assert vm.halted
        assert vm.registers.get('R1') == 42
    
    def test_run_add_program(self):
        """Test running ADD program."""
        vm = VirtualMachine()
        
        # MOV R1, 10
        # MOV R2, 20
        # ADD R1, R2
        # HLT
        # New format: [opcode] [type1] [value1] [type2] [value2]
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 10,  # MOV R1, 10 (5 bytes)
            Opcode.MOV.value, 0x00, 1, 0x02, 20,  # MOV R2, 20 (5 bytes)
            Opcode.ADD.value, 0x00, 0, 0x00, 1,   # ADD R1, R2 (5 bytes)
            Opcode.HLT.value,                      # HLT (1 byte)
        ])
        vm.load_program(program)
        vm.run()
        
        assert vm.halted
        assert vm.registers.get('R1') == 30
    
    def test_step_execution(self):
        """Test step-by-step execution."""
        vm = VirtualMachine()
        
        # MOV R1, 42
        # HLT
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 42,  # MOV R1, 42 (5 bytes)
            Opcode.HLT.value,                      # HLT (1 byte)
        ])
        vm.load_program(program)
        
        # Step 1: MOV
        vm.step()
        assert not vm.halted
        assert vm.registers.get('R1') == 42
        
        # Step 2: HLT
        vm.step()
        assert vm.halted
    
    def test_reset(self):
        """Test resetting VM."""
        vm = VirtualMachine()
        
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 42,  # MOV R1, 42
            Opcode.HLT.value,
        ])
        vm.load_program(program)
        vm.run()
        
        vm.reset()
        
        assert vm.registers.get('R1') == 0
        assert vm.registers.ip == 0
        assert not vm.halted
        assert vm.instruction_count == 0
    
    def test_get_state(self):
        """Test getting VM state."""
        vm = VirtualMachine()
        
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 42,  # MOV R1, 42
            Opcode.HLT.value,
        ])
        vm.load_program(program)
        vm.run()
        
        state = vm.get_state()
        
        assert 'registers' in state
        assert 'ip' in state
        assert 'sp' in state
        assert 'flags' in state
        assert 'halted' in state
        assert 'instruction_count' in state
    
    def test_max_instructions(self):
        """Test max instruction limit."""
        vm = VirtualMachine()
        
        # Infinite loop: JMP 0
        # New format: [opcode] [type] [value]
        program = bytes([
            Opcode.JMP.value, 0x02, 0,  # JMP 0 (3 bytes)
        ])
        vm.load_program(program)
        vm.run(max_instructions=100)
        
        assert not vm.halted
        assert vm.instruction_count == 100


class TestRunBytecode:
    """Test run_bytecode convenience function."""
    
    def test_simple_program(self):
        """Test running simple program."""
        program = bytes([Opcode.HLT.value])
        state = run_bytecode(program)
        
        assert state['halted']
    
    def test_mov_program(self):
        """Test running MOV program."""
        # New format: [opcode] [type1] [value1] [type2] [value2]
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 42,  # MOV R1, 42
            Opcode.HLT.value,
        ])
        state = run_bytecode(program)
        
        assert state['halted']
        assert state['registers']['R1'] == 42


class TestVirtualMachinePrograms:
    """Test complete programs."""
    
    def test_arithmetic_program(self):
        """Test arithmetic program."""
        vm = VirtualMachine()
        
        # MOV R1, 10
        # ADD R1, 5
        # SUB R1, 3
        # HLT
        # New format: [opcode] [type1] [value1] [type2] [value2]
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 10,  # MOV R1, 10 (5 bytes)
            Opcode.ADD.value, 0x00, 0, 0x02, 5,   # ADD R1, 5 (5 bytes)
            Opcode.SUB.value, 0x00, 0, 0x02, 3,   # SUB R1, 3 (5 bytes)
            Opcode.HLT.value,                      # HLT (1 byte)
        ])
        vm.load_program(program)
        vm.run()
        
        assert vm.registers.get('R1') == 12  # 10 + 5 - 3
    
    def test_loop_program(self):
        """Test loop program (sum 1 to 5)."""
        vm = VirtualMachine()
        
        # MOV R1, 0   ; sum
        # MOV R2, 1   ; counter
        # loop:
        # ADD R1, R2
        # ADD R2, 1
        # CMP R2, 6
        # JL loop     ; jump to byte 10
        # HLT
        # New format: 2 operands = 5 bytes, 1 operand = 3 bytes
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 0,   # 0: MOV R1, 0 (5 bytes)
            Opcode.MOV.value, 0x00, 1, 0x02, 1,   # 5: MOV R2, 1 (5 bytes)
            Opcode.ADD.value, 0x00, 0, 0x00, 1,   # 10: ADD R1, R2 (loop, 5 bytes)
            Opcode.ADD.value, 0x00, 1, 0x02, 1,   # 15: ADD R2, 1 (5 bytes)
            Opcode.CMP.value, 0x00, 1, 0x02, 6,   # 20: CMP R2, 6 (5 bytes)
            Opcode.JL.value, 0x02, 10,            # 25: JL 10 (3 bytes)
            Opcode.HLT.value,                      # 28: HLT (1 byte)
        ])
        vm.load_program(program)
        vm.run()
        
        assert vm.registers.get('R1') == 15  # 1+2+3+4+5
    
    def test_stack_program(self):
        """Test stack operations."""
        vm = VirtualMachine()
        
        # MOV R1, 42
        # PUSH R1
        # MOV R1, 0
        # POP R1
        # HLT
        # New format: 2 operands = 5 bytes, 1 operand = 3 bytes
        program = bytes([
            Opcode.MOV.value, 0x00, 0, 0x02, 42,  # MOV R1, 42 (5 bytes)
            Opcode.PUSH.value, 0x00, 0,           # PUSH R1 (3 bytes)
            Opcode.MOV.value, 0x00, 0, 0x02, 0,   # MOV R1, 0 (5 bytes)
            Opcode.POP.value, 0x00, 0,            # POP R1 (3 bytes)
            Opcode.HLT.value,                      # HLT (1 byte)
        ])
        vm.load_program(program)
        vm.run()
        
        assert vm.registers.get('R1') == 42


class TestVirtualMachineRepresentation:
    """Test string representation."""
    
    def test_str(self):
        """Test string representation."""
        vm = VirtualMachine()
        s = str(vm)
        
        assert 'Virtual Machine' in s
    
    def test_repr(self):
        """Test repr."""
        vm = VirtualMachine()
        s = repr(vm)
        
        assert 'VirtualMachine' in s