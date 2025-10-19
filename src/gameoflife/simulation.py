from collections.abc import Callable
import random
import itertools
import subprocess
from typing import Literal
import click
import time
import copy
import platform



class ConwayGOL:
    """Simulation class for Conway's Game of Life."""

    def __init__(
        self,
        *,
        size: int,
        n_sources: int,
        source_gain_if_n_neighbours: int = 3,
        source_loss_if_n_neighbours_lt: int = 2,
        source_loss_if_n_neighbours_gt: int = 3,
    ) -> None:
        """Initialise a new GOL simulation.

        Parameters
        ----------
        size : int
            size of grid measured as axis length
            must be at least 10
        n_sources : int
            number of sources to add to the grid
            must be at least 1
        """
        _min_grid_size: int = 10

        if size < _min_grid_size:
            raise ValueError("Grid dimension must be >= 10")
        if n_sources < 1:
            raise ValueError("At least one source required")

        self._styles: dict[Literal["source", "plain"], str] = {
            "source": click.style("■", fg="yellow"),
            "plain": click.style("■", fg="white"),
        }

        self._size: int = size
        self._grid: list[list[str]]
        self._simulation_steps: list[list[list[str]]]
        self._sources: list[tuple[int, int]]
        self._grid, self._sources = self._generate_grid(n_sources=n_sources)
        self._simulation_steps = [copy.deepcopy(self._grid)]
        self._criteria: dict[str, Callable[[int], bool]] = {
            "source_lost_if": lambda x: x > source_loss_if_n_neighbours_gt
            or x < source_loss_if_n_neighbours_lt,
            "source_gained_if": lambda x: x == source_gain_if_n_neighbours,
        }

    def __str__(self) -> str:
        """Return String representation."""
        return "\n".join("".join(column for column in row) for row in self._grid)

    def _generate_grid(
        self, n_sources: int
    ) -> tuple[list[list[str]], list[tuple[int, int]]]:
        """Generate a random grid for GOL from the given arguments."""
        _grid: list[list[str]] = [[self._styles["plain"]] * self._size] * self._size
        _sources: list[tuple[int, int]] = []
        _random_coords: list[tuple[int, int]] = [
            (random.randint(0, self._size - 1), random.randint(0, self._size - 1))
            for _ in range(n_sources)
        ]
        for coord in _random_coords:
            _grid[coord[0]][coord[1]] = self._styles["source"]
            for square in self._get_neighbours(coord, no_diags=True):
                _grid[square[0]][square[1]] = self._styles["source"]
            _sources.append(coord)
        return _grid, _sources

    def _get_neighbours(
        self,
        coords: tuple[int, int],
        *,
        no_diags: bool = False,
        conditional_value: str | None = None,
    ) -> list[tuple[int, int]]:
        _neighbour_indices: list[tuple[int, int]] = [(0, 1), (1, 0), (-1, 0), (0, -1)]

        if not no_diags:
            _neighbour_indices += [(1, 1), (-1, 1), (1, -1), (-1, -1)]

        _neighbours: list[tuple[int, int]] = []

        for x, y in _neighbour_indices:
            if coords[1] + y >= self._size:
                continue
            if coords[0] + x >= self._size:
                continue
            if conditional_value is not None and self._grid[y][x] == conditional_value:
                continue
            _neighbours.append((x, y))
        return _neighbours

    def _simulate_cell(self, coords: tuple[int, int]) -> None:
        """Determine next stage of simulation for cell."""
        _source_neighbours = self._get_neighbours(
            coords, conditional_value=self._styles["source"]
        )

        _n_sources: int = len(_source_neighbours)
        _target_row: list[str] = self._simulation_steps[-1][coords[1]]

        if self._criteria["source_lost_if"](_n_sources):
            _target_row[coords[0]] = self._styles["plain"]
        elif self._criteria["source_gain_if"](_n_sources):
            _target_row[coords[0]] = self._styles["source"]

    def run(self, *, n_steps: int | None = None) -> None:
        """Run the simulation."""
        _n_steps: int = 0
        while n_steps is None or _n_steps < n_steps:
            for coords in itertools.product(range(self._size), range(self._size)):
                self._simulate_cell(coords)
            click.echo(self)
            time.sleep(0.1)
            click.clear()


if __name__ in "__main__":
    ConwayGOL(size=30, n_sources=60).run()
