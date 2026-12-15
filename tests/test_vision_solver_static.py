import cv2
import numpy as np
from time import perf_counter_ns
import pytest
import re

# internal
from src.img_preprocessing import cargar_imagen
from src.aux_tools.file_utils import DATA, save_result_image, save_result_data
from src.vision_solver import solve_visual_marupeke, solve_visual_marupeke_test

from pathlib import Path

IMAGES = Path(__file__).parents[1] / "data" / "imagenes"

# Camera photos: maru{N}x{N}_{number}_{angle}.jpg
PHOTOS = sorted(
    path for path in IMAGES.rglob("*.jpg")
    if re.search(r"_(frontal|arriba|abajo|izquierda|derecha)\.jpg$", path.name)
)

# Photos that fail now. If one starts working, pytest shows it as XPASS.
KNOWN_FAILURES = set()

def expected_size(path):
    """maru6x6_01_abajo.png -> 6"""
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
def test_solve_static(path, run_folder, record_property):
    name = path.stem
    I = cv2.resize(cargar_imagen(path), (1000, 1000))

    img_final, img_prob, img_sol, data = solve_visual_marupeke_test(I)
    
    data["imagen"] = str(path)

    # Tiempo total de esta foto, para el resumen
    times = data.get("times") or {}
    record_property("time_total", times.get("total", sum(times.values())))

    # Las que no se resuelven van a failures/
    ok = data["status"] and data["error"] is None
    folder = run_folder if ok else f"{run_folder}/failures"
    
    if img_prob is not None:
        save_result_image("solve_static", f"P3_prob_static_{name}", img_prob)
    if img_final is not None:
        save_result_image(folder, f"P2_sol_overlay_static_{name}", img_final)
    if img_sol is not None:
        save_result_image(folder, f"P2_sol_static_{name}", img_sol)
    if not ok:
        save_result_image(folder, f"P2_input_{name}", I)
    save_result_data(folder, f"P2_data_sol_static_{name}", data)

    if data["tablero_detectado"] is None:
        pytest.fail(f"board not read - {data['error']}")
    if not data["status"]:
        pytest.xfail(f"no solution - {data['error']}")

    size = expected_size(path)
    assert img_final is not None
    assert len(data["solucion"]) == size
    assert all(len(fila) == size for fila in data["solucion"])

"""
if __name__=="__main__":
    name = "maru6x6_01_abajo.png" 
    dir = DATA / "datasets" / name 
    I = cargar_imagen(dir)

    I = cv2.resize(I,[1000,1000])

    img_final, img_sol, data = solve_visual_marupeke_test(I)

    cv2.imshow("Original", I)
    cv2.imshow("Solucion", img_final)

    save_result_image('solve_static',f'sol_overlay_static_{name}',img_final)
    save_result_image('solve_static',f'sol_static_{name}',img_sol)
    save_result_data('solve_static',f'data_sol_static_{name}',data )

    cv2.waitKey(0)
    cv2.destroyAllWindows()
"""