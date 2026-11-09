from lexer import lexer
from parser import parser
from directorio import directorio
from cubo_semantico import cubo_semantico

aprobadas = 0
fallidas = 0


# Corre un programa completo (lexer + parser + puntos neurálgicos)
def correr(codigo):
    lexer.lineno = 1  # reinicia el número de línea antes de cada prueba
    parser.parse(codigo, lexer=lexer)


# Lleva la cuenta e imprime el resultado de cada prueba
def resultado(ok, descripcion, detalle=""):
    global aprobadas, fallidas
    if ok:
        aprobadas += 1
        print(f"Correcto: {descripcion}")
    else:
        fallidas += 1
        print(f"MAL:      {descripcion} {detalle}")


# ------------------------------------------------------------------
# 1. Directorio: programas válidos y revisión de las tarjetas
# ------------------------------------------------------------------
print("--- Directorio: programas válidos ---")

validos = [
    ("Tarjeta global vacía",
     "program p; main { } end",
     lambda d: d == {"global": {"regresa": "void", "recibe": [], "variables": {}}}),

    ("Variables globales con su tipo",
     "program p; var x, y : int; z : float; main { } end",
     lambda d: d["global"]["variables"] == {"x": "int", "y": "int", "z": "float"}),

    ("Función void sin parámetros",
     "program p; void f() [ { } ]; main { } end",
     lambda d: d["f"] == {"regresa": "void", "recibe": [], "variables": {}}),

    ("Función con tipo y parámetros en orden",
     "program p; int suma(a : int, b : float) [ { return a + b; } ]; main { } end",
     lambda d: d["suma"]["regresa"] == "int"
               and d["suma"]["recibe"] == ["int", "float"]
               and d["suma"]["variables"] == {"a": "int", "b": "float"}),

    ("Variables locales van a la función, no a global",
     "program p; var g : int; void f(a : int) [ var t : float; { } ]; main { } end",
     lambda d: d["global"]["variables"] == {"g": "int"}
               and d["f"]["variables"] == {"a": "int", "t": "float"}),

    ("Misma variable local en dos funciones distintas",
     "program p; void f() [ var i : int; { } ]; void g() [ var i : float; { } ]; main { } end",
     lambda d: d["f"]["variables"] == {"i": "int"} and d["g"]["variables"] == {"i": "float"}),

    ("Local con el mismo nombre que una global",
     "program p; var x : int; void f() [ var x : float; { } ]; main { } end",
     lambda d: d["global"]["variables"] == {"x": "int"} and d["f"]["variables"] == {"x": "float"}),
]

for descripcion, codigo, revisar in validos:
    try:
        correr(codigo)
        resultado(revisar(directorio), descripcion, f"-> directorio: {directorio}")
    except Exception as e:
        resultado(False, descripcion, f"-> lanzó error: {e}")

# El directorio se debe vaciar al empezar otro programa
try:
    correr("program p; void f() [ { } ]; main { } end")
    correr("program q; main { } end")
    resultado("f" not in directorio, "El directorio se reinicia entre programas",
              f"-> directorio: {directorio}")
except Exception as e:
    resultado(False, "El directorio se reinicia entre programas", f"-> lanzó error: {e}")


# ------------------------------------------------------------------
# 2. Directorio: errores semánticos (deben ser rechazados)
# ------------------------------------------------------------------
print("\n--- Directorio: errores semánticos ---")

invalidos = [
    ("Variable global doblemente declarada",
     "program p; var x : int; x : float; main { } end"),
    ("Variable repetida en la misma lista",
     "program p; var x, x : int; main { } end"),
    ("Función doblemente declarada",
     "program p; void f() [ { } ]; void f() [ { } ]; main { } end"),
    ("Función repetida aunque cambie el tipo",
     "program p; void f() [ { } ]; int f() [ { return 1; } ]; main { } end"),
    ("Parámetro repetido",
     "program p; void f(a : int, a : float) [ { } ]; main { } end"),
    ("Variable local con el mismo nombre que un parámetro",
     "program p; void f(a : int) [ var a : float; { } ]; main { } end"),
    ("Variable local doblemente declarada",
     "program p; void f() [ var t : int; t : int; { } ]; main { } end"),
]

for descripcion, codigo in invalidos:
    try:
        correr(codigo)
        resultado(False, descripcion, "-> fue aceptado y debía rechazarse")
    except SyntaxError as e:
        # si cae aquí es error de sintaxis, no semántico: la prueba está mal planteada
        resultado(False, descripcion, f"-> salió error de sintaxis, no semántico: {e}")
    except Exception as e:
        print(f"          {e}")
        resultado("doblemente declarada" in str(e), descripcion)


# ------------------------------------------------------------------
# 3. Cubo semántico
# ------------------------------------------------------------------
print("\n--- Cubo semántico ---")

# Regresa el tipo resultante o "error" si la combinación no existe
def tipo_resultado(izq, op, der):
    return cubo_semantico.get((izq, op, der), "error")

casos_cubo = [
    # (izq, op, der, esperado)
    ("int", "+", "int", "int"),
    ("int", "+", "float", "float"),
    ("float", "-", "int", "float"),
    ("int", "*", "int", "int"),
    ("float", "*", "float", "float"),
    ("int", "/", "int", "float"),     # la división siempre da float
    ("int", ">", "float", "bool"),
    ("float", "<", "int", "bool"),
    ("int", "!=", "int", "bool"),
    ("int", "=", "int", "ok"),
    ("float", "=", "int", "ok"),      # int cabe en float
    ("int", "=", "float", "error"),   # float no cabe en int
    ("bool", "+", "int", "error"),    # bool no se usa en aritmética
    ("int", "==", "int", "error"),    # == no existe en Baby_Duck
]

for izq, op, der, esperado in casos_cubo:
    obtenido = tipo_resultado(izq, op, der)
    resultado(obtenido == esperado, f"{izq} {op} {der} -> {esperado}",
              f"(obtenido: {obtenido})")

# Todas las combinaciones int/float de los 7 operadores deben existir
faltantes = [(a, op, b)
             for op in ["+", "-", "*", "/", ">", "<", "!="]
             for a in ["int", "float"]
             for b in ["int", "float"]
             if (a, op, b) not in cubo_semantico]
resultado(not faltantes, "El cubo cubre int/float en los 7 operadores",
          f"-> faltan: {faltantes}")


# ------------------------------------------------------------------
print(f"\nResumen: {aprobadas} correctas, {fallidas} mal")