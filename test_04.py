# Test plan: pilas, fila de cuádruplos, expresiones y estatutos lineales
# Cada caso prueba una sola cosa. Los válidos deben generar cuádruplos y
# dejar las tres pilas vacías; los inválidos deben lanzar un error.

from lexer import lexer
from parser import parser
import cuadruplos

validos = [
    # --- Asignación y tipos ---
    "program p; var a : int; main { a = 5; } end",                                  # constante int
    "program p; var x : float; main { x = 3.14; } end",                             # constante float
    "program p; var x : float; main { x = 3; } end",                                # int a float se permite
    "program p; var x : float; b, c : int; main { x = b / c; } end",                # int / int da float
    "program p; var x : float; a : int; main { x = a * 2.5; } end",                 # int * float da float

    # --- Precedencia y asociatividad ---
    "program p; var a, b, c : int; main { a = a + b * c; } end",                    # * antes que +
    "program p; var a, b, c : int; main { a = a - b - c; } end",                    # (a - b) - c
    "program p; var a, b, c : int; main { a = a * b * c; } end",                    # (a * b) * c
    "program p; var x : float; a, b, c : int; main { x = a * b / c; } end",         # (a * b) / c
    "program p; var a, b, c, d : int; main { a = a + b * c - d; } end",             # mezcla de niveles

    # --- Paréntesis (fondo falso) ---
    "program p; var a, b, c : int; main { a = a * (b + c); } end",                  # paréntesis cambian el orden
    "program p; var a, b, c, d : int; main { a = (b + c) * d; } end",               # paréntesis al inicio
    "program p; var a : int; main { a = ((a)); } end",                              # paréntesis anidados sin operación
    "program p; var a, b, c, d : int; main { a = (a + (b - c)) * d; } end",         # paréntesis anidados

    # --- Signo unario ---
    "program p; var y : int; main { y = -y; } end",                                 # negativo de un id
    "program p; var a : int; b : float; x : float; main { x = a * -b; } end",       # negativo dentro de una expresión
    "program p; var a : int; main { a = +a; } end",                                 # + unario no genera nada
    "program p; var a : int; main { a = -5 + +3; } end",                            # signos en constantes

    # --- Relacionales (se prueban en print porque no se pueden asignar) ---
    "program p; var a, b : int; main { print(a + 1 > b * 2); } end",                # relacional al final
    "program p; var a : int; b : float; main { print(a < b); } end",                # int < float
    "program p; var a, b : int; main { print(a != b); } end",                       # diferente

    # --- Read ---
    "program p; var a : int; main { read(a); } end",                                # read de una variable

    # --- Print ---
    'program p; main { print("hola"); } end',                                       # solo string
    'program p; var x : int; main { print("x vale", x + 1, "fin"); } end',          # orden de izquierda a derecha
    'program p; var a : int; main { print("a", a); } end',                          # string y variable con el mismo nombre

    # --- Varias sentencias ---
    "program p; var a, b : int; main { a = 1; b = a * (a + 2); } end",              # pilas limpias entre sentencias
    "program p; var a : int; main { read(a); print(a * 2); a = a + 1; } end",       # read, print y asignación
    "program p; var a : int; main { [ a = 1; [ a = a + 1; ] ] } end",               # bloques anidados

    # --- Alcance de variables ---
    "program p; var g : int; void f(x : int) [ var l : int; { l = x + g; } ]; main { g = 1; } end",  # local, parámetro y global
]

invalidos = [
    # --- Variables no declaradas ---
    "program p; var a : int; main { a = b + 1; } end",                              # variable no declarada en expresión
    "program p; main { z = 1; } end",                                               # destino no declarado
    "program p; main { read(z); } end",                                             # read de variable no declarada
    "program p; main { print(z); } end",                                            # print de variable no declarada
    "program p; void f() [ var l : int; { l = 1; } ]; main { l = 2; } end",         # local de otra función no es visible

    # --- Asignaciones incompatibles ---
    "program p; var a : int; main { a = 3.5; } end",                                # float a int
    "program p; var a, b, c : int; main { a = b / c; } end",                        # int / int da float, no cabe en int
    "program p; var a : int; main { a = 1 > 2; } end",                              # bool a int (antes válido en sintaxis)
    "program p; var x : float; main { x = 1 < 2; } end",                            # bool a float

    # --- Operaciones con bool ---
    "program p; var a, b : int; main { print((a > b) + 1); } end",                  # bool + int
    "program p; var a, b : int; main { print((a > b) * 2); } end",                  # bool * int
    "program p; var a, b : int; main { print((a > b) < 1); } end",                  # bool < int

    # --- Limitación de la gramática ---
    "program p; var a, b : int; main { a = -(a + b); } end",                        # signo antes de paréntesis
]


def correr(programa):
    lexer.lineno = 1  # cada programa empieza en la línea 1
    parser.parse(programa, lexer=lexer)


print("========== VÁLIDOS ==========")
fallos = 0
for programa in validos:
    try:
        correr(programa)
        pilas_vacias = not cuadruplos.pila_o and not cuadruplos.pila_tipos and not cuadruplos.pila_oper
        if pilas_vacias:
            print(f"\nCorrecto: {programa}")
        else:
            fallos += 1
            print(f"\nFALLO (pilas con basura): {programa}")
            print(f"PilaO={cuadruplos.pila_o} PTypes={cuadruplos.pila_tipos} POper={cuadruplos.pila_oper}")
        cuadruplos.imprimir_cuadruplos()
    except Exception as e:
        fallos += 1
        print(f"\nFALLO (debía ser válido): {programa}\n{e}")

print("\n========== INVÁLIDOS ==========")
for programa in invalidos:
    try:
        correr(programa)
        fallos += 1
        print(f"\nFALLO (debía dar error): {programa}")
    except Exception as e:
        print(f"\n{e}\nIncorrecto: {programa}")

print(f"\n{len(validos)} válidos, {len(invalidos)} inválidos, {fallos} fallos")