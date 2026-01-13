# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
#This code was written with the help of Gemini
#also geeks for geeks: https://www.geeksforgeeks.org/compiler-design/constant-folding/

from three_addr import *

class TACGenerator:
    """
    Generates Three-Address Code (TAC) from an Abstract Syntax Tree (AST).
    Manages temporary variable and label counters.
    """
    
    def __init__(self):
        # List to store TAC instruction objects
        self.instructions = [] 
        # Counter for intermediate values (t1, t2, etc.)
        self.temp_counter = 0  
        # Counter for jump targets (L1, L2, etc.)
        self.label_counter = 0 

    # --- Helper Methods for Counters ---
    
    def new_temp(self):
        """Generates a new unique temporary variable name."""
        self.temp_counter += 1
        return f"t{self.temp_counter}"
    
    def new_label(self):
        """Generates a new unique label name for jump targets."""
        self.label_counter += 1
        return f"L{self.label_counter}"
        
    def reset_label_counter(self):
        """Resets the label counter for a new scope (e.g., function)."""
        self.label_counter = 0

    # --- Expression Processing ---
    
    def process_expression(self, expr):
        """
        Processes expression nodes and returns the result as a temporary 
        variable name or a literal value.
        """
        expr_type = type(expr).__name__

        # 1. Variable and Literal Nodes (Return result directly)
        if expr_type == 'VariableNode':
            return expr.name
        elif expr_type in ['IntegerNode', 'FloatNode']:
            # Returns the value as a string literal
            return str(expr.value) 
        elif expr_type == 'CharNode':
            # Handle CharNode value extraction (as in original code)
            char_value = expr.value
            if char_value.startswith("'") and char_value.endswith("'"):
                char_value = char_value[1:-1]
            return f"'{char_value}'"
            
        # 2. Binary Operation Node
        elif expr_type == 'BinaryOpNode':
            # Process operands recursively
            left = self.process_expression(expr.left)
            right = self.process_expression(expr.right)
            
            # Generate TAC: t = left op right (using BinaryOpTAC object)
            temp = self.new_temp()
            self.instructions.append(BinaryOpTAC(temp, left, expr.operator, right))
            return temp
        
        # 3. Unary Operation Node
        elif expr_type == 'UnaryOpNode':
            operand = self.process_expression(expr.operand)
            
            # Generate TAC: t = op operand (using UnaryOpTAC object)
            temp = self.new_temp()
            self.instructions.append(UnaryOpTAC(temp, expr.operator, operand))
            return temp
            
        return None 

    # --- Statement Processing ---
    
    def process_statement(self, stmt):
        """
        Processes statement nodes and generates TAC instruction objects.
        """
        stmt_type = type(stmt).__name__
        
        # 1. AssignmentNode: var = expr
        if stmt_type == 'AssignmentNode':
            value = self.process_expression(stmt.value)
            # Generate TAC: var = value (using CopyTAC object)
            self.instructions.append(CopyTAC(stmt.variable, value))
            
        # 2. IfStatementNode
        elif stmt_type == 'IfStatementNode':
            L_then = self.new_label()
            L_else = self.new_label()
            L_end = self.new_label()
            
            # Process condition
            cond = self.process_expression(stmt.condition)
            
            self.instructions.append(IfGotoTAC(cond, L_then))
            self.instructions.append(GotoTAC(L_else))
            self.instructions.append(LabelTAC(L_then))
            
            # Process then branch
            self.process_statement(stmt.then_branch)
            self.instructions.append(GotoTAC(L_end))
            self.instructions.append(LabelTAC(L_else))
            
            # Process else branch if it exists
            if stmt.else_branch:
                self.process_statement(stmt.else_branch)
                
            self.instructions.append(LabelTAC(L_end))
            
        # 3. WhileStatementNode
        elif stmt_type == 'WhileStatementNode':
            L_start = self.new_label()
            L_body = self.new_label()
            L_end = self.new_label()
            
            self.instructions.append(LabelTAC(L_start))
            
            # Process condition
            cond = self.process_expression(stmt.condition)
            self.instructions.append(IfGotoTAC(cond, L_body))
            self.instructions.append(GotoTAC(L_end))
            self.instructions.append(LabelTAC(L_body))
            
            # Process loop body
            self.process_statement(stmt.body)
            self.instructions.append(GotoTAC(L_start))
            self.instructions.append(LabelTAC(L_end))

        # 4. ForStatementNode
        elif stmt_type == 'ForStatementNode':
            L_start = self.new_label()
            L_body = self.new_label()
            L_end = self.new_label()
            
            # Process initialization
            if stmt.init:
                self.process_statement(stmt.init)
            
            self.instructions.append(LabelTAC(L_start))
            
            # Process condition
            if stmt.condition:
                cond = self.process_expression(stmt.condition)
                self.instructions.append(IfGotoTAC(cond, L_body))
                self.instructions.append(GotoTAC(L_end))
            else:
                self.instructions.append(GotoTAC(L_body))
            
            self.instructions.append(LabelTAC(L_body))
            
            # Process loop body
            self.process_statement(stmt.body)
            
            # Process increment
            if stmt.increment:
                self.process_statement(stmt.increment)
            
            self.instructions.append(GotoTAC(L_start))
            self.instructions.append(LabelTAC(L_end))
            
        # 5. ReturnStatementNode
        elif stmt_type == 'ReturnStatementNode':
            value = None
            if stmt.expression:
                value = self.process_expression(stmt.expression)
            self.instructions.append(ReturnTAC(value))
            
        # 6. CompoundStatementNode (Block of statements)
        elif stmt_type == 'CompoundStatementNode':
            for nested_stmt in stmt.statements:
                self.process_statement(nested_stmt)
                
        # 7. FunctionNode
        elif stmt_type == 'FunctionNode':
            self.reset_label_counter() # Reset labels for local function scope
            # Function label format: _functionName:
            self.instructions.append(LabelTAC(f"_{stmt.name}"))
            
            # Process function body
            if stmt.body:
                self.process_statement(stmt.body)

    # --- Main Entry Point ---
    
    def generate(self, ast):
        """Processes the AST's top-level statements and returns TAC instruction objects."""
        # Reset state for a new compilation run
        self.instructions = [] 
        self.temp_counter = 0
        self.label_counter = 0
        
        if hasattr(ast, 'statements'):
            for stmt in ast.statements:
                self.process_statement(stmt)
                
        return self.instructions

# --- Interface Wrapper for Compatibility ---

def generate_tac(ast):
    """
    Original function signature wrapper.
    Creates an instance of TACGenerator and calls its generate method.
    """
    generator = TACGenerator()
    return generator.generate(ast)