# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Google Gemini was used in the design portion of this code.

# dead_code_elimination.py

# Import necessary classes and helper from your TAC and Constant Prop modules
from constant_prop import is_constant_value 
from three_addr import (
    CopyTAC, BinaryOpTAC, UnaryOpTAC, 
    LabelTAC, GotoTAC, IfGotoTAC, ReturnTAC
)

#================
# function to check if an instruction has (return, jump, label, or function calls)
#================
def _important_instr(instruction):
    """
    Checks if an instruction has side effects or changes control flow.
    These instructions can never be dead and must always be kept.
    """
    return isinstance(instruction, (LabelTAC, GotoTAC, IfGotoTAC, ReturnTAC))

#================
# function to get USE and DEF sets from an instruction object
#================
def _get_use_def(instruction):
    """
    Analyzes a TAC instruction object to find:
    - used_vars (USE): The set of variables on the RHS.
    - defined_var (DEF): The single variable on the LHS.
    """
    defined_var = None
    used_vars = set()

    # --- Handle Assignments and Expressions ---
    if isinstance(instruction, (CopyTAC, BinaryOpTAC, UnaryOpTAC)):
        defined_var = instruction.result

        # Identify USE variables (RHS operands)
        if isinstance(instruction, CopyTAC):
            if not is_constant_value(instruction.operand):
                used_vars.add(instruction.operand)
                
        elif isinstance(instruction, BinaryOpTAC):
            # Handles BinaryOpTAC (op1, op2)
            for operand in [instruction.operand1, instruction.operand2]:
                if operand is not None and not is_constant_value(operand):
                    used_vars.add(operand)
            
        elif isinstance(instruction, UnaryOpTAC):
            # Handles UnaryOpTAC (only operand)
            operand = instruction.operand
            if operand is not None and not is_constant_value(operand):
                used_vars.add(operand)

    # --- Handle Conditionals (IF_GOTO) ---
    elif isinstance(instruction, IfGotoTAC):
        condition_var = instruction.condition
        used_vars.add(condition_var)

    # --- Handle Returns ---
    elif isinstance(instruction, ReturnTAC) and instruction.result is not None:
        if not is_constant_value(instruction.result):
            used_vars.add(instruction.result)

    return used_vars, defined_var

#================
# Main DCE Function (Single Backward Pass)
#================
def dead_code_elimination(tac):
    """
    Applies Dead Code Elimination using a single backward pass for liveness analysis.
    Returns: (new_tac, changed)
    """
    initial_tac = list(tac)
    
    live_vars = set() 
    
    new_tac = [] 
    changed = False 

    # 1. Iterate Backwards through the TAC from last to first instr
    for instruction in reversed(initial_tac):
        
        used_vars, defined_var = _get_use_def(instruction)
        
        is_dead = False 

        # 2. Check for Dead Code
        if defined_var:
            if defined_var not in live_vars:
                if not _important_instr(instruction):
                    
                    is_dead = True
                    changed = True

        # 3. Update Liveness Set and Build New TAC
        if not is_dead:
            # --- Instruction is KEPT ---
            new_tac.append(instruction)
                        
            # a) KILL: If this instruction defines a variable, it is no longer live above this point.
            if defined_var:
                live_vars.discard(defined_var)
            
            # b) GEN/USE: Any variable used by this instruction must be live above this point.
            live_vars.update(used_vars)
            
    # 4. Finalize
    new_tac.reverse()
    
    return new_tac, changed

#notes
"""LHS - of the instruction is dead code so its removed from the live set before the this instruction
RHS - are live variables which are live before the instruction

If an instruction defines a variable that is not in the current set of live variables, that instruction is dead and can be removed.

block 1: main function = dead_code_eliminate(tac) - backward loop function
block 2: helper function = _get_use_def(instruction) - parses the string to find what variable is defined on the LHS and what is used on the RHS.
block 3: liveness and elimination loop(instruction) - a safety check to ensure we dont delete goto, if or return.
block 4: finalization

did the single backward pass approach

so it starts at the bottom of the code 
it then moves up one instruction at a time.
"""