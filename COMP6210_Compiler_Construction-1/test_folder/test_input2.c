int main() {
    int x;
    int y;
    int t; 
    int a; 
    int result;
    int condition;
    int neg_x;      
    int not_cond;
    int arg_result; 
    int k;         
    int op1;      
    int op2;
    int sum;
    
    x = 5;
    y = 10;
    condition = 1; 

    // 1. Logic for helper_func() (Tests CF and DCE)
    k = 10 * 4; 
    result = k; 

    // 2. Logic for helper_func_with_args(x, y) (Tests Arg Passing/BinaryOp)
    op1 = x;
    op2 = y;
    sum = op1 + op2; 
    arg_result = sum; 

    result = result + arg_result; //combine = live
    // --- TEST 1: Constant Folding ---
    t = 5 + 3; 

    // --- TEST 2: UnaryOpTAC ---
    neg_x = -x;      
    not_cond = 1; 

    // --- TEST 3: If/Else & Control Flow ---
    if (condition == 1) { 
        // Test Copy Propagation: a = t should become a = 8
        a = t; 
        // Dead Code: Should be removed by DCE
        x = x + 1; 
        // Live code to use the final return value
        result = result + a + neg_x; // Use 'a' and 'neg_x' to make them live
    } else {
        // Dead Code: Should be removed by DCE
        y = y - 1; 
    }
    // --- TEST 4: Return ---
    return result; 
}