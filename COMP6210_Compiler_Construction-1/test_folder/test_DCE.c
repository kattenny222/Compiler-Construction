
int main() {
    int a; int b; int c; int d; int e; int f; int g;
    int condition;
    condition = 1;

    a = 5; 
    b = 10; 
    c = a + b; 
    
    // START CONTROL FLOW: Use IF/ELSE to skip the dead section
    if (condition == 1) { 
        d = e - 1; 
    } else { 
        // This block contains the dead code (which is now unreachable)
        f = a * 10;
        g = b / 2;
    }
    // END CONTROL FLOW

    return d; 
}

