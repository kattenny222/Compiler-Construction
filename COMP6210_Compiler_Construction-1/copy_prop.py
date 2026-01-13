# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# sources: https://www.geeksforgeeks.org/compiler-design/copy-propagation/

 #================
 # Imports is_constant_value to avoid propagating copies of constant values during optimization.
 #================
from three_addr import CopyTAC, BinaryOpTAC, UnaryOpTAC, IfGotoTAC, ReturnTAC, GotoTAC

from constant_prop import is_constant_value

#================
# Initializes copy_map, new_tac, and operators for copy propagation optimization within basic blocks.
#================
def copy_prop(tac):
    """Applies copy propagation optimization within basic blocks."""
    
    initial_tac = list(tac)
    
    copy_map = {} 
    new_tac = []
    
    changed = False

    #================
    # Iterate through instructions, applying copy propagation
    #================
    for instruction in tac:
        
        # --- CONTROL FLOW INSTRUCTIONS (Jump/Return/Label) ---
        if isinstance(instruction, (GotoTAC, ReturnTAC)):
            new_tac.append(instruction)
            copy_map = {}
            continue

        # --- TEST 1: IfGotoTAC (Propagating copies in IF conditions) ---
        if isinstance(instruction, IfGotoTAC):
            condition_var = instruction.condition
            
            propagated_condition = copy_map.get(condition_var, condition_var)
            
            if propagated_condition != condition_var:
                new_instruction = IfGotoTAC(propagated_condition, instruction.target)
                new_tac.append(new_instruction)
                changed = True
            else:
                new_tac.append(instruction)
            
            copy_map = {} 
            continue
        
        # --- TEST 2: Assignment/Expression Instructions ---
        if not isinstance(instruction, (CopyTAC, BinaryOpTAC, UnaryOpTAC)):
             new_tac.append(instruction)
             continue

        #================
        # Parses assignments and substitutes RHS variables using copy_map for copy propagation.
        #================
        variable = instruction.result 
        
        new_instruction = None
        
        if isinstance(instruction, CopyTAC):
            operand = instruction.operand
            propagated_operand = copy_map.get(operand, operand)
            
            new_instruction = CopyTAC(variable, propagated_operand)
            
        elif isinstance(instruction, BinaryOpTAC):
            op1 = instruction.operand1
            op2 = instruction.operand2
            
            propagated_op1 = copy_map.get(op1, op1)
            propagated_op2 = copy_map.get(op2, op2)
            
            new_instruction = BinaryOpTAC(
                variable, 
                propagated_op1, 
                instruction.operator, 
                propagated_op2
            )
            
        elif isinstance(instruction, UnaryOpTAC):
            operand = instruction.operand
            propagated_operand = copy_map.get(operand, operand)
            
            new_instruction = UnaryOpTAC(
                variable, 
                instruction.operator, 
                propagated_operand
            )
            
        if str(new_instruction) != str(instruction):
            changed = True

        #================
        # Checks if RHS is a simple variable copy to update copy_map; otherwise, kills affected mappings.
        #================
        
        if isinstance(new_instruction, CopyTAC) and not is_constant_value(new_instruction.operand):
            
            source_var = new_instruction.operand
            
            copy_map[variable] = source_var
            
        else:
            
            # 1. Kill the LHS: The variable is redefined, so any copy mapping it defined is invalid.
            if variable in copy_map:
                del copy_map[variable]
            
            # 2. Kill the RHS: Find and remove any entry where this variable was the source.
            keys_to_delete = [k for k, v in copy_map.items() if v == variable]
            for k in keys_to_delete:
                del copy_map[k]

        new_tac.append(new_instruction)

    #================
    # Finalize and return result
    #================
    return new_tac, changed