"""
Tests for the encoder.
"""

import pytest
from vm.compiler import (
    Encoder,
    compile_source,
    compile_file,
    parse_source,
)
from vm.common import (
    Opcode,
    OperandType,
    Operand,
    MEMORY_SIZE,
)


class TestEncoder:
    """Test encoder functionality."""
    
    def test_empty_source(self):
        """Test encoding empty source."""
        bytecode = compile_source("")
        assert len(bytecode) == MEMORY_SIZE
        assert all(b == 0 for b in bytecode)
    
    def test_single_hlt(self):
        """Test encoding single HLT instruction."""
        bytecode = compile_source("HLT")
        
        # HLT is opcode 0x00
        assert bytecode[0] == Opcode.HLT.value
    
    def test_mov_instruction(self):
        """Test encoding MOV instruction."""
        bytecode = compile_source("MOV R1, 42")
        
        # Check opcode
        assert bytecode[0] == Opcode.MOV.value
        
        # New format: [opcode] [type1] [value1] [type2] [value2]
        # Check first operand (R1): type at byte 1, value at byte 2
        assert bytecode[1] == 0x00  # REGISTER type
        assert bytecode[2] == 0     # R1 value
        
        # Check second operand (42): type at byte 3, value at byte 4
        assert bytecode[3] == 0x02  # CONSTANT type
        assert bytecode[4] == 42    # value 42
    
    def test_add_instruction(self):
        """Test encoding ADD instruction."""
        bytecode = compile_source("ADD R1, R2")
        
        assert bytecode[0] == Opcode.ADD.value
    
    def test_multiple_instructions(self):
        """Test encoding multiple instructions."""
        source = """
        MOV R1, 10
        MOV R2, 20
        ADD R1, R2
        HLT
        """
        bytecode = compile_source(source)
        
        # Check opcodes
        # New format: MOV with 2 operands = 5 bytes
        assert bytecode[0] == Opcode.MOV.value
        assert bytecode[5] == Opcode.MOV.value   # Second MOV at byte 5
        assert bytecode[10] == Opcode.ADD.value  # ADD at byte 10
        assert bytecode[15] == Opcode.HLT.value  # HLT at byte 15 (1 byte)
    
    def test_address_operand(self):
        """Test encoding address operand."""
        bytecode = compile_source("MOV R1, [100]")
        
        # New format: [opcode] [type1] [value1] [type2] [value2]
        # Check second operand is address at byte 3
        assert bytecode[3] == 0x01  # ADDRESS type
        assert bytecode[4] == 100   # address value
    
    def test_hex_values(self):
        """Test encoding hexadecimal values."""
        bytecode = compile_source("MOV R1, 0xFF")
        
        # New format: value at byte 4
        # 0xFF = 255, full 8-bit value now supported
        assert bytecode[4] == 255
    
    def test_binary_values(self):
        """Test encoding binary values."""
        bytecode = compile_source("MOV R1, 0b1010")
        
        # New format: value at byte 4
        assert bytecode[4] == 10
    
    def test_all_registers(self):
        """Test encoding all registers."""
        for i, reg in enumerate(['R1', 'R2', 'R3', 'R4']):
            bytecode = compile_source(f"MOV {reg}, 0")
            # New format: type at byte 1, value at byte 2
            assert bytecode[1] == 0x00  # REGISTER type
            assert bytecode[2] == i     # register number
    
    def test_arithmetic_instructions(self):
        """Test encoding arithmetic instructions."""
        instructions = [
            ("ADD R1, R2", Opcode.ADD),
            ("SUB R1, R2", Opcode.SUB),
            ("MUL 10", Opcode.MUL),
            ("DIV 5", Opcode.DIV),
        ]
        
        for source, expected_opcode in instructions:
            bytecode = compile_source(source)
            assert bytecode[0] == expected_opcode.value
    
    def test_bitwise_instructions(self):
        """Test encoding bitwise instructions."""
        instructions = [
            ("AND R1, R2", Opcode.AND),
            ("OR R1, R2", Opcode.OR),
            ("XOR R1, R2", Opcode.XOR),
            ("NOT R1", Opcode.NOT),
        ]
        
        for source, expected_opcode in instructions:
            bytecode = compile_source(source)
            assert bytecode[0] == expected_opcode.value
    
    def test_shift_instructions(self):
        """Test encoding shift instructions."""
        instructions = [
            ("SHL R1, 2", Opcode.SHL),
            ("SHR R1, 3", Opcode.SHR),
        ]
        
        for source, expected_opcode in instructions:
            bytecode = compile_source(source)
            assert bytecode[0] == expected_opcode.value
    
    def test_jump_instructions(self):
        """Test encoding jump instructions."""
        source = """
        start:
            JMP start
            JE start
            JL start
            JG start
        """
        bytecode = compile_source(source)
        
        # First instruction after label is JMP
        assert bytecode[0] == Opcode.JMP.value
    
    def test_call_ret_instructions(self):
        """Test encoding CALL and RET."""
        source = """
        CALL subroutine
        HLT
        subroutine:
            RET
        """
        bytecode = compile_source(source)
        
        assert bytecode[0] == Opcode.CALL.value
        # CALL with 1 operand = 3 bytes, HLT = 1 byte
        # RET is at subroutine label (after CALL(3) + HLT(1) = 4 bytes)
        assert bytecode[4] == Opcode.RET.value
    
    def test_stack_instructions(self):
        """Test encoding PUSH and POP."""
        source = """
        PUSH R1
        POP R1
        """
        bytecode = compile_source(source)
        
        assert bytecode[0] == Opcode.PUSH.value
        # PUSH with 1 operand = 3 bytes
        assert bytecode[3] == Opcode.POP.value
    
    def test_bytecode_size(self):
        """Test that bytecode is always 256 bytes."""
        for source in ["", "HLT", "MOV R1, 42", "MOV R1, 10\n" * 50]:
            bytecode = compile_source(source)
            assert len(bytecode) == MEMORY_SIZE


class TestCompileSource:
    """Test compile_source function."""
    
    def test_simple_program(self):
        """Test compiling simple program."""
        source = """
        MOV R1, 10
        MOV R2, 20
        ADD R1, R2
        HLT
        """
        bytecode = compile_source(source)
        
        assert len(bytecode) == MEMORY_SIZE
        assert bytecode[0] == Opcode.MOV.value
    
    def test_program_with_labels(self):
        """Test compiling program with labels."""
        source = """
        start:
            MOV R1, 0
        loop:
            ADD R1, 1
            CMP R1, 10
            JL loop
            HLT
        """
        bytecode = compile_source(source)
        
        assert len(bytecode) == MEMORY_SIZE
    
    def test_program_with_constants(self):
        """Test compiling program with constants."""
        source = """
        DB LIMIT, 10
        MOV R1, LIMIT
        HLT
        """
        bytecode = compile_source(source)
        
        assert len(bytecode) == MEMORY_SIZE


class TestEncoderIntegration:
    """Integration tests for encoder."""
    
    def test_complete_program(self):
        """Test encoding complete program."""
        source = """
        ; Sum 1 to 10
        MOV R1, 0      ; sum
        MOV R2, 1      ; counter
        MOV R3, 10     ; limit
        
        loop:
            ADD R1, R2
            ADD R2, 1
            CMP R2, R3
            JL loop
        
        HLT
        """
        bytecode = compile_source(source)
        
        # Verify structure
        assert bytecode[0] == Opcode.MOV.value
        assert len(bytecode) == MEMORY_SIZE
    
    def test_factorial_program(self):
        """Test encoding factorial program."""
        source = """
        ; 5! = 120
        MOV R1, 1      ; result
        MOV R2, 5      ; n
        
        loop:
            MUL R2
            SUB R2, 1
            CMP R2, 1
            JG loop
        
        HLT
        """
        bytecode = compile_source(source)
        
        assert len(bytecode) == MEMORY_SIZE