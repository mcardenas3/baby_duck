import os
from baby_duck import correr

# Ejecuta todos los programas de la carpeta pruebas, en orden alfabético
CARPETA = "pruebas"

for archivo in sorted(os.listdir(CARPETA)):
    print(f"========== {archivo} ==========")
    correr(os.path.join(CARPETA, archivo))
    print()
