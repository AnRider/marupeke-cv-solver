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

