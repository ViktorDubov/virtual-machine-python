"""
CLI command for running compiled bytecode files.
"""

import sys
import argparse
from pathlib import Path

from ..vm import VirtualMachine
from ..common import VMError


def main():
    """Main entry point for vm-run command."""
    parser = argparse.ArgumentParser(
        description='Run compiled bytecode',
        prog='vm-run'
    )
    parser.add_argument(
        'bytecode',
        help='Path to bytecode file (.bin)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print verbose output (registers, memory)'
    )
    parser.add_argument(
        '-s', '--step',
        action='store_true',
        help='Run in step mode (one instruction at a time)'
    )
    parser.add_argument(
        '-m', '--max-instructions',
        type=int,
        default=10000,
        help='Maximum number of instructions to execute (default: 10000)'
    )
    
    args = parser.parse_args()
    
    bytecode_path = Path(args.bytecode)
    
    if not bytecode_path.exists():
        print(f"Error: Bytecode file not found: {bytecode_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Load bytecode
        bytecode = bytecode_path.read_bytes()
        
        if args.verbose:
            print(f"Loading: {bytecode_path}")
            print(f"Size: {len(bytecode)} bytes")
        
        # Create and run VM
        vm = VirtualMachine()
        vm.load_program(bytecode)
        
        if args.step:
            # Step mode
            print("Running in step mode. Press Enter to execute each instruction.")
            print("Type 'q' to quit, 'r' to show registers, 'm' to show memory.\n")
            
            while not vm.halted:
                instruction_count = vm.instruction_count
                print(f"Instruction #{instruction_count + 1}")
                
                user_input = input("> ").strip().lower()
                
                if user_input == 'q':
                    print("Quitting.")
                    break
                elif user_input == 'r':
                    print(vm.registers)
                    continue
                elif user_input == 'm':
                    print(vm.memory.dump(0, 64))
                    continue
                
                vm.step()
                
                if args.verbose:
                    print(vm.registers)
            
            print(f"\nExecuted {vm.instruction_count} instructions.")
        else:
            # Normal run
            vm.run(max_instructions=args.max_instructions)
            
            if args.verbose:
                print("\n=== Final State ===")
                vm.print_state()
            else:
                print(f"Executed {vm.instruction_count} instructions.")
            
            if vm.halted:
                print("Program halted successfully.")
            elif not vm.running:
                print("Program ended (reached end of code without HLT).")
            
            # Print final register values when program terminated
            if vm.halted or not vm.running:
                print("\n=== Register Values ===")
                for name, value in vm.registers.get_all().items():
                    print(f"  {name} = {value} (0x{value:02X})")
            else:
                print("Warning: Maximum instruction limit reached.")
        
        # Print final register values in verbose mode (additional details)
        if args.verbose and vm.halted:
            print("\n=== Memory Dump (first 64 bytes) ===")
            print(vm.memory.dump(0, 64))
        
    except VMError as e:
        print(f"Runtime error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()