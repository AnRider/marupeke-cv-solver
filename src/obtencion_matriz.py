# Funcion para crear la matriz con los simbolitos
# necesita de la funcion clasificar_celda de cell_classification.py

import cv2
import numpy as np
from src.cell_classification import clasificar_celda

def obtener_matriz_puzzle(imagen_binaria, celdas):
    matriz = []
    # lista de listas para ir guardando los simbolitos

    for i in range(len(celdas)):
        fila_simbolos = []
        for j in range(len(celdas[i])):
            x, y, ancho, alto = celdas[i][j]
            celda = imagen_binaria[y : y + alto, x : x + ancho]
            simbolo = clasificar_celda(celda) #saber que simbolo hay dentro
            fila_simbolos.append(simbolo)
        matriz.append(fila_simbolos) # al terminar la fila se añade a matriz

    return matriz
