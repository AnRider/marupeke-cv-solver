# Tests grid_alignment and obtener_matriz_puzzle together:
# the matrix read from each photo must be a valid puzzle for the solver,
# and the same as the one read from the frontal photo of the same puzzle.
# Run it from the project root: python -m pytest tests/test_marupeke_detection.py
# Only the photos that fail show their matrix.

import contextlib
import io
import re
from pathlib import Path

import pytest

from src.img_preprocessing import cargar_imagen
from src.grid_alignment import align_grid
from src.obtencion_matriz import obtener_matriz_puzzle
from src.marupeke_solver import MarupekeSolver


IMAGES = Path(__file__).parents[1] / "data" / "imagenes"

# Camera photos: maru{N}x{N}_{number}_{angle}.jpg
PHOTOS = sorted(
    path for path in IMAGES.rglob("*.jpg")
    if re.search(r"_(frontal|arriba|abajo|izquierda|derecha)\.jpg$", path.name)
)
ANGLED = [path for path in PHOTOS if "_frontal" not in path.name]

def read_matrix(path):
    straight_binary, cells, matrix = align_grid(cargar_imagen(path))
    return obtener_matriz_puzzle(straight_binary, cells)


def photo_params(paths):
    return [pytest.param(path, id=path.name) for path in paths]


def matrix_text(puzzle):
    return "\n".join(" ".join(row) for row in puzzle)


@pytest.mark.parametrize("path", photo_params(PHOTOS))
def test_matrix_has_solution(path):
    puzzle = read_matrix(path)

    try:
        with contextlib.redirect_stdout(io.StringIO()):  # the solver prints a lot
            solution = MarupekeSolver(puzzle)
    except ValueError as error:  # e.g. 3 equal symbols in a row
        solution = None
        reason = str(error)
    else:
        reason = "the solver found no solution"

    assert solution is not None, f"{reason}\n{path.name}\n{matrix_text(puzzle)}"


@pytest.mark.parametrize("path", photo_params(ANGLED))
def test_same_matrix_as_frontal(path):
    frontal = path.with_name(re.sub(r"_[a-z]+\.jpg$", "_frontal.jpg", path.name))
    puzzle = read_matrix(path)
    expected = read_matrix(frontal)

    assert puzzle == expected, (
        f"\n{path.name}\n{matrix_text(puzzle)}\n\n{frontal.name}\n{matrix_text(expected)}"
    )