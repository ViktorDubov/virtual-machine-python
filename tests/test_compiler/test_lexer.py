"""
Tests for the lexer.
"""

import pytest
from vm.compiler import (
    Lexer,
    TokenType,
    Token,
    tokenize,
    parse_number,
)
from vm.common import SyntaxError


class TestTokenType:
    """Test token types."""
    
    def test_token_type_exists(self):
        """Test that all expected token types exist."""
        assert TokenType.OPCODE
        assert TokenType.REGISTER
        assert TokenType.NUMBER
        assert TokenType.ADDRESS
        assert TokenType.LABEL
        assert TokenType.IDENTIFIER
        assert TokenType.COMMA
        assert TokenType.NEWLINE
        assert TokenType.EOF
        assert TokenType.COMMENT
        assert TokenType.DIRECTIVE


class TestParseNumber:
    """Test number parsing."""
    
    def test_decimal(self):
        """Test decimal number parsing."""
        assert parse_number("42") == 42
        assert parse_number("0") == 0
        assert parse_number("255") == 255
    
    def test_hexadecimal(self):
        """Test hexadecimal number parsing."""
        assert parse_number("0x00") == 0
        assert parse_number("0xFF") == 255
        assert parse_number("0x10") == 16
        assert parse_number("0xAB") == 171
    
    def test_binary(self):
        """Test binary number parsing."""
        assert parse_number("0b00000000") == 0
        assert parse_number("0b11111111") == 255
        assert parse_number("0b10101010") == 170


class TestLexer:
    """Test lexer functionality."""
    
    def test_empty_source(self):
        """Test tokenizing empty source."""
        tokens = tokenize("")
        assert len(tokens) == 1
        assert tokens[0].type == TokenType.EOF
    
    def test_single_opcode(self):
        """Test tokenizing single opcode."""
        tokens = tokenize("MOV")
        assert len(tokens) == 2
        assert tokens[0].type == TokenType.OPCODE
        assert tokens[0].value == "MOV"
    
    def test_opcode_case_insensitive(self):
        """Test that opcodes are case insensitive."""
        tokens = tokenize("mov")
        assert tokens[0].type == TokenType.OPCODE
        assert tokens[0].value == "MOV"
    
    def test_register(self):
        """Test tokenizing registers."""
        for i in range(1, 5):
            tokens = tokenize(f"R{i}")
            assert tokens[0].type == TokenType.REGISTER
            assert tokens[0].value == f"R{i}"
    
    def test_register_lowercase(self):
        """Test that registers work with lowercase."""
        tokens = tokenize("r1")
        assert tokens[0].type == TokenType.REGISTER
        assert tokens[0].value == "R1"
    
    def test_decimal_number(self):
        """Test tokenizing decimal numbers."""
        tokens = tokenize("42")
        assert tokens[0].type == TokenType.NUMBER
        assert tokens[0].value == "42"
    
    def test_hex_number(self):
        """Test tokenizing hexadecimal numbers."""
        tokens = tokenize("0xFF")
        assert tokens[0].type == TokenType.NUMBER
        assert tokens[0].value == "0xFF"
    
    def test_binary_number(self):
        """Test tokenizing binary numbers."""
        tokens = tokenize("0b1010")
        assert tokens[0].type == TokenType.NUMBER
        assert tokens[0].value == "0b1010"
    
    def test_address(self):
        """Test tokenizing addresses."""
        tokens = tokenize("[15]")
        assert tokens[0].type == TokenType.ADDRESS
        assert tokens[0].value == "15"
    
    def test_address_hex(self):
        """Test tokenizing hex addresses."""
        tokens = tokenize("[0xFF]")
        assert tokens[0].type == TokenType.ADDRESS
        assert tokens[0].value == "0xFF"
    
    def test_label(self):
        """Test tokenizing labels."""
        tokens = tokenize("start:")
        assert tokens[0].type == TokenType.LABEL
        assert tokens[0].value == "start"
    
    def test_identifier(self):
        """Test tokenizing identifiers."""
        tokens = tokenize("my_constant")
        assert tokens[0].type == TokenType.IDENTIFIER
        assert tokens[0].value == "my_constant"
    
    def test_comma(self):
        """Test tokenizing comma."""
        tokens = tokenize(",")
        assert tokens[0].type == TokenType.COMMA
    
    def test_comment(self):
        """Test tokenizing comments."""
        tokens = tokenize("; this is a comment")
        assert tokens[0].type == TokenType.COMMENT
        assert "comment" in tokens[0].value.lower()
    
    def test_newline(self):
        """Test tokenizing newlines."""
        tokens = tokenize("\n")
        assert tokens[0].type == TokenType.NEWLINE
    
    def test_db_directive(self):
        """Test tokenizing DB directive."""
        tokens = tokenize("DB")
        assert tokens[0].type == TokenType.DIRECTIVE
        assert tokens[0].value == "DB"
    
    def test_simple_instruction(self):
        """Test tokenizing simple instruction."""
        tokens = tokenize("MOV R1, 42")
        
        # Should have: MOV, R1, comma, 42, EOF
        assert len(tokens) == 5
        assert tokens[0].type == TokenType.OPCODE
        assert tokens[1].type == TokenType.REGISTER
        assert tokens[2].type == TokenType.COMMA
        assert tokens[3].type == TokenType.NUMBER
    
    def test_instruction_with_address(self):
        """Test tokenizing instruction with address."""
        tokens = tokenize("MOV R1, [100]")
        
        assert tokens[0].type == TokenType.OPCODE
        assert tokens[0].value == "MOV"
        assert tokens[1].type == TokenType.REGISTER
        assert tokens[2].type == TokenType.COMMA
        assert tokens[3].type == TokenType.ADDRESS
        assert tokens[3].value == "100"
    
    def test_multiline_source(self):
        """Test tokenizing multiple lines."""
        source = """
        MOV R1, 10
        MOV R2, 20
        ADD R1, R2
        HLT
        """
        tokens = tokenize(source)
        
        # Check we have opcodes
        opcodes = [t for t in tokens if t.type == TokenType.OPCODE]
        assert len(opcodes) == 4
    
    def test_line_tracking(self):
        """Test that line numbers are tracked."""
        source = "MOV R1, 10\nADD R1, R2"
        tokens = tokenize(source)
        
        # First instruction on line 1
        mov_token = tokens[0]
        assert mov_token.line == 1
        
        # Find ADD token (should be on line 2)
        add_token = next(t for t in tokens if t.type == TokenType.OPCODE and t.value == "ADD")
        assert add_token.line == 2
    
    def test_whitespace_handling(self):
        """Test that whitespace is properly handled."""
        tokens = tokenize("   MOV    R1   ,   42   ")
        
        assert tokens[0].type == TokenType.OPCODE
        assert tokens[1].type == TokenType.REGISTER
        assert tokens[2].type == TokenType.COMMA
        assert tokens[3].type == TokenType.NUMBER
    
    def test_all_opcodes(self):
        """Test that all opcodes are recognized."""
        opcodes = [
            "MOV", "ADD", "SUB", "MUL", "DIV",
            "AND", "OR", "XOR", "NOT",
            "SHL", "SHR",
            "CMP",
            "JMP", "JE", "JL", "JG",
            "CALL", "RET",
            "PUSH", "POP",
            "HLT"
        ]
        
        for opcode in opcodes:
            tokens = tokenize(opcode)
            assert tokens[0].type == TokenType.OPCODE, f"Failed for {opcode}"
            assert tokens[0].value == opcode
    
    def test_invalid_character(self):
        """Test that invalid characters raise error."""
        with pytest.raises(SyntaxError):
            tokenize("@")
    
    def test_unterminated_address(self):
        """Test that unterminated address raises error."""
        with pytest.raises(SyntaxError):
            tokenize("[15")


class TestLexerIntegration:
    """Integration tests for lexer."""
    
    def test_complete_program(self):
        """Test tokenizing a complete program."""
        source = """
        ; Simple program
        start:
            MOV R1, 10
            MOV R2, 20
            ADD R1, R2
            HLT
        """
        tokens = tokenize(source)
        
        # Should have tokens for all parts
        assert any(t.type == TokenType.LABEL and t.value == "start" for t in tokens)
        assert any(t.type == TokenType.COMMENT for t in tokens)
        assert sum(1 for t in tokens if t.type == TokenType.OPCODE) == 4
    
    def test_program_with_constants(self):
        """Test tokenizing program with constants."""
        source = """
        DB VALUE, 42
        MOV R1, VALUE
        HLT
        """
        tokens = tokenize(source)
        
        assert any(t.type == TokenType.DIRECTIVE for t in tokens)
        assert any(t.type == TokenType.IDENTIFIER and t.value == "VALUE" for t in tokens)