# IMPORTANTE: Antes de volver a ejecutar el script, pulsa Esc en
# cualquiera de las ventanas de vista previa para cerrarlas todas.

# Para la prueba manual, ajusta la ruta y las salidas en el bloque principal.

from pathlib import Path

import cv2
import numpy as np

VENTANA, C = 31, 10  # Parámetros de binarización adaptativa
# Línea 123: Quieres guardar las imágenes preprocesadas en archivos PNG? True / False
# Línea 126: Qué tipos de salida quieres ver? (Línea 32/33)

def cargar_imagen(ruta):
    datos = np.frombuffer(Path(ruta).read_bytes(), dtype=np.uint8)
    imagen = cv2.imdecode(datos, cv2.IMREAD_COLOR)

    if imagen is None:
        raise ValueError(f"No se pudo abrir la imagen: {ruta}")

    return imagen


def preprocesar_imagen(original, *salidas, ventana=VENTANA, c=C):
    """Devolver un diccionario con las salidas solicitadas, sin guardar archivos.

    Si no se indican salidas, devolver solo la binarización adaptativa.
    """
    salidas = salidas or ("Imagen binaria",)
    disponibles = {
        "Original", "Escala de grises", "Contraste", "Imagen binaria",
        "Binaria Otsu", "Regiones oscuras", "Candidatas a casillas negras",
    }
    for nombre in salidas:
        if nombre not in disponibles:
            raise ValueError(f"Salida de preprocesado desconocida: {nombre}")

    resultados = {"Original": original}
    if set(salidas) == {"Original"}:
        return resultados

    gris = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
    resultados["Escala de grises"] = gris

    if any(nombre in salidas for nombre in ("Contraste", "Imagen binaria", "Binaria Otsu")):
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        contraste = clahe.apply(gris)
        resultados["Contraste"] = contraste

        if "Imagen binaria" in salidas or "Binaria Otsu" in salidas:
            suavizada = cv2.GaussianBlur(contraste, (3, 3), 0)

            if "Imagen binaria" in salidas:
                resultados["Imagen binaria"] = cv2.adaptiveThreshold(
                    suavizada, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY, ventana, c,
                )

            if "Binaria Otsu" in salidas:
                _, resultados["Binaria Otsu"] = cv2.threshold(
                    suavizada, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU,
                )

    if "Regiones oscuras" in salidas or "Candidatas a casillas negras" in salidas:
        gris_suavizada = cv2.GaussianBlur(gris, (5, 5), 0)
        _, mascara_oscuros = cv2.threshold(
            gris_suavizada, 0, 255,
            cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU,
        )
        resultados["Regiones oscuras"] = mascara_oscuros

        if "Candidatas a casillas negras" in salidas:
            lado_kernel = max(3, round(min(gris.shape) / 60))
            kernel = cv2.getStructuringElement(
                cv2.MORPH_RECT, (lado_kernel, lado_kernel),
            )
            resultados["Candidatas a casillas negras"] = cv2.morphologyEx(
                mascara_oscuros, cv2.MORPH_OPEN, kernel,
            )

    return {nombre: resultados[nombre] for nombre in salidas}


def guardar_preprocesadas(ruta, preprocesadas, *, parametros_adaptativos=None):
    """Guardar las versiones PNG en una carpeta junto a la captura."""

    ruta = Path(ruta)
    carpeta = ruta.parent / ruta.stem
    carpeta.mkdir(exist_ok=True)

    for nombre, imagen in preprocesadas.items():
        estilo = nombre.lower().replace(" ", "_")
        if estilo == "imagen_binaria" and parametros_adaptativos is not None:
            ventana, c = parametros_adaptativos
            estilo = f"{estilo}_{ventana}x{ventana}_c{c}"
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

    # / "capturas"
    # / "captura_20261205_162538_055400.jpg"

    / "imagenes"
    / "7x7"
    / "maru7x7_05_abajo.jpg"
)

    original = cargar_imagen(ruta)
    preprocesadas = preprocesar_imagen(original, "Imagen binaria")  # Cuál(es) tipos de salida quieres ver? (Línea 32/33)

    guardar_resultados = False   # Quieres guardar las imagenes?
    if guardar_resultados:
        carpeta = guardar_preprocesadas(
            ruta, preprocesadas, parametros_adaptativos=(VENTANA, C)
        )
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