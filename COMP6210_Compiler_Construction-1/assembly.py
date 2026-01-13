# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
# This code was written with the help of Gemini
# https://flint.cs.yale.edu/cs421/papers/x86-asm/asm.html

# Formatting Convention: destination, source

class Assembly:
    def __repr__(self):
        return str(self)

class MovInstruction(Assembly):  
    def __init__(self, dest, src): 
        self.dest = dest    
        self.src = src
    def __str__(self):          
        return f"mov {self.dest}, {self.src}"
    
class PushInstruction(Assembly):
    def __init__(self, operand):
        self.operand = operand
    def __str__(self):
        return f"push {self.operand}"

class PopInstruction(Assembly):
    def __init__(self, operand):
        self.operand = operand
    def __str__(self):
        return f"pop {self.operand}"

class RetInstruction(Assembly):
    def __str__(self):
        return "ret"
        
class AddInstruction(Assembly):
    def __init__(self, dest, src):
        self.dest = dest
        self.src = src
    def __str__(self):
        return f"add {self.dest}, {self.src}"

class SubInstruction(Assembly):    
    def __init__(self, dest, src):
        self.dest = dest
        self.src = src
    def __str__(self):
        return f"sub {self.dest}, {self.src}"
    
class MulInstruction(Assembly):     
    def __init__(self, dest, src):
        self.dest = dest
        self.src = src
    def __str__(self):
        return f"imul {self.dest}, {self.src}"

class DivInstruction(Assembly):     
    def __init__(self, divisor):
        self.divisor = divisor
        # Division only uses a single explicit operand (the divisor)
    def __str__(self):
        return f"idiv {self.divisor}"

class Comment(Assembly):
    def __init__(self, text):
        self.text = text
    def __str__(self):
        return f"; {self.text}"

class Label(Assembly):
    def __init__(self, name):
        self.name = name
    def __str__(self):
        return f"{self.name}:" 
    
# Still having issues with generating assembly for control flow

class CmpInstruction(Assembly):     
    def __init__(self, op1, op2):
        self.op1 = op1
        self.op2 = op2
    def __str__(self):
        return f"cmp {self.op1}, {self.op2}"
    
class JmpInstruction(Assembly):     
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"jmp {self.target}"
    
class JeInstruction(Assembly): 	# Jump Equal (==)
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"je {self.target}"

class JneInstruction(Assembly): 	# Jump Not Equal (!=)
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"jne {self.target}"

class JlInstruction(Assembly): 	# Jump Less Than (<)
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"jl {self.target}"

class JgInstruction(Assembly): 	# Jump Greater Than (>)
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"jg {self.target}"

class JleInstruction(Assembly): 	# Jump Less Than or Equal (<=)
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"jle {self.target}"

class JgeInstruction(Assembly): 	# Jump Greater Than or Equal (>=)
    def __init__(self, target_label):
        self.target = target_label
    def __str__(self):
        return f"jge {self.target}"


