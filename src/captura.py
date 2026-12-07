from pathlib import Path

import cv2
import numpy as np

def cargar_imagen(ruta):
    datos = np.frombuffer(Path(ruta).read_bytes(), dtype=np.uint8)
    imagen = cv2.imdecode(datos, cv2.IMREAD_COLOR)

    if imagen is None:
        raise ValueError(f"No se pudo abrir la imagen: {ruta}")

    return imagen


def preprocesar_imagen(original):
    """Generar las versiones preprocesadas de una imagen BGR."""

    gris = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8),
    )
    contraste = clahe.apply(gris)

    suavizada = cv2.GaussianBlur(contraste, (3, 3), 0)

    binaria = cv2.adaptiveThreshold(
        suavizada,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10,
    )

    _, binaria_otsu = cv2.threshold(
        suavizada,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )

    return {
        "Original": original,
        "Escala de grises": gris,
        "Contraste": contraste,
        "Imagen binaria": binaria,
        "Binaria Otsu": binaria_otsu,
    }


if __name__ == "__main__":
    ruta = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "capturas"
    / "captura_20261205_162538_055400.jpg"
)
    # ruta = Path(
        # r"G:\Mi unidad\Marupeke\4x4\maru4x4_01_frontal.jpg"
        # r"G:\Mi unidad\IMG_8995.JPG"
    # )

    original = cargar_imagen(ruta)
    preprocesadas = preprocesar_imagen(original)

    # Mostrar los resultados con el mismo tamaño.
    alto, ancho = original.shape[:2]
    escala = min(1.0, 700 / max(alto, ancho))
    tamano = (round(ancho * escala), round(alto * escala))

    for nombre, imagen in preprocesadas.items():
        vista = cv2.resize(imagen, tamano)
        cv2.imshow(nombre, vista)

    cv2.waitKey(0)
    cv2.destroyAllWindows()