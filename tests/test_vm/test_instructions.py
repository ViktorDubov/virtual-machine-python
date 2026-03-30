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
            size=5  # 2 operands = 5 bytes
        )
        
        assert inst.opcode == Opcode.MOV
        assert inst.operand1_type == OperandType.REGISTER
        assert inst.operand1_value == 0
        assert inst.operand2_type == OperandType.CONSTANT
        assert inst.operand2_value == 42
        assert inst.size == 5
    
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
            size=3  # 1 operand = 3 bytes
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
            size=5  # 2 operands = 5 bytes
        )
        
        assert inst.operand_count == 2


class TestEncodeInstruction:
    """Test instruction encoding."""
    
    def test_encode_hlt(self):
        """Test encoding HLT instruction."""
        inst = Instruction(opcode='HLT', operands=[], line=1)
        bytecode = encode_instruction(inst)
        
        # HLT has 0 operands = 1 byte
        assert len(bytecode) == 1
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
        
        # MOV has 2 operands = 5 bytes: [opcode] [type1] [value1] [type2] [value2]
        assert len(bytecode) == 5
        assert bytecode[0] == Opcode.MOV.value
        
        # Check first operand (R1): type at byte 1, value at byte 2
        assert bytecode[1] == 0x00  # REGISTER type
        assert bytecode[2] == 0     # R1 value
        
        # Check second operand (42): type at byte 3, value at byte 4
        assert bytecode[3] == 0x02  # CONSTANT type
        assert bytecode[4] == 42    # value 42
    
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
            
            # Value is at byte 2
            assert bytecode[2] == i
    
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
        
        # Second operand type at byte 3
        assert bytecode[3] == 0x01  # ADDRESS type
        assert bytecode[4] == 100   # address value
    
    def test_encode_large_constant(self):
        """Test encoding constant with full 8-bit value (0-255)."""
        inst = Instruction(
            opcode='MOV',
            operands=[
                Operand(OperandType.REGISTER, 0, 'R1'),
                Operand(OperandType.CONSTANT, 200, '200'),
            ],
            line=1
        )
        bytecode = encode_instruction(inst)
        
        # Full 8-bit value should be preserved
        assert bytecode[4] == 200


class TestDecodeInstruction:
    """Test instruction decoding."""
    
    def test_decode_hlt(self):
        """Test decoding HLT instruction."""
        bytecode = bytes([Opcode.HLT.value])
        inst = decode_instruction(bytecode, 0)
        
        assert inst.opcode == Opcode.HLT
        assert inst.size == 1
    
    def test_decode_mov(self):
        """Test decoding MOV instruction."""
        # Encode MOV R1, 42 with new format:
        # [opcode] [type1] [value1] [type2] [value2]
        bytecode = bytes([
            Opcode.MOV.value,
            0x00,  # REGISTER type
            0,     # R1 value
            0x02,  # CONSTANT type
            42,    # value 42
        ])
        inst = decode_instruction(bytecode, 0)
        
        assert inst.opcode == Opcode.MOV
        assert inst.size == 5
        assert inst.operand1_type == OperandType.REGISTER
        assert inst.operand1_value == 0
        assert inst.operand2_type == OperandType.CONSTANT
        assert inst.operand2_value == 42
    
    def test_decode_push(self):
        """Test decoding PUSH instruction."""
        # PUSH R2: [opcode] [type] [value]
        bytecode = bytes([
            Opcode.PUSH.value,
            0x00,  # REGISTER type
            1,     # R2 value
        ])
        inst = decode_instruction(bytecode, 0)
        
        assert inst.opcode == Opcode.PUSH
        assert inst.size == 3
        assert inst.operand1_type == OperandType.REGISTER
        assert inst.operand1_value == 1
    
    def test_decode_at_address(self):
        """Test decoding at specific address."""
        # Put HLT at address 5
        bytecode = bytes([0, 0, 0, 0, 0, Opcode.HLT.value])
        inst = decode_instruction(bytecode, 5)
        
        assert inst.opcode == Opcode.HLT
    
    def test_decode_large_constant(self):
        """Test decoding constant with full 8-bit value."""
        bytecode = bytes([
            Opcode.MOV.value,
            0x00,  # REGISTER type
            0,     # R1 value
            0x02,  # CONSTANT type
            200,   # value 200 (full 8-bit)
        ])
        inst = decode_instruction(bytecode, 0)
        
        assert inst.operand2_value == 200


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