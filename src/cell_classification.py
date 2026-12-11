# CODIGO LUCIA

# Detectar contenido de cada celda y crear la matriz con los simbolitos
# función que detecte el contenido de cada celda y cree la matriz con los simbolitos
# input será una imagen del puzzle y output será una matriz con los simbolitos detectados

# me mandan imagen del puzzle con grid "resaltado" y posiciones de las casillas

# Flujo de trabajo:
# 1. Me llega una estructura tipo celdas[i][j]= (x, y, ancho, alto)
# 2. Quitar el margen de las celdas (proporcional al tamaño de las celdas)
# 3. La función va recorriendo cada celda y llamando al clasificador
# 4. Clasificador:
#   - Celda negra (#): calcula el porcentaje de pixeles negros y si supera el umbral es #
#   - Celda vacía (?): calcula el porcentaje de pixeles no blancos. Si es practicamente cero, es ?
#   - Círculo (0): calculamos circularidad o contornos (agujeros)
#   - Cruz (X): puede ser o con 'else' o mirando también la solidez o los defectos de convexidad

import cv2
import numpy as np

def clasificar_celda(celda):
    h, w = celda.shape

    # Quitamos el margen (15% por cada lado) 
    margen_x = int(w*0.15)
    margen_Y = int(h*0.15)
    recorte = celda[margen_Y : h - margen_Y, margen_x : w - margen_x]

    #Calculamos el porcentaje de píxeles negros
    total_pixeles = recorte.size
    pixeles_negros = np.sum(recorte == 0)
    porcentaje_negros = pixeles_negros / total_pixeles

    # Celda negra (#)
    if porcentaje_negros > 0.70:
        return '#'

    # Celda vacia (?)
    if porcentaje_negros < 0.02:
        return '?'

    # Invertimos la imagen para buscar el contorno exterior
    # 0 pasa a 255
    # necesitamos que busque objetos negros sobre fondo blanco y esta funcion va al reves
    invertida = 255 - recorte
    contornos, _ = cv2.findContours(invertida, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if len(contornos) > 0:
        # Cogemos el contorno más grande por si hubiera algún puntito suelto
        contorno = max(contornos, key = cv2.contourArea)

        area = cv2.contourArea(contorno)
        perimetro = cv2.arcLength(contorno, True)

        if perimetro > 0:
            circularidad = 4 * np.pi * area / (perimetro ** 2)

            if circularidad > 0.6:
                return '0'

    return 'X'





