
# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
# This code was written with the help of Gemini
# https://flint.cs.yale.edu/cs421/papers/x86-asm/asm.html


from assembly import (MovInstruction, PushInstruction, PopInstruction, RetInstruction, AddInstruction, SubInstruction, MulInstruction, DivInstruction, Comment, Label,
                      CmpInstruction, JmpInstruction, JeInstruction, JneInstruction, JlInstruction, JgInstruction, JgeInstruction, JleInstruction)
from symbol_table import Scope
from three_addr import (LabelTAC, CopyTAC, BinaryOpTAC, GotoTAC, IfGotoTAC, ReturnTAC)

# Currently not supporting function defs (this was supported in the front and middle ends, but has not been carried through to the back end)

class AssemblyGenerator:    
    def __init__(self, tac_instructions, symbol_table, function_scope: 'Scope'):
        self.tac_instructions = tac_instructions
        self.symbol_table = symbol_table
        self.function_scope = function_scope # attempted to integrate symbol table but difficulty with correctly accessing scope (this is not currently being used)
        self.assembly = []

        self.var_to_location = {} 
        self.stack_size = 0

        # Register allocation
        self.registers = ["eax", "ebx", "ecx", "edx"]  # Available registers
        self.register_map = {}  # variable name -> register
        self.spilled_vars = {}  # variable name -> stack offset (for spilled vars)
    
    def _initialize_variables(self):
        current_offset = 0

        for scope in self.symbol_table._all_scopes:
            for symbol in scope.get_all_symbols():
                if symbol.symbol_type in ['var', 'variable']:
                    current_offset += symbol.size
                    symbol.stack_offset = -current_offset
                    self.var_to_location[symbol.name] = f"[ebp - {current_offset}]"
            
        self.stack_size = current_offset
        if self.stack_size % 4 != 0:
            self.stack_size += (4 - (self.stack_size % 4))

    def _get_var_in_register(self, var_name):
        """Get variable into a register, loading from memory if needed."""
        # If already in register, return it
        if var_name in self.register_map:
            return self.register_map[var_name]
        
        # Allocate a register
        reg = self._allocate_register(var_name)
        
        # Load value into register
        if var_name.isdigit():
            # Constant
            self.assembly.append(MovInstruction(reg, var_name))
        elif var_name in self.var_to_location:
            # In original stack location
            self.assembly.append(MovInstruction(reg, self.var_to_location[var_name]))
        elif var_name in self.spilled_vars:
            # In spill area
            self.assembly.append(MovInstruction(reg, self.spilled_vars[var_name]))
        else:
            pass
        
        self.register_map[var_name] = reg
        return reg
        
    def _allocate_register(self, var_name):
        """Get a register for variable, spilling if needed."""
        if var_name in self.register_map:   # check for existing allocation
            return self.register_map[var_name]
        
        preferred_order = ["eax", "ebx", "ecx", "edx"]
        
        for reg in preferred_order:     # search for free register
            if reg not in self.register_map.values():
                self.register_map[var_name] = reg
                return reg
        
        # No free registers - need to spill eax
        reg_to_spill = "eax"
        
        # Find what variable is in eax
        var_to_spill = None
        for var, reg in self.register_map.items():
            if reg == reg_to_spill:
                var_to_spill = var
                break
        
        if var_to_spill:
            # Spill to stack
            self._spill_register(reg_to_spill, var_to_spill)
        
        # Now eax is free
        self.register_map[var_name] = reg_to_spill
        return reg_to_spill
    
    def _spill_register(self, reg, var_name):
        """Spill variable from register to stack."""
        if var_name not in self.spilled_vars:
            # Allocate stack space
            self.stack_size += 4
            self.spilled_vars[var_name] = f"[ebp - {self.stack_size}]"
        
        # Generate store instruction
        self.assembly.append(MovInstruction(self.spilled_vars[var_name], reg))
        del self.register_map[var_name]
    
    def _get_location(self, name):
        """Get assembly location for a variable name."""
        # Check if it's in our variable map
        if name in self.var_to_location:
            return self.var_to_location[name]
        # If not, assume it's a constant or temporary
        return name
    
    def _generate_prologue(self):
        self.assembly.append(Comment("Function Prologue: Setup stack frame"))
        self.assembly.append(PushInstruction("ebp"))    # Save caller's base pointer
        self.assembly.append(MovInstruction("ebp", "esp"))  # Set base pointer to current stack top
        if self.stack_size > 0:
            self.assembly.append(SubInstruction("esp", self.stack_size))    # Allocate N bytes for local variables

    def _process_tac(self):
        for instr in self.tac_instructions:
            if isinstance(instr, LabelTAC):
                self.assembly.append(Label(instr.label))
            elif isinstance(instr, CopyTAC):
                self._handle_copy(instr)
            elif isinstance(instr, BinaryOpTAC):
                self._handle_binary(instr)
            elif isinstance(instr, GotoTAC):
                self.assembly.append(JmpInstruction(instr.target))
            elif isinstance(instr, IfGotoTAC):
                self.assembly.append(CmpInstruction("eax", "0"))  
                self.assembly.append(JneInstruction(instr.target))
            elif isinstance(instr, ReturnTAC):
                if instr.result:
                    self.assembly.append(Comment(f"Return {instr.result}"))

    def _handle_copy(self, instr):
        # Get source into a register
        if instr.operand.isdigit():
            # Constant: load into register
            reg = self._allocate_register(instr.result)
            self.assembly.append(MovInstruction(reg, instr.operand))
            self.register_map[instr.result] = reg
        else:
            # Variable: get its register
            src_reg = self._get_var_in_register(instr.operand)
            self.register_map[instr.result] = src_reg
        
        if instr.result in self.var_to_location:
            reg = self.register_map[instr.result]  # Get from register_map
            # Store to memory
            self.assembly.append(MovInstruction(self.var_to_location[instr.result], reg))

    def _handle_binary(self, instr):
        if instr.operator in ['==', '!=', '<', '>', '<=', '>=']:
            self._handle_comparison(instr)
            return
        
        left = self._get_location(instr.operand1)
        self.assembly.append(MovInstruction("eax", left))
        
        if instr.operator == '+':
            self._handle_add(instr.operand2)
        elif instr.operator == '-':
            self._handle_sub(instr.operand2)
        elif instr.operator == '*':
            self._handle_mul(instr.operand2)
        elif instr.operator == '/':
            self._handle_div(instr.operand2)
        
        # Track that result is in eax
        self.register_map[instr.result] = "eax"

    def _handle_add(self, right_operand):
        if right_operand.isdigit():
            self.assembly.append(AddInstruction("eax", right_operand))
        else:
            right = self._get_location(right_operand)
            self.assembly.append(AddInstruction("eax", right))

    def _handle_sub(self, right_operand):
        if right_operand.isdigit():
            self.assembly.append(SubInstruction("eax", right_operand))
        else:
            right = self._get_location(right_operand)
            self.assembly.append(SubInstruction("eax", right))

    def _handle_mul(self, right_operand):
        if right_operand.isdigit():
            self.assembly.append(MulInstruction("eax", right_operand))
        else:
            right = self._get_location(right_operand)
            self.assembly.append(MulInstruction("eax", right))

    def _handle_div(self, right_operand):  
        self.assembly.append(MovInstruction("edx", "0"))    # Clear edx first (prevents leftover junk value in EDX from causing a division overflow)
        if right_operand.isdigit():
            self.assembly.append(MovInstruction("ebx", right_operand))
        else:
            right = self._get_location(right_operand)
            self.assembly.append(MovInstruction("ebx", right))
        self.assembly.append(DivInstruction("ebx"))

    def _handle_comparison(self, instr):
        left = self._get_location(instr.operand1)   
        self.assembly.append(MovInstruction("eax", left))   # first operand loaded
        
        if instr.operand2.isdigit():
            self.assembly.append(CmpInstruction("eax", instr.operand2)) # second operand (digit) compared against eax
        else:
            right = self._get_location(instr.operand2)
            self.assembly.append(CmpInstruction("eax", right))  # second operand (variable) compared against eax
        
        true_label = f"{instr.result}_true"
        done_label = f"{instr.result}_done"
        
        if instr.operator == '>':
            self.assembly.append(JgInstruction(true_label))
        elif instr.operator == '<':
            self.assembly.append(JlInstruction(true_label))
        elif instr.operator == '>=':
            self.assembly.append(JgeInstruction(true_label))
        elif instr.operator == '<=':
            self.assembly.append(JleInstruction(true_label))
        elif instr.operator == '==':
            self.assembly.append(JeInstruction(true_label))
        elif instr.operator == '!=':
            self.assembly.append(JneInstruction(true_label))
        
        self.assembly.append(MovInstruction("eax", "0"))    # false path 
        self.assembly.append(JmpInstruction(done_label))
    
        self.assembly.append(Label(true_label))     # true path
        self.assembly.append(MovInstruction("eax", "1"))

        self.assembly.append(Label(done_label)) # merge point
        

        self.register_map[instr.result] = "eax"
    
    def _generate_epilogue(self):
        self.assembly.append(Comment("Function Epilogue: Restore stack frame and return"))
        self.assembly.append(MovInstruction("esp", "ebp"))  # Deallocate local variables (restore stack pointer)
        self.assembly.append(PopInstruction("ebp")) # Restore caller's base pointer
        self.assembly.append(RetInstruction())  # Return to caller

    def generate(self):
        self._initialize_variables()
        self._generate_prologue()
        self._process_tac()
        self._generate_epilogue()   
        return self.assembly
