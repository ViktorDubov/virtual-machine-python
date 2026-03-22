"""
Tests for instruction encoding and decoding.
"""

import pytest
from vm.vm import decode_instruction, encode_instruction, DecodedInstruction
from vm.common import (
    Opcode,
    OperandType,
    Operand,
    Instruction,
)


class TestDecodedInstruction:
    """Test DecodedInstruction class."""
    
    def test_create(self):
        """Test creating decoded instruction."""
        inst = DecodedInstruction(
            opcode=Opcode.MOV,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=42,
            size=3
        )
        
        assert inst.opcode == Opcode.MOV
        assert inst.operand1_type == OperandType.REGISTER
        assert inst.operand1_value == 0
        assert inst.operand2_type == OperandType.CONSTANT
        assert inst.operand2_value == 42
        assert inst.size == 3
    
    def test_operand_count_zero(self):
        """Test operand count for zero operands."""
        inst = DecodedInstruction(
            opcode=Opcode.HLT,
            operand1_type=None,
            operand1_value=None,
            operand2_type=None,
            operand2_value=None,
            size=1
        )
        
        assert inst.operand_count == 0
    
    def test_operand_count_one(self):
        """Test operand count for one operand."""
        inst = DecodedInstruction(
            opcode=Opcode.PUSH,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=None,
            operand2_value=None,
            size=2
        )
        
        assert inst.operand_count == 1
    
    def test_operand_count_two(self):
        """Test operand count for two operands."""
        inst = DecodedInstruction(
            opcode=Opcode.MOV,
            operand1_type=OperandType.REGISTER,
            operand1_value=0,
            operand2_type=OperandType.CONSTANT,
            operand2_value=42,
            size=3
        )
        
        assert inst.operand_count == 2


class TestEncodeInstruction:
    """Test instruction encoding."""
    
    def test_encode_hlt(self):
        """Test encoding HLT instruction."""
        inst = Instruction(opcode='HLT', operands=[], line=1)
        bytecode = encode_instruction(inst)
        
        assert len(bytecode) == 3
        assert bytecode[0] == Opcode.HLT.value
    
    def test_encode_mov(self):
        """Test encoding MOV instruction."""
        inst = Instruction(
            opcode='MOV',
            operands=[
                Operand(OperandType.REGISTER, 0, 'R1'),
                Operand(OperandType.CONSTANT, 42, '42'),
            ],
            line=1
        )
        bytecode = encode_instruction(inst)
        
        assert bytecode[0] == Opcode.MOV.value
        
        # Check first operand (R1)
        op1 = bytecode[1]
        op1_type = (op1 >> 6) & 0x03
        op1_value = op1 & 0x3F
        assert op1_type == 0x00  # REGISTER
        assert op1_value == 0    # R1
        
        # Check second operand (42)
        op2 = bytecode[2]
        op2_type = (op2 >> 6) & 0x03
        op2_value = op2 & 0x3F
        assert op2_type == 0x02  # CONSTANT
        assert op2_value == 42
    
    def test_encode_register_operand(self):
        """Test encoding register operand."""
        for i in range(4):
            inst = Instruction(
                opcode='MOV',
                operands=[
                    Operand(OperandType.REGISTER, i, f'R{i+1}'),
                    Operand(OperandType.CONSTANT, 0, '0'),
                ],
                line=1
            )
            bytecode = encode_instruction(inst)
            
            op1_value = bytecode[1] & 0x3F
            assert op1_value == i
    
    def test_encode_address_operand(self):
        """Test encoding address operand."""
        inst = Instruction(
            opcode='MOV',
            operands=[
                Operand(OperandType.REGISTER, 0, 'R1'),
                Operand(OperandType.ADDRESS, 100, '[100]'),
            ],
            line=1
        )
        bytecode = encode_instruction(inst)
        
        op2 = bytecode[2]
        op2_type = (op2 >> 6) & 0x03
        assert op2_type == 0x01  # ADDRESS


class TestDecodeInstruction:
    """Test instruction decoding."""
    
    def test_decode_hlt(self):
        """Test decoding HLT instruction."""
        bytecode = bytes([Opcode.HLT.value, 0, 0])
        inst = decode_instruction(bytecode, 0)
        
        assert inst.opcode == Opcode.HLT
        assert inst.size == 1
    
    def test_decode_mov(self):
        """Test decoding MOV instruction."""
        # Encode MOV R1, 42
        bytecode = bytes([
            Opcode.MOV.value,
            0x00,  # R1 (type=00, value=0)
            0x80 | 42,  # Constant 42 (type=10, value=42)
        ])
        inst = decode_instruction(bytecode, 0)
        
        assert inst.opcode == Opcode.MOV
        assert inst.operand1_type == OperandType.REGISTER
        assert inst.operand1_value == 0
        assert inst.operand2_type == OperandType.CONSTANT
        assert inst.operand2_value == 42
    
    def test_decode_at_address(self):
        """Test decoding at specific address."""
        bytecode = bytes([0, 0, 0, Opcode.HLT.value, 0, 0])
        inst = decode_instruction(bytecode, 3)
        
        assert inst.opcode == Opcode.HLT


class TestEncodeDecodeRoundTrip:
    """Test encode/decode round trip."""
    
    def test_mov_roundtrip(self):
        """Test MOV encode/decode round trip."""
        inst = Instruction(
            opcode='MOV',
            operands=[
                Operand(OperandType.REGISTER, 0, 'R1'),
                Operand(OperandType.CONSTANT, 42, '42'),
            ],
            line=1
        )
        
        bytecode = encode_instruction(inst)
        decoded = decode_instruction(bytecode, 0)
        
        assert decoded.opcode == Opcode.MOV
        assert decoded.operand1_type == OperandType.REGISTER
        assert decoded.operand2_type == OperandType.CONSTANT
    
    def test_add_roundtrip(self):
        """Test ADD encode/decode round trip."""
        inst = Instruction(
            opcode='ADD',
            operands=[
                Operand(OperandType.REGISTER, 0, 'R1'),
                Operand(OperandType.REGISTER, 1, 'R2'),
            ],
            line=1
        )
        
        bytecode = encode_instruction(inst)
        decoded = decode_instruction(bytecode, 0)
        
        assert decoded.opcode == Opcode.ADD
    
    def test_push_roundtrip(self):
        """Test PUSH encode/decode round trip."""
        inst = Instruction(
            opcode='PUSH',
            operands=[
                Operand(OperandType.REGISTER, 0, 'R1'),
            ],
            line=1
        )
        
        bytecode = encode_instruction(inst)
        decoded = decode_instruction(bytecode, 0)
        
        assert decoded.opcode == Opcode.PUSH
        assert decoded.operand_count == 1


class TestOperandTypeEncoding:
    """Test operand type encoding."""
    
    def test_register_encoding(self):
        """Test register type encoding."""
        from vm.vm.instructions import encode_operand_type, decode_operand_type
        
        assert encode_operand_type(OperandType.REGISTER) == 0x00
        assert decode_operand_type(0x00) == OperandType.REGISTER
    
    def test_address_encoding(self):
        """Test address type encoding."""
        from vm.vm.instructions import encode_operand_type, decode_operand_type
        
        assert encode_operand_type(OperandType.ADDRESS) == 0x01
        assert decode_operand_type(0x01) == OperandType.ADDRESS
    
    def test_constant_encoding(self):
        """Test constant type encoding."""
        from vm.vm.instructions import encode_operand_type, decode_operand_type
        
        assert encode_operand_type(OperandType.CONSTANT) == 0x02
        assert decode_operand_type(0x02) == OperandType.CONSTANT