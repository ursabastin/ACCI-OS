"""Exam-ready Markdown study notes for FY BCA (Science) Semester I:
- CA-111-TH: Problem Solving using Computer and C Programming (sub-c)
- SEC-111-CA: Basics of Web Designing (sub-web)

MES Abasaheb Garware College (Autonomous) - NEP 2024 Syllabus.
"""

NOTES_C_WEB = [
    {
        "id": "note-c-u1",
        "subjectId": "sub-c",
        "unitId": "sub-c-u1",
        "title": "C Unit 1: Problem Solving, Algorithms, Flowcharts, Data Types & Operators",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# C Unit 1: Problem Solving, Algorithms, Flowcharts, Data Types & Operators

> **Course:** CA-111-TH (Problem Solving using Computer and C Programming) | **Syllabus Coverage:** Topics 1.1–1.12 | **Weightage:** Core Foundation (Theory + Output Tracing + Short Programs)

---

## 1.1 Problem Solving Using Computers
Solving a problem programmatically follows six systematic phases:

1. **Problem Definition / Analysis:** Identify inputs, required outputs, constraints, and edge cases.
2. **Algorithm Design:** Draft step-by-step finite logic independent of any programming language.
3. **Flowchart / Pseudocode:** Visualize control flow and verify logic via dry run.
4. **Coding:** Translate the algorithm into C source code (`.c`).
5. **Compilation, Testing & Debugging:** Fix syntax errors (compile-time), run-time errors (e.g., division by zero), and logical errors (wrong output).
6. **Documentation & Maintenance:** Add comments, usage instructions, and refine for future changes.

---

## 1.2 Programming Languages & Generations

| Generation | Category | Examples | Characteristics |
| :--- | :--- | :--- | :--- |
| **1GL** | Machine Language | Binary (`10110000`) | Directly executed by CPU; fastest; machine-dependent; error-prone. |
| **2GL** | Assembly Language | x86, ARM (`MOV`, `ADD`) | Uses mnemonics; requires **Assembler**; hardware-specific. |
| **3GL** | High-Level Language | **C**, C++, Java, Python | English-like syntax; portable; requires **Compiler** or **Interpreter**. |
| **4GL** | Very High-Level / Declarative | SQL, MATLAB | Specifies *what* to do rather than *how*; high productivity. |

*C is called a **middle-level language** because it combines high-level structured constructs (functions, loops) with low-level hardware access (bitwise operators, pointers, direct memory manipulation).*

---

## 1.3 Algorithms (Definition, Characteristics & Examples)
An **algorithm** is a finite, unambiguous, step-by-step procedure to solve a specific problem in finite time.

### Five Essential Characteristics (Donald Knuth)
1. **Input:** Zero or more well-defined external inputs.
2. **Output:** At least one verifiable result produced.
3. **Definiteness:** Every instruction must be clear and unambiguous.
4. **Finiteness:** Must terminate after a finite number of steps (no infinite loops).
5. **Effectiveness:** Each step must be basic enough to execute accurately in finite time.

### Worked Algorithm: Largest of Three Numbers
```text
Step 1: Start
Step 2: Read three numbers A, B, C
Step 3: If (A >= B) and (A >= C) then
            Print A is largest
        Else If (B >= A) and (B >= C) then
            Print B is largest
        Else
            Print C is largest
Step 4: Stop
```

- **Advantages:** Language-independent, easy to debug before coding, simplifies complex logic into modular steps.
- **Limitations:** Time-consuming for large problems; branching and nested loops are harder to visualize compared to flowcharts.

---

## 1.4 Flowcharts & Comparison with Algorithms
A **flowchart** is a graphical representation of an algorithm using standardized ANSI symbols connected by directional flowlines.

### Standard Flowchart Symbols

| Symbol | Shape | Purpose / Usage |
| :--- | :--- | :--- |
| **Terminal** | Oval / Rounded Rectangle | Marks **Start** and **Stop / End** of the flowchart. |
| **Input / Output** | Parallelogram | Reads input (`Read a, b`) or displays output (`Print sum`). |
| **Process** | Rectangle | Arithmetic calculations, assignments (`sum = a + b`). |
| **Decision** | Diamond | Conditional branching (`a > b ?`) with **Yes/True** and **No/False** paths. |
| **Flowlines** | Arrows | Indicate direction of execution flow. |
| **On-Page Connector** | Small Circle | Joins broken flow paths on the **same page** (labeled A, B, ...). |
| **Off-Page Connector** | Pentagon (Home Plate) | Continues flow onto **another page**. |
| **Predefined Process** | Double-lined Rectangle | Represents a function / subroutine call. |

### Algorithm vs Flowchart

| Feature | Algorithm | Flowchart |
| :--- | :--- | :--- |
| **Representation** | Step-by-step plain text / pseudocode | Graphical diagram using standard symbols |
| **Comprehension** | Better for complex mathematical logic | Immediately intuitive for visual flow & branches |
| **Modification** | Easy to edit lines of text | Tedious to redraw when logic changes |
| **Standards** | No rigid formatting rules | Follows strict ANSI symbol conventions |

---

## 1.5 Structure of a C Program

```c
#include <stdio.h>   /* 1. Preprocessor Directive (Header file) */
#define PI 3.14159   /* 2. Symbolic Constant / Macro */

int main(void) {     /* 3. Entry Point Function */
    float r, area;   /* 4. Variable Declarations */

    printf("Enter radius: ");
    scanf("%f", &r); /* 5. Executable Statements */

    area = PI * r * r;
    printf("Area = %.2f\n", area);

    return 0;        /* 6. Exit Status to OS (0 = success) */
}
```

- Every C statement ends with a semicolon (`;`).
- Execution **always** begins at `main()`.
- Comments: single-line `// ...` and multi-line `/* ... */` (ignored by the compiler).

---

## 1.6 Compilation Process & Compiler vs Interpreter

### Four Stages of C Compilation
```text
Source (.c) ──► [Preprocessor] ──► Expanded (.i)
            ──► [Compiler]     ──► Assembly (.s)
            ──► [Assembler]    ──► Object Code (.o / .obj)
            ──► [Linker]       ──► Executable (.exe / a.out)
```
1. **Preprocessor:** Handles `#include` (pastes header files), `#define` (expands macros), strips comments.
2. **Compiler:** Checks syntax/semantics and translates `.i` into assembly instructions (`.s`).
3. **Assembler:** Converts assembly into machine-level relocatable object code (`.o`/`.obj`).
4. **Linker:** Resolves library function calls (like `printf` from `libc`) and builds the final executable.

### Compiler vs Interpreter

| Basis | Compiler (C, C++) | Interpreter (Python, JS) |
| :--- | :--- | :--- |
| **Translation Unit** | Entire program translated at once | Translates and executes line-by-line |
| **Output File** | Generates standalone executable (`.exe`) | No separate object/executable file |
| **Execution Speed** | Very fast after compilation | Slower during runtime |
| **Error Reporting** | Lists all syntax errors after scanning whole file | Stops immediately at the first error |
| **Memory Overhead** | Higher during compilation | Lower memory requirement |

---

## 1.7 Character Set, Keywords & Identifiers

- **C Character Set:** Letters (`A–Z`, `a–z`), Digits (`0–9`), Special characters (`+`, `-`, `*`, `/`, `{`, `}`, `;`, `#`, `&`, etc.), and Whitespace (` `, `\t`, `\n`).
- **Keywords (32 in ANSI C89):** Reserved words with fixed meaning in lowercase (`int`, `float`, `char`, `if`, `else`, `for`, `while`, `do`, `switch`, `case`, `break`, `continue`, `return`, `void`, `static`, `struct`, `union`, `enum`, `sizeof`, `const`, `goto`, `typedef`, etc.). Cannot be used as variable names.

### Rules for Identifiers (Variable / Function Names)
1. Can contain letters, digits, and underscore (`_`) only.
2. **Must begin** with a letter or underscore (`_`), **never** a digit.
3. **Case-sensitive:** `total`, `Total`, and `TOTAL` are three distinct identifiers.
4. No spaces or special symbols (`@`, `$`, `-`, `.`) allowed.
5. Cannot be a C keyword.

- **Valid:** `roll_no`, `_count`, `marks2`, `avgScore`
- **Invalid:** `2ndVal` (starts with digit), `roll no` (space), `int` (keyword), `net-pay` (hyphen)

---

## 1.8 Variables, Constants, Escape Sequences & Enumeration

### Types of Constants
- **Integer Constants:** Decimal (`42`), Octal (prefix `0`, e.g., `052` = 42), Hexadecimal (prefix `0x`, e.g., `0x2A` = 42).
- **Floating-Point Constants:** Fractional (`3.14`) or Exponential (`2.5e-3` = 0.0025).
- **Character Constants:** Single character in single quotes (`'A'`, `'7'`, `'\n'`); stored as its **ASCII integer value** (`'A'` = 65, `'a'` = 97, `'0'` = 48).
- **String Constants:** Sequence of characters in double quotes (`"BCA"`); automatically terminated by null character `'\0'` (so `"A"` takes **2 bytes**, whereas `'A'` takes **1 byte**).
- **Symbolic Constants:** `#define MAX 100` (macro, no memory, no type check) vs `const int MAX = 100;` (read-only typed variable in memory).

### Common Escape Sequences

| Sequence | Meaning | Sequence | Meaning |
| :--- | :--- | :--- | :--- |
| `\n` | Newline | `\t` | Horizontal tab |
| `\\` | Backslash (`\`) | `\"` | Double quote (`"`) |
| `\'` | Single quote (`'`) | `\0` | Null character (string terminator) |
| `\b` | Backspace | `\r` | Carriage return |
| `\a` | Audible alert (bell) | `%%` | Literal `%` in `printf` |

### Enumeration (`enum`)
Assigns readable names to integral constants starting from `0` by default:
```c
enum Day { MON, TUE, WED = 10, THU };
/* MON = 0, TUE = 1, WED = 10, THU = 11 */
```

---

## 1.9 Data Types & Memory Sizes

### Classification
1. **Built-in (Primary):** `char`, `int`, `float`, `double`, `void`
2. **Derived:** Arrays, Pointers, Functions
3. **User-Defined:** `struct`, `union`, `enum`, `typedef`

### Built-in Data Types (Standard 32-bit / 64-bit GCC)

| Data Type | Size (Bytes) | Range | Format Specifier |
| :--- | :---: | :--- | :---: |
| `char` / `signed char` | 1 | `-128` to `127` | `%c` |
| `unsigned char` | 1 | `0` to `255` | `%c` / `%u` |
| `short int` | 2 | `-32,768` to `32,767` | `%hd` |
| `int` (4-byte modern / 2-byte Turbo C) | 4 (or 2) | `-2,147,483,648` to `2,147,483,647` | `%d` / `%i` |
| `unsigned int` | 4 | `0` to `4,294,967,295` | `%u` |
| `long int` | 4 or 8 | At least 32-bit | `%ld` |
| `long long int` | 8 | $\pm 9.22 \times 10^{18}$ | `%lld` |
| `float` | 4 | ~6–7 decimal digits precision | `%f` |
| `double` | 8 | ~15–16 decimal digits precision | `%lf` |
| `long double` | 10 / 12 / 16 | Extended precision | `%Lf` |

*Note: Always mention `sizeof(type)` returns size in bytes (type `size_t`, printed with `%zu` or `%lu`).*

---

## 1.10 & 1.11 Operators, Expressions & Precedence

### Key Operator Details
1. **Arithmetic:** `+`, `-`, `*`, `/`, `%` (modulus works **only on integers**; `7 / 2 == 3`, `7 % 2 == 1`, `-7 % 2 == -1`).
2. **Increment / Decrement:**
   - **Pre (`++a`):** Increment first, then use new value.
   - **Post (`a++`):** Use current value first, then increment.
   ```c
   int a = 5, b, c;
   b = ++a;  /* a becomes 6, b = 6 */
   c = a++;  /* c = 6, then a becomes 7 */
   ```
3. **Relational (`<`, `<=`, `>`, `>=`, `==`, `!=`):** Evaluate to `1` (True) or `0` (False).
4. **Logical (`&&`, `||`, `!`):** Short-circuit evaluation — in `A && B`, if `A` is `0`, `B` is **not** evaluated; in `A || B`, if `A` is non-zero, `B` is **not** evaluated.
5. **Bitwise Operators (work on integer bits):**
   - Example with `a = 5 (0101)`, `b = 3 (0011)`:
     - `a & b` (AND) = `0001` = **1**
     - `a | b` (OR)  = `0111` = **7**
     - `a ^ b` (XOR) = `0110` = **6**
     - `~a` (1's Complement) = `-(a + 1)` = **-6**
     - `a << 1` (Left shift by 1 = multiply by $2^1$) = `1010` = **10**
     - `a >> 1` (Right shift by 1 = divide by $2^1$) = `0010` = **2**
6. **Ternary / Conditional (`cond ? expr1 : expr2`):** Compact `if-else`:
   ```c
   int max = (a > b) ? a : b;
   ```
7. **Comma Operator (`,`):** Evaluates operands left-to-right and returns the **rightmost** value:
   ```c
   int x = (a = 3, b = 4, a + b);  /* x = 7 */
   ```
8. **`sizeof` Operator:** Compile-time unary operator returning bytes occupied by a type or variable (`sizeof(int)`, `sizeof(arr)`).

### Operator Precedence & Associativity Table (Highest to Lowest)

| Priority | Category | Operators | Associativity |
| :---: | :--- | :--- | :---: |
| 1 | Postfix | `()` `[]` `->` `.` `++` `--` (post) | Left → Right |
| 2 | Unary | `++` `--` (pre) `+` `-` `!` `~` `(type)` `*` `&` `sizeof` | **Right → Left** |
| 3 | Multiplicative | `*` `/` `%` | Left → Right |
| 4 | Additive | `+` `-` | Left → Right |
| 5 | Shift | `<<` `>>` | Left → Right |
| 6 | Relational | `<` `<=` `>` `>=` | Left → Right |
| 7 | Equality | `==` `!=` | Left → Right |
| 8 | Bitwise AND | `&` | Left → Right |
| 9 | Bitwise XOR | `^` | Left → Right |
| 10 | Bitwise OR | `|` | Left → Right |
| 11 | Logical AND | `&&` | Left → Right |
| 12 | Logical OR | `||` | Left → Right |
| 13 | Conditional | `?:` | **Right → Left** |
| 14 | Assignment | `=` `+=` `-=` `*=` `/=` `%=` | **Right → Left** |
| 15 | Comma | `,` | Left → Right |

*Type Casting:* Implicit (automatic promotion `int` → `float` → `double`) vs Explicit (`(float)a / b` prevents integer truncation).

---

## 1.12 Formatted I/O (`printf` / `scanf`) & Common Exam Pitfalls

### Essential Format Specifiers

| Specifier | Usage | Example Output |
| :--- | :--- | :--- |
| `%d` / `%i` | Signed decimal integer | `42` |
| `%u` | Unsigned integer | `42` |
| `%f` / `%.2f` | Float / Float rounded to 2 decimals | `3.14` |
| `%lf` | `double` (mandatory in `scanf`!) | `3.141593` |
| `%c` / `%s` | Single character / Null-terminated string | `A` / `Garware` |
| `%o` / `%x` / `%X` | Octal / lowercase hex / UPPERCASE hex | `52` / `2a` / `2A` |
| `%5d` / `%-5d` | Right-aligned / Left-aligned width 5 | `   42` / `42   ` |
| `%p` | Memory address (pointer) | `0x7ffd...` |

### Top 5 Exam Pitfalls
1. **Missing `&` in `scanf`:** `scanf("%d", n);` crashes/fails — always pass address `&n` (except for strings/arrays where the array name is already an address).
2. **Leftover newline in `scanf("%c", &ch)`:** Put a leading space `scanf(" %c", &ch);` to skip buffered `\n` from previous input.
3. **Integer division truncation:** `float avg = 5 / 2;` stores `2.0`, NOT `2.5`! Write `5.0 / 2` or `(float)5 / 2`.
4. **Assignment (`=`) vs Equality (`==`):** `if (x = 0)` assigns `0` and evaluates to **False**; always double-check `==`.
5. **Using `%` on floats:** `5.5 % 2.0` is a **compile-time error** (use `fmod()` from `<math.h>`).

---

## Viva & Short-Answer Quick-Fire Points
- **What does `printf()` return?** The total number of characters successfully printed (`printf("Hi")` returns `2`).
- **What does `scanf()` return?** The number of input items successfully read and assigned.
- **Difference between `'A'` and `"A"`?** `'A'` is a `char` constant (1 byte, ASCII 65); `"A"` is a string literal (2 bytes: `'A'` + `'\0'`).
- **Why `#include <stdio.h>`?** Provides prototypes of standard I/O functions (`printf`, `scanf`, `getchar`, `putchar`).
- **Can `sizeof` evaluate side effects?** No — `int x = 5; sizeof(++x);` does **not** increment `x`; `x` remains `5`.
""",
    },
    {
        "id": "note-c-u2",
        "subjectId": "sub-c",
        "unitId": "sub-c-u2",
        "title": "C Unit 2: Control Structures, Loops & Branching",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# C Unit 2: Control Structures, Loops & Branching

> **Course:** CA-111-TH | **Syllabus Coverage:** Topics 2.1–2.5 | **Weightage:** High — Loop Tracing, Pattern Programs, Menu-Driven `switch`

---

## 2.1 Decision-Making (Selection) Structures
In C, any **non-zero** value is treated as **True**, and **`0`** is treated as **False**.

### 1. `if`, `if-else`, and Nested `if-else`
```c
if (marks >= 40) {
    printf("Pass\n");
} else {
    printf("Fail\n");
}
```
- **Dangling `else` Rule:** An `else` always pairs with the **nearest unmatched `if`** in the same block. Use braces `{}` to eliminate ambiguity.

### 2. `else-if` Ladder (Multi-Way Decision)
Evaluates conditions top-to-bottom and executes **only the first matching branch**:
```c
if (per >= 75)
    printf("Distinction\n");
else if (per >= 60)
    printf("First Class\n");
else if (per >= 50)
    printf("Second Class\n");
else if (per >= 40)
    printf("Pass\n");
else
    printf("Fail\n");
```

### 3. `switch-case` Statement
Selects one branch based on an exact **integer or character** match:
```c
int ch;
printf("1.Add  2.Sub  3.Mul\nChoice: ");
scanf("%d", &ch);

switch (ch) {
    case 1:
        printf("Sum = %d\n", a + b);
        break;
    case 2:
        printf("Diff = %d\n", a - b);
        break;
    case 3:
        printf("Prod = %d\n", a * b);
        break;
    default:
        printf("Invalid choice\n");
}
```

#### Strict Rules & Fall-Through Behavior
1. The `switch(expr)` expression **must** evaluate to an integral type (`int`, `char`, `enum`). **`float`, `double`, and strings are illegal.**
2. Every `case` label must be a **unique compile-time constant** (`case 5:`, `case 'a':`). Variables (`case x:`) or ranges (`case > 5:`) cause compile errors.
3. **Fall-Through:** If `break;` is omitted at the end of a `case`, execution continues into the next `case` body unconditionally! This is useful for grouping cases:
   ```c
   switch (ch) {
       case 'a': case 'e': case 'i': case 'o': case 'u':
           printf("Vowel\n");
           break;
       default:
           printf("Consonant\n");
   }
   ```
4. `default:` is optional and can appear anywhere (usually last).

### `else-if` Ladder vs `switch-case`

| Feature | `else-if` Ladder | `switch-case` |
| :--- | :--- | :--- |
| **Data Types Supported** | Any (`int`, `float`, `double`, expressions) | Integral types only (`int`, `char`, `enum`) |
| **Conditions Allowed** | Ranges (`x >= 60`), logical (`&&`, `||`) | Exact constant equality only |
| **Execution Style** | Stops automatically after matching block | Needs explicit `break` to prevent fall-through |
| **Readability & Speed** | Good for complex conditions | Cleaner for menus; compiler may build jump table |

---

## 2.2 Loop Control Structures (Iteration)
Every loop has three parts: **Initialization**, **Condition (Test)**, and **Update (Increment/Decrement)**.

### Complete Comparison: `while` vs `do-while` vs `for`

| Feature | `while` Loop | `do-while` Loop | `for` Loop |
| :--- | :--- | :--- | :--- |
| **Control Type** | Entry-controlled (pre-test) | Exit-controlled (post-test) | Entry-controlled (pre-test) |
| **Minimum Executions** | **0** times (if condition false initially) | **1** time (guaranteed at least once) | **0** times |
| **Semicolon after `while(...)`** | **No** (adding `;` makes an empty loop!) | **Mandatory** (`} while (cond);`) | **No** |
| **Best Use Case** | Unknown iterations (read until sentinel/EOF) | Menu-driven programs, input validation | Known / fixed count of iterations |

### Syntax & Infinite Loop Forms
```c
/* while */
int i = 1;
while (i <= 5) {
    printf("%d ", i);
    i++;
}

/* do-while (runs body first, checks condition at bottom) */
int choice;
do {
    printf("Enter 0 to exit: ");
    scanf("%d", &choice);
} while (choice != 0);

/* for (all 3 expressions are optional; commas allow multiple vars) */
for (int i = 1, j = 10; i <= j; i++, j--) {
    printf("%d-%d ", i, j);
}
```
- **Infinite loops:** `while (1) { ... }` or `for (;;) { ... }` (terminated inside via `break`).

### Worked Exam Program: Reverse a Number & Check Palindrome
```c
#include <stdio.h>

int main(void) {
    int n, orig, rev = 0, rem;
    printf("Enter an integer: ");
    scanf("%d", &n);
    orig = n;

    while (n != 0) {
        rem = n % 10;          /* extract last digit */
        rev = rev * 10 + rem;  /* append digit to reversed number */
        n = n / 10;            /* remove last digit */
    }

    printf("Reversed = %d\n", rev);
    if (orig == rev)
        printf("Palindrome\n");
    else
        printf("Not a Palindrome\n");
    return 0;
}
```
*(Dry run for `n = 121`: Iteration 1: `rem=1, rev=1, n=12` -> Iteration 2: `rem=2, rev=12, n=1` -> Iteration 3: `rem=1, rev=121, n=0` -> Loop ends -> `orig == rev` True!)*

---

## 2.3 `break` vs `continue`

| Feature | `break` | `continue` |
| :--- | :--- | :--- |
| **Effect on Loop** | Immediately **terminates** the innermost loop | **Skips** remaining statements of current iteration and jumps to next iteration |
| **Allowed In** | Loops (`for`, `while`, `do-while`) **and** `switch` | Loops **only** (invalid inside standalone `switch`) |
| **Next Statement Executed** | First statement **after** the loop/switch | Update expression (in `for`) or condition test (in `while`/`do-while`) |

### Output Trace Example
```c
for (int i = 1; i <= 5; i++) {
    if (i == 3) continue;  /* skips printing 3 */
    if (i == 5) break;     /* exits loop when i == 5 */
    printf("%d ", i);
}
/* Output: 1 2 4 */
```
*Exam Warning:* In a `while` loop, placing `continue;` **before** `i++;` causes an **infinite loop** because the update is skipped!

---

## 2.4 Nested Control Structures & Pattern Logic
In nested loops:
- **Outer loop (`i`)** controls the **rows** (`1` to `n`).
- **Inner loop (`j`)** controls the **columns / spaces / symbols** printed in each row.
- After the inner loop finishes, `printf("\n");` moves to the next row.

### Worked Pattern 1: Floyd's Triangle
```c
/* Output for n = 4:
1
2 3
4 5 6
7 8 9 10
*/
int num = 1;
for (int i = 1; i <= 4; i++) {
    for (int j = 1; j <= i; j++) {
        printf("%d ", num++);
    }
    printf("\n");
}
```

### Worked Pattern 2: Centered Star Pyramid
```c
/* For row i (1..n): print (n - i) spaces, then (2*i - 1) stars */
int n = 4;
for (int i = 1; i <= n; i++) {
    for (int s = 1; s <= n - i; s++)
        printf(" ");
    for (int k = 1; k <= 2 * i - 1; k++)
        printf("*");
    printf("\n");
}
```

---

## 2.5 Unconditional Branching (`goto` Statement)
The `goto` statement transfers control unconditionally to a labeled statement within the **same function**.

```c
int i = 1;
start:              /* label ends with colon */
    if (i > 5)
        goto end;   /* forward jump */
    printf("%d ", i);
    i++;
    goto start;     /* backward jump */
end:
    printf("\nDone\n");
```

### Why `goto` Should Be Avoided
1. Produces **spaghetti code** — non-linear jumps make execution paths hard to trace.
2. Violates **structured programming** principles (sequence, selection, iteration).
3. Makes debugging, testing, and maintenance significantly harder.
4. Can accidentally skip variable initializations.

- **Only Legitimate Use Case:** Breaking cleanly out of **deeply nested loops** (where `break` exits only one level) or jumping to a single cleanup label on error.

---

## Common Exam Pitfalls & Viva Quick-Fire
- **Stray semicolon trap:** `for (i = 0; i < 5; i++); printf("%d", i);` runs an empty loop 5 times and prints **`5`** once!
- **Condition with `=`:** `while (x = 5)` is an **infinite loop** because assignment evaluates to `5` (non-zero = True).
- **Can a `for` loop have two conditions?** `for (i=0, j=5; i<3, j>0; i++, j--)` uses the comma operator — **only the rightmost condition (`j > 0`)** controls termination! Use `&&` if both must hold.
- **How many times does `do { ... } while (0);` run?** Exactly **once**.
- **Does `break` exit all nested loops?** No — it exits only the **innermost enclosing** loop or `switch`.
""",
    },
    {
        "id": "note-c-u3",
        "subjectId": "sub-c",
        "unitId": "sub-c-u3",
        "title": "C Unit 3: Functions, Recursion & Storage Classes",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# C Unit 3: Functions, Recursion & Storage Classes

> **Course:** CA-111-TH | **Syllabus Coverage:** Topics 3.1–3.5 | **Weightage:** Very High — Recursion Programs (Factorial, Fibonacci, Hanoi) & Storage Classes Table

---

## 3.1 Functions: Concept, Types & Structure
A **function** is a self-contained, named block of code that performs a specific task.

### Advantages of Functions
- **Modularity (Divide & Conquer):** Breaks large problems into smaller manageable sub-tasks.
- **Code Reusability:** Write once, invoke anywhere without duplicating logic.
- **Easier Debugging & Maintenance:** Errors are isolated inside individual functions.

### Two Types of Functions
1. **Standard Library Functions:** Pre-defined in C headers — e.g., `printf()`, `scanf()` (`<stdio.h>`), `sqrt()`, `pow()` (`<math.h>`), `strlen()`, `strcpy()` (`<string.h>`), `isalpha()` (`<ctype.h>`).
2. **User-Defined Functions (UDF):** Written by the programmer with three parts:
   - **Function Declaration (Prototype):** Tells compiler return type, name, and parameter types before use. Ends with `;`.
   - **Function Call:** Transfers control to the function with actual arguments.
   - **Function Definition:** Contains the actual header and body `{ ... }`.

```c
#include <stdio.h>

int add(int a, int b);          /* 1. Function Prototype / Declaration */

int main(void) {
    int x = 10, y = 20, res;
    res = add(x, y);            /* 2. Function Call (x, y = Actual args) */
    printf("Sum = %d\n", res);
    return 0;
}

int add(int a, int b) {         /* 3. Function Definition (a, b = Formal params) */
    return a + b;
}
```

### Four Categories of User-Defined Functions
1. No arguments, no return value: `void greet(void)`
2. Arguments passed, no return value: `void printSquare(int n)`
3. No arguments, returns a value: `int getNumber(void)`
4. Arguments passed, returns a value: `int add(int a, int b)` *(most reusable)*

---

## 3.2 Actual vs Formal Parameters

| Basis | Actual Parameters (Arguments) | Formal Parameters |
| :--- | :--- | :--- |
| **Where Used** | Inside the **function call** (`add(x, y + 2)`) | Inside the **function header/definition** (`int add(int a, int b)`) |
| **Allowed Forms** | Variables, constants, or expressions (`x + 5`, `10`) | Must be **variable names with data types** only |
| **Memory** | Already exist in caller's stack frame | Created fresh in callee's stack frame upon call; destroyed on return |
| **Matching Rule** | Must match formal parameters in **number, order, and type** | Receive copies of actual parameter values |

---

## 3.3 Parameter Passing (Call by Value) & `return` Statement
In C, all function arguments are passed **by value** by default:
- A **copy** of each actual argument is placed into the corresponding formal parameter.
- Changes made to formal parameters inside the function **do NOT modify** the original variables in the caller.

### Classic Exam Proof: Why `swap(a, b)` by Value Fails
```c
void swap(int x, int y) {
    int temp = x;
    x = y;
    y = temp;
    /* Only local copies x and y are swapped! */
}

int main(void) {
    int a = 5, b = 10;
    swap(a, b);
    printf("a = %d, b = %d\n", a, b);  /* Output: a = 5, b = 10 (UNCHANGED) */
    return 0;
}
```

### Rules of the `return` Statement
1. Immediately terminates the current function and returns control to the caller.
2. A function can return **at most one value** (`return expr;`).
3. If the return type is `void`, use bare `return;` (optional at the end).
4. If the returned expression type differs from the declared return type, it is implicitly converted to the declared return type.

---

## 3.4 Recursive Functions
**Recursion** is a technique where a function calls **itself** directly or indirectly to solve smaller sub-instances of the same problem.

### Two Mandatory Components
1. **Base Case (Terminating Condition):** Stops recursion without making another recursive call. Missing it causes **infinite recursion → Stack Overflow**.
2. **Recursive Case:** Reduces the problem size toward the base case on each call.

### Worked Example 1: Factorial ($n!$)
```c
long fact(int n) {
    if (n == 0 || n == 1)     /* Base case */
        return 1;
    return n * fact(n - 1);   /* Recursive step */
}
```
- **Call Stack Trace for `fact(4)`:**
  - Winding: `fact(4)` → `4 * fact(3)` → `3 * fact(2)` → `2 * fact(1)` → returns `1`
  - Unwinding: `2 * 1 = 2` → `3 * 2 = 6` → `4 * 6 = 24`

### Worked Example 2: Fibonacci Series
```c
int fib(int n) {
    if (n == 0) return 0;     /* Base cases */
    if (n == 1) return 1;
    return fib(n - 1) + fib(n - 2);
}
/* Sequence: 0, 1, 1, 2, 3, 5, 8, 13, ... */
```

### Worked Example 3: Towers of Hanoi (Guaranteed Exam Question!)
Move $n$ disks from **Source (`src`)** to **Destination (`dest`)** using **Auxiliary (`aux`)** without ever placing a larger disk on a smaller disk.
- **Minimum moves required:** $2^n - 1$ (e.g., for $n = 3$, $2^3 - 1 = 7$ moves; for $n = 4$, $15$ moves).

```c
#include <stdio.h>

void hanoi(int n, char src, char aux, char dest) {
    if (n == 1) {
        printf("Move disk 1 from %c to %c\n", src, dest);
        return;
    }
    hanoi(n - 1, src, dest, aux);   /* Step 1: Move n-1 disks src -> aux */
    printf("Move disk %d from %c to %c\n", n, src, dest);  /* Step 2 */
    hanoi(n - 1, aux, src, dest);   /* Step 3: Move n-1 disks aux -> dest */
}

int main(void) {
    hanoi(3, 'A', 'B', 'C');
    return 0;
}
```
- **Output for $n = 3$ (7 moves):** `1: A->C`, `2: A->B`, `1: C->B`, `3: A->C`, `1: B->A`, `2: B->C`, `1: A->C`.

### Recursion vs Iteration

| Feature | Recursion | Iteration (`for`/`while`) |
| :--- | :--- | :--- |
| **Mechanism** | Function calls itself | Repeats block via loop condition |
| **Memory Usage** | High (each call allocates a stack frame) | Low (constant stack memory) |
| **Speed** | Slower (call/return overhead) | Faster |
| **Termination Risk** | Stack Overflow if base case missing | Infinite loop if condition never false |
| **Best Suited For** | Trees, Towers of Hanoi, Divide & Conquer | Simple counting, array traversal |

---

## 3.5 Scope of Variables & Storage Classes

### Scope Types
- **Local (Block) Scope:** Declared inside `{ ... }`; accessible only within that block.
- **Global (File) Scope:** Declared outside all functions; accessible to all functions below it in the file.

### Complete Storage Classes Comparison Table (Must-Memorize!)

| Storage Class | Storage Location | Default Initial Value | Scope | Lifetime (Visibility Duration) |
| :--- | :--- | :--- | :--- | :--- |
| **`auto`** *(default for locals)* | RAM (Stack) | **Garbage** (unpredictable) | Local to the block where declared | Until control exits the block |
| **`register`** | CPU Register *(if available; else RAM)* | **Garbage** | Local to the block | Until control exits the block |
| **`static`** (local) | RAM (Data / BSS segment) | **Zero (`0`)** | Local to the block (or file if global `static`) | **Entire program execution** (retains value between calls!) |
| **`extern`** | RAM (Data / BSS segment) | **Zero (`0`)** | **Global** (across multiple source files) | **Entire program execution** |

### Worked `static` Output Tracing Example
```c
#include <stdio.h>

void counter(void) {
    auto int a = 1;      /* re-initialized to 1 on EVERY call */
    static int s = 1;    /* initialized ONCE; persists across calls */
    printf("a = %d, s = %d\n", a++, s++);
}

int main(void) {
    counter();  /* a = 1, s = 1 */
    counter();  /* a = 1, s = 2 */
    counter();  /* a = 1, s = 3 */
    return 0;
}
```

### Key Storage Class Notes
- **Address of `register` variable:** Applying `&` to a `register` variable is a **compile-time error** in C (CPU registers do not have RAM addresses).
- **Global `static`:** Restricts a global variable or function's linkage to the **current `.c` file only** (internal linkage).
- **`extern`:** Declares (references) a global variable defined in another file or later in the same file without allocating new memory.

---

## Viva & Short-Answer Quick-Fire Points
- **What is the default return type of a function in ANSI C89?** `int` (though modern C99/C11 requires explicit return types).
- **Can `main()` be called recursively?** Technically yes in C (unlike C++), though rarely useful unless given a terminating condition.
- **What happens if a local variable and global variable have the same name?** The **local variable shadows (hides)** the global variable inside that block.
- **Difference between `static` local and global variable?** Both live for the full program and default to `0`, but a `static` local variable is accessible **only inside its function**, preserving encapsulation.
""",
    },
    {
        "id": "note-c-u4",
        "subjectId": "sub-c",
        "unitId": "sub-c-u4",
        "title": "C Unit 4: 1D & 2D Arrays, Memory Mapping, Linear Search & Bubble Sort",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# C Unit 4: 1D & 2D Arrays, Memory Mapping, Linear Search & Bubble Sort

> **Course:** CA-111-TH | **Syllabus Coverage:** Topics 4.1–4.6 | **Weightage:** Very High — 2D Address Formulas, Matrix Programs, Searching & Sorting

---

## 4.1 Concept of Array
An **array** is a fixed-size, ordered collection of **homogeneous** (same data type) elements stored in **contiguous memory locations** and accessed using a zero-based index (`0` to `n - 1`).

| Advantages | Disadvantages |
| :--- | :--- |
| **O(1) Random Access:** Direct access to `a[i]` via base address arithmetic. | **Fixed Size:** Size cannot grow or shrink dynamically at runtime. |
| **Cache Friendly:** Contiguous layout gives excellent spatial locality. | **Costly Insert/Delete:** Shifting elements in the middle takes $O(n)$ time. |
| **Simple Iteration:** Easy to process bulk data with loops & single name. | **No Bounds Checking in C:** Accessing `a[n]` causes undefined behavior / memory corruption. |
| **Foundation for Structures:** Used to build strings, matrices, stacks, queues. | **Homogeneous Only:** Cannot mix `int` and `float` in the same array. |

---

## 4.2 & 4.3 1D and 2D Arrays: Declaration, Initialization & Access

### 1D Arrays
```c
int marks[5];                       /* Declaration: garbage values if local */
int a[5] = {10, 20, 30, 40, 50};    /* Full initialization */
int b[5] = {10, 20};                /* Partial: b[2]=0, b[3]=0, b[4]=0 */
int c[]  = {4, 8, 12};              /* Auto-sized to 3 elements */
int z[5] = {0};                     /* All 5 elements initialized to 0 */
```
- **Total bytes occupied:** `sizeof(a)` = `number_of_elements * sizeof(data_type)` (e.g., `5 * 4 = 20` bytes).
- **1D Address Formula:**
  $$\text{LOC}(A[i]) = \text{Base}(A) + w \times (i - \text{LB})$$
  where $w$ = size of one element in bytes, and $\text{LB}$ = lower bound (`0` in C).

### 2D Arrays (Matrices)
Think of `int mat[R][C]` as **`R` rows and `C` columns** (an array of `R` 1D arrays, each of size `C`):
```c
int m[2][3] = {
    {1, 2, 3},
    {4, 5, 6}
};
int n[][3] = {1, 2, 3, 4, 5, 6};  /* Row size can be omitted; COLUMN size is MANDATORY */
```

### Worked Exam Program: Matrix Addition (`C = A + B`)
```c
#include <stdio.h>

int main(void) {
    int r = 2, c = 2, A[10][10], B[10][10], C[10][10];
    int i, j;

    printf("Enter elements of 2x2 Matrix A:\n");
    for (i = 0; i < r; i++)
        for (j = 0; j < c; j++)
            scanf("%d", &A[i][j]);

    printf("Enter elements of 2x2 Matrix B:\n");
    for (i = 0; i < r; i++)
        for (j = 0; j < c; j++)
            scanf("%d", &B[i][j]);

    printf("Sum Matrix C:\n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            C[i][j] = A[i][j] + B[i][j];
            printf("%4d", C[i][j]);
        }
        printf("\n");
    }
    return 0;
}
```
*(For **Transpose**: `T[j][i] = A[i][j]`. For **Matrix Multiplication** `A[m][p] * B[p][n]`: use 3 nested loops `i`, `j`, `k` with `C[i][j] += A[i][k] * B[k][j]`.)*

---

## 4.4 Memory Representation of 2D Arrays (Row-Major vs Column-Major)
Computer RAM is 1-dimensional (linear). A 2D array `A[M][N]` ($M$ rows, $N$ columns, element size $w$ bytes, starting at address $\text{Base}$) is linearized in two ways:

### 1. Row-Major Order *(Used by C, C++, Java, Python)*
Elements are stored **row by row**: Row 0 completely, then Row 1, then Row 2...
- **0-Based Indexing (`0..M-1`, `0..N-1`):**
  $$\text{LOC}(A[i][j]) = \text{Base} + w \times (i \times N + j)$$
- **General Bounds (`L1..U1`, `L2..U2`):**
  $$\text{LOC}(A[i][j]) = \text{Base} + w \times \big((i - L_1) \times N + (j - L_2)\big), \quad N = U_2 - L_2 + 1$$

### 2. Column-Major Order *(Used by Fortran, MATLAB, R)*
Elements are stored **column by column**: Column 0 completely, then Column 1...
- **0-Based Indexing (`0..M-1`, `0..N-1`):**
  $$\text{LOC}(A[i][j]) = \text{Base} + w \times (j \times M + i)$$
- **General Bounds (`L1..U1`, `L2..U2`):**
  $$\text{LOC}(A[i][j]) = \text{Base} + w \times \big((j - L_2) \times M + (i - L_1)\big), \quad M = U_1 - L_1 + 1$$

### Worked Numerical Exam Problem
> **Question:** Given `int A[4][5]` with Base Address = `1000` and `sizeof(int) = 4` bytes (0-based indexing). Find the address of `A[2][3]` in both Row-Major and Column-Major order.

**Solution:** Here $M = 4$ (rows), $N = 5$ (cols), $w = 4$, $i = 2$, $j = 3$, $\text{Base} = 1000$.
- **Row-Major Order:**
  $$\text{LOC}(A[2][3]) = 1000 + 4 \times (2 \times 5 + 3) = 1000 + 4 \times 13 = \mathbf{1052}$$
- **Column-Major Order:**
  $$\text{LOC}(A[2][3]) = 1000 + 4 \times (3 \times 4 + 2) = 1000 + 4 \times 14 = \mathbf{1056}$$

---

## 4.5 Passing Arrays to Functions
When an array is passed to a function in C:
- Only its **base address** (`&arr[0]`) is passed — NOT a full copy of every element!
- Therefore, **modifications inside the called function directly change the original array** in `main()`.
- Always pass the array's **size `n`** as a separate parameter (inside the callee, `sizeof(arr)` returns pointer size, not array size).
- For **2D arrays**, specifying the **column dimension is mandatory** so the compiler knows the row stride `N`.

```c
#include <stdio.h>

void doubleElements(int a[], int n) {       /* 1D array parameter */
    for (int i = 0; i < n; i++)
        a[i] *= 2;
}

void printMatrix(int m[][3], int rows) {    /* 2D array: column size 3 required */
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < 3; j++)
            printf("%d ", m[i][j]);
        printf("\n");
    }
}

int main(void) {
    int arr[3] = {5, 10, 15};
    doubleElements(arr, 3);  /* pass array name WITHOUT brackets */
    /* arr is now {10, 20, 30} */
    return 0;
}
```

---

## 4.6 Array Applications: Linear Search & Bubble Sort

### 1. Linear Search (Sequential Search)
Scans array elements one by one from index `0` to `n - 1` until `key` is found. Works on **both sorted and unsorted** arrays.

```c
int linearSearch(int a[], int n, int key) {
    for (int i = 0; i < n; i++) {
        if (a[i] == key)
            return i;    /* Found at index i */
    }
    return -1;           /* Not found */
}
```
- **Time Complexity:** Best = $O(1)$ (found at index `0`), Average = $O(n)$, Worst = $O(n)$ (at last index or absent).
- **Space Complexity:** $O(1)$.

### 2. Bubble Sort
Repeatedly compares adjacent elements `a[j]` and `a[j+1]` and swaps them if out of order. After Pass $k$, the **$k$-th largest element "bubbles" to its final position at the end**.

```c
void bubbleSort(int a[], int n) {
    int i, j, temp, swapped;
    for (i = 0; i < n - 1; i++) {
        swapped = 0;
        for (j = 0; j < n - 1 - i; j++) {
            if (a[j] > a[j + 1]) {
                temp = a[j];
                a[j] = a[j + 1];
                a[j + 1] = temp;
                swapped = 1;
            }
        }
        if (!swapped)   /* Optimization: stop early if already sorted */
            break;
    }
}
```

#### Pass-by-Pass Dry Run on `[64, 34, 25, 12, 22]` ($n = 5$)
| Pass | Comparisons Performed | Array State After Pass | Locked at End |
| :---: | :--- | :--- | :--- |
| **Initial** | — | `[64, 34, 25, 12, 22]` | — |
| **Pass 1** (`i=0`) | 4 comparisons (`64` bubbles right) | `[34, 25, 12, 22, 64]` | `64` |
| **Pass 2** (`i=1`) | 3 comparisons (`34` bubbles right) | `[25, 12, 22, 34, 64]` | `34, 64` |
| **Pass 3** (`i=2`) | 2 comparisons (`25` bubbles right) | `[12, 22, 25, 34, 64]` | `25, 34, 64` |
| **Pass 4** (`i=3`) | 1 comparison (`12 < 22`, no swap) | `[12, 22, 25, 34, 64]` | **Sorted!** |

- **Complexity Summary:**
  - **Best Case:** $O(n)$ with `swapped` flag (already sorted); $O(n^2)$ without flag.
  - **Average & Worst Case:** $O(n^2)$ — maximum $\frac{n(n-1)}{2}$ comparisons.
  - **Space Complexity:** $O(1)$ (In-place) | **Stability:** **Stable** (equal elements preserve relative order).

---

## Common Exam Pitfalls & Viva Quick-Fire
- **Invalid index access:** In `int a[5]`, valid indices are `0` to `4`. Writing `a[5] = 10;` is an **out-of-bounds bug** — C does not throw an exception!
- **Array assignment:** `b = a;` is **illegal** in C! Copy elements one by one using a loop.
- **Why does `j` run up to `n - 1 - i` in Bubble Sort?** Because the last `i` elements are already sorted after `i` passes, and `a[j + 1]` must stay within index `n - 1`.
- **What is the name of an array?** It decays to a constant pointer to its first element (`a == &a[0]`).
""",
    },
    {
        "id": "note-web-u1",
        "subjectId": "sub-web",
        "unitId": "sub-web-u1",
        "title": "Web Unit 1: HTML5 Structure, Colors, Lists, Tables, Links & Iframes",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# Web Unit 1: HTML5 Structure, Colors, Lists, Tables, Links & Iframes

> **Course:** SEC-111-CA (Basics of Web Designing) | **Syllabus Coverage:** Topics 1.1–1.10 | **Weightage:** Practical + Theory Foundation (Tables, Lists, Links, Colors)

---

## 1.1 Introduction to HTML5 & Document Skeleton
**HTML (HyperText Markup Language)** defines the **structure and semantic meaning** of web content. It is a *markup* language (not a programming language) interpreted directly by web browsers.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My First HTML5 Page</title>
</head>
<body>
    <h1>Welcome to FY BCA (Science)</h1>
    <p>This is a standard HTML5 document.</p>
</body>
</html>
```
- `<!DOCTYPE html>`: Instructs the browser to render in **HTML5 standards mode** (case-insensitive).
- `<head>`: Holds metadata, `<title>`, `<meta>`, CSS `<link>`/`<style>`, and scripts (not displayed directly on page canvas).
- `<body>`: Contains all visible content (headings, text, images, tables, forms).

---

## 1.2 Tags, Attributes & HTML Comments
- **Container (Paired) Tags:** Have both opening and closing tags — `<p>...</p>`, `<h1>...</h1>`, `<table>...</table>`.
- **Empty (Void / Self-Closing) Tags:** No closing tag or inner content — `<br>`, `<hr>`, `<img>`, `<meta>`, `<input>`, `<link>`.
- **Attributes:** Name-value pairs placed inside the **opening tag** to configure behavior (`<img src="logo.png" alt="Logo" width="120">`). Common **global attributes**: `id` (unique), `class` (reusable), `style` (inline CSS), `title` (hover tooltip).
- **HTML Comments:** Ignored by the browser; used for developer notes. Written with an opening delimiter of `<` immediately followed by `!--`, the comment text, and a closing `-->` (example escaped: `&lt;!-- Navigation Section --&gt;`). Comments cannot be nested.

---

## 1.3 & 1.4 Headings, Paragraphs & Formatting Tags
- **Headings:** `<h1>` (largest, highest semantic importance) through `<h6>` (smallest). Use only one `<h1>` per page for SEO/accessibility.
- **Text Flow:** `<p>` (paragraph block), `<br>` (line break), `<hr>` (thematic horizontal rule), `<pre>` (preserves exact spaces and line breaks).

### HTML Formatting Tags Reference

| Tag | Visual Effect | Semantic Meaning / Exam Note |
| :--- | :--- | :--- |
| `<b>` / `<strong>` | **Bold** | `<b>` is visual only; `<strong>` indicates **strong importance** (screen readers emphasize it). |
| `<i>` / `<em>` | *Italic* | `<i>` is visual; `<em>` indicates **stressed emphasis**. |
| `<u>` / `<ins>` | Underlined | `<ins>` marks inserted/added text. |
| `<del>` / `<s>` | ~~Strikethrough~~ | `<del>` marks deleted text (e.g., old price). |
| `<mark>` | Highlighted (yellow) | Marks relevant / searched text. |
| `<sub>` / `<sup>` | Subscript / Superscript | Chemical/math formulas: `H<sub>2</sub>O`, `x<sup>2</sup>`. |
| `<small>` | Smaller text | Fine print, copyright notices. |
| `<code>` | Monospace font | Inline programming code snippets. |

---

## 1.5 Four Ways to Define Colors in HTML / CSS

| Format | Syntax | Red Example | Notes |
| :--- | :--- | :--- | :--- |
| **Plain (Named)** | Color keyword | `red`, `navy`, `tomato` | 140 standard CSS color names; easy to read, limited palette. |
| **RGB / RGBA** | `rgb(R, G, B)` / `rgba(R, G, B, A)` | `rgb(255, 0, 0)` / `rgba(255, 0, 0, 0.5)` | Each channel `0–255`; Alpha `A` is `0.0` (transparent) to `1.0` (opaque). |
| **Hexadecimal** | `#RRGGBB` or `#RGB` | `#FF0000` or `#F00` | Base-16 (`00`–`FF` per channel). `#000000` = Black, `#FFFFFF` = White. |
| **HSL / HSLA** | `hsl(H, S%, L%)` | `hsl(0, 100%, 50%)` | **H**ue (`0–360°`: 0=Red, 120=Green, 240=Blue), **S**aturation (`0–100%`), **L**ightness (`0%=black`, `50%=pure`, `100%=white`). |

---

## 1.6 Inserting Images (`<img>`)
```html
<img src="images/college.jpg" alt="Garware College Campus" width="400" height="250" title="Main Building">
```
- **`src`** *(required)*: Relative (`images/pic.jpg`) or absolute (`https://...`) URL of the image.
- **`alt`** *(required for accessibility)*: Fallback text shown if the image fails to load and read aloud by screen readers.
- **`width` / `height`**: Dimensions in pixels (set both or use CSS to prevent layout shift).
- **`loading="lazy"`**: Defers loading off-screen images until the user scrolls near them.

---

## 1.7 HTML Lists (Unordered, Ordered, Description & Nested)

1. **Unordered List (`<ul>`):** Bulleted items (`<li>`). Style via CSS `list-style-type: disc | circle | square | none`.
2. **Ordered List (`<ol>`):** Numbered items. Attributes: `type="1 | A | a | I | i"`, `start="5"`, `reversed`.
3. **Description List (`<dl>`):** Term-definition pairs using `<dt>` (term) and `<dd>` (description).

```html
<ol type="A" start="1">
    <li>Frontend
        <ul>
            <li>HTML5</li>
            <li>CSS3</li>
        </ul>
    </li>
    <li>Scripting</li>
</ol>

<dl>
    <dt>HTML</dt>
    <dd>HyperText Markup Language</dd>
</dl>
```

---

## 1.8 HTML Tables (`colspan` & `rowspan`)
- **Structure Tags:** `<table>`, `<caption>`, `<thead>`, `<tbody>`, `<tfoot>`, `<tr>` (table row), `<th>` (header cell — bold & centered by default), `<td>` (data cell).
- **Cell Merging (High-Frequency Exam Question!):**
  - **`colspan="n"`:** Merges `n` cells **horizontally** across columns.
  - **`rowspan="n"`:** Merges `n` cells **vertically** down rows.

```html
<table border="1">
    <caption>BCA Sem I Timetable</caption>
    <thead>
        <tr>
            <th>Day</th>
            <th colspan="2">Morning Sessions</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td rowspan="2">Monday</td>
            <td>C Programming</td>
            <td>Web Designing</td>
        </tr>
        <tr>
            <td colspan="2">Practical Lab</td>
        </tr>
    </tbody>
</table>
```
*Exam Tip:* When a cell uses `rowspan="2"`, the **next `<tr>` needs one fewer `<td>`** because that column slot is already occupied!

---

## 1.9 Hyperlinks & Image Links (`<a>`)
```html
<a href="https://mesgarwarecollege.org" target="_blank" rel="noopener noreferrer">College Site</a>

<a href="#unit1">Jump to Unit 1</a>

<a href="mailto:info@example.com">Email Us</a>
<a href="tel:+919876543210">Call Now</a>

<a href="profile.html">
    <img src="avatar.png" alt="Open Profile" width="80">
</a>
```
- **Link types shown above:** External new-tab link (`target="_blank"` + `rel="noopener noreferrer"`), same-page bookmark anchor (`#unit1`), `mailto:` / `tel:` protocol links, and a clickable **Image Link** (wrapping `<img>` inside `<a>`).

### `target` Attribute Values
- `_self` *(default)*: Opens in the same tab/frame.
- `_blank`: Opens in a new browser tab/window.
- `_parent` / `_top`: Opens in parent frame / full browser window.

---

## 1.10 Iframes vs Deprecated Framesets

### Modern `<iframe>` (Inline Frame)
Embeds another HTML page, video, or map inside a rectangular region of the current document:
```html
<iframe src="https://example.com" width="600" height="350" title="Embedded Page" loading="lazy"></iframe>
```

### `<iframe>` vs `<frameset>` / `<frame>`

| Feature | `<iframe>` (HTML5 Standard) | `<frameset>` / `<frame>` (Deprecated) |
| :--- | :--- | :--- |
| **HTML5 Support** | Fully supported | **Removed / obsolete** in HTML5 |
| **Body Tag** | Placed **inside `<body>`** alongside normal content | **Replaces `<body>`** completely |
| **SEO & Bookmarking** | Clean parent URL & indexing | Poor SEO, broken back-button & bookmarking |
| **Use Cases** | YouTube embeds, Google Maps, PDF viewers | Legacy multi-pane layouts (now done with CSS Flexbox/Grid) |

---

## Viva & Short-Answer Quick-Fire Points
- **Difference between HTML element and HTML tag?** A tag is just `<p>` or `</p>`; an **element** is the opening tag + content + closing tag (`<p>Hello</p>`).
- **Why prefer `<strong>` and `<em>` over `<b>` and `<i>`?** Semantic tags convey meaning to search engines and assistive screen readers, not just visual styling.
- **What is the shorthand hex for `#AABBCC`?** `#ABC` (valid only when each R, G, B pair has identical digits).
- **What happens if `alt` is omitted on `<img>`?** Fails accessibility standards and leaves users with no description when the image cannot load.
""",
    },
    {
        "id": "note-web-u2",
        "subjectId": "sub-web",
        "unitId": "sub-web-u2",
        "title": "Web Unit 2: HTML5 Form Designing & GET vs POST",
        "sourceType": "exam_cheat_sheet",
        "isPinned": False,
        "markdownBody": r"""# Web Unit 2: HTML5 Form Designing & GET vs POST

> **Course:** SEC-111-CA | **Syllabus Coverage:** Topics 2.1–2.4 | **Weightage:** Guaranteed Practical & Theory Question (Registration Form + GET vs POST + HTML5 Validation)

---

## 2.1 Form Container & Classic Form Controls
The `<form>` element collects user input and submits it to a server script specified by `action`.

### Key `<form>` Attributes
- **`action`:** Server URL that processes submitted form data (e.g., `action="/register"`).
- **`method`:** HTTP method used to transmit data (`get` or `post`).
- **`enctype`:** Encoding type — **must be `multipart/form-data`** when uploading files (`<input type="file">`).
- **`autocomplete`:** `"on"` or `"off"` to control browser autofill.
- **`novalidate`:** Disables default browser HTML5 validation (used when custom JS validation runs instead).

### Essential Form Controls Reference

| Control | HTML Tag & Type | Key Exam Notes |
| :--- | :--- | :--- |
| **Text Box** | `<input type="text" name="uname">` | Single-line plain text input. |
| **Password Box** | `<input type="password" name="pwd">` | Masks typed characters with dots/asterisks (does **not** encrypt transit—use HTTPS + POST!). |
| **Text Area** | `<textarea name="addr" rows="4" cols="35"></textarea>` | Multi-line text input; paired tag (default text goes inside, NOT in `value`). |
| **Radio Button** | `<input type="radio" name="gender" value="M">` | **Single choice** from a group. All options **must share the exact same `name`**. |
| **Checkbox** | `<input type="checkbox" name="lang" value="C">` | **Zero, one, or multiple** selections allowed. |
| **Dropdown / List Box** | `<select name="city"><option value="pune">Pune</option></select>` | Add `size="4"` and `multiple` to turn a dropdown into a multi-select **List Box**. Group items with `<optgroup>`. |
| **Submit Button** | `<input type="submit" value="Register">` or `<button type="submit">` | Validates and sends form data to `action`. |
| **Reset Button** | `<input type="reset" value="Clear">` | Resets all form controls to their initial default values. |
| **Generic Button** | `<input type="button" value="Click">` or `<button type="button">` | Triggers JavaScript without submitting the form. |

- **Accessibility Tip:** Connect `<label for="emailId">` to `<input id="emailId">` so clicking the label focuses the input. Group related fields with `<fieldset>` and `<legend>`.

---

## 2.2 Complete Worked Exam Form (Student Registration)
```html
<form action="/submit-registration" method="POST">
    <fieldset>
        <legend>FY BCA Admission Form</legend>

        <label for="fname">Full Name:</label>
        <input type="text" id="fname" name="fname" placeholder="e.g. Aarav Joshi" required><br><br>

        <label for="email">Email:</label>
        <input type="email" id="email" name="email" required><br><br>

        <label for="pwd">Password:</label>
        <input type="password" id="pwd" name="pwd" minlength="8" required><br><br>

        <label for="dob">Date of Birth:</label>
        <input type="date" id="dob" name="dob" min="2000-01-01" max="2010-12-31" required><br><br>

        <label>Gender:</label>
        <input type="radio" id="gm" name="gender" value="Male" checked>
        <label for="gm">Male</label>
        <input type="radio" id="gf" name="gender" value="Female">
        <label for="gf">Female</label><br><br>

        <label>Skills:</label>
        <input type="checkbox" name="skills" value="C"> C
        <input type="checkbox" name="skills" value="HTML"> HTML5
        <input type="checkbox" name="skills" value="JS"> JavaScript<br><br>

        <label for="div">Division:</label>
        <select id="div" name="division">
            <option value="A">Division A</option>
            <option value="B">Division B</option>
        </select><br><br>

        <label for="bio">Address:</label><br>
        <textarea id="bio" name="address" rows="3" cols="35"></textarea><br><br>

        <button type="submit">Register</button>
        <button type="reset">Reset</button>
    </fieldset>
</form>
```

---

## 2.3 `GET` vs `POST` Methods (High-Yield Exam Table)

| Basis of Comparison | `GET` Method *(Default)* | `POST` Method |
| :--- | :--- | :--- |
| **Where Data Travels** | Appended to the **URL query string** (`?user=raj&age=19`) | Sent inside the **HTTP request body** (not visible in URL) |
| **Visibility & Privacy** | Visible in address bar, browser history, and server logs | Hidden from URL and browser history (use with HTTPS for full security) |
| **Data Length Limit** | Restricted (~2,048 characters depending on browser/server) | Effectively **unlimited** (server-configured) |
| **Data Types Allowed** | ASCII text characters only | Both ASCII text and **binary data** (file uploads) |
| **Bookmarking & Caching** | Can be bookmarked and cached by browsers | **Cannot** be bookmarked or cached |
| **Back Button / Reload** | Harmless (idempotent — safe to repeat) | Warns user about re-submitting data (can duplicate transactions) |
| **Best Use Cases** | Search queries, filters, pagination, fetching public pages | Login forms, passwords, registrations, payments, file uploads |

---

## 2.4 HTML5 Input Types & Validation Attributes

### Modern HTML5 `<input>` Types

| `type` Value | Purpose & Browser UI Behavior |
| :--- | :--- |
| `email` | Validates email format (`user@domain.com`); shows `@` key on mobile keyboards. |
| `url` | Validates web address format (`https://...`). |
| `number` | Numeric spinner box; supports `min`, `max`, `step`. |
| `range` | Horizontal slider control (`min="0" max="100" step="10"`). |
| `date` / `time` / `month` / `week` | Native calendar date-picker or time-picker widget. |
| `color` | Native color picker returning a 7-char hex value (`#3b82f6`). |
| `tel` | Telephone number field (opens numeric keypad on mobile; combine with `pattern`). |
| `search` | Search box with a quick clear (`×`) button. |
| `file` | File chooser dialog (add `accept=".pdf,.jpg"` and `multiple`). |
| `hidden` | Invisible field carrying metadata (like CSRF tokens or record IDs) on submit. |

*Helper Element:* `<datalist id="cities">` paired with `<input list="cities">` gives an autocomplete dropdown while still letting the user type custom text!

### HTML5 Validation & UX Attributes

| Attribute | Function | Example |
| :--- | :--- | :--- |
| `required` | Blocks form submission if field is empty | `<input type="text" required>` |
| `pattern` | Enforces a Regular Expression match | `pattern="[0-9]{10}" title="10-digit mobile"` |
| `min` / `max` / `step` | Sets numeric or date bounds and increment step | `min="18" max="60" step="1"` |
| `minlength` / `maxlength` | Enforces minimum and maximum character counts | `minlength="6" maxlength="20"` |
| `placeholder` | Faint hint text inside empty input | `placeholder="Enter roll no"` |
| `autofocus` | Automatically places cursor in this field on page load | `<input autofocus>` |
| `readonly` | User cannot edit, **value IS submitted** with form | `<input value="FYBCA" readonly>` |
| `disabled` | Greyed out, uneditable, **value is NOT submitted** | `<input value="N/A" disabled>` |

---

## Common Exam Pitfalls & Viva Quick-Fire
- **Why is the `name` attribute mandatory on inputs?** Without a `name` attribute, a form control's value is **completely omitted** when the form is submitted!
- **Crucial difference: `readonly` vs `disabled`?** `readonly` fields can receive focus and **are sent** on submit; `disabled` fields cannot be focused and **are excluded** from form submission.
- **Why can't two radio buttons belong to the same group if their `name` differs?** Browsers group mutually exclusive radio buttons strictly by matching `name` attributes.
- **Does `method="POST"` alone encrypt passwords?** No — it only hides them from the URL. Always use **HTTPS (TLS)** to encrypt the request body in transit.
- **Difference between `<input type="submit">` and `<button type="submit">`?** `<input>` is a void tag holding plain text in `value`; `<button>` is a container tag that can hold HTML, icons, or images inside.
""",
    },
    {
        "id": "note-web-u3",
        "subjectId": "sub-web",
        "unitId": "sub-web-u3",
        "title": "Web Unit 3: CSS3 Styling, Box Model, Animations & Bootstrap Grid",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# Web Unit 3: CSS3 Styling, Box Model, Animations & Bootstrap Grid

> **Course:** SEC-111-CA | **Syllabus Coverage:** Topics 3.1–3.8 | **Weightage:** Very High — Box Model, Specificity, CSS3 Animations, Bootstrap 12-Column Grid

---

## 3.1 & 3.2 Introduction to CSS & Three Ways to Apply CSS
**CSS (Cascading Style Sheets)** controls the **presentation, layout, typography, and responsiveness** of HTML documents, separating design from content.

### Three Ways to Apply CSS

| Method | Syntax / Placement | Scope & Best Use | Priority |
| :--- | :--- | :--- | :---: |
| **Inline CSS** | `<p style="color: blue;">Hi</p>` | Single HTML element; quick override; bad for maintenance | **1 (Highest)** |
| **Internal CSS** | `<style> p { color: blue; } </style>` inside `<head>` | Single HTML document | **2** |
| **External CSS** | `<link rel="stylesheet" href="style.css">` inside `<head>` | **Entire website**; cached by browser; industry best practice | **3 (Lowest)** |

### Selector Specificity Hierarchy (Tie-Breaker Rules)
When multiple rules target the same element, the browser picks the highest specificity score `(a, b, c, d)`:
1. `!important` declaration *(overrides normal cascade — use sparingly)*
2. **Inline styles** (`style="..."`) → **`(1, 0, 0, 0)`**
3. **ID selectors** (`#header`) → **`(0, 1, 0, 0)`**
4. **Class, Attribute, Pseudo-class** (`.card`, `[type="text"]`, `:hover`) → **`(0, 0, 1, 0)`**
5. **Element / Pseudo-element** (`p`, `h1`, `::before`) → **`(0, 0, 0, 1)`**
6. **Universal selector** (`*`) → **`(0, 0, 0, 0)`**

*If two rules have identical specificity, the **last one declared** wins (Cascade).*

---

## 3.3 Core CSS Properties & The CSS Box Model
Every HTML element is rendered as a rectangular box made of four concentric layers:

```text
+---------------------------------------------------+
|                    MARGIN                         |
|  +---------------------------------------------+  |
|  |                  BORDER                     |  |
|  |  +---------------------------------------+  |  |
|  |  |               PADDING                 |  |  |
|  |  |  +---------------------------------+  |  |  |
|  |  |  |            CONTENT              |  |  |  |
|  |  |  |        (width x height)         |  |  |  |
|  |  |  +---------------------------------+  |  |  |
|  |  +---------------------------------------+  |  |
|  +---------------------------------------------+  |
+---------------------------------------------------+
```

### Box Sizing Calculation (Frequent Exam Problem!)
- **`box-sizing: content-box` *(default)*:**
  `Total Width = width + padding-left + padding-right + border-left + border-right`
  *(Margin adds outer space outside the border.)*
- **`box-sizing: border-box` *(recommended)*:**
  `width` **already includes** padding and border — total rendered box width stays fixed at `width`!

### Margin / Padding Shorthand (Clockwise: Top → Right → Bottom → Left)
- `margin: 10px;` → all 4 sides `10px`
- `margin: 10px 20px;` → Top/Bottom `10px`, Left/Right `20px`
- `margin: 10px 20px 30px;` → Top `10px`, Left/Right `20px`, Bottom `30px`
- `margin: 10px 20px 30px 40px;` → Top, Right, Bottom, Left

### CSS `position` Property Values

| Value | Positioning Behavior |
| :--- | :--- |
| **`static`** *(default)* | Normal document flow; `top`/`left`/`z-index` have **no effect**. |
| **`relative`** | Offset relative to its **own normal position**; original space is preserved. |
| **`absolute`** | Removed from flow; positioned relative to the **nearest positioned ancestor** (non-`static`), or `<html>`. |
| **`fixed`** | Removed from flow; pinned to the **browser viewport** (stays put during scrolling, e.g., sticky navbar). |
| **`sticky`** | Acts `relative` until a scroll threshold (`top: 0`) is crossed, then sticks like `fixed` within its parent. |

### `display`, `z-index`, `opacity` & Essential Styling Properties
- **`display`:** `block` (full width, starts new line), `inline` (flows with text, ignores `width`/`height`), `inline-block` (flows inline **and** accepts `width`/`height`), `none` (removed from layout), `flex` / `grid`.
- **`display: none` vs `visibility: hidden`:** `display: none` removes the element and **collapses its space**; `visibility: hidden` hides it visually while **preserving its blank space**.
- **`z-index`:** Controls vertical stacking order (higher integer appears on top). **Works ONLY on positioned elements** (`position` other than `static`) or flex/grid children.
- **`opacity`:** Transparency from `0.0` (completely invisible) to `1.0` (fully opaque). Affects element **and** all its children (use `rgba()` to fade background only).
- **Link States (Remember `LoVe HAte` order!):** `a:link` → `a:visited` → `a:hover` → `a:active`.
- **Tables & Lists:** `border-collapse: collapse;` removes double cell borders; `list-style-type: none;` removes bullets.
- **Backgrounds & Text:** `background-color`, `background-image`, `background-size: cover`, `text-align`, `text-decoration: none`, `line-height`, `border-radius`.

---

## 3.4 & 3.5 ID vs Class Selectors & `<div>` vs `<span>`

### `#id` vs `.class`

| Feature | ID Selector (`#nav`) | Class Selector (`.btn`) |
| :--- | :--- | :--- |
| **Uniqueness** | Must be **unique** per HTML page | Reusable on **multiple** elements |
| **Multiple Per Element** | Only **one** `id` per element | Multiple space-separated classes (`class="btn btn-lg"`) |
| **Specificity** | Higher `(0, 1, 0, 0)` | Lower `(0, 0, 1, 0)` |

### `<div>` vs `<span>`

| Feature | `<div>` | `<span>` |
| :--- | :--- | :--- |
| **Default Display** | **Block-level** (starts on new line, stretches full width) | **Inline** (takes only content width, stays on same line) |
| **Purpose** | Grouping large page sections, cards, layout wrappers | Styling a small word/phrase inside a paragraph |

```html
<div class="card">
    <p>Total Fee: <span class="highlight">Rs. 15,000</span></p>
</div>
```

---

## 3.6 CSS3 Features: Gradients, Transitions, Animations & Multi-Column

```css
/* 1. CSS3 Gradients (Linear & Radial) */
.hero   { background: linear-gradient(to right, #2563eb, #06b6d4); }
.badge  { background: radial-gradient(circle, #facc15, #ef4444); }

/* 2. CSS3 Transition (smooth change between two states, e.g., on hover) */
.btn {
    background-color: #2563eb;
    transition: background-color 0.3s ease, transform 0.2s ease;
}
.btn:hover {
    background-color: #1d4ed8;
    transform: scale(1.05);
}

/* 3. CSS3 Keyframe Animation (multi-step autonomous animation) */
@keyframes slideIn {
    0%   { opacity: 0; transform: translateY(20px); }
    100% { opacity: 1; transform: translateY(0); }
}
.banner {
    animation: slideIn 0.8s ease-out 0s 1 forwards;
}

/* 4. CSS3 Multi-Column Newspaper Layout */
.article {
    column-count: 3;
    column-gap: 24px;
    column-rule: 1px solid #cbd5e1;
}
```
- **Transition vs Animation:** Transitions require a **trigger** (like `:hover`) and only move between start & end states; `@keyframes` Animations can run **automatically on load**, loop infinitely (`infinite`), and define intermediate stops (`0%`, `50%`, `100%`).

---

## 3.7 & 3.8 Bootstrap 5 Framework (Grid, Tables, Images & Buttons)
**Bootstrap** is an open-source, mobile-first CSS/JS framework for rapid responsive web design. Include via CDN `<link>` in `<head>`.

### The 12-Column Responsive Grid System
Every `.row` is divided into **12 equal columns** inside a `.container` (fixed responsive width) or `.container-fluid` (100% full width).

| Class Prefix | Breakpoint Width | Target Devices |
| :--- | :--- | :--- |
| `.col-*` | `< 576px` | Extra small (phones) |
| `.col-sm-*` | `>= 576px` | Small (landscape phones) |
| `.col-md-*` | `>= 768px` | Medium (tablets) |
| `.col-lg-*` | `>= 992px` | Large (laptops/desktops) |
| `.col-xl-*` / `.col-xxl-*` | `>= 1200px` / `>= 1400px` | Large / wide monitors |

*Responsive layout example — 1 column on mobile (`12`), 2 columns on tablet (`6+6`), and 3 columns on desktop (`4+4+4`):*
```html
<div class="container">
    <div class="row g-3">
        <div class="col-12 col-md-6 col-lg-4">Card 1</div>
        <div class="col-12 col-md-6 col-lg-4">Card 2</div>
        <div class="col-12 col-md-12 col-lg-4">Card 3</div>
    </div>
</div>
```

### Bootstrap Utility Classes (Tables, Images & Buttons)

| Component | Base Class | Key Modifier Classes |
| :--- | :--- | :--- |
| **Tables** | `.table` | `.table-striped` (zebra rows), `.table-bordered`, `.table-hover`, `.table-dark`, `.table-sm`, wrap in `.table-responsive` for horizontal scroll |
| **Images** | `.img-fluid` (`max-width: 100%; height: auto;`) | `.rounded`, `.rounded-circle` (circular avatar), `.img-thumbnail` (framed border) |
| **Buttons** | `.btn` | Contextual: `.btn-primary`, `.btn-secondary`, `.btn-success`, `.btn-danger`, `.btn-warning`, `.btn-info`, `.btn-dark`; Outline: `.btn-outline-primary`; Sizes: `.btn-sm`, `.btn-lg` |

---

## Viva & Short-Answer Quick-Fire Points
- **What is the "Cascade" in CSS?** The algorithm that resolves conflicting styles using origin/importance, selector specificity, and source order.
- **Why does `z-index` sometimes fail?** Because the element still has default `position: static`. Set `position: relative` (or `absolute`/`fixed`).
- **How do you horizontally center a block `<div>` of width `600px`?** Set `width: 600px; margin: 0 auto;`.
- **What happens if columns in a Bootstrap `.row` sum to more than 12?** The extra columns automatically wrap onto a new line.
""",
    },
    {
        "id": "note-web-u4",
        "subjectId": "sub-web",
        "unitId": "sub-web-u4",
        "title": "Web Unit 4: JavaScript Fundamentals, DOM, Validation & jQuery",
        "sourceType": "exam_cheat_sheet",
        "isPinned": True,
        "markdownBody": r"""# Web Unit 4: JavaScript Fundamentals, DOM, Validation & jQuery

> **Course:** SEC-111-CA | **Syllabus Coverage:** Topics 4.1–4.12 | **Weightage:** Very High — `var/let/const`, `==` vs `===`, String/Math/Date, DOM Validation, jQuery Selectors & Methods

---

## 4.1 & 4.2 Concept of Scripting & Introduction to JavaScript
A **script** is a lightweight program interpreted at runtime to automate tasks or make web pages interactive.

| Feature | Client-Side Scripting (JavaScript) | Server-Side Scripting (Node.js, PHP, Python) |
| :--- | :--- | :--- |
| **Where Executed** | Inside the user's **web browser** | On the **web server** |
| **Main Uses** | Form validation, DOM updates, animations, instant UX | Database queries, authentication, file storage |
| **Source Visibility** | Visible in browser DevTools | Hidden from end users |
| **Server Load** | Reduces server load (runs locally) | Uses server CPU/RAM |

### Ways to Include JavaScript
1. **Inline:** `<button onclick="alert('Hi')">Click</button>` *(avoid in large apps)*
2. **Internal:** `<script> console.log("Hello"); </script>`
3. **External *(Best Practice)*:** `<script src="app.js" defer></script>` (`defer` downloads in parallel and executes after HTML finishes parsing).

---

## 4.3 Variables, Data Types, Operators & Control Structures

### `var` vs `let` vs `const` (Guaranteed Exam Question!)

| Feature | `var` | `let` | `const` |
| :--- | :--- | :--- | :--- |
| **Scope** | **Function-scoped** (leaks out of `if`/`for` blocks!) | **Block-scoped** (`{ ... }`) | **Block-scoped** (`{ ... }`) |
| **Re-declaration (same scope)** | Allowed | **Error** | **Error** |
| **Re-assignment** | Allowed | Allowed | **Error** *(note: object/array contents can still mutate)* |
| **Hoisting** | Hoisted & initialized as `undefined` | Hoisted into Temporal Dead Zone (ReferenceError) | Hoisted into Temporal Dead Zone |

### Data Types
- **Primitives (7):** `Number`, `String`, `Boolean`, `Undefined`, `Null`, `BigInt`, `Symbol`.
- **Reference:** `Object`, `Array`, `Function`.
- Check type with `typeof x` *(famous JS quirk: `typeof null === "object"`)*.

### `==` (Loose Equality) vs `===` (Strict Equality)
- **`==`** performs **type coercion** before comparing: `5 == "5"` → **`true`**, `0 == false` → **`true`**, `null == undefined` → **`true`**.
- **`===`** compares **both value AND data type** without coercion: `5 === "5"` → **`false`**, `5 === 5` → **`true`**. *(Always prefer `===` and `!==`.)*

### Control Structures
Same syntax as C (`if / else if / else`, `switch`, `for`, `while`, `do-while`, `break`, `continue`), plus modern `for (const item of arr)` for arrays.

---

## 4.4 Functions in JavaScript
```javascript
// 1. Function Declaration (hoisted — can be called before definition)
function square(n) {
    return n * n;
}

// 2. Function Expression
const add = function(a, b = 0) {   // default parameter b = 0
    return a + b;
};

// 3. ES6 Arrow Function (concise syntax)
const multiply = (a, b) => a * b;
```

---

## 4.5 Event Handling in JavaScript
Events are signals fired when the user or browser interacts with the page.

| Event | Triggered When | Common Usage |
| :--- | :--- | :--- |
| `onclick` / `click` | User clicks an element | Buttons, toggles |
| `onsubmit` / `submit` | Form is submitted | Client-side validation |
| `onchange` / `change` | Input/select loses focus after value changed | Dropdowns, checkboxes |
| `oninput` / `input` | Fires immediately on every keystroke | Live character count / search |
| `onfocus` / `onblur` | Field gains / loses focus | Highlight active input, validate on blur |
| `onmouseover` / `onmouseout` | Mouse enters / leaves element | Tooltips, hover effects |
| `onkeydown` / `onkeyup` | Keyboard key pressed / released | Shortcuts, Enter-key handling |
| `onload` / `DOMContentLoaded` | Page / DOM finishes loading | Initialize app state |

```javascript
// Recommended modern approach (allows multiple listeners on one element):
const btn = document.getElementById("saveBtn");
btn.addEventListener("click", function(event) {
    alert("Saved!");
});
```

---

## 4.6 Built-In `Math` and `Date` Objects

### `Math` Object (Static — no `new Math()`)

| Method / Constant | Result / Purpose | Example |
| :--- | :--- | :--- |
| `Math.PI` | `3.141592653589793` | Circle area |
| `Math.round(x)` | Nearest integer | `Math.round(4.5)` → `5` |
| `Math.floor(x)` | Rounds **down** | `Math.floor(4.9)` → `4` |
| `Math.ceil(x)` | Rounds **up** | `Math.ceil(4.1)` → `5` |
| `Math.abs(x)` | Absolute value | `Math.abs(-9)` → `9` |
| `Math.pow(a, b)` / `Math.sqrt(x)` | Power $a^b$ / Square root | `Math.pow(2, 3)` → `8`, `Math.sqrt(25)` → `5` |
| `Math.min(...)` / `Math.max(...)` | Smallest / Largest argument | `Math.max(3, 9, 1)` → `9` |
| `Math.random()` | Random float in `[0, 1)` | Random int `1..10`: `Math.floor(Math.random() * 10) + 1` |

### `Date` Object
```javascript
const now = new Date();
now.getFullYear();  // e.g. 2026 (4-digit year)
now.getMonth();     // 0–11 (EXAM TRAP: Jan = 0, Dec = 11 -> add +1 for display!)
now.getDate();      // 1–31 (day of month)
now.getDay();       // 0–6  (0 = Sunday, 6 = Saturday)
now.getHours();     // 0–23
now.getMinutes();   // 0–59
now.toLocaleDateString();
```

---

## 4.7 `String` Object & Predefined String Methods
Strings in JavaScript are **immutable** — every method returns a **new** string without altering the original.

| Method / Property | Description | Example (`let s = "BCA Science"`) |
| :--- | :--- | :--- |
| `s.length` | Number of characters (property, no `()`) | `11` |
| `s.toUpperCase()` / `toLowerCase()` | Converts case | `"BCA SCIENCE"` / `"bca science"` |
| `s.charAt(i)` | Character at index `i` | `s.charAt(0)` → `"B"` |
| `s.indexOf(sub)` | First index of substring (`-1` if absent) | `s.indexOf("Sci")` → `4` |
| `s.includes(sub)` | Returns `true` / `false` | `s.includes("BCA")` → `true` |
| `s.slice(start, end)` | Extracts `[start, end)`; accepts negative indices | `s.slice(0, 3)` → `"BCA"` |
| `s.substring(start, end)` | Similar to `slice`, no negative indices | `s.substring(4, 11)` → `"Science"` |
| `s.replace(a, b)` | Replaces first match (`replaceAll` for all) | `s.replace("BCA", "FYBCA")` |
| `s.split(sep)` | Splits string into an **Array** | `"a,b,c".split(",")` → `["a","b","c"]` |
| `s.trim()` | Removes leading & trailing whitespace | `"  hi  ".trim()` → `"hi"` |

---

## 4.8 DOM (Document Object Model) Concept & Manipulation
The **DOM** represents an HTML page as a live hierarchical **tree of nodes** (`window` → `document` → `<html>` → `<head>` / `<body>` → elements) that JavaScript can read and modify dynamically.

### Selecting DOM Elements
- `document.getElementById("title")` → Single element (fastest).
- `document.getElementsByClassName("item")` → Live `HTMLCollection`.
- `document.getElementsByTagName("p")` → Live `HTMLCollection`.
- `document.querySelector(".card > h2")` → **First** matching CSS selector.
- `document.querySelectorAll("li.active")` → Static `NodeList` of **all** matches.

### Modifying DOM Content, Styles & Structure
```javascript
const el = document.getElementById("msg");
el.textContent = "Hello FY BCA!";       // Safe plain text (prevents XSS)
el.innerHTML   = "<b>Bold</b> text";    // Parses HTML markup
el.style.color = "#2563eb";             // Inline style update
el.classList.add("highlight");          // Toggle/add/remove CSS classes

const li = document.createElement("li");
li.textContent = "New Topic";
document.querySelector("ul").appendChild(li);
```

---

## 4.9 Worked Exam Program: Client-Side Form Validation
```html
<form id="regForm" onsubmit="return validateForm()">
    Name: <input type="text" id="uname"><br>
    Email: <input type="text" id="uemail"><br>
    Password: <input type="password" id="upwd"><br>
    <p id="err" style="color: red;"></p>
    <button type="submit">Submit</button>
</form>

<script>
function validateForm() {
    const name  = document.getElementById("uname").value.trim();
    const email = document.getElementById("uemail").value.trim();
    const pwd   = document.getElementById("upwd").value;
    const err   = document.getElementById("err");
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (name === "") {
        err.textContent = "Name is required.";
        return false;
    }
    if (!emailRegex.test(email)) {
        err.textContent = "Enter a valid email address.";
        return false;
    }
    if (pwd.length < 8) {
        err.textContent = "Password must be at least 8 characters.";
        return false;
    }
    err.textContent = "";
    alert("Form Validated Successfully!");
    return true;
}
</script>
```

---

## 4.10–4.12 jQuery Library: Setup, Selectors & DOM Manipulation
**jQuery** is a fast, lightweight JavaScript library (*"Write Less, Do More"*) that simplifies DOM traversal, event handling, animations, and cross-browser compatibility using the `$` alias.

### Including jQuery & Document Ready
```html
<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script>
$(document).ready(function() {
    // Runs safely after full DOM is loaded (shorthand: $(function(){ ... });)
});
</script>
```

### Core jQuery Selectors (Uses CSS Selector Syntax)

| Selector | Matches |
| :--- | :--- |
| `$("#header")` | Element with `id="header"` |
| `$(".card")` | All elements with `class="card"` |
| `$("p")` | All `<p>` elements |
| `$("ul > li")` | Direct `<li>` children of `<ul>` |
| `$("input[type='text']")` | Attribute match |
| `$("tr:even")` / `$("li:first")` | Positional filter |
| `$(this)` | Current HTML element inside an event handler |

### Essential jQuery DOM, CSS & Effects Methods

| Method | Getter (no arg) vs Setter (with arg) | Example |
| :--- | :--- | :--- |
| `.html()` | Gets / sets inner HTML | `$("#box").html("<b>Done</b>");` |
| `.text()` | Gets / sets plain text | `$("#msg").text("Saved");` |
| `.val()` | Gets / sets form input value | `let v = $("#uname").val();` |
| `.attr()` | Gets / sets HTML attribute | `$("img").attr("src", "new.png");` |
| `.css()` | Gets / sets inline CSS property | `$("p").css("color", "blue");` |
| `.addClass()` / `.removeClass()` / `.toggleClass()` | Manages CSS classes | `$("#card").toggleClass("active");` |
| `.append()` / `.prepend()` / `.remove()` | Inserts / deletes DOM nodes | `$("ul").append("<li>Item</li>");` |
| `.hide()` / `.show()` / `.toggle()` | Visibility effects (optional ms) | `$("#panel").toggle(300);` |
| `.fadeIn()` / `.fadeOut()` / `.slideToggle()` | Smooth opacity / height animations | `$(".alert").fadeOut(500);` |

### Worked jQuery Example (Method Chaining + Events)
```javascript
$(function() {
    $("#toggleBtn").click(function() {
        $("#notice")
            .text("Practical exam starts Monday!")
            .css({ color: "white", backgroundColor: "#1d4ed8", padding: "10px" })
            .slideToggle(300);
    });
});
```

---

## Common Exam Pitfalls & Viva Quick-Fire
- **Why does `new Date().getMonth()` return `0` in January?** JavaScript months are **0-indexed** (`0` = Jan through `11` = Dec); `getDate()` is 1-indexed (`1–31`).
- **Difference between `textContent` and `innerHTML`?** `textContent` treats everything as safe plain text; `innerHTML` parses HTML tags (risk of XSS if fed unsanitized user input).
- **Difference between `null` and `undefined`?** `undefined` means a variable was declared but never assigned a value; `null` is an intentional assignment representing "no object / empty value".
- **What does `$` stand for in jQuery?** It is simply a short alias for the global `jQuery()` function.
- **Why use `$(document).ready(...)`?** Ensures DOM elements exist before jQuery selectors try to attach events or manipulate them.
""",
    },
]
