from cubo_semantico import cubo_semantico

# Pilas y Fila 
pila_o = []
pila_oper = []
pila_saltos = []
pila_tipos = []

fila_cuadruplos = []

# Generador de temporales
contador_temporales = 1

def generar_temporal():
    global contador_temporales
    temp = f"t{contador_temporales}"
    contador_temporales += 1
    return temp

# Reiniciar todo
def reiniciar_cuadruplos():
    global contador_temporales
    
    pila_o.clear()
    pila_oper.clear()
    pila_saltos.clear()
    pila_tipos.clear()
    fila_cuadruplos.clear()
    
    contador_temporales = 1

# Manejo de la fila de cuádruplos
def agregar_cuadruplo(operador, operando_izq, operando_der, resultado):
    fila_cuadruplos.append((operador, operando_izq, operando_der, resultado))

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

    # Genera el cuádruplo y el temporal toma el lugar de los dos operandos
    temporal = generar_temporal()
    agregar_cuadruplo(operador, operando_izq, operando_der, temporal)
    pila_o.append(temporal)
    pila_tipos.append(tipo_resultado)