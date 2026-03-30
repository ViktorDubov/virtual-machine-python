"""
Main virtual machine class that coordinates all components.
"""

from typing import Optional, List, Dict
from .registers import Registers
from .memory import Memory
from .stack import Stack
from .executor import Executor
from .instructions import decode_instruction, DecodedInstruction
from ..common import MEMORY_SIZE, InvalidOperationError


class VirtualMachine:
    """
    The main virtual machine class.
    
    Coordinates the execution of bytecode programs,
    managing registers, memory, stack, and instruction execution.
    """
    
    def __init__(self):
        """Initialize the virtual machine with all components."""
        self.registers = Registers()
        self.memory = Memory()
        self.stack = Stack(self.memory)  # Stack uses memory for storage
        self.executor = Executor(self.registers, self.memory, self.stack)
        self._running = False
        self._program: bytes = b''
        self._instruction_count = 0
    
    def load_program(self, program: bytes) -> None:
        """
        Load a program into memory.
        
        Args:
            program: Compiled bytecode program
        """
        self._program = program
        self.memory.reset()
        self.memory.load_program(program)
        self.registers.reset()
        self.registers.sp = self.stack.reset()  # Initialize SP from stack reset
        self.executor.reset()
        self._instruction_count = 0
    
    def run(self, max_instructions: int = 10000) -> None:
        """
        Run the loaded program until HLT or max instructions.
        
        Args:
            max_instructions: Maximum number of instructions to execute
            
        Raises:
            InvalidOperationError: If no program is loaded
        """
        if not self._program:
            raise InvalidOperationError(message="No program loaded")
        
        self._running = True
        self._instruction_count = 0
        
        while self._running and self._instruction_count < max_instructions:
            self.step()
    
    def step(self) -> bool:
        """
        Execute a single instruction.
        
        Returns:
            True if instruction was executed, False if halted or no program
            
        Raises:
            InvalidOperationError: If no program is loaded
        """
        if not self._program:
            raise InvalidOperationError(message="No program loaded")
        
        if self.executor.halted:
            self._running = False
            return False
        
        # Fetch instruction at current IP
        ip = self.registers.ip
        
        # Check if we're past the program
        if ip >= len(self._program):
            self._running = False
            return False
        
        # Decode instruction
        instruction = decode_instruction(self._program, ip)
        
        # Calculate next IP for non-jump instructions
        next_ip = ip + instruction.size
        
        # Execute instruction
        self.executor.execute(instruction)
        
        # Update IP based on whether a jump was executed
        # The executor sets the jumped flag when any jump/call/ret is performed
        if instruction.opcode.name in ['JMP', 'JE', 'JL', 'JG', 'CALL', 'RET']:
            # If jump was executed, IP was already set by executor
            # If not (conditional jump condition not met), advance to next instruction
            if not self.executor.jumped:
                self.registers.ip = next_ip
        else:
            # Normal instruction: always advance IP
            self.registers.ip = next_ip
        
        self._instruction_count += 1
        
        # Check for halt
        if self.executor.halted:
            self._running = False
            return False
        
        return True
    
    def reset(self) -> None:
        """Reset the virtual machine to initial state."""
        self.registers.reset()
        self.memory.reset()
        self.registers.sp = self.stack.reset()  # Initialize SP from stack reset
        self.executor.reset()
        self._running = False
        self._instruction_count = 0
    
    @property
    def running(self) -> bool:
        """Check if machine is currently running."""
        return self._running
    
    @property
    def halted(self) -> bool:
        """Check if machine is halted."""
        return self.executor.halted
    
    @property
    def instruction_count(self) -> int:
        """Get the number of instructions executed."""
        return self._instruction_count
    
    def get_state(self) -> Dict:
        """
        Get the current state of the machine.
        
        Returns:
            Dictionary with register values and status
        """
        return {
            'registers': self.registers.get_all(),
            'ip': self.registers.ip,
            'sp': self.registers.sp,
            'flags': self.registers.flags.name,
            'halted': self.executor.halted,
            'instruction_count': self._instruction_count,
        }
    
    def print_state(self) -> None:
        """Print the current machine state."""
        print("\n=== Virtual Machine State ===")
        print(f"Instruction count: {self._instruction_count}")
        print(f"Halted: {self.executor.halted}")
        print()
        print(self.registers)
    
    def __repr__(self) -> str:
        return f"VirtualMachine(IP={self.registers.ip}, Halted={self.executor.halted})"
    
    def __str__(self) -> str:
        lines = ["Virtual Machine:"]
        lines.append(f"  Running: {self._running}")
        lines.append(f"  Halted: {self.executor.halted}")
        lines.append(f"  Instructions executed: {self._instruction_count}")
        lines.append("")
        lines.append(str(self.registers))
        return '\n'.join(lines)


def run_bytecode(bytecode: bytes, verbose: bool = False) -> Dict:
    """
    Convenience function to run bytecode and return the final state.
    
    Args:
        bytecode: Compiled bytecode to execute
        verbose: If True, print state after execution
        
    Returns:
        Final machine state dictionary
    """
    vm = VirtualMachine()
    vm.load_program(bytecode)
    vm.run()
    
    if verbose:
        vm.print_state()
    
    return vm.get_state()