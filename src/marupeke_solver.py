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

def hay_tres_seguidos(m, r, c, simbolo):
    filas = len(m)
    cols = len(m[0])

    for dr, dc in DIRECCIONES:
        seguidos = 1  # Contamos la propia casilla (r, c)

        # Avanzamos en sentido positivo (+dr, +dc) y luego en sentido contrario (-dr, -dc)
        for signo in (1, -1):
            nr = r + dr * signo
            nc = c + dc * signo
            while 0 <= nr < filas and 0 <= nc < cols and m[nr][nc] == simbolo:
                seguidos += 1
                nr += dr * signo
                nc += dc * signo

        if seguidos >= 3:
            return True

    return False

def tablero_inicial_valido(m):
    for r in range(len(m)):
        for c in range(len(m[0])):
            celda = m[r][c]
            if celda in (X, O) and hay_tres_seguidos(m, r, c, celda):
                return False
    return True

def resolver(m, vacias, i):
    # TODO: backtracking recursivo sobre la lista de celdas vacías
    ...

def MarupekeSolver(matrix):
    # TODO: validar, listar celdas vacías, llamar a resolver,
    #       devolver la matriz resuelta o None
    ...

    if not tablero_inicial_valido(m):
        return None

    vacias = [
        (r, c)
        for r in range(len(m))
        for c in range(len(m[0]))
        if m[r][c] == EMPTY
    ]

    if resolver(m, vacias, 0):
        return m
    return None

def imprimir_matriz(matrix):
    if matrix is None:
        print("Sin solución")
        return
    for fila in matrix:
        print(" ".join(fila))


def main():
    puzzle = [
        ["0", "#", ".", ".", ".", "."],
        ["0", ".", "0", "#", "X", "#"],
        ["#", "0", "0", ".", "#", "."],
        [".", ".", "#", "0", ".", "0"],
        [".", "0", ".", "x", ".", "#"],
        [".", ".", ".", "0", "#", "X"],
    ]

    print("Puzle inicial:")
    imprimir_matriz(puzzle)
    
    print("Puzle normalizado:")
    puzzle_norm = validar_entrada(puzzle);
    imprimir_matriz(puzzle_norm)

    salida = tablero_inicial_valido(puzzle)
    if salida == True: 
        print("\nEl tablero inicial es válido")
    else:
        print ("\nEl tablero inicial no es válido")

if __name__ == "__main__":
    main()