import cv2
import numpy as np
# Importamos tu función desde tu archivo (cambia 'detector_matriz' por el nombre de tu archivo sin .py)
from obtencion_matriz import obtener_matriz_puzzle

# 1. Cargar la imagen de prueba en escala de grises
img = cv2.imread("../imagenes/4x4/06-10/maru4x4_6.png", cv2.IMREAD_GRAYSCALE)

# Simulamos el trabajo de tu compañero (binarizar la imagen a 0 y 255)
_, img_binaria = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)

# 2. Definir manualmente los bordes exteriores del tablero en píxeles
# (En la segunda imagen de 10x10 que pasaste, el tablero ocupa casi toda la imagen)
h, w = img_binaria.shape
filas = 10      # Pon 4 si usas la primera imagen, o 10 si usas la segunda
columnas = 10   # Pon 4 si usas la primera imagen, o 10 si usas la segunda

# Margen exterior aproximado de la foto donde empieza el tablero
x_inicio, y_inicio = int(w * 0.04), int(h * 0.03)
x_fin, y_fin = int(w * 0.94), int(h * 0.94)

ancho_celda = (x_fin - x_inicio) // columnas
alto_celda = (y_fin - y_inicio) // filas

# 3. Construir la estructura celdas[i][j] = (x, y, ancho, alto) que te pasará tu compañero
celdas = []
for i in range(filas):
    fila_celdas = []
    for j in range(columnas):
        x = x_inicio + j * ancho_celda
        y = y_inicio + i * alto_celda
        fila_celdas.append((x, y, ancho_celda, alto_celda))
    celdas.append(fila_celdas)

# 4. ¡Probar tu función!
resultado = obtener_matriz_puzzle(img_binaria, celdas)

# 5. Imprimir la matriz resultante de forma bonita por consola
print("Matriz detectada:")
for fila in resultado:
    print(" ".join(fila))

# 6. (Opcional) Dibujar las cajas recortadas para comprobar visualmente que caen bien
img_debug = cv2.cvtColor(img_binaria, cv2.COLOR_GRAY2BGR)
for i in range(filas):
    for j in range(columnas):
        x, y, ancho, alto = celdas[i][j]
        cv2.rectangle(img_debug, (x, y), (x + ancho, y + alto), (0, 255, 0), 2)

cv2.imshow("Comprobacion de celdas", img_debug)
cv2.waitKey(0)
cv2.destroyAllWindows()