from contextlib import closing
from datetime import datetime
from pathlib import Path

import cv2


def capturar_fotogramas(indice=0):
    """Entregar los fotogramas de la cámara uno a uno."""
    camara = cv2.VideoCapture(indice)

    try:
        if not camara.isOpened():
            raise RuntimeError("No se pudo abrir la cámara.")

        while True:
            correcto, imagen = camara.read()
            if not correcto:
                raise RuntimeError("No se pudo obtener una imagen.")

            yield imagen
    finally:
        camara.release()


def prueba_manual():
    """Mostrar la cámara y guardar una captura al pulsar Espacio."""
    carpeta = Path(__file__).resolve().parents[1] / "data" / "capturas"
    carpeta.mkdir(parents=True, exist_ok=True)

    titulo = "Pulsa la barra espaciadora para capturar"
    print("ESPACIO: capturar imagen | X o Q: salir")

    try:
        with closing(capturar_fotogramas()) as fotogramas:
            for imagen in fotogramas:
                cv2.imshow(titulo, imagen)
                tecla = cv2.waitKey(1) & 0xFF

                if cv2.getWindowProperty(titulo, cv2.WND_PROP_VISIBLE) < 1:
                    break

                if tecla in (ord("q"), ord("Q")):
                    break

                if tecla == ord(" "):
                    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    ruta = carpeta / f"captura_{fecha}.jpg"

                    correcto, datos = cv2.imencode(".jpg", imagen)
                    if not correcto:
                        raise RuntimeError("No se pudo codificar la imagen.")

                    ruta.write_bytes(datos.tobytes())
                    print(f"Imagen guardada: {ruta}")
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    prueba_manual()