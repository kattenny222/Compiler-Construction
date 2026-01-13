# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Areas of code written with AI assistance are flagged within the code below
#https://www.geeksforgeeks.org/compiler-design/constant-propagation-in-complier-design/


def constant_prop(tac):
    initial_tac = list(tac)
    constant_map = {}   # Create dictionary of variables holding constant values
    new_tac = []    # Create list to store new, optimized three address code instructions
    operators = ['+', '-', '*', '/', '<', '>', '==', '!=', '<=', '>=']    # Define simple arithmetic operators 

    for instruction in tac: # Iterate through all of the instructions in the three address code looking for assignments
        if "=" not in instruction:

        #############################################################################
        #       This section handles control flow instructions (IF statements)      #
        #############################################################################

            # Break up the assignment instruction
            instruction_parts = instruction.split() 

            if instruction_parts and instruction_parts[0].upper() == 'IF':  # The code in this if statement block were written with the assistance of DeepSeek AI
                # Process IF conditions by substituting constants in the condition
                try:
                    goto_index = instruction_parts.index('GOTO') 
                    condition_components = instruction_parts[1:goto_index]  # Get the condition 
                    
                    # Substitute variables with their constant values in the condition
                    substituted_condition = []
                    for component in condition_components:
                        if component in constant_map:
                            substituted_condition.append(str(constant_map[component]))
                        else:
                            substituted_condition.append(component)
                    
                    # Rebuild the IF instruction with propagated constants
                    new_condition = " ".join(substituted_condition)
                    label_part = " ".join(instruction_parts[goto_index:])
                    new_instruction = f"IF {new_condition} {label_part}"
                    new_tac.append(new_instruction)
                    
                except ValueError:
                    # If no GOTO found, keep original instruction
                    new_tac.append(instruction)

            else:
                new_tac.append(instruction)  
            continue

        #############################################################################
        #               This section handles assignment instructions                #
        #############################################################################


        variable, rhs = instruction.split("=", 1)
        variable = variable.strip()
        rhs = rhs.strip()
        new_rhs = rhs

        # Build new RHS by substituting variables with their constant values
        new_rhs_components = []
        components = rhs.split()

        for component in components:
            if component in operators:
                new_rhs_components.append(component)
                continue
            
            if component in constant_map:
                # Replace variable with its constant value
                new_rhs_components.append(constant_map[component])
            else:
                 # Keep original component if not a known constant
                new_rhs_components.append(component)

        new_rhs = " ".join(new_rhs_components)

        # Track if this variable now holds a simple constant value
        # (only single constants, not expressions)
        is_new_constant = is_constant_value(new_rhs) and len(new_rhs_components) == 1

        if is_new_constant:
            # Variable holds a new constant - add to tracking map
            constant_map[variable] = new_rhs
        elif variable in constant_map:
            # Variable no longer holds a constant - remove from tracking
            del constant_map[variable]

        # Add the optimized instruction to output
        new_instruction = f"{variable} = {new_rhs}"
        new_tac.append(new_instruction)

    # Return boolean to let optimization driver know if more iterations are needed
    if initial_tac == new_tac:
        changed = False
    else:
        changed = True

    return new_tac, changed


#####################################################
#               Supporting Functions                #
#####################################################

def is_constant_value(value):       
    """Check if a value is a constant (int, float, or char)"""
    # Check for integers
    if value.isdigit() or (value.startswith('-') and value[1:].isdigit()):
        return True
    
    # Check for floats
    try:
        float(value)
        return True
    except ValueError:
        pass
    
    # Check for character literals (single quotes)  -- This section of code written with the assistance of DeepSeek AI
    if (value.startswith("'") and value.endswith("'") and len(value) == 3) or \
       (value.startswith('"') and value.endswith('"') and len(value) == 3):
        return True
    
    return False
