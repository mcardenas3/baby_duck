import sys
from lexer import lexer
from parser import parser
from directorio import imprimir_directorio
from memoria import imprimir_constantes
from cuadruplos import imprimir_cuadruplos
from maquina_virtual import ejecutar

# Compila el código: deja listos el directorio, las constantes y los cuádruplos
def compilar(codigo):
    lexer.lineno = 1  # cada programa empieza a contar líneas desde 1
    parser.parse(codigo, lexer=lexer)

# Compila y ejecuta un archivo. Con detalle=True imprime lo que generó el compilador
def correr(archivo, detalle=False):
    with open(archivo, encoding="utf-8") as f:
        codigo = f.read()
    try:
        compilar(codigo)
        if detalle:
            imprimir_directorio()
            imprimir_constantes()
            imprimir_cuadruplos()
            print("--- EJECUCIÓN ---")
        ejecutar()
    except Exception as error:  # errores léxicos, sintácticos, semánticos y de ejecución
        print(error)

# Uso: python baby_duck.py programa.bd        (solo ejecuta)
#      python baby_duck.py programa.bd -v     (muestra directorio, constantes y cuádruplos)
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python baby_duck.py programa.bd [-v]")
    else:
        correr(sys.argv[1], "-v" in sys.argv)
