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
        
        # Check first operand (R1)
        # Type: REGISTER (0x00) in bits 7-6, value in bits 5-0
        op1 = bytecode[1]
        op1_type = (op1 >> 6) & 0x03
        op1_value = op1 & 0x3F
        assert op1_type == 0x00  # REGISTER
        assert op1_value == 0    # R1 = 0
        
        # Check second operand (42)
        op2 = bytecode[2]
        op2_type = (op2 >> 6) & 0x03
        op2_value = op2 & 0x3F
        assert op2_type == 0x02  # CONSTANT
        assert op2_value == 42
    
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
        assert bytecode[0] == Opcode.MOV.value
        # MOV is 3 bytes, so next instruction at byte 3
        assert bytecode[3] == Opcode.MOV.value
        # Next at byte 6
        assert bytecode[6] == Opcode.ADD.value
        # Next at byte 9
        assert bytecode[9] == Opcode.HLT.value
    
    def test_address_operand(self):
        """Test encoding address operand."""
        bytecode = compile_source("MOV R1, [100]")
        
        # Check second operand is address
        op2 = bytecode[2]
        op2_type = (op2 >> 6) & 0x03
        assert op2_type == 0x01  # ADDRESS
    
    def test_hex_values(self):
        """Test encoding hexadecimal values."""
        bytecode = compile_source("MOV R1, 0xFF")
        
        op2 = bytecode[2]
        op2_value = op2 & 0x3F
        # Note: 0xFF = 255, but only 6 bits stored (0-63)
        # Higher values may need special handling
        assert op2_value == 63  # 255 & 0x3F
    
    def test_binary_values(self):
        """Test encoding binary values."""
        bytecode = compile_source("MOV R1, 0b1010")
        
        op2 = bytecode[2]
        op2_value = op2 & 0x3F
        assert op2_value == 10
    
    def test_all_registers(self):
        """Test encoding all registers."""
        for i, reg in enumerate(['R1', 'R2', 'R3', 'R4']):
            bytecode = compile_source(f"MOV {reg}, 0")
            op1 = bytecode[1]
            op1_value = op1 & 0x03  # Only 2 bits for register
            assert op1_value == i
    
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
        assert bytecode[2] == Opcode.POP.value  # PUSH is 2 bytes
    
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