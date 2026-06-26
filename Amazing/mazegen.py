"""Reusable Maze Generator
Example:
    from mazegen import MazeGenerator

    maze = MazeGenerator(
        width=20,
        height=15,
        entry=(0, 0),
        exit_=(19, 14),
        seed=42,
        perfect=True,
    )

    maze.generate()

    grid = maze.get_grid()
    solution = maze.get_solution()
"""

from collections import deque
import random


# ===================================#
# CONSTS, TYPES, DIRECTNS: l.52      #
# 42: l.69                           #
# CLS Maze Head: l.78                #
# _validate_parameters: l.111        #
# _reset_grid: l.131                 #
# _build_42_pattern: l.140           #
# _pattern_cells_at: l.175           #
# _free_cells_are_connected: l.186   #
# _get_open_neighbors: l.224         #
# _solve_shortest_path: l.244        #
# _reconstruct_path: l.264           #
# generate: l.283                    #
# get_grid: l.306                    #
# get_solution: l.310                #
# get_solution_positions: l.314      #
# _get_cell_marker: l.329            #
# _color_wall: l.349                 #
# render_ascii: l.356                #
# to_hex_lines: l.413                #
# _format_position: l.420            #
# to_output_text: l.426              #
# write_to_file: l.439               #
# _generate_backtracker: l.449       #
# _add_loops: l.471                  #
# _has_open_3x3: l.529               #
# _get_unvisited_neighbors: l.550    #
# _is_inside: l.570                  #
# _remove_wall_between: l.576        #
# ===================================#


NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8
ALL_WALLS = NORTH | EAST | SOUTH | WEST

Position = tuple[int, int]

DIRECTIONS: dict[str, tuple[int, int, int, int]] = {
    "N": (0, -1, NORTH, SOUTH),
    "E": (1, 0, EAST, WEST),
    "S": (0, 1, SOUTH, NORTH),
    "W": (-1, 0, WEST, EAST),
}

RESET_COLOR = "\033[0m"

PATTERN_42 = (
    "# #  ###",
    "# #    #",
    "###  ###",
    "  #  #  ",
    "  #  ###",
)


class MazeGenerator:
    """Generate and store a maze."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Position,
        exit_: Position,
        seed: int | None = None,
        perfect: bool = True,
        algorithm: str = "backtracker",
    ) -> None:
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit_
        self.seed = seed
        self.perfect = perfect
        self.algorithm = algorithm

        self.random = random.Random(seed)

        self.grid: list[list[int]] = [
            [ALL_WALLS for _ in range(width)]
            for _ in range(height)
        ]

        self.solution: list[str] = []
        self.blocked_cells: set[Position] = set()

        self._validate_parameters()

    def _validate_parameters(self) -> None:
        """Validate maze generation parameters."""
        if self.width <= 0:
            raise ValueError("WIDTH must be greater than 0")

        if self.height <= 0:
            raise ValueError("HEIGHT must be greater than 0")

        if not self._is_inside(self.entry):
            raise ValueError("ENTRY must be inside the maze bounds")

        if not self._is_inside(self.exit):
            raise ValueError("EXIT must be inside the maze bounds")

        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT must be different")

        if self.algorithm != "backtracker":
            raise ValueError(f"Unknown algorithm: {self.algorithm}")

    def _reset_grid(self) -> None:
        """Reset the maze grid to a fully closed state."""
        self.grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.solution = []
        self.blocked_cells = self._build_42_pattern()

    def _build_42_pattern(self) -> set[Position]:
        """Build the set of cells used to draw the 42 pattern."""
        pattern_height = len(PATTERN_42)
        pattern_width = len(PATTERN_42[0])

        if self.width < pattern_width or self.height < pattern_height:
            print("Error: maze too small to display the 42 pattern")
            return set()

        centered_x = (self.width - pattern_width) // 2
        centered_y = (self.height - pattern_height) // 2

        centered_cells = self._pattern_cells_at(centered_x, centered_y)

        if (
            self.entry not in centered_cells
            and self.exit not in centered_cells
            and self._free_cells_are_connected(centered_cells)
        ):
            return centered_cells

        for y in range(self.height - pattern_height + 1):
            for x in range(self.width - pattern_width + 1):
                cells = self._pattern_cells_at(x, y)

                if (
                    self.entry not in cells
                    and self.exit not in cells
                    and self._free_cells_are_connected(cells)
                ):
                    return cells

        print("Error: could not place the 42 pattern safely")
        return set()

    def _pattern_cells_at(self, origin_x: int, origin_y: int) -> set[Position]:
        """Return 42 pattern cells for a specific origin."""
        cells: set[Position] = set()

        for y, row in enumerate(PATTERN_42):
            for x, character in enumerate(row):
                if character == "#":
                    cells.add((origin_x + x, origin_y + y))

        return cells

    def _free_cells_are_connected(
        self,
        blocked_cells: set[Position],
    ) -> bool:
        """Return True if all non-blocked cells form one region."""
        free_cells: set[Position] = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in blocked_cells
        }

        if self.entry not in free_cells:
            return False

        visited: set[Position] = {self.entry}
        stack: list[Position] = [self.entry]

        while stack:
            current_x, current_y = stack.pop()

            for (
                dx,
                dy,
                _current_wall,
                _neighbor_wall,
            ) in DIRECTIONS.values():
                neighbor = (current_x + dx, current_y + dy)

                if (
                    neighbor in free_cells
                    and neighbor not in visited
                ):
                    visited.add(neighbor)
                    stack.append(neighbor)

        return visited == free_cells

    def _get_open_neighbors(
        self,
        position: Position,
    ) -> list[tuple[Position, str]]:
        """Return reachable neighbors and the direction used to reach them."""
        open_neighbors: list[tuple[Position, str]] = []
        x, y = position

        for direction, values in DIRECTIONS.items():
            dx, dy, current_wall, _neighbor_wall = values
            neighbor = (x + dx, y + dy)

            if (
                self._is_inside(neighbor)
                and not self.grid[y][x] & current_wall
            ):
                open_neighbors.append((neighbor, direction))

        return open_neighbors

    def _solve_shortest_path(self) -> list[str]:
        """Find the shortest path from entry to exit using BFS."""
        queue: deque[Position] = deque([self.entry])
        visited: set[Position] = {self.entry}
        parents: dict[Position, tuple[Position, str]] = {}

        while queue:
            current = queue.popleft()

            if current == self.exit:
                return self._reconstruct_path(parents)

            for neighbor, direction in self._get_open_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parents[neighbor] = (current, direction)
                    queue.append(neighbor)

        raise ValueError("No path from entry to exit")

    def _reconstruct_path(
        self,
        parents: dict[Position, tuple[Position, str]],
    ) -> list[str]:
        """Rebuild the path from exit back to entry."""
        path: list[str] = []
        current = self.exit

        while current != self.entry:
            if current not in parents:
                raise ValueError("Could not reconstruct solution path")

            previous, direction = parents[current]
            path.append(direction)
            current = previous

        path.reverse()
        return path

    def generate(self) -> None:
        """Generate the maze and compute its solution path."""
        self._reset_grid()

        if self.algorithm == "backtracker":
            visited = self._generate_backtracker()
        else:
            raise ValueError(f"Unknown algorithm: {self.algorithm}")

        expected_cells = (
            self.width * self.height - len(self.blocked_cells)
        )

        if len(visited) != expected_cells:
            raise ValueError(
                "Maze generation left unreachable cells"
            )

        if not self.perfect:
            self._add_loops()

        self.solution = self._solve_shortest_path()

    def get_grid(self) -> list[list[int]]:
        """Return the maze grid."""
        return self.grid

    def get_solution(self) -> list[str]:
        """Return the solution path as directions."""
        return self.solution

    def get_solution_positions(self) -> set[Position]:
        """Return all positions used by the solution path."""
        if not self.solution:
            return set()

        positions: set[Position] = {self.entry}
        current = self.entry

        for direction in self.solution:
            dx, dy, _current_wall, _neighbor_wall = DIRECTIONS[direction]
            current = (current[0] + dx, current[1] + dy)
            positions.add(current)

        return positions

    def _get_cell_marker(
        self,
        position: Position,
        path_positions: set[Position],
    ) -> str:
        """Symbols for Entry, Exit, 42 Blocked cells and Path"""
        if position in self.blocked_cells:
            return "█"

        if position == self.entry:
            return "$"

        if position == self.exit:
            return "&"

        if position in path_positions:
            return "."

        return " "

    def _color_wall(self, text: str, wall_color: str) -> str:
        """Apply a terminal color to wall text."""
        if wall_color == "":
            return text

        return f"{wall_color}{text}{RESET_COLOR}"

    def render_ascii(
        self,
        show_path: bool = True,
        wall_color: str = "",
    ) -> str:
        """Return an ASCII representation of the maze."""
        path_positions: set[Position] = set()

        if show_path:
            path_positions = self.get_solution_positions()

        lines: list[str] = []

        for y in range(self.height):
            top_line = self._color_wall("+", wall_color)

            if self.grid[y][0] & WEST:
                middle_line = self._color_wall("|", wall_color)
            else:
                middle_line = " "

            for x in range(self.width):
                cell = self.grid[y][x]
                position = (x, y)

                if cell & NORTH:
                    top_line += self._color_wall("---+", wall_color)
                else:
                    top_line += "   "
                    top_line += self._color_wall("+", wall_color)

                marker = self._get_cell_marker(position, path_positions)
                middle_line += f" {marker} "

                if cell & EAST:
                    middle_line += self._color_wall("|", wall_color)
                else:
                    middle_line += " "

            lines.append(top_line)
            lines.append(middle_line)

        bottom_line = self._color_wall("+", wall_color)

        for x in range(self.width):
            cell = self.grid[self.height - 1][x]

            if cell & SOUTH:
                bottom_line += self._color_wall("---+", wall_color)
            else:
                bottom_line += "   "
                bottom_line += self._color_wall("+", wall_color)

        lines.append(bottom_line)

        return "\n".join(lines)

    def to_hex_lines(self) -> list[str]:
        """Convert the maze grid into hexadecimal output lines."""
        return [
            "".join(format(cell, "X") for cell in row)
            for row in self.grid
        ]

    def _format_position(self, position: Position) -> str:
        """Format a position as x,y."""
        x, y = position

        return f"{x},{y}"

    def to_output_text(self) -> str:
        """Convert the full maze output into the subject file format."""
        if not self.solution:
            raise ValueError("Maze has not been generated yet")

        lines = self.to_hex_lines()
        lines.append("")
        lines.append(self._format_position(self.entry))
        lines.append(self._format_position(self.exit))
        lines.append("".join(self.solution))

        return "\n".join(lines) + "\n"

    def write_to_file(self, output_file: str) -> None:
        """Write the maze output to a file."""
        try:
            with open(output_file, "w", encoding="utf-8") as file:
                file.write(self.to_output_text())
        except OSError as error:
            raise ValueError(
                f"Could not write output file: {output_file}"
            ) from error

    def _generate_backtracker(self) -> set[Position]:
        """Generate a perfect maze using iterative DFS backtracking."""
        visited: set[Position] = set()
        stack: list[Position] = []

        start = self.entry
        visited.add(start)
        stack.append(start)

        while stack:
            current = stack[-1]
            neighbors = self._get_unvisited_neighbors(current, visited)

            if neighbors:
                neighbor = self.random.choice(neighbors)
                self._remove_wall_between(current, neighbor)
                visited.add(neighbor)
                stack.append(neighbor)
            else:
                stack.pop()
        return visited

    def _add_loops(self) -> None:
        """Remove some internal walls to create cycles."""
        candidates: list[tuple[Position, Position, int, int]] = []

        for y in range(self.height):
            for x in range(self.width):
                current = (x, y)

                if current in self.blocked_cells:
                    continue

                for direction in ("E", "S"):
                    dx, dy, current_wall, neighbor_wall = DIRECTIONS[direction]
                    neighbor = (x + dx, y + dy)

                    if not self._is_inside(neighbor):
                        continue

                    if neighbor in self.blocked_cells:
                        continue

                    if self.grid[y][x] & current_wall:
                        candidates.append(
                            (
                                current,
                                neighbor,
                                current_wall,
                                neighbor_wall,
                            )
                        )

        self.random.shuffle(candidates)

        loops_to_add = max(1, len(candidates) // 20)
        loops_added = 0

        for (
            current,
            neighbor,
            current_wall,
            neighbor_wall,
        ) in candidates:
            current_x, current_y = current
            neighbor_x, neighbor_y = neighbor

            self.grid[current_y][current_x] &= ~current_wall
            self.grid[neighbor_y][neighbor_x] &= ~neighbor_wall

            if self._has_open_3x3():
                self.grid[current_y][current_x] |= current_wall
                self.grid[neighbor_y][neighbor_x] |= neighbor_wall
                continue

            loops_added += 1

            if loops_added >= loops_to_add:
                break

    def _has_open_3x3(self) -> bool:
        """Return True if the maze contains a fully open 3x3 area."""
        for start_y in range(self.height - 2):
            for start_x in range(self.width - 2):
                fully_open = True

                for y in range(start_y, start_y + 3):
                    for x in range(start_x, start_x + 2):
                        if self.grid[y][x] & EAST:
                            fully_open = False

                for y in range(start_y, start_y + 2):
                    for x in range(start_x, start_x + 3):
                        if self.grid[y][x] & SOUTH:
                            fully_open = False

                if fully_open:
                    return True

        return False

    def _get_unvisited_neighbors(
        self,
        position: Position,
        visited: set[Position],
    ) -> list[Position]:
        """Return valid neighboring cells that were not visited yet."""
        neighbors: list[Position] = []
        x, y = position

        for dx, dy, _current_wall, _neighbor_wall in DIRECTIONS.values():
            neighbor = (x + dx, y + dy)

            if (
                self._is_inside(neighbor)
                and neighbor not in visited
                and neighbor not in self.blocked_cells
            ):
                neighbors.append(neighbor)
        return neighbors

    def _is_inside(self, position: Position) -> bool:
        """Return True if the position is inside the maze bounds."""
        x, y = position

        return 0 <= x < self.width and 0 <= y < self.height

    def _remove_wall_between(
        self,
        current: Position,
        neighbor: Position,
    ) -> None:
        """Remove the shared wall between two neighboring cells."""
        current_x, current_y = current
        neighbor_x, neighbor_y = neighbor

        dx = neighbor_x - current_x
        dy = neighbor_y - current_y

        for step_x, step_y, current_wall, neighbor_wall in DIRECTIONS.values():
            if dx == step_x and dy == step_y:
                self.grid[current_y][current_x] &= ~current_wall
                self.grid[neighbor_y][neighbor_x] &= ~neighbor_wall
                return

        raise ValueError("Cells are not adjacent")
