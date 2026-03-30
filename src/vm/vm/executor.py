"""
Instruction executor for the virtual machine.
"""

from typing import Optional
from .registers import Registers
from .memory import Memory
from .stack import Stack
from .instructions import DecodedInstruction, get_register_name
from ..common import (
    Opcode,
    OperandType,
    ComparisonFlag,
    DivisionByZeroError,
    InvalidOperationError,
    ARITHMETIC_OPS,
    BITWISE_OPS,
    SHIFT_OPS,
    JUMP_OPS,
    ZERO_OPERAND_OPS,
    ONE_OPERAND_OPS,
    TWO_OPERAND_OPS,
)


class Executor:
    """
    Executes instructions for the virtual machine.
    
    The executor fetches, decodes, and executes instructions,
    updating registers, memory, and stack as needed.
    """
    
    def __init__(self, registers: Registers, memory: Memory, stack: Stack):
        """
        Initialize the executor.
        
        Args:
            registers: Register manager
            memory: Memory manager
            stack: Stack manager
        """
        self.registers = registers
        self.memory = memory
        self.stack = stack
        self._halted = False
        self._jumped = False  # Track if a jump was executed
        self._call_stack = []  # Track return addresses
    
    @property
    def halted(self) -> bool:
        """Check if machine is halted."""
        return self._halted
    
    @property
    def jumped(self) -> bool:
        """Check if a jump was executed in the last instruction."""
        return self._jumped
    
    def execute(self, instruction: DecodedInstruction) -> None:
        """
        Execute a decoded instruction.
        
        Args:
            instruction: The instruction to execute
        """
        self._halted = False
        self._jumped = False  # Reset jump flag at start of each instruction
        
        opcode = instruction.opcode
        
        # Dispatch to appropriate handler
        if opcode == Opcode.HLT:
            self._exec_hlt()
        elif opcode == Opcode.MOV:
            self._exec_mov(instruction)
        elif opcode in ARITHMETIC_OPS:
            self._exec_arithmetic(instruction)
        elif opcode in BITWISE_OPS:
            self._exec_bitwise(instruction)
        elif opcode in SHIFT_OPS:
            self._exec_shift(instruction)
        elif opcode == Opcode.CMP:
            self._exec_cmp(instruction)
        elif opcode in JUMP_OPS:
            self._exec_jump(instruction)
        elif opcode == Opcode.CALL:
            self._exec_call(instruction)
        elif opcode == Opcode.RET:
            self._exec_ret()
        elif opcode == Opcode.PUSH:
            self._exec_push(instruction)
        elif opcode == Opcode.POP:
            self._exec_pop(instruction)
        else:
            raise InvalidOperationError(operation=opcode.name)
    
    def _get_value(self, operand_type: Optional[OperandType], operand_value: Optional[int]) -> int:
        """Get the value of an operand."""
        if operand_type is None or operand_value is None:
            raise InvalidOperationError(message="Missing operand")
        
        if operand_type == OperandType.REGISTER:
            reg_name = get_register_name(operand_value)
            return self.registers.get(reg_name)
        elif operand_type == OperandType.ADDRESS:
            return self.memory.read(operand_value)
        else:  # CONSTANT
            return operand_value
    
    def _set_value(self, operand_type: Optional[OperandType], operand_value: Optional[int], value: int) -> None:
        """Set the value of a destination operand."""
        if operand_type is None or operand_value is None:
            raise InvalidOperationError(message="Missing destination operand")
        
        if operand_type == OperandType.REGISTER:
            reg_name = get_register_name(operand_value)
            self.registers.set(reg_name, value)
        elif operand_type == OperandType.ADDRESS:
            self.memory.write(operand_value, value)
        else:
            raise InvalidOperationError(message="Cannot set a constant value")
    
    # === Data Movement ===
    
    def _exec_mov(self, instruction: DecodedInstruction) -> None:
        """Execute MOV instruction."""
        value = self._get_value(instruction.operand2_type, instruction.operand2_value)
        self._set_value(instruction.operand1_type, instruction.operand1_value, value)
    
    # === Arithmetic Operations ===
    
    def _exec_arithmetic(self, instruction: DecodedInstruction) -> None:
        """Execute arithmetic instructions (ADD, SUB, MUL, DIV)."""
        opcode = instruction.opcode
        
        if opcode == Opcode.MUL or opcode == Opcode.DIV:
            # Single operand: operates on R1
            value = self._get_value(instruction.operand1_type, instruction.operand1_value)
            r1_value = self.registers.get('R1')
            
            if opcode == Opcode.MUL:
                result = (r1_value * value) & 0xFF
            else:  # DIV
                if value == 0:
                    raise DivisionByZeroError()
                result = r1_value // value
            
            self.registers.set('R1', result)
        else:
            # Two operands: ADD, SUB
            # First operand must be a register (destination)
            if instruction.operand1_type != OperandType.REGISTER:
                raise InvalidOperationError(
                    message=f"{opcode.name}: first operand must be a register"
                )
            value1 = self._get_value(instruction.operand1_type, instruction.operand1_value)
            value2 = self._get_value(instruction.operand2_type, instruction.operand2_value)
            
            if opcode == Opcode.ADD:
                result = (value1 + value2) & 0xFF
            else:  # SUB
                result = (value1 - value2) & 0xFF
            
            self._set_value(instruction.operand1_type, instruction.operand1_value, result)
    
    # === Bitwise Operations ===
    
    def _exec_bitwise(self, instruction: DecodedInstruction) -> None:
        """Execute bitwise instructions (AND, OR, XOR, NOT)."""
        opcode = instruction.opcode
        
        if opcode == Opcode.NOT:
            # NOT has only one operand - must be a register
            if instruction.operand1_type != OperandType.REGISTER:
                raise InvalidOperationError(
                    message="NOT: operand must be a register"
                )
            value = self._get_value(instruction.operand1_type, instruction.operand1_value)
            result = (~value) & 0xFF
            self._set_value(instruction.operand1_type, instruction.operand1_value, result)
        else:
            # Two operands: AND, OR, XOR
            # First operand must be a register (destination)
            if instruction.operand1_type != OperandType.REGISTER:
                raise InvalidOperationError(
                    message=f"{opcode.name}: first operand must be a register"
                )
            value1 = self._get_value(instruction.operand1_type, instruction.operand1_value)
            value2 = self._get_value(instruction.operand2_type, instruction.operand2_value)
            
            if opcode == Opcode.AND:
                result = value1 & value2
            elif opcode == Opcode.OR:
                result = value1 | value2
            else:  # XOR
                result = value1 ^ value2
            
            self._set_value(instruction.operand1_type, instruction.operand1_value, result)
    
    # === Shift Operations ===
    
    def _exec_shift(self, instruction: DecodedInstruction) -> None:
        """Execute shift instructions (SHL, SHR)."""
        # First operand must be a register (destination)
        if instruction.operand1_type != OperandType.REGISTER:
            raise InvalidOperationError(
                message=f"{instruction.opcode.name}: first operand must be a register"
            )
        value1 = self._get_value(instruction.operand1_type, instruction.operand1_value)
        value2 = self._get_value(instruction.operand2_type, instruction.operand2_value)
        
        shift_amount = value2 & 0x07  # Limit shift to 0-7 bits
        
        if instruction.opcode == Opcode.SHL:
            result = (value1 << shift_amount) & 0xFF
        else:  # SHR
            result = value1 >> shift_amount
        
        self._set_value(instruction.operand1_type, instruction.operand1_value, result)
    
    # === Comparison ===
    
    def _exec_cmp(self, instruction: DecodedInstruction) -> None:
        """Execute CMP instruction."""
        value1 = self._get_value(instruction.operand1_type, instruction.operand1_value)
        value2 = self._get_value(instruction.operand2_type, instruction.operand2_value)
        self.registers.set_comparison(value1, value2)
    
    # === Jump Instructions ===
    
    def _exec_jump(self, instruction: DecodedInstruction) -> None:
        """Execute jump instructions (JMP, JE, JL, JG)."""
        address = instruction.operand1_value
        opcode = instruction.opcode
        
        should_jump = False
        
        if opcode == Opcode.JMP:
            should_jump = True
        elif opcode == Opcode.JE:
            should_jump = self.registers.flags == ComparisonFlag.EQUAL
        elif opcode == Opcode.JL:
            should_jump = self.registers.flags == ComparisonFlag.LESS
        elif opcode == Opcode.JG:
            should_jump = self.registers.flags == ComparisonFlag.GREATER
        
        if should_jump:
            # Jump to address (address is the instruction index, not byte address)
            self.registers.ip = address
            self._jumped = True
    
    # === Subroutines ===
    
    def _exec_call(self, instruction: DecodedInstruction) -> None:
        """Execute CALL instruction."""
        address = instruction.operand1_value
        # Save return address (next instruction after CALL)
        self._call_stack.append(self.registers.ip + instruction.size)
        self.registers.ip = address
        self._jumped = True
    
    def _exec_ret(self) -> None:
        """Execute RET instruction."""
        if not self._call_stack:
            raise InvalidOperationError(message="RET without CALL")
        return_address = self._call_stack.pop()
        self.registers.ip = return_address
        self._jumped = True
    
    # === Stack Operations ===
    
    def _exec_push(self, instruction: DecodedInstruction) -> None:
        """Execute PUSH instruction."""
        value = self._get_value(instruction.operand1_type, instruction.operand1_value)
        self.registers.sp = self.stack.push(value, self.registers.sp)
    
    def _exec_pop(self, instruction: DecodedInstruction) -> None:
        """Execute POP instruction."""
        value, new_sp = self.stack.pop(self.registers.sp)
        self.registers.sp = new_sp
        self._set_value(instruction.operand1_type, instruction.operand1_value, value)
    
    # === Control ===
    
    def _exec_hlt(self) -> None:
        """Execute HLT instruction."""
        self._halted = True
    
    def reset(self) -> None:
        """Reset executor state."""
        self._halted = False
        self._call_stack = []