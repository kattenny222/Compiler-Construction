# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
#This code was written with the help of Deepseek AI
#https://docs.python.org/3/library/re.html#writing-a-tokenizer

from typing import NamedTuple, Iterator
import re
import unittest
import os

class Token(NamedTuple):
    type: str
    value: str
    line: int
    column: int
    
# this scans a C source string and shows the token(type, value, line, column)
# the ordering is: comments, preprocessor, strings,
# chars, numbers, operators, punctuation, identifiers, 
# whitespace, newlines, mismatch
def tokenize_c_code(code: str) -> Iterator[Token]:
    """Tokenize C source code string."""
    
    # C keywords
    keywords = {
        'auto', 'break', 'case', 'char', 'const', 'continue', 'default', 'do',
        'double', 'else', 'enum', 'extern', 'float', 'for', 'goto', 'if',
        'int', 'long', 'register', 'return', 'short', 'signed', 'sizeof',
        'static', 'struct', 'switch', 'typedef', 'union', 'unsigned', 'void',
        'volatile', 'while'
    }
    
    # C operators and punctuation
    # Token specs (NAME, REGEX); combined into one named-group
    # regex. Order matters.
    token_specification = [
        # Comments (single-line and multi-line)
        ('COMMENT',     r'//.*|/\*[\s\S]*?\*/'),
        
        # Preprocessor directives
        # I didnt test for these in test_lexer.py will possibly fix later
        ('PREPROCESSOR', r'#\s*(include|define|ifdef|ifndef|endif|if|else|elif|pragma|error|warning)\b'),
        
        # String literals
        # tests double quotes and escape sequences
        ('STRING',      r'\"(\\.|[^"\\])*\"'),
        
        # Character literals
        # tests single quotes and escape sequences
        ('CHAR',        r'\'(\\.|[^\'\\])*\''),
        
        # Numbers (integers, floats, hex, octal)
        # Fixed regex to correctly match hex, octal, decimal, and floating-point numbers
        ('NUMBER',      r'\b(0[xX][0-9a-fA-F]+|\d+\.\d*|\.\d+|0[0-7]*|\d+)([uUlL]*|[fF])?\b'),
        
        # Operators
        # tests multi-char and single-char operators such as ++, --, +=, etc.
        ('OPERATOR',    r'[+\-*/%=&|^~!<>?:]{1,3}'),
        
        # Punctuation
        # tests parentheses, braces, brackets, semicolons, commas, and periods
        ('PUNCTUATION', r'[(){}\[\];.,]'),
        
        # Identifiers
        # tests variable and function names
        ('ID',          r'[a-zA-Z_][a-zA-Z_0-9]*'),
        
        # Whitespace (to skip)
        # tests spaces and tabs
        ('WHITESPACE',  r'[ \t]+'),
        
        # Newlines (for line tracking)
        # tests new line characters
        ('NEWLINE',     r'\n'),
        
        # Mismatch (any other character)
        # tests any unexpected characters
        ('MISMATCH',    r'.'),
    ]
    
    # Build the regex pattern
    # "tok_regex" is used to scan the entire string with re.finditer.
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification)
    
    # Line and column tracking
    line_num = 1
    line_start = 0
    
    # Iterate over every match in order. MULTILINE lets ^/$ behave per line
    for mo in re.finditer(tok_regex, code, re.MULTILINE):
        kind = mo.lastgroup
        value = mo.group()
        column = mo.start() - line_start
        
        # Handle different token types
        if kind == 'COMMENT':
            # Skip comments
            continue
            
        elif kind == 'WHITESPACE':
            # Skip whitespace
            continue
            
        elif kind == 'NEWLINE':
            # Update line tracking
            line_start = mo.end()
            line_num += 1
            continue
            
        elif kind == 'ID' and value in keywords:
            # Convert identifier to keyword if it matches
            kind = 'KEYWORD'
            
        elif kind == 'NUMBER':
            # Keep number as string, let parser handle conversion
            pass
            
        elif kind == 'STRING' or kind == 'CHAR':
            # Keep quotes and escapes intact; parser can interpret later
            pass
            
        elif kind == 'PREPROCESSOR':
            # Handle preprocessor directives
            pass
            
        elif kind == 'MISMATCH':
            raise RuntimeError(f'Unexpected character {value!r} at line {line_num}, column {column}')
        
        yield Token(kind, value, line_num, column)



#===========
# helper methods to shorten and clarify assertions
#===========
class Lexer_testers:
    @staticmethod
    def kinds(tokens):
        return [t.type for t in tokens]

    @staticmethod
    def values(tokens):
        return [t.value for t in tokens]

#===========
# Create tests folder and sample C file to verify file-based tokenization matches string-based tokenization
#===========
class TestLexer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tests_dir = "tests"
        os.makedirs(cls.tests_dir, exist_ok=True)
        cls.sample_path = os.path.join(cls.tests_dir, "sample_test_to_delete.c")
        cls.sample_code = (
            '#include <stdio.h>\n'
            'int main() {\n'
            '    // say hello\n'
            '    int x = 42;\n'
            '    char c = \'A\';\n'
            '    printf("hi\\n");\n'
            '    return 0;\n'
            '}\n'
        )
        with open(cls.sample_path, "w", encoding="utf-8") as f:
            f.write(cls.sample_code)
            
#===========
# actual tests
# checks to make sure things are tagged correctly
# shows that keyword recognition works
#===========
    def test_keywords_and_ids(self):
        keyword = list(tokenize_c_code("int x; return x;"))
        self.assertEqual(Lexer_testers.kinds(keyword),
                         ["KEYWORD","ID","PUNCTUATION",
                          "KEYWORD","ID","PUNCTUATION"]
                         )
        
        self.assertEqual(Lexer_testers.values(keyword),
                         ["int","x",";","return","x",";"]
                         )

#===========
# actual tests
# confirms the identifier patterns, including leading 
# underscore and mixed-case constants
#===========
    def test_identifiers(self):
        identifier = Lexer_testers.values(
            list(tokenize_c_code("int _p=0; _p += MAX_VALUE + var123;"))
            )
        for a in ["_p", "MAX_VALUE", "var123"]:
            self.assertIn(a, identifier)
        
#===========
# test cases for various number formats
# this section covers the number forms your regex supports
# including hex, octal, decimal, floats, and suffixes
#===========
    def test_numbers(self):
        nums = Lexer_testers.values(list(tokenize_c_code(
        "int a=0; int b=42U; int c=0xFF;"
        "int d=0777; float e=3.14f; double z=0.5;"
    )))
        for b in ["0", "42U", "0xFF", "0777", "3.14f", "0.5"]:
            self.assertIn(b, nums)
        
#===========
# test cases for strings and characters
# Checks that string and character literals preserve quotes and escapes.
#===========
    def test_strings_and_chars(self):
        string_char = r'''char c = 'A'; char* s = "hello\nworld"; 
                        char* q = "quote:\"";'''
        value = Lexer_testers.values(list(tokenize_c_code(string_char)))
        self.assertIn("'A'", value)
        self.assertIn('"hello\\nworld"', value)
        self.assertIn('"quote:\\""', value)

#===========
# test cases for operators and punctuation
# Checks correct recognition of operators and punctuation.
#===========
    def test_operators_and_punctuation(self):
        ops = Lexer_testers.values(list(tokenize_c_code(
            "x = y + 3; if(a==b){x++;} else {x-=2;}"))
                                   )
        for needed in ["=", "+", ";", "(", ")", "{", "}",
                       "==", "++", "-="]:
            self.assertIn(needed, ops)
            
#===========
# Test line and column tracking for specific token positions.
#===========
    def test_line_and_column_simple(self):
        token = list(tokenize_c_code("int x;\nreturn 0;"))
        column = {t.value: (t.line, t.column) for t in token}
        self.assertEqual(column["int"], (1, 0))
        self.assertEqual(column["x"], (1, 4))
        self.assertEqual(column["return"], (2, 0))
        self.assertEqual(column["0"], (2, 7))
        
        semis = [(t.line, t.column) for t in token if t.value == ";"]
        self.assertIn((1, 5), semis)  
        self.assertIn((2, 8), semis)  
        
#===========
# Feeds an illegal character and expects a runtime error 
# whose message mentions the unexpected char
#===========
    def test_invalid_character_raises(self):
        with self.assertRaises(RuntimeError) as ctx:
            list(tokenize_c_code("int x = 5; $"))
        self.assertIn("Unexpected character '$'", str(ctx.exception))
        
#===========
# this section makes sure that empty string is not considered as a token
# as wellas whitespaces and newlines
#===========
    def test_empty_and_whitespace_only(self):
        self.assertEqual(list(tokenize_c_code("")), [])
        self.assertEqual(list(tokenize_c_code(" \t\n ")), [])

#===========
# Compare token kinds and values from file-based and string-based tokenization for consistency
#===========
    def test_tokenize_c_file_entry_point(self):
        # Read the file content directly and tokenize it here, so we don't import compiler.py
        with open(self.sample_path, "r", encoding="utf-8") as f:
            file_code = f.read()

        entry = list(tokenize_c_code(file_code))
        point = list(tokenize_c_code(self.sample_code))
        self.assertEqual(Lexer_testers.kinds(entry), Lexer_testers.kinds(point))
        self.assertEqual(Lexer_testers.values(entry), Lexer_testers.values(point))
   
if __name__ == "__main__":
    unittest.main()

