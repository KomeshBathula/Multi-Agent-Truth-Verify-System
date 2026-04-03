# Recursion in Computer Science

**Source:** Computer Science Fundamentals Textbook, 2024 Edition

## Definition
Recursion is a programming technique where a function calls itself to solve smaller instances of the same problem.

## Key Characteristics

### Base Case
Every recursive function must have a terminating condition to prevent infinite loops.

### Recursive Case
The function calls itself with modified parameters that move toward the base case.

## Common Applications

1. **Tree Traversal**: In-order, pre-order, post-order traversals
2. **Divide and Conquer**: Merge sort, quick sort, binary search
3. **Mathematical Computations**: Factorial, Fibonacci sequence
4. **Backtracking**: N-Queens problem, Sudoku solvers

## Performance Considerations

- **Time Complexity**: Often equivalent to iterative solutions
- **Space Complexity**: O(n) due to call stack overhead
- **Tail Call Optimization**: Some languages optimize tail-recursive functions

## When to Use Recursion

- Problem has a naturally recursive structure (trees, graphs)
- Solution is more readable than iterative approach
- Stack depth won't cause overflow

## When to Avoid Recursion

- Performance is critical and iterative solution is equally clear
- Deep recursion may cause stack overflow
- Language doesn't support tail call optimization

**Conclusion**: Recursion is a fundamental technique with specific use cases, neither universally superior nor inferior to iteration.
