# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# sources: https://www.geeksforgeeks.org/compiler-design/constant-folding/

from three_addr import TACInstruction, CopyTAC, BinaryOpTAC, UnaryOpTAC

from constant_prop import is_constant_value 

OPERATORS = ['+', '-', '*', '/', '<', '>', '==', '!=', '<=', '>=']

#================
# Main Constant Folding Function
#================
def constant_fold(tac):
    """
    Performs Constant Folding optimization on the list of TAC instruction objects.
    Returns: (new_tac, changed)
    """
    initial_tac = list(tac)
    new_tac = []
    changed = False 

    # 1. Iterate through instructions and apply folding
    for instruction in tac:
        
        if not isinstance(instruction, (CopyTAC, BinaryOpTAC, UnaryOpTAC)):
            new_tac.append(instruction)
            continue
        
        folded_result = _fold_expression(instruction)
        
        # 2. Append Folded Constant as New Assignment or Keep Original
        if folded_result is not None:
            variable = instruction.result 
            
            new_instruction = CopyTAC(variable, folded_result)
            
            new_tac.append(new_instruction)
            changed = True
        else:
            new_tac.append(instruction)

    #================
    # Final check is simplified as 'changed' is already set inside the loop
    #================
    return new_tac, changed

#================
#  Function: _fold_expression
#================
def _fold_expression(instruction: TACInstruction):
    """
    Attempts to evaluate a constant expression directly from the TAC object attributes.
    Returns the folded constant value as a string  or None.
    """
    result = None
    
    if isinstance(instruction, BinaryOpTAC):
        op1 = instruction.operand1
        op2 = instruction.operand2
        operator = instruction.operator

        if is_constant_value(op1) and is_constant_value(op2):
            try:
                left_num = float(op1)
                right_num = float(op2)

                if operator == '+': result = left_num + right_num
                elif operator == '-': result = left_num - right_num
                elif operator == '*': result = left_num * right_num
                elif operator == '/':
                    if right_num == 0: return None 
                    result = left_num / right_num
                elif operator == '<': result = 1 if left_num < right_num else 0
                elif operator == '>': result = 1 if left_num > right_num else 0
                elif operator == '==': result = 1 if left_num == right_num else 0
                elif operator == '!=': result = 1 if left_num != right_num else 0
                elif operator == '<=': result = 1 if left_num <= right_num else 0
                elif operator == '>=': result = 1 if left_num >= right_num else 0

            except ValueError:
                return None 

    elif isinstance(instruction, UnaryOpTAC):
        operator = instruction.operator
        op1 = instruction.operand

        if operator in ['+', '-'] and is_constant_value(op1):
            try:
                op_num = float(op1)
                result = op_num if operator == '+' else -op_num
            except ValueError:
                return None

    #================
    # Format and Return Result
    #================
    # this line was used with assistance from google gemini
    if result is not None:
        return str(int(result)) if result == int(result) else str(result)
        
    return None

