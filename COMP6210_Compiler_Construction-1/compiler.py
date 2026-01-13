# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
#This code was written with the help of Deepseek AI
#https://docs.python.org/3/library/re.html#writing-a-tokenizer


from lexer import tokenize_c_code
from c_parser import *
from three_addr import *
from tac_generator import *
from assembly import *
from assembly_generator import *
from constant_prop import constant_prop
from constant_fold import constant_fold
from algebraic_simplification import algebraic_simplify
from invariant_lifting import invariant_lifting
from copy_prop import copy_prop
from Dead_code_Em import *
from symbol_table import SymbolTable
import os

####################################
# USER INTERFACE SUPPORT FUNCTIONS #
####################################

def display_commands():
    """Display available commands to the user."""
    print("\n" + "="*60)
    print("AVAILABLE COMMANDS")
    print("="*60)
    print(".f or .file       - Load a C source file")
    print(".d or .dir        - View directory of input files")
    print(".r or .read       - Read and display current file contents")
    print(".c                - Compile without optimizations")
    print("optimizations     - 01:constant folding")
    print("                  - 02:algebraic simplification")
    print("                  - 03:constant propagation")
    print("                  - 04:copy propagation")
    print("                  - 05:invariant lifting")
    print("                  - 06:dead code elimination")
    print(".c 01             - Example: Compile with constant folding")
    print(".c 01 02          - Example: Compile with constant folding, and algebraic simplification")
    print(".c 01 02 04       - Example: Compile with constant folding, algebraic simplification, and copy propagation")
    print(".l or .list       - Print list of tokens")
    print(".s or .symtab     - Print symbol table")
    print(".t or .tac        - Print three address code")
    print(".a or .ast        - Print three address code")
    print(".q or .quit       - Exit the compiler") 
    print("="*60)

def load_file():
    """Prompt user to load a C file and validate it's readable before lexing."""
    file_path = input("Please enter the path to the C program you would like to load or enter the name of a test file in the test directory: ")
    
    # First, check if the user entered a full, valid path
    if os.path.exists(file_path) and os.path.isfile(file_path):
        print(f"Loading: {file_path}")
        filename = file_path
    else:
        # If not, assume the user meant a file in the 'tests' directory
        test_files_directory = 'test_folder'
        test_file_path = os.path.join(test_files_directory, file_path)
        
        if os.path.exists(test_file_path) and os.path.isfile(test_file_path):
            print(f"Loading: {test_file_path}")
            filename = test_file_path
        else:
            print(f"Error: The specified file '{file_path}' was not found in the current directory or the 'tests' directory.")
            return None

    # Validate the file is readable before returning it
    try:
        # Test reading with UTF-8 first
        with open(filename, 'r', encoding='utf-8') as file:
            code = file.read()
        print("File validated and ready for compiling.")
        return filename, code
    except UnicodeDecodeError:
        try:
            # Fallback to latin-1 if UTF-8 fails
            with open(filename, 'r', encoding='latin-1') as file:
                code = file.read()
            print("File validated and ready for compiling.")
            return filename, code
        except Exception as e:
            print(f"Error: File '{filename}' is not readable with latin-1 encoding: {e}")
            return None, None
    except Exception as e:
        print(f"Error: Cannot read file '{filename}': {e}")
        return None, None   

def tokenize_program(current_file, code):
    """Tokenize the program and display results."""

    print(f"\nTokenizing {current_file}...")
        
    tokens = list(tokenize_c_code(code))
        
    # Display token count and prompt user to print token list or not
    print(f"Found {len(tokens)} tokens")
        
    display = input("Display all tokens? (y/n): ").lower().strip()
        
    if display == 'y':
        print("\n" + "="*50)
        print("TOKENS")
        print("="*50)
        for token in tokens:
            print(f"Line {token.line:3d}, Col {token.column:3d}: {token.type:12} -> {repr(token.value)}")
    else: 
        pass
    return tokens

def parse(tokens):  
    """Tokenize the program and display results."""
    print(f"\nParsing...")
        
    parser = Parser(tokens)
    ast = parser.parse_program()

    print("\n" + "="*50)
    print("AST")
    print("="*50)
    print(f"{ast}")
    
    table = parser.symtab.print_table()
    print(f"{table}")

    tac_instructions = generate_tac(ast) 

    return parser, tac_instructions 

def optimizer(tac, opt_flags = []):
    opt_dict = {"01": constant_fold, "02": algebraic_simplify, "03": constant_prop, "04": copy_prop, "05": invariant_lifting, "06": dead_code_elimination} # Dictionary to map opt flags to opt functions 
    callable_functions = [opt_dict[flag] for flag in opt_flags if flag in opt_dict] # This line written by DeepSeek AI
    overall_changed = True
    while overall_changed:
        overall_changed = False
        for function in callable_functions:
            #print(f"DEBUG: Entering optimization function: {function.__name__}")
            new_tac, tac_changed = function(tac)
            if tac_changed:
                #print(f"DEBUG: {function.__name__} made a change.")
                tac = new_tac
                overall_changed = True
    return tac    

def compile_program(parser_obj, tac_instructions):
    """Compile TAC instructions to assembly code"""
    try:
        sym_table = parser_obj.symtab
        
        generator = AssemblyGenerator(tac_instructions, sym_table, None) 
        
        assembly_instructions = generator.generate()
        return assembly_instructions

    except Exception as e:
        print(f"Error during compilation: {e}") 
        return None

#######################################################
# MAIN CONTROL FOR HANDLING PROGRAM FLOW OF EXECUTION #
#######################################################

current_file = None
code = None

def main():
    """Main compiler function."""
    print("\nWelcome to Kat and Amee's COMP6210 Compiler Program.")
    
    tokens = []
    parser_obj = None
    ast = None
    tac_instructions = None
    optimized_tac = None
    display_commands()
    current_file, code = load_file()

    while True:
        try:
            command = input("\nEnter command (.help for options): ").lower().strip()

            ################ Load File ################           
            if command in ['.f', '.file']:
                current_file, code = load_file()
       
            ################ View Test File Directory ################        
            elif command in ['.d', '.dir']:   
                test_files_directory = 'tests'
                try:
                    # List all the files and directories inside the specified path
                    files = os.listdir(test_files_directory)
                    
                    # Check if the directory is empty
                    if not files:
                        print(f"The directory is empty.")
                    else:
                        # Print each file on a new line
                        print(f"Files in test directory:")
                        for file in files:
                            print(file)
                            
                except FileNotFoundError:
                    print(f"Error: The directory was not found.")
                except Exception as e:
                    print(f"An error occurred: {e}")

            ################ Read and Display Current File Contents ################            
            elif command in ['.r', '.read']:
                if current_file and code:  
                    print(code)
                else:
                    print("Error: No file loaded. Use '.f or .file' to load a file first.")
                    load_file()

            ################ Print Current Token List ################   
            elif command in ['.l', '.list']:
                if current_file:
                    if tokens and len(tokens) > 0:  # Check if tokens list exists and has elements
                        print(f"\nTotal tokens: {len(tokens)}")
                        for token in tokens:
                            print(f"Line {token.line:3d}, Col {token.column:3d}: {token.type:12} -> {repr(token.value)}")
                    else:
                        print("Error: No tokens found. Run the command to compile the program first.")
                else:
                    print("Error: No file loaded. Use '.f or .file' to load a file first.")

            ################ Compile Current File without Opts ################   
            elif command in ['.c']:
                if current_file:
                    # Only tokenize if tokens list is empty/None
                    if not tokens: 
                        tokens = tokenize_program(current_file, code)

                    parser_obj, tac_instructions = parse(tokens) 

                    print("\n" + "="*50)
                    print("TAC")
                    print("="*50)
                    for i, instruction in enumerate(tac_instructions, 1):
                        print(f"{instruction}")

                    # Generate and display assembly code
                    print("\n" + "="*50)
                    print("x86 ASSEMBLY")
                    print("="*50)
                    assembly_instructions = compile_program(parser_obj, tac_instructions)
                    if assembly_instructions:
                        for i, instruction in enumerate(assembly_instructions, 1):
                            print(f"{instruction}")


                else:
                    print("Error: No file loaded. Use '.f or .file' to load a file first.")
                    load_file()


            ################ Compile Current File with ALL/ANY Opts ################
            elif command.startswith(('.c ')):
                try:
                    opt_flags = command.split(' ', 1)[-1].split()          # The lines contained within the try/except statement provided by DeepSeek AI
                except IndexError:
                    # Handle case where only '.c' is entered without a space/flag
                    opt_flags = []
                if current_file:
                    # Only tokenize if tokens list is empty/None
                    if not tokens: 
                        tokens = tokenize_program(current_file, code)

                    parser_obj, tac_instructions = parse(tokens)  
                    optimized_tac = optimizer(tac_instructions, opt_flags)
                    tac_instructions = optimized_tac

                    print("\n" + "="*50)
                    print("TAC")
                    print("="*50)
                    for i, instruction in enumerate(tac_instructions, 1):
                        print(f"{instruction}")

                    # Generate and display assembly code
                    print("\n" + "="*50)
                    print("x 86 ASSEMBLY")
                    print("="*50)
                    assembly_instructions = compile_program(parser_obj, tac_instructions)
                    if assembly_instructions:
                        for i, instruction in enumerate(assembly_instructions, 1):
                            print(f"{instruction}")

                else:
                    print("Error: No file loaded. Use '.f or .file' to load a file first.")
                    load_file()        
                                
            ################ Show Symbol Table ################ 
            elif command in ['.s', '.symtab']:
                if current_file is None:
                    print("Error: No file loaded. Use '.f or .file' to load a file first.")
                elif parser_obj is not None and hasattr(parser_obj, 'symtab') and parser_obj.symtab:
                    parser_obj.symtab.print_table()
                else:
                    print("Error: No symbol table to show. Run the command to compile the program first.")

            ################ Show Three Address Code ################ 
            elif command in ['.t', '.tac']:
                if ast is None:
                    print("Error: No AST available. Run the command to compile the program first.")
                else:
                    if tac_instructions is None:
                        generate_tac(ast)
                    
                    if not tac_instructions:  # Check if the list is empty
                        print("Error: No three-address code generated. Run the command to compile the program first.")
                    else:
                        print("\n" + "="*50)
                        print("TAC")
                        print("="*50)
                        for i, instruction in enumerate(tac_instructions, 1):
                            print(f"{instruction}")

            ################ Show Abstract Syntax Tree ################ 
            elif command in ['.a', '.ast']:
                if current_file is None:
                    print("Error: No file loaded. Use '.f or .file' to load a file first.")
                elif ast is None:
                    print("Error: No AST available. Run the command to compile the program first.")
                else:
                    print("\n" + "="*50)
                    print("Abstract Syntax Tree")
                    print("="*50)
                    ast.print_tree()

            ################ Quit - Exit Main Loop ################   
            elif command in ['.q', '.quit']:
                print("Thank you for using our compiler. Goodbye!")
                break  
            elif command == '':
                continue      
            else:
                print(f"Unknown command: {command}")
                print("Type '.help' to see available commands")  
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == '__main__':
    main()
