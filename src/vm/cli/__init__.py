"""
CLI commands for the virtual machine.
"""

from .main import main
from .compile import main as compile_main
from .run import main as run_main

__all__ = [
    'main',
    'compile_main',
    'run_main',
]