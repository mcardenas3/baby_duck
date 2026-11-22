from cubo_semantico import cubo_semantico
from memoria import nueva_direccion

# Pilas y Fila
pila_o = []
pila_oper = []
pila_saltos = []
pila_tipos = [] 
pila_llamadas = []

fila_cuadruplos = []

# Un temporal ahora es una dirección del segmento temporal de su tipo
def generar_temporal(tipo):
    return nueva_direccion("temporal", tipo)

# cont: índice del siguiente cuádruplo que se va a generar
def contador():
    return len(fila_cuadruplos)

# Reiniciar todo
def reiniciar_cuadruplos():
    pila_o.clear()
    pila_oper.clear()
    pila_saltos.clear()
    pila_tipos.clear()
    pila_llamadas.clear()
    fila_cuadruplos.clear()

# Manejo de la fila de cuádruplos
def agregar_cuadruplo(operador, operando_izq, operando_der, resultado):
    fila_cuadruplos.append((operador, operando_izq, operando_der, resultado))

# pone el destino de un salto que se generó en blanco
def rellenar(posicion, destino):
    operador, izq, der, _ = fila_cuadruplos[posicion]
    fila_cuadruplos[posicion] = (operador, izq, der, destino)

def imprimir_cuadruplos():
    print("--- CUÁDRUPLOS ---")
    for i, cuadruplo_actual in enumerate(fila_cuadruplos):
        op, izq, der, res = ["_" if x is None else x for x in cuadruplo_actual]
        print(f"{i}:\t{op}\t{izq}\t{der}\t{res}")

    print("---"*4)

# Función genérica para expresiones aritméticas y lógicas
def resolver_expresion(operadores_esperados):
    # No hay operadores pendientes
    if len(pila_oper) == 0:
        return

    # El tope no es de este nivel
    if pila_oper[-1] not in operadores_esperados:
        return

    # El derecho sale primero porque fue el último en entrar
    operando_der = pila_o.pop()
    tipo_der = pila_tipos.pop()
    operando_izq = pila_o.pop()
    tipo_izq = pila_tipos.pop()
    operador = pila_oper.pop()

    # La llave va en el mismo orden que en el cubo: (izq, op, der)
    tipo_resultado = cubo_semantico.get((tipo_izq, operador, tipo_der))
    if tipo_resultado is None:
        raise Exception(f"Error semántico: tipos incompatibles '{tipo_izq} {operador} {tipo_der}'")

    # El temporal se pide del tipo del resultado (int, float o bool)
    temporal = generar_temporal(tipo_resultado)
    agregar_cuadruplo(operador, operando_izq, operando_der, temporal)
    pila_o.append(temporal)
    pila_tipos.append(tipo_resultado)