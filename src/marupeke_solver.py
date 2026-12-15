from __future__ import annotations

import random
from typing import List, Optional, Sequence

X = "X"
O = "0"
EMPTY = "?"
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
        raise ValueError(f"Símbolo no válido en la matriz: {cell!r} (usa 'X', '0', '?' o '#')")
    return s

def validar_entrada(matrix):
    if matrix is None or len(matrix) == 0:
        raise ValueError("La matriz está vacía")

    # Normaliza cada celda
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
    if i == len(vacias):
        return True

    r, c = vacias[i]

    for simbolo in (X, O):
        if not hay_tres_seguidos(m, r, c, simbolo):
            m[r][c] = simbolo
            if resolver(m, vacias, i + 1):
                return True
            m[r][c] = EMPTY
    return False


def MarupekeSolver(matrix):
    m = validar_entrada(matrix)

    if not tablero_inicial_valido(m):
        raise ValueError ("Hay 3 símbolos iguales seguidos en la matriz original");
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

def es_solucion_valida(matriz):
    if matriz is None:
        return False
    sin_vacias = all(EMPTY not in fila for fila in matriz)
    return sin_vacias and tablero_inicial_valido(matriz)

def solucion_solo_rellenadas(puzzle, solucion):
    if solucion is None:
        return None

    original = validar_entrada(puzzle)

    return [
        ["." if original[r][c] in (X, O) else solucion[r][c]
        for c in range(len(solucion[0]))]
        for r in range(len(solucion))
    ]

def solve(puzzle):

    print("Input:")
    imprimir_matriz(puzzle)

    #try:
    solucion = MarupekeSolver(puzzle)
    #except ValueError as e:
    #    print(f"\nError capturado correctamente: {e}\n")
    #    return False, None, None          # entrada inválida -> no hay solución

    print("\nSolución:")
    imprimir_matriz(solucion)       # imprime "Sin solución" si es None

    if solucion is None:
        print()
        return False, None, None          # puzle válido pero sin solución

    print("\n¿Solución válida?", es_solucion_valida(solucion))
    solucion_sin_iniciales = solucion_solo_rellenadas(puzzle, solucion)
    print("\nSolución (solo casillas rellenadas por el solver):")
    imprimir_matriz(solucion_sin_iniciales)
    print()
    return True, solucion, solucion_sin_iniciales


def main():
    puzzle_con_errores = [
        ["#", "o", ".", "."],
        ["x", ".", ".", "o"],
        [".", "x", ".", "o"],
        [".", "#", "x", "o"],
        ]
    
    puzzle_3x3 = [
        ["o", ".", "."],
        [".", ".", "x"],
        ["#", "x", "o"],
    ]
    
    puzzle_4x4 = [
        ["?", "?", "?", "o"],
        ["?", "?", "#", "o"],
        ["?", "x", "?", "#"],
        ["?", "o", "?", "o"],
    ]

    puzzle_5x5 = [
        ["x", ".", ".", ".", "x"],
        [".", ".", ".", ".", "x"],
        [".", ".", "x", ".", "#"],
        ["0", ".", "#", ".", "#"],
        [".", "0", "#", "o", "."],
        ]
    puzzle_6x6 = [
        ["x", ".", ".", "0", ".", "."],
        [".", "o", "#", ".", "x", "."],
        [".", ".", "x", ".", ".", "o"],
        ["o", ".", ".", "#", ".", "x"],
        [".", "x", ".", ".", "o", "."],
        [".", ".", "o", ".", ".", "x"],
        ]
    puzzle_7x7 = [
        [".", "#", "o", ".", "x", "#", "x"],
        ["#", ".", ".", "#", ".", ".", "#"],
        ["x", "x", ".", ".", ".", "#", "x"],
        [".", "x", "#", ".", ".", ".", "#"],
        [".", ".", ".", ".", ".", "#", "0"],
        ["#", ".", ".", ".", "#", ".", "#"],
        [".", ".", ".", ".", ".", ".", "o"],
        ]
    puzzle_8x8 = [
        [".", "#", "o", ".", "x", "#", "x", "o"],
        ["#", ".", ".", "#", ".", ".", "#", "o"],
        ["x", "x", ".", ".", ".", "#", "x", "o"],
        [".", "x", "#", ".", ".", ".", "#", "o"],
        [".", ".", ".", ".", ".", "#", "0", "o"],
        ["#", ".", ".", ".", "#", ".", "#", "o"],
        [".", ".", ".", ".", ".", ".", "o", "o"],
        [".", ".", ".", ".", ".", ".", "o", "o"],
        ]
    puzzle_9x9 = [
        [".", "#", "o", ".", "x", "#", "x", ".", "o"],
        ["#", ".", ".", "#", ".", ".", "#", ".", "o"],
        ["x", "x", ".", ".", ".", "#", "x", ".", "o"],
        [".", "x", "#", ".", ".", ".", "#", ".", "o"],
        [".", ".", ".", ".", ".", "#", "0", ".", "o"],
        ["#", ".", ".", ".", "#", ".", "#", ".", "o"],
        [".", ".", ".", ".", ".", ".", "o", ".", "o"],
        [".", ".", ".", ".", ".", ".", "o", ".", "o"],
        [".", ".", ".", ".", ".", ".", "o", ".", "o"],
        ]
    puzzle_10x10 = [
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        [".", "#", "o", ".", "x", "#", "x", "x", "#", "x"],
        ]

#    probar_caso("Prueba", puzzle_con_errores)
    solve(puzzle_4x4)



if __name__ == "__main__":
    main()