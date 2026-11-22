# Test plan de la entrega 4:
# direcciones virtuales, estatutos condicionales/cíclicos y funciones.
# Los válidos revisan los cuádruplos exactos y que todas las pilas queden vacías;
# los inválidos deben lanzar un error semántico.

from lexer import lexer
from parser import parser
import cuadruplos
from cuadruplos import imprimir_cuadruplos
from directorio import directorio, imprimir_directorio
from memoria import tabla_constantes, imprimir_constantes

aprobadas = 0
fallidas = 0


def correr(programa):
    lexer.lineno = 1  # cada programa empieza en la línea 1
    parser.parse(programa, lexer=lexer)


# Todas las pilas deben terminar vacías en un programa válido
def pilas_vacias():
    return not (cuadruplos.pila_o or cuadruplos.pila_tipos or cuadruplos.pila_oper
                or cuadruplos.pila_saltos or cuadruplos.pila_llamadas)


def resultado(ok, descripcion, detalle=""):
    global aprobadas, fallidas
    if ok:
        aprobadas += 1
        print(f"Correcto: {descripcion}")
    else:
        fallidas += 1
        print(f"MAL:      {descripcion} {detalle}")


# Corre un programa válido y compara la fila contra los cuádruplos esperados
# None en la lista esperada se escribe como None (igual que en la fila)
def probar_cuadruplos(descripcion, programa, esperados):
    try:
        correr(programa)
        ok = cuadruplos.fila_cuadruplos == esperados and pilas_vacias()
        resultado(ok, descripcion)
        if not ok:
            imprimir_cuadruplos()
    except Exception as e:
        resultado(False, descripcion, f"-> lanzó error: {e}")


# ------------------------------------------------------------------
# 1. Direcciones virtuales
# ------------------------------------------------------------------
print("--- Direcciones virtuales ---")

probar_cuadruplos(
    "Variables, constantes y temporales con dirección",
    'program p; var a : int; x : float; main { a = -a + 1; x = a * 2.5; print(a > 1, "fin"); } end',
    [
        ("GOTO", None, None, 1),
        ("*", 1000, 8000, 5000),      # a * -1 -> temporal int
        ("+", 5000, 8001, 5001),      # ... + 1
        ("=", 5001, None, 1000),      # a = ...
        ("*", 1000, 9000, 6000),      # int * float -> temporal float
        ("=", 6000, None, 2000),      # x = ...
        (">", 1000, 8001, 7000),      # temporal bool, el 1 reusa la 8001
        ("print", None, None, 7000),
        ("print", None, None, 10000), # "fin"
        ("END", None, None, None),
    ])

# Variables globales en orden y separadas por tipo
try:
    correr("program p; var a, b : int; x : float; c : int; main { } end")
    variables = directorio["global"]["variables"]
    esperado = {"a": {"tipo": "int", "dir": 1000}, "b": {"tipo": "int", "dir": 1001},
                "x": {"tipo": "float", "dir": 2000}, "c": {"tipo": "int", "dir": 1002}}
    resultado(variables == esperado, "Globales en orden de declaración", f"-> {variables}")
except Exception as e:
    resultado(False, "Globales en orden de declaración", f"-> lanzó error: {e}")

# 1 y 1.0 no deben compartir dirección
try:
    correr("program p; var x : float; main { x = 1 + 1.0; x = 1 + 1; } end")
    ok = tabla_constantes == {(1, "int"): 8000, (1.0, "float"): 9000}
    resultado(ok, "1 y 1.0 son constantes distintas; 1 se reusa", f"-> {tabla_constantes}")
except Exception as e:
    resultado(False, "1 y 1.0 son constantes distintas", f"-> lanzó error: {e}")

# Locales y temporales empiezan de cero en cada función
try:
    correr("program p; var g : float; "
           "void f(a : int, b : float) [ var c : int; { print(a + c); } ]; "
           "void h(z : int) [ { print(z * 2); } ]; main { } end")
    f = directorio["f"]
    h = directorio["h"]
    ok = (f["variables"] == {"a": {"tipo": "int", "dir": 3000},
                             "b": {"tipo": "float", "dir": 4000},
                             "c": {"tipo": "int", "dir": 3001}}
          and f["dirs_parametros"] == [3000, 4000]
          and h["variables"] == {"z": {"tipo": "int", "dir": 3000}}
          and f["recursos"] == {"local": {"int": 2, "float": 1},
                                "temporal": {"int": 1, "float": 0, "bool": 0}})
    resultado(ok, "Locales, parámetros y recursos por función")
    if not ok:
        imprimir_directorio()
except Exception as e:
    resultado(False, "Locales, parámetros y recursos por función", f"-> lanzó error: {e}")


# ------------------------------------------------------------------
# 2. Condicionales y ciclos
# ------------------------------------------------------------------
print("\n--- Condicionales y ciclos ---")

probar_cuadruplos(
    "if sin else",
    "program p; var a : int; main { if (a > 0) [ a = 1; ]; } end",
    [
        ("GOTO", None, None, 1),
        (">", 1000, 8000, 7000),
        ("GOTOF", 7000, None, 4),     # si es falso se brinca la asignación
        ("=", 8001, None, 1000),
        ("END", None, None, None),
    ])

probar_cuadruplos(
    "if con else",
    "program p; var a : int; main { if (a > 0) [ a = 1; ] else [ a = 2; ]; } end",
    [
        ("GOTO", None, None, 1),
        (">", 1000, 8000, 7000),
        ("GOTOF", 7000, None, 5),     # falso -> inicio del else
        ("=", 8001, None, 1000),
        ("GOTO", None, None, 6),      # verdadero -> se brinca el else
        ("=", 8002, None, 1000),
        ("END", None, None, None),
    ])

probar_cuadruplos(
    "while",
    "program p; var a : int; main { while (a < 10) do [ a = a + 1; ]; } end",
    [
        ("GOTO", None, None, 1),
        ("<", 1000, 8000, 7000),
        ("GOTOF", 7000, None, 6),     # falso -> sale del ciclo
        ("+", 1000, 8001, 5000),
        ("=", 5000, None, 1000),
        ("GOTO", None, None, 1),      # regresa a evaluar la condición
        ("END", None, None, None),
    ])

probar_cuadruplos(
    "if dentro de while (saltos anidados)",
    "program p; var a, b : int; main { while (a < 5) do [ if (a != b) [ b = a; ] else [ print(a); ]; a = a + 1; ]; } end",
    [
        ("GOTO", None, None, 1),
        ("<", 1000, 8000, 7000),
        ("GOTOF", 7000, None, 11),
        ("!=", 1000, 1001, 7001),
        ("GOTOF", 7001, None, 7),
        ("=", 1000, None, 1001),
        ("GOTO", None, None, 8),
        ("print", None, None, 1000),
        ("+", 1000, 8001, 5000),
        ("=", 5000, None, 1000),
        ("GOTO", None, None, 1),
        ("END", None, None, None),
    ])

probar_cuadruplos(
    "if sin bloque (estatuto simple, lleva ;;)",
    "program p; var a : int; main { if (a > 0) a = 1;; } end",
    [
        ("GOTO", None, None, 1),
        (">", 1000, 8000, 7000),
        ("GOTOF", 7000, None, 4),
        ("=", 8001, None, 1000),
        ("END", None, None, None),
    ])


# ------------------------------------------------------------------
# 3. Funciones
# ------------------------------------------------------------------
print("\n--- Funciones ---")

probar_cuadruplos(
    "Declaración y llamada (void e int)",
    """program p;
       var g : int;
       int suma(a : int, b : int) [ var r : int; { r = a + b; return r; } ];
       void saluda(n : int) [ { print("hola", n); } ];
       main { g = suma(1, 2) * 3; saluda(g); } end""",
    [
        ("GOTO", None, None, 8),      # se brinca las funciones
        ("+", 3000, 3001, 5000),      # suma empieza aquí (inicio = 1)
        ("=", 5000, None, 3002),
        ("RETURN", 3002, None, 1001), # 1001: dirección global de retorno de suma
        ("ENDFUNC", None, None, None),
        ("print", None, None, 10000), # saluda empieza aquí (inicio = 5)
        ("print", None, None, 3000),
        ("ENDFUNC", None, None, None),
        ("ERA", None, None, "suma"),  # main empieza aquí
        ("PARAM", 8000, None, 1),
        ("PARAM", 8001, None, 2),
        ("GOSUB", "suma", None, 1),
        ("=", 1001, None, 5000),      # copia lo que regresó a un temporal
        ("*", 5000, 8002, 5001),
        ("=", 5001, None, 1000),
        ("ERA", None, None, "saluda"),
        ("PARAM", 1000, None, 1),
        ("GOSUB", "saluda", None, 5),
        ("END", None, None, None),
    ])

probar_cuadruplos(
    "Llamada dentro de una expresión con operador pendiente (fondo falso)",
    "program p; var a, b, c, x : int; int f(n : int) [ { return n; } ]; main { x = a + f(b * c); } end",
    [
        ("GOTO", None, None, 3),
        ("RETURN", 3000, None, 1004),
        ("ENDFUNC", None, None, None),
        ("ERA", None, None, "f"),
        ("*", 1001, 1002, 5000),      # el + de afuera NO se resuelve aquí
        ("PARAM", 5000, None, 1),
        ("GOSUB", "f", None, 1),
        ("=", 1004, None, 5001),
        ("+", 1000, 5001, 5002),      # ahora sí: a + f(...)
        ("=", 5002, None, 1003),
        ("END", None, None, None),
    ])

probar_cuadruplos(
    "Llamadas anidadas f(g(1), 2)",
    "program p; var x : int; int g(a : int) [ { return a; } ]; "
    "int f(a : int, b : int) [ { return a + b; } ]; main { x = f(g(1), 2); } end",
    [
        ("GOTO", None, None, 6),
        ("RETURN", 3000, None, 1001),
        ("ENDFUNC", None, None, None),
        ("+", 3000, 3001, 5000),
        ("RETURN", 5000, None, 1002),
        ("ENDFUNC", None, None, None),
        ("ERA", None, None, "f"),
        ("ERA", None, None, "g"),
        ("PARAM", 8000, None, 1),
        ("GOSUB", "g", None, 1),
        ("=", 1001, None, 5000),
        ("PARAM", 5000, None, 1),     # primer argumento de f
        ("PARAM", 8001, None, 2),     # segundo argumento de f
        ("GOSUB", "f", None, 3),
        ("=", 1002, None, 5001),
        ("=", 5001, None, 1000),
        ("END", None, None, None),
    ])

# Recursión: la función se llama a sí misma
try:
    correr("""program p; var r : int;
              int fact(n : int) [ { if (n < 2) [ return 1; ] else [ return n * fact(n - 1); ]; } ];
              main { r = fact(5); print(r); } end""")
    gosubs = [c for c in cuadruplos.fila_cuadruplos if c[0] == "GOSUB"]
    ok = gosubs == [("GOSUB", "fact", None, 1), ("GOSUB", "fact", None, 1)] and pilas_vacias()
    resultado(ok, "Recursión (factorial)")
except Exception as e:
    resultado(False, "Recursión (factorial)", f"-> lanzó error: {e}")

# Parámetro float recibe argumento int (int cabe en float)
try:
    correr("program p; void f(x : float) [ { print(x); } ]; main { f(3); } end")
    resultado(pilas_vacias(), "Argumento int en parámetro float")
except Exception as e:
    resultado(False, "Argumento int en parámetro float", f"-> lanzó error: {e}")


# ------------------------------------------------------------------
# 4. Errores semánticos (deben ser rechazados)
# ------------------------------------------------------------------
print("\n--- Errores semánticos ---")

invalidos = [
    ("Condición de if no bool",
     "program p; var a : int; main { if (a) [ a = 1; ]; } end"),
    ("Condición de while no bool",
     "program p; var x : float; main { while (x + 1) do [ x = 0; ]; } end"),
    ("Llamada a función no declarada",
     "program p; main { f(); } end"),
    ("Llamar a una variable como función",
     "program p; var a : int; main { a(1); } end"),
    ("Más argumentos que parámetros",
     "program p; void f(a : int) [ { } ]; main { f(1, 2); } end"),
    ("Menos argumentos que parámetros",
     "program p; void f(a : int, b : int) [ { } ]; main { f(1); } end"),
    ("Argumento float en parámetro int",
     "program p; void f(a : int) [ { } ]; main { f(2.5); } end"),
    ("Argumento bool en parámetro int",
     "program p; void f(a : int) [ { } ]; main { f(1 > 2); } end"),
    ("Función void dentro de una expresión",
     "program p; var a : int; void f() [ { } ]; main { a = f() + 1; } end"),
    ("Función con valor llamada como estatuto",
     "program p; int f() [ { return 1; } ]; main { f(); } end"),
    ("Función int sin return",
     "program p; int f() [ { print(1); } ]; main { } end"),
    ("Return en función void",
     "program p; void f() [ { return 1; } ]; main { } end"),
    ("Return en main",
     "program p; var a : int; main { return a; } end"),
    ("Return float en función int",
     "program p; int f() [ { return 2.5; } ]; main { } end"),
    ("Llamada a función declarada después",
     "program p; void f() [ { g(); } ]; void g() [ { } ]; main { } end"),
]

for descripcion, programa in invalidos:
    try:
        correr(programa)
        resultado(False, descripcion, "-> fue aceptado y debía rechazarse")
    except SyntaxError as e:
        resultado(False, descripcion, f"-> salió error de sintaxis, no semántico: {e}")
    except Exception as e:
        print(f"          {e}")
        resultado("Error semántico" in str(e), descripcion)


# ------------------------------------------------------------------
# 5. Programa completo de ejemplo (para la documentación)
# ------------------------------------------------------------------
print("\n--- Programa de ejemplo ---")
ejemplo = """program ejemplo;
var i, n : int;
    prom : float;
int cuadrado(x : int) [
    { return x * x; }
];
void reporte(total : int, media : float) [
    { print("total", total, "promedio", media); }
];
main {
    read(n);
    i = 0;
    while (i < n) do [
        if (cuadrado(i) > 10) [ print("grande", i); ] else [ print("chico", i); ];
        i = i + 1;
    ];
    prom = n / 2;
    reporte(n, prom);
} end"""
correr(ejemplo)
imprimir_cuadruplos()
imprimir_directorio()
imprimir_constantes()

print(f"\nResumen: {aprobadas} correctas, {fallidas} mal")