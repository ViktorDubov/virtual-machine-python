"""
Integration tests for complete programs.
"""

import pytest
from vm.vm import VirtualMachine
from vm.compiler import compile_source


class TestHelloProgram:
    """Test hello.asm program."""
    
    def test_hello_compiles(self):
        """Test that hello.asm compiles."""
        source = """
        ; Simple hello program
        MOV R1, 42
        HLT
        """
        bytecode = compile_source(source)
        
        assert len(bytecode) == 256
        assert bytecode[0] != 0  # First instruction should not be 0
    
    def test_hello_runs(self):
        """Test that hello program runs."""
        source = """
        MOV R1, 42
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.halted
        assert vm.registers.get('R1') == 42


class TestArithmeticPrograms:
    """Test arithmetic programs."""
    
    def test_addition(self):
        """Test addition program."""
        source = """
        MOV R1, 10
        MOV R2, 20
        ADD R1, R2
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 30
    
    def test_subtraction(self):
        """Test subtraction program."""
        source = """
        MOV R1, 50
        SUB R1, 20
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 30
    
    def test_multiplication(self):
        """Test multiplication program."""
        source = """
        MOV R1, 5
        MUL 6
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 30
    
    def test_division(self):
        """Test division program."""
        source = """
        MOV R1, 20
        DIV 4
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 5


class TestBitwisePrograms:
    """Test bitwise programs."""
    
    def test_and(self):
        """Test AND program."""
        source = """
        MOV R1, 0b1100
        MOV R2, 0b1010
        AND R1, R2
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 0b1000
    
    def test_or(self):
        """Test OR program."""
        source = """
        MOV R1, 0b1100
        MOV R2, 0b0011
        OR R1, R2
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 0b1111
    
    def test_xor(self):
        """Test XOR program."""
        source = """
        MOV R1, 0b1100
        MOV R2, 0b1010
        XOR R1, R2
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 0b0110
    
    def test_not(self):
        """Test NOT program."""
        source = """
        MOV R1, 0b00001111
        NOT R1
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 0b11110000


class TestLoopPrograms:
    """Test loop programs."""
    
    def test_sum_loop(self):
        """Test sum loop (1+2+3+4+5)."""
        source = """
        ; Sum 1 to 5
        MOV R1, 0    ; sum
        MOV R2, 1    ; counter
        MOV R3, 6    ; limit
        
        loop:
            ADD R1, R2
            ADD R2, 1
            CMP R2, R3
            JL loop
        
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 15  # 1+2+3+4+5
    
    def test_countdown(self):
        """Test countdown loop."""
        source = """
        ; Countdown from 10 to 0
        MOV R1, 10
        
        loop:
            CMP R1, 0
            JE end
            SUB R1, 1
            JMP loop
        
        end:
            HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 0


class TestStackPrograms:
    """Test stack programs."""
    
    def test_push_pop(self):
        """Test push and pop."""
        source = """
        MOV R1, 42
        PUSH R1
        MOV R1, 0
        POP R1
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 42
    
    def test_stack_swap(self):
        """Test swapping values using stack."""
        source = """
        MOV R1, 10
        MOV R2, 20
        
        PUSH R1
        PUSH R2
        POP R1
        POP R2
        
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 20
        assert vm.registers.get('R2') == 10


class TestCallPrograms:
    """Test subroutine call programs."""
    
    def test_simple_call(self):
        """Test simple subroutine call."""
        source = """
        CALL subroutine
        HLT
        
        subroutine:
            MOV R1, 42
            RET
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 42


class TestConstants:
    """Test programs with constants."""
    
    def test_constant_usage(self):
        """Test using constants."""
        source = """
        DB VALUE, 42
        MOV R1, VALUE
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 42


class TestComplexPrograms:
    """Test complex programs."""
    
    def test_factorial(self):
        """Test factorial program (5! = 120)."""
        source = """
        ; Calculate 5!
        MOV R1, 1    ; result
        MOV R2, 5    ; n
        
        loop:
            MUL R2
            SUB R2, 1
            CMP R2, 1
            JG loop
        
        HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        assert vm.registers.get('R1') == 120  # 5! = 120
    
    def test_fibonacci(self):
        """Test Fibonacci program."""
        # Note: VM only supports R1-R4, so we use a different approach
        # We compute fib(n) iteratively using available registers
        source = """
        ; Calculate Fibonacci(7) = 13
        ; R1 = fib(n-2), R2 = fib(n-1), R3 = counter, R4 = temp
        MOV R1, 0    ; fib(0) = 0
        MOV R2, 1    ; fib(1) = 1
        MOV R3, 6    ; n-1 iterations to get fib(7)
        
        loop:
            CMP R3, 0
            JE end
            MOV R4, R2    ; temp = fib(n-1)
            ADD R4, R1    ; temp = fib(n-2) + fib(n-1)
            MOV R1, R2    ; fib(n-2) = old fib(n-1)
            MOV R2, R4    ; fib(n-1) = temp
            SUB R3, 1
            JMP loop
        
        end:
            HLT
        """
        bytecode = compile_source(source)
        
        vm = VirtualMachine()
        vm.load_program(bytecode)
        vm.run()
        
        # fib(7) = 13
        assert vm.registers.get('R2') == 13
