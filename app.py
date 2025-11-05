from flask import Flask, render_template, request

app = Flask(__name__)

# --- Helper Functions (The "Teacher") ---

def to_binary(num):
    """Converts a number to a clean 8-bit binary string."""
    return bin(num & 0xFF)[2:].zfill(8)

def get_decimal_to_binary_steps(num, num_label="Number"):
    """
    Generates a step-by-step string for decimal to binary conversion
    using the "repeated division" method.
    """
    # Start the explanation string
    steps = [f"Convert {num_label} ({num}) to Binary:"]
    
    if num == 0:
        steps.append("  0  -->  00000000")
        return "\n".join(steps)
        
    n = num
    remainders = []
    
    # Loop for repeated division
    while n > 0:
        quotient = n // 2
        remainder = n % 2
        steps.append(f"  {n} / 2 = {quotient}  (Remainder: {remainder})")
        remainders.append(str(remainder))
        n = quotient
        
    # Read remainders bottom-to-top
    remainders.reverse()
    binary_str = "".join(remainders)
    steps.append(f"  Read remainders (bottom-to-top): {binary_str}")
    
    # Pad to 8 bits
    padded_binary = binary_str.zfill(8)
    if binary_str != padded_binary:
        steps.append(f"  Pad to 8 bits: {padded_binary}")
    
    return "\n".join(steps) # Return the whole explanation as one string


def get_binary_to_decimal_steps(bin_str):
    """
    Generates a step-by-step string explaining how
    to convert a binary string back to decimal.
    """
    steps = []
    power = len(bin_str) - 1
    equation_parts = []
    value_parts = []
    total = 0

    # Start the explanation string
    steps.append(f"Convert Binary Result ({bin_str}) to Decimal:")
    steps.append(f"  (Bit * 2^Position) + ...")
    
    for bit in bin_str:
        # Build the (1 * 2^7) + (0 * 2^6) ... part
        part = f"({bit} * 2^{power})"
        equation_parts.append(part)
        
        # Build the (1 * 128) + (0 * 64) ... part
        value = int(bit) * (2**power)
        value_parts.append(str(value))
        
        total += value
        power -= 1
        
    steps.append(f"  = " + " + ".join(equation_parts))
    steps.append(f"  = " + " + ".join(value_parts))
    steps.append(f"  = {total}")
    return "\n".join(steps)

# --- Page Routes (The "Address Book") ---

@app.route('/')
def home():
    """Renders the 'index.html' (home) page."""
    return render_template('index.html')

@app.route('/operation/<op_name>')
def show_calculator(op_name):
    """
    Renders the 'calculator.html' page, passing in the
    operation name so the page can customize itself.
    """
    if op_name not in ['and', 'or', 'xor', 'not']:
        return "Invalid Operation", 404
        
    return render_template('calculator.html', op_name=op_name, steps=[])

@app.route('/calculate', methods=['POST'])
def calculate():
    """
    Handles the form submission. This is where all the
    work is done.
    """
    try:
        # 1. Get all data from the form
        op_name = request.form['operation']
        num1 = int(request.form['num1'])
        num2_str = request.form.get('num2')
        
        steps = [] # This will hold all our step-by-step strings
        bin1 = to_binary(num1)
        result = 0
        step_counter = 1

        # --- Step 1: Convert Number 1 ---
        steps.append(f"Step {step_counter}: {get_decimal_to_binary_steps(num1, 'Number 1')}")
        step_counter += 1

        # --- Step 2: Convert Number 2 (if it exists) ---
        if op_name in ['and', 'or', 'xor']:
            if num2_str is None or num2_str == '':
                raise ValueError("Number 2 is missing.")
            num2 = int(num2_str)
            bin2 = to_binary(num2)
            
            steps.append(f"Step {step_counter}: {get_decimal_to_binary_steps(num2, 'Number 2')}")
            step_counter += 1

            # --- Step 3: Perform Operation ---
            op_symbol = ''
            if op_name == 'and':
                result = num1 & num2
                op_symbol = '&'
            elif op_name == 'or':
                result = num1 | num2
                op_symbol = '|'
            elif op_name == 'xor':
                result = num1 ^ num2
                op_symbol = '^'
            
            bin_result = to_binary(result)
            
            calc_step = f"Step {step_counter}: Perform {op_name.upper()} operation (bit by bit):\n" \
                        f"    {bin1}  ({num1})\n" \
                        f"  {op_symbol} {bin2}  ({num2})\n" \
                        f"  ------------------\n" \
                        f"  = {bin_result}"
            steps.append(calc_step)

        elif op_name == 'not':
            result = ~num1
            bin_result = to_binary(result)
            
            calc_step = f"Step {step_counter}: Perform NOT operation (flip all bits):\n" \
                        f"  ~ {bin1}  ({num1})\n" \
                        f"  ------------------\n" \
                        f"  = {bin_result}"
            steps.append(calc_step)

        # --- Final Step: Convert Result back to Decimal ---
        step_counter += 1
        final_step = f"Step {step_counter}: {get_binary_to_decimal_steps(bin_result)}"
        steps.append(final_step)
        
        # 5. Re-render the same page, but this time with all the steps
        return render_template('calculator.html', op_name=op_name, steps=steps, 
                               num1=num1, num2=num2_str)

    except ValueError as e:
        op_name = request.form.get('operation', 'and')
        error = f"Error: Please enter valid numbers (0-255). ({e})"
        return render_template('calculator.html', op_name=op_name, error=error)

# --- Run the App ---
if __name__ == '__main__':
    app.run(debug=True)