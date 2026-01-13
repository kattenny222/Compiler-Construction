# Amee Kivette and Keanna Tennyson
# COMP6210 Compiler Construction
# Dr. Samuel Mulder
# Fall 2025
# Sources:
# Areas of code written with AI assistance are flagged within the code below
# https://www.geeksforgeeks.org/software-engineering/software-engineering-control-flow-graph-cfg/
# https://www.csl.cornell.edu/~zhiruz/5997/pdf/lecture04.pdf#page=10.00
# https://networkx.org/documentation/stable/tutorial.html


# INVARIANT LIFTING

def invariant_lifting(tac):
    optimized_tac = tac[:]
    
    # Find basic blocks
    basic_blocks = find_basic_blocks(optimized_tac)
    
    # Find loops
    loops = identify_loops(basic_blocks)

    changed = False
    
    # Find and lift invariants
    for loop in loops:
        invariants = analyze_invariants(loop, basic_blocks)
        if invariants:
            print(f"Found invariants to lift: {invariants}")
            
            # Find the actual loop start label      # This for loop written with the help of DeepSeek AI
            loop_start_label = None
            for instr in loop['body_instructions']:
                if instr.startswith('goto'):
                    target_label = instr.split()[1] + ':'
                    if target_label in optimized_tac:
                        loop_start_label = target_label
                        break

            if loop_start_label:
                new_tac = []
                for instr in optimized_tac:
                    if instr == loop_start_label:
                        # Insert invariants before the loop start
                        for inv in invariants:
                            new_tac.append(inv)
                        new_tac.append(instr)
                    elif instr not in invariants:  # Don't add the invariant if it's in the loop body
                        new_tac.append(instr)
                    # If instr is in invariants and we're not at loop start, skip it (it's being moved)
                
                optimized_tac = new_tac
                changed = True
            

    return optimized_tac, changed


# FIND BASIC BLOCKS

def find_basic_blocks(tac):
    """Identify and return basic blocks from TAC instructions"""
    basic_blocks = {}
    current_block = []
    block_num = 0
    
    for i, instruction in enumerate(tac):

        if instruction.endswith(':'):
            if current_block and not current_block[0].endswith(':'):    # This avoids creating new blocks for consecutive labels (for merge points, etc.) (Written with help from DeepSeek AI)
                basic_blocks[f"block_{block_num}"] = current_block
                block_num += 1
                current_block = [instruction]
            else:
                current_block.append(instruction)
        else:
            current_block.append(instruction)
            
        # End block on jumps/returns
        if "goto" in instruction or "return" in instruction:   # Not perfectly handling return statements -- creating new block for all return statements instead of just fall throughs
            if current_block:
                basic_blocks[f"block_{block_num}"] = current_block
                block_num += 1
                current_block = []
    
    # Add final block
    if current_block:
        basic_blocks[f"block_{block_num}"] = current_block
        
    return basic_blocks



# FIND LOOPS

def identify_loops(basic_blocks):
    """Loop detection - find backward jumps"""
    loops = []
    
    for name, instructions in basic_blocks.items():
        last_instr = instructions[-1]   # Check the last instruction in each block to see if contains goto
        if 'goto' in last_instr.lower():
            target = last_instr.split()[1]
            
            # Find block with this target label (check ALL instructions)
            for other_name, other_instructions in basic_blocks.items():
                if any(instr.endswith(target + ':') for instr in other_instructions):
                    # Only count if jumping to earlier block (back edge)
                    if int(name.split('_')[1]) > int(other_name.split('_')[1]):
                        loops.append({'header': other_name, 'body': name, 'body_instructions': instructions})
    return loops
    
# FIND INVARIANTS

def analyze_invariants(loop, basic_blocks):
    """Find invariant computations in loop body"""
    invariants = []
    instructions = loop['body_instructions']
    
    # Get variables modified in the loop
    modified_vars = set()
    for instr in instructions:
        if '=' in instr and not instr.endswith(':') and not instr.startswith(('if', 'goto')):
            parts = instr.split('=')
            if len(parts) >= 2:
                lhs = parts[0].strip()
                if lhs:  # Only add non-empty variable names
                    modified_vars.add(lhs)
    
    
    # Check each computation
    for instr in instructions:
        if '=' in instr and not instr.endswith(':') and not instr.startswith(('if', 'goto')):
            parts = instr.split('=')
            if len(parts) >= 2:
                lhs = parts[0].strip()
                rhs = parts[1].strip()
                
                # Check if RHS uses any modified variables
                uses_modified = any(var in rhs for var in modified_vars)
                
                if not uses_modified:
                    invariants.append(instr)
    
    return invariants
