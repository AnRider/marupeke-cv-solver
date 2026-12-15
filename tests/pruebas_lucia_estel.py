import re
from pathlib import Path

import cv2
import pytest

from src.img_preprocessing import cargar_imagen, preprocesar_imagen
from src.grid_alignment import align_grid, grid_border, GridCutOffError
from src.obtencion_matriz import obtener_matriz_puzzle


IMAGES = Path(__file__).parents[1] / "data" / "imagenes"

# Camera photos: maru{N}x{N}_{number}_{angle}.jpg
PHOTOS = sorted(
    path for path in IMAGES.rglob("*.jpg")
    if re.search(r"_(frontal|arriba|abajo|izquierda|derecha)\.jpg$", path.name)
)

# Photos that fail now. If one starts working, pytest shows it as XPASS.
KNOWN_FAILURES = {
    "maru5x5_04_derecha.jpg",
}

FRONTAL = [path for path in PHOTOS if "_frontal" in path.name][:5]


def expected_size(path):
    """maru9x9_02_abajo.jpg -> 9"""
    return int(re.search(r"maru(\d+)x", path.name).group(1))


def photo_params(paths):
    params = []
    for path in paths:
        marks = []
        if path.name in KNOWN_FAILURES:
            marks = [pytest.mark.xfail(reason="known failure")]
        params.append(pytest.param(path, id=path.name, marks=marks))
    return params


@pytest.mark.parametrize("path", photo_params(PHOTOS))
def test_grid_size(path):
    straight_binary, cells, matrix = align_grid(cargar_imagen(path))

    sol_matrix = obtener_matriz_puzzle(straight_binary, cells)

    print("Detected matrix:")
    for fila in sol_matrix:
        print(" ".join(fila))

    size = expected_size(path)
    assert len(cells) == size
    assert all(len(row) == size for row in cells)


@pytest.mark.parametrize("path", photo_params(FRONTAL))
def test_dark_background(path):
    photo = cargar_imagen(path)
    dark = cv2.copyMakeBorder(photo, 400, 400, 400, 400, cv2.BORDER_CONSTANT, value=(40, 40, 40))

    straight_binary, cells, matrix = align_grid(dark)

    sol_matrix = obtener_matriz_puzzle(straight_binary, cells)

    print("Detected matrix:")
    for fila in sol_matrix:
        print(" ".join(fila))

    assert len(cells) == expected_size(path)


@pytest.mark.parametrize("path", photo_params(FRONTAL))
def test_cut_off_grid(path):
    photo = cargar_imagen(path)
    corners = grid_border(preprocesar_imagen(photo, "Imagen binaria")["Imagen binaria"])

    # Keep only the left half of the grid
    middle = int((corners[:, 0].min() + corners[:, 0].max()) / 2)
    cut = photo[:, :middle].copy()

    with pytest.raises(GridCutOffError):
        align_grid(cut)


@pytest.mark.parametrize("angle", [30, 45, 60])
@pytest.mark.parametrize("path", photo_params(FRONTAL))
def test_rotated(path, angle):
    photo = cargar_imagen(path)
    height, width = photo.shape[:2]

    # Rotate around the centre, on a canvas big enough to keep the whole photo
    matrix = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1)
    cos, sin = abs(matrix[0, 0]), abs(matrix[0, 1])
    new_width = int(height * sin + width * cos)
    new_height = int(height * cos + width * sin)
    matrix[0, 2] += new_width / 2 - width / 2
    matrix[1, 2] += new_height / 2 - height / 2
    rotated = cv2.warpAffine(photo, matrix, (new_width, new_height), borderMode=cv2.BORDER_REPLICATE)

    straight_binary, cells, matrix = align_grid(rotated)

    sol_matrix = obtener_matriz_puzzle(straight_binary, cells)

    print("Detected matrix:")
    for fila in sol_matrix:
        print(" ".join(fila))

    assert len(cells) == expected_size(path)