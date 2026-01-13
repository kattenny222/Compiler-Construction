# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
#This code was written with the help of Deepseek AI

from typing import List, Optional, Union
from lexer import *
from symbol_table import SymbolTable


###############
# AST CLASSES #
###############

class ASTNode:
    """Base AST node class - all other nodes inherit from this"""
    pass

class ProgramNode(ASTNode):    
    def __init__(self, statements): 
        self.type = 'PROGRAM'
        self.statements = statements  
    
    def __repr__(self):
        stmts = ', '.join(repr(stmt) for stmt in self.statements)
        return f"Program([{stmts}])"

class DeclarationNode(ASTNode):
    def __init__(self, data_type, variable_name):
        self.data_type = data_type  # 'int', 'char', 'float'
        self.variable_name = variable_name
        
    def __repr__(self):
        return f"DeclarationNode({self.data_type} {self.variable_name})"

class FunctionNode:
    def __init__(self, return_type, name, parameters, body):
        self.return_type = return_type
        self.name = name
        self.parameters = parameters  # Empty for now
        self.body = body  # This will be a CompoundStatementNode
        
    def __repr__(self):
        return f"FunctionNode({self.return_type} {self.name}(), body={self.body})"

class CompoundStatementNode(ASTNode):
    def __init__(self, statements):
        self.type = 'COMPOUND_STATEMENT'
        self.statements = statements  
    
    def __repr__(self):
        stmts = ', '.join(repr(stmt) for stmt in self.statements)
        return f"Compound([{stmts}])"

class IfStatementNode(ASTNode):
    def __init__(self, condition, then_branch, else_branch=None):
        self.type = 'IF_STATEMENT'
        self.condition = condition      # Expression node
        self.then_branch = then_branch  # Statement node  
        self.else_branch = else_branch  # Statement node (optional)
    
    def __repr__(self):
        if self.else_branch:
            return f"If({repr(self.condition)}, {repr(self.then_branch)}, Else({repr(self.else_branch)}))"
        else:
            return f"If({repr(self.condition)}, {repr(self.then_branch)})"

class WhileStatementNode(ASTNode):
    def __init__(self, condition, body):
        self.type = 'WHILE_STATEMENT'
        self.condition = condition  # Expression node
        self.body = body           # Statement node
    
    def __repr__(self):
        return f"While({repr(self.condition)}, {repr(self.body)})"
    
class ForStatementNode(ASTNode):                # This class node written with the assistance of DeepSeek AI
    def __init__(self, init, condition, increment, body):
        self.type = 'FOR_STATEMENT'
        self.init = init           # Expression statement (f = 0;)
        self.condition = condition # Expression statement (f < 5;)  
        self.increment = increment # Expression (f = f + 1)
        self.body = body           # Statement node
    
    def __repr__(self):
        return f"For({repr(self.init)}, {repr(self.condition)}, {repr(self.increment)}, {repr(self.body)})"

class ReturnStatementNode(ASTNode):
    def __init__(self, expression=None):
        self.type = 'RETURN_STATEMENT'
        self.expression = expression  # Expression node (optional)
    
    def __repr__(self):
        if self.expression:
            return f"Return({repr(self.expression)})"
        else:
            return "Return()"

class AssignmentNode(ASTNode):
    def __init__(self, variable: str, value: ASTNode):
        self.type = 'ASSIGNMENT'
        self.variable = variable
        self.value = value
    
    def __repr__(self):
        return f"Assign({self.variable} = {repr(self.value)})"  

class BinaryOpNode(ASTNode):
    def __init__(self, operator: str, left: ASTNode, right: ASTNode):
        self.type = 'BINARY_OP'
        self.operator = operator
        self.left = left
        self.right = right
    
    def __repr__(self):
        return f"Op({self.operator}, {repr(self.left)}, {repr(self.right)})" 

class UnaryOpNode(ASTNode):
    def __init__(self, operator, operand):
        self.operator = operator
        self.operand = operand
        
    def __repr__(self):
        return f"UnaryOp({self.operator}, {repr(self.operand)})"

class VariableNode(ASTNode):
    def __init__(self, name: str):
        self.type = 'VARIABLE'
        self.name = name
    
    def __repr__(self):
        return f"Variable({self.name})"

class IntegerNode(ASTNode):
    def __init__(self, value: int):
        self.type = 'INTEGER'
        self.value = value
    
    def __repr__(self):
        return f"Integer({self.value})"

class FloatNode(ASTNode):
    def __init__(self, value: float):
        self.type = 'FLOAT'
        self.value = value
    
    def __repr__(self):
        return f"Float({self.value})"
    
class CharNode(ASTNode):
    def __init__(self, value):
        # value is the raw string like "'x'", "'\\n'", etc.
        self.value = value
        
    def __repr__(self):
        return f"CharNode({self.value})"
    
####################
# PARSER FUNCTIONS #
####################

class Parser:

    def __init__(self, tokens: List[Token], symtab: Optional[SymbolTable] = None):
        self.tokens = tokens
        self.tokens.append(Token('EOF', '', 0, 0))  # Add EOF marker
        self.pos = 0
        self.current_token = self.tokens[0]
        self.data_types = ['INT', 'FLOAT', 'CHAR']  # Supported data types
        # Initialize symbol table
        self.symtab = symtab if symtab is not None else SymbolTable()
        self.current_function = None
    
    def error(self, message: str):
        raise SyntaxError(f"{message} at line {self.current_token.line}")
    
    def eat(self, expected_type: str, expected_value: str = None) -> Token:
        """Consume a token of the expected type (and optionally value)"""
        if not self.current_token:
            self.error(f"Expected {expected_type} but found end of input")
        
        if self.current_token.type != expected_type:
            self.error(f"Expected {expected_type} but found {self.current_token.type}")
        
        if expected_value and self.current_token.value != expected_value:
            self.error(f"Expected {expected_value} but found {self.current_token.value}")
        
        token = self.current_token
        self.advance()
        return token
        
    def advance(self):
        """Move to the next token"""
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None
    
    def peek(self) -> Optional[Token]:
        """Look at next token without consuming it"""
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return None
    
    def parse_program(self):
        """program ::= (declaration | statement)* EOF"""
        statements = [] 
        while self.current_token and self.current_token.type != 'EOF':
            # Try to parse as declaration first, then as statement
            if (self.current_token.type == 'KEYWORD' and 
                self.current_token.value in ['int', 'float', 'char', 'void']): 
                statement_node = self.parse_declaration()
            else:
                statement_node = self.parse_statement()
                
            # Filter out None nodes
            if statement_node is not None:
                statements.append(statement_node)
                    
        self.eat('EOF')
        return ProgramNode(statements)

    def parse_declaration(self):
        """Parse variable declaration OR function definition"""
        # Parse type keyword (int, char, float, void)
        type_tok = self.eat('KEYWORD')  
        data_type = type_tok.value

        # Parse variable/function name
        var_name_tok = self.eat('ID')
        var_name = var_name_tok.value

        # Check if this is a function (next token is '(' instead of ';')
        if self.current_token and self.current_token.value == '(':
            # This is a function - SET CURRENT FUNCTION
            self.current_function = data_type  # 'int', 'void', etc.
            # Parse function parameters
            self.eat('PUNCTUATION', '(')
            self.eat('PUNCTUATION', ')')
            
            self.symtab.add_symbol(
            name=var_name,
            symbol_type='func',
            data_type=data_type,
            line=var_name_tok.line
            )
            self.symtab.enter_scope(var_name)
            # Parse function body (compound statement)
            body = self.parse_compound_statement()

            self.symtab.exit_scope() 
            # CLEAR CURRENT FUNCTION when done
            self.current_function = None

            return FunctionNode(data_type, var_name, [], body)
            # Record function in symbol table 
        self.eat('PUNCTUATION', ';')     

        self.symtab.add_symbol(
            name=var_name,
            symbol_type='var',
            data_type=data_type,
            line=var_name_tok.line
        )
        
        return DeclarationNode(data_type, var_name)

    def parse_statement(self) -> ASTNode:
        """Handle ALL statements that are NOT declarations"""
        # Check if this is a declaration (inside function bodies too!)
        if (self.current_token.type == 'KEYWORD' and 
            self.current_token.value in ['int', 'float', 'char']):
            # --- Process the declaration for Symbol Table, but return None for AST ---
            self.parse_declaration() # Consumes the declaration, adds to symbol table
            return None
        
        if self.current_token.value == 'if':
            return self.parse_selection_statement()
        elif self.current_token.value == 'while' or self.current_token.value == 'for':
            return self.parse_iteration_statement()
        elif self.current_token.value == 'return':
            return self.parse_return_statement()
        elif self.current_token.value == '{':
            return self.parse_compound_statement()
        else:
            # Expression statements (assignments, function calls, etc.)
            expr = self.parse_expression()
            if self.current_token and self.current_token.value == ';':
                self.eat('PUNCTUATION', ';')
            return expr
    
    def parse_selection_statement(self):
        """selection_statement ::= 'if' '(' expression ')' statement ('else' statement)"""
        self.eat('KEYWORD', 'if')
        self.eat('PUNCTUATION', '(')
        condition = self.parse_expression()
        self.eat('PUNCTUATION', ')')
        then_branch = self.parse_statement()
        
        else_branch = None
        if self.current_token and self.current_token.value == 'else':
            self.eat('KEYWORD', 'else')
            else_branch = self.parse_statement()
        
        return IfStatementNode(condition, then_branch, else_branch)  

    def parse_iteration_statement(self):
        """iteration_statement ::= 'while' '(' expression ')' statement
                                | 'for' '(' expression? ';' expression? ';' expression? ')' statement"""
        
        if self.current_token.value == 'while':
            self.eat('KEYWORD', 'while')
            self.eat('PUNCTUATION', '(')
            condition = self.parse_expression()
            self.eat('PUNCTUATION', ')')
            body = self.parse_statement()
            return WhileStatementNode(condition, body)
        
        elif self.current_token.value == 'for':     # Added the logic for 'for loops' with assistance from DeepSeek AI
            self.eat('KEYWORD', 'for')
            self.eat('PUNCTUATION', '(')
            
            # Parse initialization (optional)
            init = None
            if self.current_token.value != ';':
                init = self.parse_expression()
            self.eat('PUNCTUATION', ';')
            
            # Parse condition (optional)  
            condition = None
            if self.current_token.value != ';':
                condition = self.parse_expression()
            self.eat('PUNCTUATION', ';')
            
            # Parse increment (optional)
            increment = None
            if self.current_token.value != ')':
                increment = self.parse_expression()
            self.eat('PUNCTUATION', ')')
            
            body = self.parse_statement()
            return ForStatementNode(init, condition, increment, body)

    def parse_return_statement(self):
        self.eat('KEYWORD', 'return')
        
        if self.current_token and self.current_token.value == ';':
            expr = None
        else:
            expr = self.parse_expression()
        
        self.eat('PUNCTUATION', ';')
        
        if self.current_function == 'void' and expr is not None:
            self.error("Void function cannot return a value")
        elif self.current_function != 'void' and expr is None:
            self.error("Non-void function must return a value")
        
        return ReturnStatementNode(expr)

    def parse_compound_statement(self):
            """compound_statement ::= '{' statement* '}'"""
            self.eat('PUNCTUATION', '{')
            statements = []
            while self.current_token and self.current_token.value != '}':
                # --- Store the result of parse_statement in a temp variable ---
                stmt = self.parse_statement() 
                
                # --- Only append if the statement is not None (i.e., not a DeclarationNode) ---
                if stmt is not None:
                    statements.append(stmt)
                    
            self.eat('PUNCTUATION', '}')
            return CompoundStatementNode(statements)

    def parse_expression(self):
        """expression ::= logical_expression ('=' expression)?"""
        left = self.parse_logical_expression()

        if self.current_token and self.current_token.type == 'OPERATOR' and self.current_token.value == '=':
            self.eat('OPERATOR', '=')
            right = self.parse_expression()

            # Left side must be a variable node
            if not isinstance(left, VariableNode):
                self.error("Left side of assignment must be a variable")

            var_name = left.name

            # Checks variable is declared
            if self.symtab.find_symbol(var_name) is None:
                self.error(f"Assignment to undeclared variable '{var_name}'")

            literal = self.literal_value(right)
            # If right side is a literal, update symbol table value
            self.symtab.update_symbol_value(var_name, literal)

            return AssignmentNode(var_name, right)

        return left

    def parse_logical_expression(self):
        """logical_expression ::= relational_expression (('==' | '!=') relational_expression)*"""
        node = self.parse_relational_expression()
        
        while (self.current_token and 
            self.current_token.type == 'OPERATOR' and 
            self.current_token.value in ['==', '!=']):
            operator = self.current_token.value
            self.eat('OPERATOR')
            right = self.parse_relational_expression()
            node = BinaryOpNode(operator, node, right)
        
        return node

    def parse_relational_expression(self):
        """relational_expression ::= additive_expression (('<' | '>') additive_expression)*"""
        node = self.parse_additive_expression()
        
        while (self.current_token and 
            self.current_token.type == 'OPERATOR' and 
            self.current_token.value in ['<', '>']):
            operator = self.current_token.value
            self.eat('OPERATOR')
            right = self.parse_additive_expression()
            node = BinaryOpNode(operator, node, right)
        
        return node

    def parse_additive_expression(self):
        """additive_expression ::= multiplicative_expression (('+' | '-') multiplicative_expression)*"""
        node = self.parse_multiplicative_expression()
        
        while (self.current_token and 
            self.current_token.type == 'OPERATOR' and 
            self.current_token.value in ['+', '-']):
            operator = self.current_token.value
            self.eat('OPERATOR')
            right = self.parse_multiplicative_expression()
            node = BinaryOpNode(operator, node, right)
        
        return node

    def parse_multiplicative_expression(self):
        """multiplicative_expression ::= unary_expression (('*' | '/') unary_expression)*"""
        node = self.parse_unary_expression()
        
        while (self.current_token and 
            self.current_token.type == 'OPERATOR' and 
            self.current_token.value in ['*', '/']):
            operator = self.current_token.value
            self.eat('OPERATOR')
            right = self.parse_unary_expression()
            node = BinaryOpNode(operator, node, right)
        
        return node

    def parse_unary_expression(self):
        """unary_expression ::= ('+' | '-' | '!')? primary_expression"""
        if (self.current_token and 
            self.current_token.type == 'OPERATOR' and 
            self.current_token.value in ['+', '-', '!']):
            operator = self.current_token.value
            self.eat('OPERATOR')
            operand = self.parse_primary_expression()
            return UnaryOpNode(operator, operand)
        else:
            return self.parse_primary_expression()

    def parse_primary_expression(self):
        """primary_expression ::= identifier | integer_constant | char_constant | '(' expression ')'"""
        if self.current_token.type == 'ID':
            ident_tok = self.eat('ID')
            name = ident_tok.value

            # Lookahead to see if this is an assignment
            next_tok = self.peek()
            if not (next_tok and next_tok.type == 'OPERATOR' and next_tok.value == '='):
                # Only check for declaration if not part of an assignment
                if self.symtab.find_symbol(name) is None:
                    self.error(f"Use of undeclared variable '{name}'")

            return VariableNode(name)

        elif self.current_token.type == 'NUMBER':
            num_tok = self.eat('NUMBER')
            # Decide int vs float by presence of '.'
            if '.' in num_tok.value:
                return FloatNode(float(num_tok.value))
            else:
                return IntegerNode(int(num_tok.value))

        elif self.current_token.type == 'CHAR':  
            char_tok = self.eat('CHAR')
            return CharNode(char_tok.value)

        elif self.current_token.value == '(':
            self.eat('PUNCTUATION', '(')
            expr = self.parse_expression()
            self.eat('PUNCTUATION', ')')
            return expr

        else:
            self.error(f"Unexpected token in primary expression: {self.current_token}")

    def literal_value(self, node):
        """
        Return a plain Python value for obvious literals; else None.
        """
        if isinstance(node, IntegerNode):
            return node.value
        if isinstance(node, FloatNode):
            return node.value
        return None

##################
# TEST FUNCTIONS #
##################

def test_comprehensive_parser():
    """Comprehensive parser tests with valid, well-formed code"""
    print("=== COMPREHENSIVE PARSER TESTS ===")
    
    test_cases = [
        # Basic declarations
        ("int x;", "Integer declaration"),
        ("char c;", "Character declaration"), 
        ("float f;", "Float declaration"),
        
        # Function definitions (NEW TESTS)
        ("int main() { return 0; }", "Simple main function"),
        ("void func() { int x; x = 5; }", "Void function with body"),
        ("char getChar() { return 'A'; }", "Char return function"),
    ]
    
    for i, (test_code, description) in enumerate(test_cases):
        print(f"\nTest {i+1}: {description}")
        print(f"Code: '{test_code}'")
        
        tokens = list(tokenize_c_code(test_code))
        
        parser = Parser(tokens)
        try:
            result = parser.parse_program()
            print(f"SUCCESS: Parsed {len(result.statements)} statements")
            for j, stmt in enumerate(result.statements):
                stmt_type = type(stmt).__name__
                if stmt_type == 'FunctionNode':
                    print(f"  Statement {j}: {stmt_type}({stmt.return_type} {stmt.name}())")
                else:
                    print(f"  Statement {j}: {stmt_type} - {stmt}")
                    
        except Exception as e:
            print(f"ERROR: {e}")
    
    print("\nCOMPREHENSIVE TESTS COMPLETED")

if __name__ == "__main__":
   
    test_comprehensive_parser()