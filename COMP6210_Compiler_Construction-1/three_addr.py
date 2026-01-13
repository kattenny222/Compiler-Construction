# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
#This code was written with the help of chatgpt
#also geeks for geeks: https://www.geeksforgeeks.org/compiler-design/constant-folding/



# three_addr.py

class TACInstruction:
    """
    Base class for all Three-Address Code instructions.
    Provides a common structure for an operation code (op).
    """
    def __init__(self, operation):
        # Stores the general type of operation (e.g., 'COPY', 'BIN_OP')
        self.op = operation
        
    def __str__(self):
        # Subclasses will override this for specific TAC format output
        return f"[{self.op}]" 

# --- Expression-Related TAC Instructions ---

class CopyTAC(TACInstruction):
    """Represents an assignment: result = operand."""
    def __init__(self, result, operand):
        super().__init__('COPY')
        self.result = result     # The target variable name
        self.operand = operand   # The source value, variable, or temporary

    def __str__(self):
        return f"{self.result} = {self.operand}"

class BinaryOpTAC(TACInstruction):
    """Represents an arithmetic/relational op: result = operand1 op operand2."""
    def __init__(self, result, operand1, operator, operand2):
        super().__init__('BIN_OP')
        self.result = result       # The temporary variable 'tX'
        self.operand1 = operand1   
        self.operator = operator   # e.g., '+', '-', '<', '=='
        self.operand2 = operand2   

    def __str__(self):
        return f"{self.result} = {self.operand1} {self.operator} {self.operand2}"

class UnaryOpTAC(TACInstruction):
    """Represents a unary operation: result = op operand."""
    def __init__(self, result, operator, operand):
        super().__init__('UNARY_OP')
        self.result = result       # The temporary variable 'tX'
        self.operator = operator   # e.g., '-', '!'
        self.operand = operand     

    def __str__(self):
        return f"{self.result} = {self.operator}{self.operand}"

# --- Control Flow TAC Instructions ---

class LabelTAC(TACInstruction):
    """Represents a jump target label."""
    def __init__(self, label):
        super().__init__('LABEL')
        self.label = label # e.g., 'L1', '_main'

    def __str__(self):
        return f"{self.label}:"
        
class GotoTAC(TACInstruction):
    """Represents an unconditional jump."""
    def __init__(self, target_label):
        super().__init__('GOTO')
        self.target = target_label 

    def __str__(self):
        return f"GOTO {self.target}"

class IfGotoTAC(TACInstruction):
    """Represents a conditional jump: IF condition GOTO label."""
    def __init__(self, condition_var, target_label):
        super().__init__('IF_GOTO')
        self.condition = condition_var # A temporary variable 'tX' holding a boolean result
        self.target = target_label     

    def __str__(self):
        return f"IF {self.condition} GOTO {self.target}"

# --- Function/Procedure TAC Instructions ---

class ReturnTAC(TACInstruction):
    """Represents a function return."""
    def __init__(self, result=None):
        super().__init__('RETURN')
        self.result = result # Value/temp to return (optional)

    def __str__(self):
        if self.result is not None:
            return f"RETURN {self.result}"
        return "RETURN"

 