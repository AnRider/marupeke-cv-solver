from datetime import datetime
from pathlib import Path

import cv2


carpeta = Path(__file__).resolve().parents[1] / "data" / "capturas"
carpeta.mkdir(parents=True, exist_ok=True)

camara = cv2.VideoCapture(0)

try:
    if not camara.isOpened():
        raise RuntimeError("No se pudo abrir la camara.")

    titulo = "Pulsa la barra espaciadora para capturar"
    print("ESPACIO: capturar imagen | X o Q: salir")

    while True:
        correcto, imagen = camara.read()

        if not correcto:
            raise RuntimeError("No se pudo obtener una imagen.")

        cv2.imshow(titulo, imagen)
        tecla = cv2.waitKey(1) & 0xFF

        if cv2.getWindowProperty(titulo, cv2.WND_PROP_VISIBLE) < 1:
            break

        if tecla in (ord("q"), ord("Q")):
            break

        if tecla == ord(" "):
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            ruta = carpeta / f"captura_{fecha}.jpg"

            # Codificar con OpenCV y guardar mediante Python.
            correcto, datos = cv2.imencode(".jpg", imagen)

            if not correcto:
                raise RuntimeError("No se pudo codificar la imagen.")

            ruta.write_bytes(datos.tobytes())

            print(f"Imagen guardada: {ruta}")

finally:
    camara.release()
    cv2.destroyAllWindows()