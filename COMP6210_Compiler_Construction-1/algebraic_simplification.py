# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025

 #================
# Utility: Parses a 3AC arithmetic instruction into its components or raises an error if format is invalid.
 #================
def parse_tac_arithmetic(instr):
   
    parts = instr.split()
    if len(parts) == 5 and parts[1] == '=':
        return parts[0], parts[2], parts[3], parts[4]
    raise ValueError("Not a correct TAC arithmetic instruction format.")

 #================
# Initializes output list and change flag, then iterates through instructions to apply algebraic simplifications.
 #================
def algebraic_simplify(tac):
   
    new_tac = []
    changed = False

    for instr in tac:
        simplified = False 

    #================
    # Try to parse and simplify the instruction; skip if not a valid arithmetic operation.
    #================
        try:
            # Step 1: Attempt to parse the instruction
            result, arg1, op, arg2 = parse_tac_arithmetic(instr)
            
            # Use .strip() right after parsing to ensure comparison is clean
            arg1_s = arg1.strip()
            arg2_s = arg2.strip()
    #================
    # Checks for algebraic simplifications: addition/subtraction with zero, multiplication/division by one.
    #================
            if op == '+':
                # x + 0 -> x  OR  0 + x -> x
                if arg1_s == '0':
                    new_tac.append(f"{result} = {arg2_s}")
                    simplified = True
                elif arg2_s == '0':
                    new_tac.append(f"{result} = {arg1_s}")
                    simplified = True
            
            elif op == '-':
                # 0 - x -> -x
                if arg1_s == '0':
                    new_tac.append(f"{result} = -{arg2_s}")
                    simplified = True
                # x - 0 -> x
                elif arg2_s == '0':
                    new_tac.append(f"{result} = {arg1_s}") 
                    simplified = True
            
            elif op in ['*', '/']:
                # x * 1 -> x  OR  1 * x -> x  OR  x / 1 -> x
                if op == '*' and arg1_s == '1': # 1 * x -> x
                    new_tac.append(f"{result} = {arg2_s}")
                    simplified = True
                elif op == '*' and arg2_s == '1': # x * 1 -> x
                    new_tac.append(f"{result} = {arg1_s}")
                    simplified = True
                elif op == '/' and arg2_s == '1': # x / 1 -> x
                    new_tac.append(f"{result} = {arg1_s}")
                    simplified = True

    #================
    # Check for multiplication by 0 (result = 0) or by 2 (result = x + x) if not already simplified.
    #================
            if not simplified and op == '*' and (arg1_s == '0' or arg2_s == '0'):
                # x * 0 or 0 * x both become 0
                new_tac.append(f"{result} = 0")
                simplified = True

            if not simplified and op == '*' and (arg1_s == '2' or arg2_s == '2'):
                # x * 2 becomes x + x 
                base_arg = arg2_s if arg1_s == '2' else arg1_s
                new_tac.append(f"{result} = {base_arg} + {base_arg}")
                simplified = True

        except ValueError:
        # Parsing failed (not an arithmetic op, or doesn't fit the pattern)
            pass
        
 #================
# If simplified, mark changed; otherwise, keep the original instruction.
 #================
        # Keep the original instruction if no simplification was applied
        if simplified:
            changed = True
        else:
            new_tac.append(instr)
            
    return new_tac, changed