# IMPORTANTE: Antes de volver a ejecutar el script, pulsa Esc en
# cualquiera de las ventanas de vista previa para cerrarlas todas.

# Cambia el path de la imagen de prueba en línea 108 según la
# imagen que quieras usar.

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

    # Conservar líneas y símbolos con iluminación no uniforme.
    binaria = cv2.adaptiveThreshold(
        suavizada,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10,
    )

    # Mantener Otsu como comparación.
    _, binaria_otsu = cv2.threshold(
        suavizada,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )

    # Detectar regiones oscuras usando la imagen en escala de grises.
    gris_suavizada = cv2.GaussianBlur(gris, (5, 5), 0)

    _, mascara_oscuros = cv2.threshold(
        gris_suavizada,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU,
    )

    # Eliminar estructuras finas y conservar regiones oscuras grandes.
    lado_kernel = max(3, round(min(gris.shape) / 60))
    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (lado_kernel, lado_kernel),
    )

    mascara_negras = cv2.morphologyEx(
        mascara_oscuros,
        cv2.MORPH_OPEN,
        kernel,
    )

    return {
        "Original": original,
        "Escala de grises": gris,
        "Contraste": contraste,
        "Imagen binaria": binaria,
        "Binaria Otsu": binaria_otsu,
        "Regiones oscuras": mascara_oscuros,
        "Candidatas a casillas negras": mascara_negras,
    }

def guardar_preprocesadas(ruta, preprocesadas):
    """Guardar las versiones PNG en una carpeta junto a la captura."""

    ruta = Path(ruta)
    carpeta = ruta.parent / ruta.stem
    carpeta.mkdir(exist_ok=True)

    for nombre, imagen in preprocesadas.items():
        estilo = nombre.lower().replace(" ", "_")
        destino = carpeta / f"{ruta.stem}_{estilo}.png"

        correcto, datos = cv2.imencode(".png", imagen)
        if not correcto:
            raise OSError(f"No se pudo codificar la imagen: {destino}")

        destino.write_bytes(datos.tobytes())

    return carpeta

if __name__ == "__main__":
    ruta = (
    Path(__file__).resolve().parents[1]
    / "data"

    / "capturas"
    / "captura_20261205_162538_055400.jpg"

    # / "imagenes"
    # / "10x10"
    # / "maru10x10_05_derecha.jpg"
)

    original = cargar_imagen(ruta)
    preprocesadas = preprocesar_imagen(original)

    carpeta = guardar_preprocesadas(ruta, preprocesadas)
    print(f"Imágenes guardadas en: {carpeta}")

    mostrar_vista_previa = True

    if mostrar_vista_previa:
        alto, ancho = original.shape[:2]
        escala = min(1.0, 700 / max(alto, ancho))
        tamano = (round(ancho * escala), round(alto * escala))

        for nombre, imagen in preprocesadas.items():
            cv2.namedWindow(nombre, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(nombre, *tamano)
            cv2.imshow(nombre, imagen)

        cv2.waitKey(0)
        cv2.destroyAllWindows()