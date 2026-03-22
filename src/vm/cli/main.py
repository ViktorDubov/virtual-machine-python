"""
Main CLI entry point for the Virtual Machine.
"""

import sys
import argparse

from .compile import main as compile_main
from .run import main as run_main


def main():
    """Main entry point for vm command."""
    parser = argparse.ArgumentParser(
        description='Virtual Machine - Assembly compiler and bytecode runner',
        prog='vm'
    )
    
    subparsers = parser.add_subparsers(
        dest='command',
        help='Available commands'
    )
    
    # Compile command
    compile_parser = subparsers.add_parser(
        'compile',
        help='Compile assembly source to bytecode'
    )
    compile_parser.add_argument(
        'source',
        help='Path to assembly source file (.asm)'
    )
    compile_parser.add_argument(
        '-o', '--output',
        help='Output bytecode file path (.bin)',
        default=None
    )
    compile_parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print verbose output'
    )
    
    # Run command
    run_parser = subparsers.add_parser(
        'run',
        help='Run compiled bytecode'
    )
    run_parser.add_argument(
        'bytecode',
        help='Path to bytecode file (.bin)'
    )
    run_parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print verbose output'
    )
    run_parser.add_argument(
        '-s', '--step',
        action='store_true',
        help='Run in step mode'
    )
    run_parser.add_argument(
        '-m', '--max-instructions',
        type=int,
        default=10000,
        help='Maximum instructions to execute'
    )
    
    args = parser.parse_args()
    
    if args.command == 'compile':
        sys.argv = ['vm-compile', args.source]
        if args.output:
            sys.argv.extend(['-o', args.output])
        if args.verbose:
            sys.argv.append('-v')
        compile_main()
    elif args.command == 'run':
        sys.argv = ['vm-run', args.bytecode]
        if args.verbose:
            sys.argv.append('-v')
        if args.step:
            sys.argv.append('-s')
        if args.max_instructions:
            sys.argv.extend(['-m', str(args.max_instructions)])
        run_main()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()