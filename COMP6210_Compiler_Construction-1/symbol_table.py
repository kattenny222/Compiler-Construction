# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
#This code was written with the help of chatgpt
#also geeks for geeks: https://www.geeksforgeeks.org/compiler-design/symbol-table-compiler/
#and stack overflow: 
#and stack overflow: https://stackoverflow.com/questions/11628278/understanding-symbol-tables-through-python


from typing import Dict, List, Optional, Any


#================
# Symbol represents a variable or function with type, data type, line, and value info.
#================
class Symbol:
    """Represents a single symbol in the symbol table."""

    # Define the map for type sizes 
    TYPE_SIZES = {
            'int': 4, 
            'float': 4, 
            'char': 1, 
            'void': 0 # For function return types
        }

    def __init__(self, name: str, symbol_type: str, data_type: str, 
                 line: int = 0, value: Any = None):
        self.name = name
        self.symbol_type = symbol_type  # labels them as 'variable', 'function'
        self.data_type = data_type      # labels them as '(int= count, add, sub)', 'float', 'char','void'
        self.line_declared = line
        self.value = value

        # a symbol will be marked true if a value is provided
        self.is_initialized = value is not None


        # 1. Determine size based on type, defaulting to 4 bytes if the type is unknown
        self.size: int = self.TYPE_SIZES.get(data_type.lower(), 4) 
        
        # 2. Storage slot for the calculated stack offset (e.g., -4, -8). 
        # The AssemblyGenerator will fill this in.
        self.stack_offset: Optional[int] = None
    
#================
# Returns a string describing the symbol for debugging and display.
#================
    def __str__(self):
        """Returns a string representation of the symbol."""
        if self.symbol_type.lower().startswith('var'):
            status = "initialized" if self.is_initialized else "declared"
            #return f"Variable '{self.name}': {self.data_type} [{status}] at line {self.line_declared}"
            offset_info = f" Offset: {self.stack_offset}, Size: {self.size}B" if self.stack_offset is not None else f" Size: {self.size}B"
            return f"Variable '{self.name}': {self.data_type} [{status}] at line {self.line_declared}.{offset_info}"

        return f"{self.symbol_type.capitalize()} '{self.name}': {self.data_type}"

#================
# Scope defined by numeric level and name, storing symbols in self.symbols (a dict) for fast lookup.
#================
class Scope:
    """Represents a single scope with its symbols."""
    def __init__(self, level: int, name: str):
        self.level = level # integer indicates depth (0=global, 1=function, etc.)
        self.name = name # so global, function name, or block description
        #uses a python dictionary to map symbol names to Symbol objects
        self.symbols: Dict[str, Symbol] = {}

#================
# Insert symbol into dict; keys enforce uniqueness and prevent duplicate declarations.
#================
    def add_symbol(self, symbol: Symbol) -> bool:
        """Add symbol to scope. Returns False if symbol already exists."""
        if symbol.name in self.symbols:
            return False
        self.symbols[symbol.name] = symbol
        return True

#================
# Quick check used by add_symbol to see if an identifier exists in the current (local) scope.
#================
    def find_symbol(self, name: str) -> Optional[Symbol]:
        """Find symbol in this scope only."""
        return self.symbols.get(name)

#================
# this section returns a list copy of all symbols in this scope
#================
    def get_all_symbols(self) -> List[Symbol]:
        """Get all symbols in this scope."""
        return list(self.symbols.values())

#================
# Maintains the active scope stack (self.scopes) and all created scopes (self._all_scopes), starting with the global scope.
#================
class SymbolTable:
    """Main symbol table managing multiple scopes."""
    def __init__(self):
        self.scopes: List[Scope] = [Scope(0, "global")]
        self._all_scopes: List[Scope] = [self.scopes[0]]
        self.errors: List[str] = []

#================
# this section accesses the top of stack scope
#================
    @property
    def current_scope(self) -> Scope:
        """Get the current active scope."""
        return self.scopes[-1]

#================
# Push a new scope onto the active stack and record it in _all_scopes.
#================
    def enter_scope(self, name: str):
        """Create and enter a new scope."""
        new_scope = Scope(len(self.scopes), name)
        self.scopes.append(new_scope)
        self._all_scopes.append(new_scope)

#================
# Called when exiting a parser block; pops the current scope.
#===============
    def exit_scope(self):
        """Exit the current scope (can't exit global)."""
        if len(self.scopes) > 1:
            self.scopes.pop()

#================
# Ensure no duplicate symbol in current scope; raise SyntaxError if duplicate, otherwise add it
#================
    def add_symbol(self, name: str, symbol_type: str, data_type: str, 
                  line: int = 0, value: Any = None) -> bool:
        """
        Add a symbol to current scope.
        Returns True if successful, False if duplicate.
        """
        existing = self.current_scope.find_symbol(name)
        if existing is not None:
            raise SyntaxError(
                f"Duplicate symbol '{name}' in {self.current_scope.name} at line {line} "
                f"(previously declared at line {existing.line_declared})"
            )
            
        symbol = Symbol(name, symbol_type, data_type, line, value)
        # We assume this call will always succeed because of the check above
        self.current_scope.add_symbol(symbol)
        
        return True
    
#================
# Search from current scope up to global and return None if not found
#================
    def find_symbol(self, name: str, current_scope_only: bool = False) -> Optional[Symbol]:
        """
        Find a symbol by name.
        If current_scope_only is False, searches all scopes from current to global.
        """
        if current_scope_only:
            return self.current_scope.find_symbol(name)
        
        # Search backward through the scope stack (local to global)
        for scope in reversed(self.scopes):
            symbol = scope.find_symbol(name)
            if symbol:
                return symbol
        return None

#================
# Find a symbol across scopes, update its value, and mark it initialized.
#================
    def update_symbol_value(self, name: str, value: Any) -> bool:
        """Update a symbol's value and mark as initialized."""
        symbol = self.find_symbol(name)
        if symbol:
            symbol.value = value
            symbol.is_initialized = True
            return True  
        return False

    # ================
    # this section formats the scope name for display
    # ================
    def _display_scope_name(self, scope: Scope) -> str:
        if scope.level == 0:
            return "Global"
        name = scope.name
        if ": " in name:
            return name.split(": ", 1)[1]
        return name
        
# ================
# export_rows gets the data from all scopes becuae it iterates through them gets the symbol object, and converts the data strcutre in to a list of dictionaries
# ================
    def export_rows(self) -> List[dict]:
        rows: List[dict] = []
        for scope in self._all_scopes: 
            scope_name = self._display_scope_name(scope)  
            for sym in scope.get_all_symbols():
                kind = 'func' if sym.symbol_type in ('function', 'func') else 'var'
                rows.append({
                    "Name": sym.name,
                    "Kind": kind,
                    "Type": sym.data_type,
                    "Scope": scope_name if scope.level > 0 else "Global"
                })
        return rows
    
#================
# Print the formatted symbol table and any errors using _display_scope_name and export_rows
#================
    def print_table(self) -> str:
        rows = self.export_rows()
        print("\nSymbol Table")
        
        print(f"{'Name':<10} {'Kind':<6} {'Type':<6} {'Scope':<10}")
        print("-" * 40)
        for row in rows:
            print(f"{row['Name']:<10} {row['Kind']:<6} {row['Type']:<6} {row['Scope']:<10}")

        if self.errors:
            print("\nErrors")
            for e in self.errors:
                print(f"- {e}")

        return ""

#================
# Returns basic statistics for the symbol table: number of scopes, symbols, and errors
#================
    def get_stats(self) -> dict:
        """Get basic statistics about the symbol table."""
        total_symbols = sum(len(scope.symbols) for scope in self.scopes)

        return {
            "scopes": len(self._all_scopes),
            "symbols": total_symbols,
            "errors": len(self.errors)
        }

