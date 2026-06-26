*This project has been created as part of the 42 curriculum by fida-sil.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator that reads its settings from a configuration file.

The program:

* generates a random maze;
* supports reproducible generation through a seed;
* supports perfect and imperfect mazes;
* places a visible `42` made of fully closed cells;
* finds the shortest path from the entry to the exit;
* writes the maze using hexadecimal wall encoding;
* displays the maze interactively in the terminal;
* provides a reusable `MazeGenerator` class.

All non-blocked maze cells are connected, neighbouring walls remain coherent, external borders stay closed, and fully open 3×3 areas are prevented.

## Instructions

### Requirements

* Python 3.10 or later
* `pip`
* `make`

The program itself only uses the Python standard library.

### Install development tools

```bash
make install
```

This installs the tools required to build and check the project, including:

* `build`
* `flake8`
* `mypy`

### Run the program

```bash
python3 a_maze_ing.py config.txt
```

Alternatively:

```bash
make run
```

The program requires exactly one argument: the path to the configuration file.

### Interactive controls

After generating the maze, the following menu is displayed:

```text
1: regenerate maze
2: show/hide path
3: change wall colour
4: quit
```

The terminal display uses the following symbols:

```text
$  Entry
&  Exit
.  Shortest path
█  Fully closed cell belonging to the 42 pattern
```

### Other Makefile rules

```bash
make debug
make lint
make clean
make build
```

* `debug` runs the program using Python's `pdb` debugger.
* `lint` runs `flake8` and `mypy` with the required flags.
* `clean` removes cache files and temporary build directories.
* `build` rebuilds the reusable `mazegen` package.

## Configuration File

The configuration file contains one `KEY=VALUE` pair per line.

Empty lines and lines beginning with `#` are ignored.

Example:

```ini
# Default A-Maze-ing config
WIDTH=18
HEIGHT=20
ENTRY=0,0
EXIT=17,19
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=4200
ALGORITHM=backtracker
```

### Configuration keys

| Key           | Required | Description                                           |
| ------------- | -------: | ----------------------------------------------------- |
| `WIDTH`       |      Yes | Number of columns. Must be greater than zero.         |
| `HEIGHT`      |      Yes | Number of rows. Must be greater than zero.            |
| `ENTRY`       |      Yes | Entry coordinates in `x,y` format.                    |
| `EXIT`        |      Yes | Exit coordinates in `x,y` format.                     |
| `OUTPUT_FILE` |      Yes | File where the generated maze is written.             |
| `PERFECT`     |      Yes | `True` creates a perfect maze; `False` adds cycles.   |
| `SEED`        |       No | Integer used to reproduce the same generation.        |
| `ALGORITHM`   |       No | Maze-generation algorithm. Defaults to `backtracker`. |

The entry and exit:

* must be inside the maze;
* must be different;
* cannot belong to the blocked `42` pattern.

Duplicate keys, unknown boolean values, invalid coordinates and malformed lines are rejected with a clear error message.

The currently supported generation algorithm is:

```text
backtracker
```

## Output File Format

Each maze cell is represented by one uppercase hexadecimal digit.

The four least significant bits describe the cell walls:

| Bit | Value | Direction |
| --: | ----: | --------- |
|   0 |   `1` | North     |
|   1 |   `2` | East      |
|   2 |   `4` | South     |
|   3 |   `8` | West      |

A bit set to `1` means that the wall is closed.
A bit set to `0` means that the wall is open.

Examples:

```text
F = 1111
```

All four walls are closed.

```text
A = 1010
```

The East and West walls are closed, while North and South are open.

The cells are written row by row, with one maze row per line.

After the grid, the file contains:

1. an empty line;
2. the entry coordinates;
3. the exit coordinates;
4. the shortest valid path using `N`, `E`, `S` and `W`.

Example structure:

```text
D395
AC53
C547

0,0
3,2
ESSE
```

All output lines end with a newline character.

## Maze Generation Algorithm

The maze is generated using an iterative depth-first search backtracker.

The algorithm starts at the entry and keeps:

* a `visited` set containing cells already discovered;
* a stack containing the current DFS path.

For the current cell, the algorithm finds neighbouring cells that:

* are inside the maze;
* have not been visited;
* do not belong to the blocked `42` pattern.

A random valid neighbour is chosen. The shared wall is removed from both cells, the neighbour is marked as visited, and it is added to the stack.

When the current cell has no unvisited neighbours, it is removed from the stack. This moves the algorithm back to the previous cell and continues the search from there.

### Perfect maze

During the initial generation, walls are only removed towards unvisited cells.

This keeps the maze connected while preventing cycles. The resulting structure is a tree, meaning that there is exactly one path between any two free cells.

When:

```ini
PERFECT=True
```

this initial tree is kept unchanged.

### Imperfect maze

When:

```ini
PERFECT=False
```

additional internal walls are removed after the initial maze has been generated.

These extra openings create cycles and alternative routes. Any removal that would create a fully open 3×3 area is rejected.

### Why this algorithm was chosen

The iterative backtracker was chosen because it:

* is straightforward to understand and test;
* naturally creates connected perfect mazes;
* works well with random neighbour selection;
* creates long and visually interesting corridors;
* can avoid blocked cells;
* avoids Python recursion-depth limitations by using an explicit stack.

## Shortest Path

The shortest path is calculated separately using breadth-first search.

BFS uses a queue and explores the maze in layers:

* first all cells one step away from the entry;
* then all cells two steps away;
* then all cells three steps away;
* and so on.

Because cells are explored in increasing distance from the entry, the first time the exit is reached corresponds to the smallest possible number of steps.

For every discovered cell, the program stores:

* the previous cell;
* the direction used to reach it.

The path is then reconstructed from the exit back to the entry and reversed before being written to the output file.

## The 42 Pattern

The `42` is represented using fully closed cells.

Before generation, the program tries to place the pattern near the centre of the maze. A position is accepted only when:

* it does not contain the entry;
* it does not contain the exit;
* all remaining free cells stay connected.

If the maze is too small to contain the pattern, the program prints an error message and generates the maze without it.

## Reusable Maze Generator

The reusable generation logic is implemented in:

```text
mazegen.py
```

The module provides the `MazeGenerator` class and can be imported into another Python project.

A built package is available at the repository root:

```text
mazegen-1.0.0-py3-none-any.whl
```

### Build the package

```bash
make build
```

The project can also be built directly with:

```bash
python3 -m build
```

### Install the wheel

It is recommended to test the package inside a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install ./mazegen-1.0.0-py3-none-any.whl
```

### Basic usage

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_=(19, 14),
    seed=42,
    perfect=True,
    algorithm="backtracker",
)

maze.generate()

grid = maze.get_grid()
solution = maze.get_solution()

print(grid)
print("".join(solution))
```

### Custom parameters

The constructor accepts:

```python
MazeGenerator(
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_: tuple[int, int],
    seed: int | None = None,
    perfect: bool = True,
    algorithm: str = "backtracker",
)
```

### Accessing generated data

```python
grid = maze.get_grid()
```

Returns the maze structure as a two-dimensional list of wall values.

```python
solution = maze.get_solution()
```

Returns the shortest path as a list of `N`, `E`, `S` and `W` directions.

```python
positions = maze.get_solution_positions()
```

Returns the positions crossed by the solution.

```python
text = maze.render_ascii()
```

Returns an ASCII representation of the maze.

```python
maze.write_to_file("maze.txt")
```

Writes the maze using the required hexadecimal output format.

## Team and Project Management

### Team

This project was completed individually by:

* `fida-sil`

### Responsibilities

As the only team member, I was responsible for:

* configuration parsing;
* maze generation;
* wall encoding;
* perfect and imperfect maze support;
* shortest-path calculation;
* placement of the 42 pattern;
* terminal rendering and interactions;
* error handling;
* reusable-package creation;
* testing and documentation.

### Planning and evolution

The project was developed incrementally:

1. Understand the hexadecimal wall representation.
2. Create the reusable grid and wall model.
3. Implement maze generation with DFS backtracking.
4. Add configuration parsing and validation.
5. Implement shortest-path calculation with BFS.
6. Add output-file generation.
7. Add the terminal representation and interactions.
8. Add the closed-cell 42 pattern.
9. Add imperfect-maze support and the 3×3 restriction.
10. Package the generator as an installable wheel.
11. Test error cases, reproducibility and maze validity.

The initial plan focused only on creating a valid perfect maze. It later evolved to include stronger validation, blocked-cell connectivity, imperfect mazes, interactive controls and reusable packaging.

### What worked well

* Separating the command-line program from `MazeGenerator`.
* Representing walls with bitmasks.
* Using an explicit stack for DFS.
* Using BFS independently for the shortest path.
* Using a private seeded random generator.
* Testing many dimensions, seeds and invalid configurations.

### What could be improved

* Add more generation algorithms.
* Add animated generation and solution display.
* Add automated unit tests using `pytest` or `unittest`.
* Improve the terminal interface and add separate colours for the 42 pattern.
* Expand the reusable API with additional generation statistics.

### Tools used

* Python 3.10
* Git
* Make
* `venv`
* `pip`
* `build`
* `flake8`
* `mypy`
* `pdb`
* the output validation script provided with the subject

## Resources

The following resources were used to understand the concepts and tools involved:

* Python documentation — `random.Random`
* Python documentation — `collections.deque`
* Python documentation — sets, dictionaries and type hints
* Python Packaging User Guide — `pyproject.toml`, source distributions and wheels
* PEP 257 — docstring conventions
* PEP 484 — type hints
* Flake8 documentation
* Mypy documentation
* Depth-first search and recursive-backtracker references
* Breadth-first search and shortest-path references
* Graph theory references concerning trees, connectivity and cycles

### Use of AI

AI tools were used to:

* discuss the project architecture;
* explain DFS, BFS, queues, stacks and wall bitmasks;
* review code and subject compliance;
* propose edge cases and testing strategies;
* help identify unclear technical explanations;
* improve the structure and wording of the documentation.

All AI suggestions were reviewed, tested and adapted before being included. The generated maze logic, output and error handling were verified using linting, static type checking, manual tests, the supplied validator and additional stress tests.
