from memoria import RANGOS, tabla_constantes, tipo_de_direccion, contar
from directorio import directorio
from cuadruplos import fila_cuadruplos

# ---------------------------------------------------------------------------
# MEMORIA DE EJECUCIÓN
#
# Un "bloque" es un diccionario con una lista por tipo:
#     {"int": [ , , ], "float": [ , ]}
# Cada lista mide exactamente lo que el compilador contó en "recursos".
#
# Una dirección virtual se convierte en una casilla así:
#     segmento, tipo = tipo_de_direccion(dir)      ej. 3001 -> ("local", "int")
#     índice = dir - inicio del rango              ej. 3001 - 3000 = 1
# ---------------------------------------------------------------------------

memoria_global = {}     # segmento global: existe una sola vez
memoria_constante = {}  # segmento de constantes: existe una sola vez
pila_ejecucion = []     # registros de activación; el tope es la función que corre ahora
pila_pendientes = []    # registros creados por ERA que todavía esperan su GOSUB

LIMITE_LLAMADAS = 5000  # para detectar recursión infinita


# Crea un bloque vacío: una lista de None por tipo, del tamaño pedido
# tamanos viene de "recursos", por ejemplo {"int": 3, "float": 1}
def crear_bloque(tamanos):
    return {tipo: [None] * cantidad for tipo, cantidad in tamanos.items()}


# Registro de activación: la memoria de UNA llamada a una función
# Tiene su propia memoria local (parámetros y variables) y su propia temporal
def crear_registro(nombre):
    recursos = directorio[nombre]["recursos"]
    return {
        "funcion": nombre,
        "local": crear_bloque(recursos.get("local", {})),  # main no tiene locales
        "temporal": crear_bloque(recursos["temporal"]),
        "regreso": None,  # cuádruplo al que se vuelve cuando la función termina
    }


# Deja la memoria lista antes de ejecutar: globales, constantes y el registro de main
def preparar_memoria():
    memoria_global.clear()
    memoria_global.update(crear_bloque(directorio["global"]["recursos"]["global"]))

    memoria_constante.clear()
    memoria_constante.update(crear_bloque(contar("constante")))
    for (valor, tipo), direccion in tabla_constantes.items():
        indice = direccion - RANGOS[("constante", tipo)][0]
        memoria_constante[tipo][indice] = valor

    pila_ejecucion.clear()
    pila_pendientes.clear()
    pila_ejecucion.append(crear_registro("global"))  # main usa la tarjeta global


# Convierte una dirección virtual en (lista, índice, tipo)
# local y temporal se buscan en el registro indicado (por defecto, el del tope)
def ubicar(direccion, registro):
    segmento, tipo = tipo_de_direccion(direccion)
    indice = direccion - RANGOS[(segmento, tipo)][0]

    if segmento == "global":
        bloque = memoria_global
    elif segmento == "constante":
        bloque = memoria_constante
    else:
        bloque = registro[segmento]

    return bloque[tipo], indice, tipo


def leer(direccion, registro=None):
    if registro is None:
        registro = pila_ejecucion[-1]
    lista, indice, _ = ubicar(direccion, registro)

    if lista[indice] is None:
        raise Exception(f"Error de ejecución: se usó una variable sin valor (dirección {direccion})")
    return lista[indice]


def escribir(direccion, valor, registro=None):
    if registro is None:
        registro = pila_ejecucion[-1]
    lista, indice, tipo = ubicar(direccion, registro)

    # la dirección dice el tipo: un int que se guarda en un float se convierte
    if tipo == "float":
        valor = float(valor)
    lista[indice] = valor


# Operaciones aritméticas y relacionales
def operar(op, a, b):
    if op == "/" and b == 0:
        raise Exception("Error de ejecución: división entre cero")
    if op == "+":  return a + b
    if op == "-":  return a - b
    if op == "*":  return a * b
    if op == "/":  return a / b
    if op == ">":  return a > b
    if op == "<":  return a < b
    if op == "!=": return a != b


OPERADORES = ["+", "-", "*", "/", ">", "<", "!="]


# Borra la memoria de la función que terminó y regresa a dónde hay que volver
def terminar_funcion():
    registro = pila_ejecucion.pop()
    return registro["regreso"]


# ---------------------------------------------------------------------------
# CICLO DE EJECUCIÓN
# ip (instruction pointer) = índice del cuádruplo que toca ejecutar
# ---------------------------------------------------------------------------
def ejecutar():
    preparar_memoria()
    ip = 0

    while True:
        op, izq, der, res = fila_cuadruplos[ip]
        ip += 1  # por defecto se sigue con el siguiente; los saltos lo cambian

        if op in OPERADORES:
            escribir(res, operar(op, leer(izq), leer(der)))

        elif op == "=":
            escribir(res, leer(izq))

        elif op == "GOTO":
            ip = res

        elif op == "GOTOF":
            if not leer(izq):
                ip = res

        elif op == "print":
            print(leer(res), end=" ")

        elif op == "println":
            print()

        elif op == "read":
            _, tipo = tipo_de_direccion(res)
            texto = input("> ")
            try:
                valor = int(texto) if tipo == "int" else float(texto)
            except ValueError:
                raise Exception(f"Error de ejecución: se esperaba un {tipo} y se leyó '{texto}'")
            escribir(res, valor)

        # ERA: se crea la memoria de la función, pero todavía no se entra
        elif op == "ERA":
            pila_pendientes.append(crear_registro(res))

        # PARAM: se lee en la memoria actual y se escribe en la memoria nueva
        elif op == "PARAM":
            nuevo = pila_pendientes[-1]
            destino = directorio[nuevo["funcion"]]["dirs_parametros"][res - 1]
            escribir(destino, leer(izq), nuevo)

        # GOSUB: la memoria nueva pasa a ser la actual y se salta al inicio
        elif op == "GOSUB":
            if len(pila_ejecucion) >= LIMITE_LLAMADAS:
                raise Exception("Error de ejecución: desbordamiento de pila (¿recursión infinita?)")
            nuevo = pila_pendientes.pop()
            nuevo["regreso"] = ip  # ip ya apunta al cuádruplo después del GOSUB
            pila_ejecucion.append(nuevo)
            ip = res

        # RETURN: guarda el valor en la dirección global de retorno y sale
        elif op == "RETURN":
            escribir(res, leer(izq))
            ip = terminar_funcion()

        # ENDFUNC: si una función no void llega aquí, nunca ejecutó su return
        elif op == "ENDFUNC":
            nombre = pila_ejecucion[-1]["funcion"]
            if directorio[nombre]["regresa"] != "void":
                raise Exception(f"Error de ejecución: la función '{nombre}' terminó sin ejecutar return")
            ip = terminar_funcion()

        elif op == "END":
            break
