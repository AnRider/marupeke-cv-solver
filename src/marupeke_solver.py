from __future__ import annotations

import random
from typing import List, Optional, Sequence

X = "X"
O = "0"
EMPTY = "."
BLOCKED = "#"

# Valores internos: 0 = vacía, 1 = X, 2 = 0. Las bloqueadas no entran en el solver.
_EMPTY, _X, _O = 0, 1, 2
_TO_INT = {X: _X, O: _O, EMPTY: _EMPTY}
_TO_SYMBOL = {_X: X, _O: O}

DIRECCIONES = [(0, 1), (1, 0), (1, 1), (1, -1)]   # horiz, vert, diag \, diag /

def normalizar_celda(cell) -> str:
#    Convierte una celda a uno de los cuatro símbolos válidos.
    s = str(cell).strip().upper() #str -> pasa el valor de cell a string, strip quita los espacios innecesarios y upper pasa el símbolo a mayúsculas
    if s == "O":
        s = O
    if s not in (X, O, EMPTY, BLOCKED):
        raise ValueError(f"Símbolo no válido en la matriz: {cell!r} (usa 'X', '0', '.' o '#')")
    return s

def validar_entrada(matrix):
    if matrix is None or len(matrix) == 0:
        raise ValueError("La matriz está vacía")

    # Normaliza cada celda con tu función; esto crea listas nuevas
    filas = [[normalizar_celda(c) for c in fila] for fila in matrix]

    ancho = len(filas[0])
    if ancho == 0 or any(len(f) != ancho for f in filas):
        raise ValueError("Todas las filas deben tener la misma longitud (y no estar vacías)")

    return filas

def crea_tres_seguidos(m, r, c, simbolo):
    # TODO: ¿poner `simbolo` en (r,c) formaría tres iguales en alguna dirección?
    ...

def tablero_inicial_valido(m):
    # TODO: ¿las pistas ya dadas incumplen la regla?
    ...

def resolver(m, vacias, i):
    # TODO: backtracking recursivo sobre la lista de celdas vacías
    ...

def MarupekeSolver(matrix):
    # TODO: validar, listar celdas vacías, llamar a resolver,
    #       devolver la matriz resuelta o None
    ...

def main():
    print("Escribe un carácter y pulsa Enter (línea vacía con Enter para salir).")
    while True:
        entrada = input("Carácter: ")
        if entrada == "":
            break
        try:
            print("  ->", repr(normalizar_celda(entrada)))
        except ValueError as e:
            print("  Error:", e)


if __name__ == "__main__":
    main()