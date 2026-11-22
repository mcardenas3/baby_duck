# La memoria se divide en segmentos (global, local, temporal, constante)
RANGOS = {
    ("global", "int"): (1000,  1999),
    ("global", "float"): (2000,  2999),
    ("local", "int"): (3000,  3999),
    ("local", "float"): (4000,  4999),
    ("temporal", "int"): (5000,  5999),
    ("temporal", "float"):  (6000,  6999),
    ("temporal", "bool"): (7000,  7999),
    ("constante", "int"): (8000,  8999),
    ("constante", "float"): (9000,  9999),
    ("constante", "string"): (10000, 10999),
}

# Siguiente dirección libre de cada (segmento, tipo)
contadores = {}

# Tabla de constantes: (valor, tipo) -> dirección
tabla_constantes = {}


# Regresa todos los contadores al inicio de su rango y vacía las constantes
# Se usa al empezar un programa nuevo
def reiniciar_memoria():
    for llave, (inicio, _) in RANGOS.items():
        contadores[llave] = inicio
    tabla_constantes.clear()


# Regresa al inicio solo los contadores de un segmento
# Se usa con "local" y "temporal" al empezar cada función y al llegar a main
def reiniciar_segmento(segmento):
    for (seg, tipo), (inicio, _) in RANGOS.items():
        if seg == segmento:
            contadores[(seg, tipo)] = inicio


# Entrega la siguiente dirección libre de un segmento y tipo
def nueva_direccion(segmento, tipo):
    llave = (segmento, tipo)

    # combinación que el lenguaje no permite (ej. una variable bool)
    if llave not in RANGOS:
        raise Exception(f"Error interno: no existe memoria {segmento} de tipo {tipo}")

    direccion = contadores[llave]

    # se acabó el rango de ese segmento y tipo
    if direccion > RANGOS[llave][1]:
        raise Exception(f"Error de memoria: se acabaron las direcciones {segmento} de tipo {tipo}")

    contadores[llave] += 1
    return direccion


# Regresa la dirección de una constante; si es nueva, le asigna una
# Así una constante que aparece varias veces usa siempre la misma dirección
def direccion_constante(valor, tipo):
    llave = (valor, tipo)
    if llave not in tabla_constantes:
        tabla_constantes[llave] = nueva_direccion("constante", tipo)
    return tabla_constantes[llave]


# Cuenta cuántas direcciones se han usado de cada tipo en un segmento
# Con esto se calcula el tamaño que pide ERA
def contar(segmento):
    usados = {}
    for (seg, tipo), (inicio, _) in RANGOS.items():
        if seg == segmento:
            usados[tipo] = contadores[(seg, tipo)] - inicio
    return usados


# Dada una dirección regresa (segmento, tipo); la usará la máquina virtual
def tipo_de_direccion(direccion):
    for (seg, tipo), (inicio, fin) in RANGOS.items():
        if inicio <= direccion <= fin:
            return seg, tipo
    return None


def imprimir_constantes():
    print("--- CONSTANTES ---")
    for (valor, tipo), direccion in tabla_constantes.items():
        texto = f'"{valor}"' if tipo == "string" else valor
        print(f"{direccion}:\t{texto}\t({tipo})")
    print("---" * 4)


# Deja los contadores listos desde que se importa el módulo
reiniciar_memoria()