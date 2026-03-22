"""
CLI command for compiling assembly files to bytecode.
"""

import sys
import argparse
from pathlib import Path

from ..compiler import compile_source, compile_file
from ..common import VMError


def main():
    """Main entry point for vm-compile command."""
    parser = argparse.ArgumentParser(
        description='Compile assembly source to bytecode',
        prog='vm-compile'
    )
    parser.add_argument(
        'source',
        help='Path to assembly source file (.asm)'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output bytecode file path (.bin). Default: same name as source with .bin extension',
        default=None
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print verbose output'
    )
    
    args = parser.parse_args()
    
    source_path = Path(args.source)
    
    if not source_path.exists():
        print(f"Error: Source file not found: {source_path}", file=sys.stderr)
        sys.exit(1)
    
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = source_path.with_suffix('.bin')
    
    try:
        if args.verbose:
            print(f"Compiling: {source_path}")
        
        bytecode = compile_file(str(source_path))
        output_path.write_bytes(bytecode)
        
        if args.verbose:
            print(f"Output: {output_path}")
            print(f"Size: {len(bytecode)} bytes")
        
        print(f"Compiled successfully: {source_path} -> {output_path}")
        
    except VMError as e:
        print(f"Compilation error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()