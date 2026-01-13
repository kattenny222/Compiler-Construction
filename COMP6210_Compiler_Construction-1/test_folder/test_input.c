int main() {
    // Variable declarations
    int count;
    float addition;
    int subtraction;
    int multiplication;
    float division;
    char letter;
    int x;
    int y;
    int z;
    // a- g to test algebraic simplification
    int a;
    int b;
    int c;
    int d;
    int e;
    int f;
    int g;
    //char a;  //update
    //char b;  //update
    //char c;  //update


    // Assignments
    count = 10;
    letter = 'A';
    x = 5;
    y = 8;
    
    a = x + 0;   // Optimized TAC: a = x
    b = 0 - y;   // Optimized TAC: b = -y
    c = 1 * x;   // Optimized TAC: c = x
    d = y / 1;   // Optimized TAC: d = y
    
    e = count * 0; // Optimized TAC: e = 0   
    f = x * 2;   // Optimized TAC: f = x + x  
    g = 2 * y;   // Optimized TAC: g = y + y   

    // If statement
    if (count > 0) {
        z = x + 2;
        letter = 'B';
        addition = 25.5+25.5;
        subtraction = 50-10;
        multiplication = 10*10;
        division = 100/3;
        
    }
    else {
        letter = 'C';
    }
    
    // While loop
    while (count < 0) {
        z = x + y;  // INVARIANT: x and y don't change in loop
        count = count - 1;
    }


    // For loop with invariant and variant  
    for (f = 0; f < 5; f = f + 1) {
        a = x * y;  // INVARIANT: x and y don't change
        count = count + 1;
    }
    
    // Return statement
    return 0;
}

// Test empty return statement for void function
void test() {
    return;
}

// Test both empty return statement for NON void functions (uncommenting should throw error)
//int test2() {
    //return;  // Should return a value since it's int
//}