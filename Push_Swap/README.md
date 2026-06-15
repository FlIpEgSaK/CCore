*This project has been created as part of the 42 curriculum by fida_sil.*

# push_swap

## Description

`push_swap` is an algorithmic project from the 42 curriculum. The objective is to sort a stack of unique integers in ascending order using a second auxiliary stack and a limited set of allowed operations.

The program receives the initial stack `a` through command-line arguments. It then calculates and prints a valid sequence of instructions that, when executed, sorts the stack with the smallest number at the top. Each instruction is printed on its own line and no extra output is produced.

This implementation focuses on:

* strict input validation;
* safe dynamic memory management;
* linked-list stack manipulation;
* normalized indexing of values;
* optimized handling of small stacks;
* chunk-based sorting for larger inputs.

## Project rules

At the beginning of the program:

* stack `a` contains a random number of unique positive and/or negative integers;
* stack `b` is empty;
* the goal is to sort stack `a` in ascending order.

The only allowed stack operations are:

| Operation | Description                                    |
| --------- | ---------------------------------------------- |
| `sa`      | Swap the first two elements of stack `a`.      |
| `sb`      | Swap the first two elements of stack `b`.      |
| `ss`      | Execute `sa` and `sb` at the same time.        |
| `pa`      | Push the top element of `b` to the top of `a`. |
| `pb`      | Push the top element of `a` to the top of `b`. |
| `ra`      | Rotate stack `a` upwards.                      |
| `rb`      | Rotate stack `b` upwards.                      |
| `rr`      | Execute `ra` and `rb` at the same time.        |
| `rra`     | Reverse rotate stack `a`.                      |
| `rrb`     | Reverse rotate stack `b`.                      |
| `rrr`     | Execute `rra` and `rrb` at the same time.      |

## Instructions

### Compilation

Compile the project with:

```sh
make
```
or
```sh
make all
```

This creates the executable:

```sh
./push_swap
```

Other available Makefile rules:

```sh
make clean
make fclean
make re
```

### Execution

Run the program with a list of integers:

```sh
./push_swap 2 1 3 6 5 8
```

Example output:

```txt
sa
pb
pb
pb
sa
pa
pa
pa
```

The program also supports receiving the numbers as a single or double quoted argument:

```sh
./push_swap "4 67 3 87 23"
./push_swap '4 67 3 87 23'
```

If no arguments are provided, the program prints nothing and exits normally:

```sh
./push_swap
```

### Error handling

For invalid input, the program writes:

```txt
Error
```

to the standard error output.

Invalid input includes:

* non-integer arguments;
* numbers outside the `int` range;
* duplicated numbers;
* an empty argument string.

Examples:

```sh
./push_swap 0 one 2 3
./push_swap 1 2 2
./push_swap 2147483648
./push_swap ""
```

## Implementation overview

### Stack representation

The stacks are implemented as doubly linked lists. Each node stores:

* the integer value;
* its final sorted index;
* a pointer to the next node;
* a pointer to the previous node.

The stack structure stores a pointer to the head node and the current stack size.

### Parsing and validation

The program accepts both classic multi-argument input and a single/double quoted string. When only one argument is provided, the string is split by spaces before the stack is initialized.

During initialization, each value is checked for:

* valid numeric syntax;
* integer overflow or underflow;
* duplicated values.

If an error is found, all allocated memory is freed before printing `Error` and exiting.

### Index assignment

Before sorting, each node receives a `final_index`, representing its position in the sorted order. This normalizes the input values and allows the sorting algorithm to work with ordered indexes instead of raw integer values.

The index assignment is done by collecting node pointers into an array, sorting those pointers by value, and then writing the final index back into each node.

### Small stack sorting

Small inputs are handled with specialized logic:

* 2 values: swap if needed;
* 3 values: direct `tiny_sort` logic;
* 4 or 5 values: push the smallest values to stack `b`, sort the remaining 3 values, then push everything back to stack `a`.

This avoids using the larger chunk algorithm when a shorter direct solution is possible.

### Chunk sorting

For larger inputs, the program uses a chunk-based strategy.

The algorithm pushes values from stack `a` to stack `b` according to their normalized indexes. The chunk size changes depending on the size of the input:

* up to 100 numbers: chunk size `13`;
* up to 500 numbers: chunk size `35`;
* above 500 numbers: chunk size `55`.

After all values are pushed to stack `b`, the program repeatedly brings the highest remaining index to the top of `b` and pushes it back to `a`. This restores stack `a` in sorted ascending order.

## Testing

### Count operations

```sh
ARG="4 67 3 87 23"
./push_swap $ARG | wc -l
```

### Validate with checker

Using the checker provided in the project resources:

```sh
ARG="4 67 3 87 23"
./push_swap $ARG | ./checker_linux $ARG
```

Expected result:

```txt
OK
```

### Useful test cases

```sh
./push_swap
./push_swap 1
./push_swap 2 1
./push_swap 1 2 3
./push_swap 3 2 1
./push_swap 5 4 3 2 1
./push_swap "3 2 1 0"
./push_swap 0 -1 42 -42 7
./push_swap 1 2 2
./push_swap 0 one 2
./push_swap 2147483648
./push_swap -2147483649
./push_swap ""
```

### Benchmark goals

For full validation and bonus eligibility, the subject expects:

* 100 random numbers sorted in fewer than 700 operations;
* 500 random numbers sorted in no more than 5500 operations.

## File structure

```txt
.
├── Makefile
├── README.md
├── push_swap.h
├── main.c
├── chunk_sort.c
├── error_free.c
├── ft_substr.c
├── push_command.c
├── reverse_rotate_command.c
├── rotate_command.c
├── split.c
├── stack_init.c
├── stack_utils.c
├── stack_utils2.c
├── stack_utils3.c
├── swap_command.c
└── tiny_sort.c
```

## Resources

* 42 push_swap subject.
* 42 Norm documentation.
* C manual pages for `write`, `malloc`, `free`, and `exit`.
* Documentation and articles about linked lists in C.
* Documentation and articles about sorting algorithms and algorithmic complexity.
* Push_swap visualizers and testers, used only to validate behavior and operation counts.
* https://www.youtube.com/results?search_query=oceano+42+push_swap
* https://42-cursus.gitbook.io/guide/2-rank-02/push_swap
* https://pt.scribd.com/document/801805143/push-swap
* https://medium.com/@jamierobertdawson push-swap-the-least-amount-of-moves-with-two-stacks-d1e76a71789a

### AI usage

AI was used to help draft and organize this README, improve wording, and summarize the implementation structure based on the existing source files.

AI was not used as a replacement for understanding the project. The code, debugging, testing, algorithmic decisions, and final submission responsibility are mine.
