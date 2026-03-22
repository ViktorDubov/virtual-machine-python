"""
Tests for the parser.
"""

import pytest
from vm.compiler import (
    Parser,
    ParsedInstruction,
    SymbolTable,
    parse_source,
    tokenize,
)
from vm.common import (
    Opcode,
    OperandType,
    SyntaxError,
    LabelError,
    ConstantError,
)


class TestParsedInstruction:
    """Test ParsedInstruction class."""
    
    def test_create_instruction(self):
        """Test creating a parsed instruction."""
        inst = ParsedInstruction(
            opcode="MOV",
            operands=[],
            line=1
        )
        assert inst.opcode == "MOV"
        assert inst.line == 1
    
    def test_to_instruction(self):
        """Test converting to Instruction."""
        from vm.common import Operand
        
        inst = ParsedInstruction(
            opcode="MOV",
            operands=[
                Operand(OperandType.REGISTER, 0, "R1"),
                Operand(OperandType.CONSTANT, 42, "42"),
            ],
            line=1
        )
        
        instruction = inst.to_instruction()
        assert instruction.opcode == "MOV"
        assert len(instruction.operands) == 2


class TestParser:
    """Test parser functionality."""
    
    def test_empty_source(self):
        """Test parsing empty source."""
        instructions, symbols = parse_source("")
        assert len(instructions) == 0
    
    def test_single_instruction(self):
        """Test parsing single instruction."""
        instructions, symbols = parse_source("MOV R1, 42")
        
        assert len(instructions) == 1
        assert instructions[0].opcode == "MOV"
        assert len(instructions[0].operands) == 2
    
    def test_multiple_instructions(self):
        """Test parsing multiple instructions."""
        source = """
        MOV R1, 10
        MOV R2, 20
        ADD R1, R2
        HLT
        """
        instructions, symbols = parse_source(source)
        
        assert len(instructions) == 4
        assert instructions[0].opcode == "MOV"
        assert instructions[1].opcode == "MOV"
        assert instructions[2].opcode == "ADD"
        assert instructions[3].opcode == "HLT"
    
    def test_label_definition(self):
        """Test parsing label definitions."""
        source = """
        start:
            MOV R1, 10
        """
        instructions, symbols = parse_source(source)
        
        assert symbols.has_label("start")
        assert symbols.get_label("start") == 0
    
    def test_multiple_labels(self):
        """Test parsing multiple labels."""
        source = """
        start:
            MOV R1, 10
        loop:
            ADD R1, R1
        end:
            HLT
        """
        instructions, symbols = parse_source(source)
        
        assert symbols.has_label("start")
        assert symbols.has_label("loop")
        assert symbols.has_label("end")
    
    def test_constant_definition(self):
        """Test parsing constant definitions."""
        source = """
        DB VALUE, 42
        MOV R1, VALUE
        """
        instructions, symbols = parse_source(source)
        
        assert symbols.has_constant("VALUE")
        assert symbols.get_constant("VALUE") == 42
    
    def test_register_operand(self):
        """Test parsing register operands."""
        instructions, symbols = parse_source("MOV R1, R2")
        
        op1 = instructions[0].operands[0]
        assert op1.type == OperandType.REGISTER
        assert op1.value == 0  # R1 -> 0
        
        op2 = instructions[0].operands[1]
        assert op2.type == OperandType.REGISTER
        assert op2.value == 1  # R2 -> 1
    
    def test_number_operand(self):
        """Test parsing number operands."""
        instructions, symbols = parse_source("MOV R1, 42")
        
        op2 = instructions[0].operands[1]
        assert op2.type == OperandType.CONSTANT
        assert op2.value == 42
    
    def test_hex_operand(self):
        """Test parsing hexadecimal operands."""
        instructions, symbols = parse_source("MOV R1, 0xFF")
        
        op2 = instructions[0].operands[1]
        assert op2.type == OperandType.CONSTANT
        assert op2.value == 255
    
    def test_binary_operand(self):
        """Test parsing binary operands."""
        instructions, symbols = parse_source("MOV R1, 0b1010")
        
        op2 = instructions[0].operands[1]
        assert op2.type == OperandType.CONSTANT
        assert op2.value == 10
    
    def test_address_operand(self):
        """Test parsing address operands."""
        instructions, symbols = parse_source("MOV R1, [100]")
        
        op2 = instructions[0].operands[1]
        assert op2.type == OperandType.ADDRESS
        assert op2.value == 100
    
    def test_zero_operand_instruction(self):
        """Test parsing zero-operand instructions."""
        instructions, symbols = parse_source("HLT")
        
        assert len(instructions) == 1
        assert instructions[0].opcode == "HLT"
        assert len(instructions[0].operands) == 0
    
    def test_one_operand_instruction(self):
        """Test parsing one-operand instructions."""
        instructions, symbols = parse_source("PUSH R1")
        
        assert len(instructions) == 1
        assert instructions[0].opcode == "PUSH"
        assert len(instructions[0].operands) == 1
    
    def test_two_operand_instruction(self):
        """Test parsing two-operand instructions."""
        instructions, symbols = parse_source("MOV R1, R2")
        
        assert len(instructions) == 1
        assert instructions[0].opcode == "MOV"
        assert len(instructions[0].operands) == 2
    
    def test_arithmetic_instructions(self):
        """Test parsing arithmetic instructions."""
        source = """
        ADD R1, R2
        SUB R1, R2
        MUL 10
        DIV 5
        """
        instructions, symbols = parse_source(source)
        
        assert instructions[0].opcode == "ADD"
        assert instructions[1].opcode == "SUB"
        assert instructions[2].opcode == "MUL"
        assert instructions[3].opcode == "DIV"
    
    def test_bitwise_instructions(self):
        """Test parsing bitwise instructions."""
        source = """
        AND R1, R2
        OR R1, R2
        XOR R1, R2
        NOT R1
        """
        instructions, symbols = parse_source(source)
        
        assert instructions[0].opcode == "AND"
        assert instructions[1].opcode == "OR"
        assert instructions[2].opcode == "XOR"
        assert instructions[3].opcode == "NOT"
    
    def test_shift_instructions(self):
        """Test parsing shift instructions."""
        source = """
        SHL R1, 2
        SHR R1, 3
        """
        instructions, symbols = parse_source(source)
        
        assert instructions[0].opcode == "SHL"
        assert instructions[1].opcode == "SHR"
    
    def test_jump_instructions(self):
        """Test parsing jump instructions."""
        source = """
        start:
            JMP start
            JE start
            JL start
            JG start
        """
        instructions, symbols = parse_source(source)
        
        assert instructions[0].opcode == "JMP"
        assert instructions[1].opcode == "JE"
        assert instructions[2].opcode == "JL"
        assert instructions[3].opcode == "JG"
    
    def test_call_ret_instructions(self):
        """Test parsing CALL and RET instructions."""
        source = """
        CALL subroutine
        HLT
        subroutine:
            MOV R1, 42
            RET
        """
        instructions, symbols = parse_source(source)
        
        assert instructions[0].opcode == "CALL"
        assert instructions[3].opcode == "RET"
    
    def test_stack_instructions(self):
        """Test parsing stack instructions."""
        source = """
        PUSH R1
        POP R1
        """
        instructions, symbols = parse_source(source)
        
        assert instructions[0].opcode == "PUSH"
        assert instructions[1].opcode == "POP"
    
    def test_comments_ignored(self):
        """Test that comments are ignored."""
        source = """
        ; This is a comment
        MOV R1, 10 ; inline comment
        """
        instructions, symbols = parse_source(source)
        
        assert len(instructions) == 1
        assert instructions[0].opcode == "MOV"
    
    def test_duplicate_label_error(self):
        """Test that duplicate labels raise error."""
        source = """
        start:
            MOV R1, 10
        start:
            HLT
        """
        with pytest.raises(LabelError):
            parse_source(source)
    
    def test_duplicate_constant_error(self):
        """Test that duplicate constants raise error."""
        source = """
        DB VALUE, 10
        DB VALUE, 20
        """
        with pytest.raises(ConstantError):
            parse_source(source)


class TestParserIntegration:
    """Integration tests for parser."""
    
    def test_complete_program(self):
        """Test parsing a complete program."""
        source = """
        ; Calculate sum of 1 to 10
        DB LIMIT, 10
        
        start:
            MOV R1, 0      ; sum = 0
            MOV R2, 1      ; i = 1
        
        loop:
            CMP R2, LIMIT
            JG end
            ADD R1, R2
            ADD R2, 1
            JMP loop
        
        end:
            HLT
        """
        instructions, symbols = parse_source(source)
        
        # Check constants
        assert symbols.has_constant("LIMIT")
        assert symbols.get_constant("LIMIT") == 10
        
        # Check labels
        assert symbols.has_label("start")
        assert symbols.has_label("loop")
        assert symbols.has_label("end")
        
        # Check instructions
        assert len(instructions) > 0
    
    def test_factorial_program(self):
        """Test parsing factorial program."""
        source = """
        ; Calculate 5!
        MOV R1, 1      ; result
        MOV R2, 5      ; counter
        
        loop:
            MUL R2
            SUB R2, 1
            CMP R2, 0
            JG loop
        
        HLT
        """
        instructions, symbols = parse_source(source)
        
        assert len(instructions) == 7
        assert symbols.has_label("loop")