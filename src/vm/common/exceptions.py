"""
Custom exceptions for the virtual machine.
"""


class VMError(Exception):
    """Base exception for all VM errors."""
    pass


class DivisionByZeroError(VMError):
    """Raised when attempting to divide by zero."""
    
    def __init__(self, message: str = "Division by zero"):
        self.message = message
        super().__init__(self.message)


class MemoryOutOfBoundsError(VMError):
    """Raised when accessing memory outside the valid range (0-255)."""
    
    def __init__(self, address: int, message: str = None):
        self.address = address
        if message is None:
            message = f"Memory address {address} is out of bounds (valid range: 0-255)"
        self.message = message
        super().__init__(self.message)


class InvalidOperationError(VMError):
    """Raised when an invalid operation is encountered."""
    
    def __init__(self, operation: str = None, message: str = None):
        self.operation = operation
        if message is None:
            if operation:
                message = f"Invalid operation: {operation}"
            else:
                message = "Invalid operation"
        self.message = message
        super().__init__(self.message)


class InvalidRegisterError(VMError):
    """Raised when an invalid register name is used."""
    
    def __init__(self, register: str = None):
        self.register = register
        if register:
            message = f"Invalid register: {register}. Valid registers are R1, R2, R3, R4"
        else:
            message = "Invalid register"
        self.message = message
        super().__init__(self.message)


class InvalidValueError(VMError):
    """Raised when a value is outside the valid range (0-255)."""
    
    def __init__(self, value: int, message: str = None):
        self.value = value
        if message is None:
            message = f"Value {value} is out of range (valid range: 0-255)"
        self.message = message
        super().__init__(self.message)


class SyntaxError(VMError):
    """Raised when a syntax error is found in the source code."""
    
    def __init__(self, line: int = None, message: str = "Syntax error"):
        self.line = line
        if line is not None:
            message = f"Line {line}: {message}"
        self.message = message
        super().__init__(self.message)


class LabelError(VMError):
    """Raised when a label is undefined or duplicated."""
    
    def __init__(self, label: str, message: str = None):
        self.label = label
        if message is None:
            message = f"Label error: {label}"
        self.message = message
        super().__init__(self.message)


class ConstantError(VMError):
    """Raised when a constant is undefined or duplicated."""
    
    def __init__(self, name: str, message: str = None):
        self.name = name
        if message is None:
            message = f"Constant error: {name}"
        self.message = message
        super().__init__(self.message)


class StackOverflowError(VMError):
    """Raised when the stack overflows."""
    
    def __init__(self, message: str = "Stack overflow"):
        self.message = message
        super().__init__(self.message)


class StackUnderflowError(VMError):
    """Raised when attempting to pop from an empty stack."""
    
    def __init__(self, message: str = "Stack underflow"):
        self.message = message
        super().__init__(self.message)