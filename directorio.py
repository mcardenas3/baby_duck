from memoria import nueva_direccion

# Directorio de funciones: una tarjeta por función
directorio = {}

# Vacía el directorio para empezar un programa nuevo
def reiniciar_directorio():
    directorio.clear() # clear vacía el mismo diccionario, no crea uno nuevo

# Crea la tarjeta de una función (el padre) en el directorio
def agregar_funcion(nombre, tipo):
    # ya existe una tarjeta con ese nombre
    if nombre in directorio:
        raise Exception(f"Error semántico: función '{nombre}' doblemente declarada")

    directorio[nombre] = {
        "regresa": tipo, # lo que regresa la función
        "recibe": [], # tipos de los parámetros en orden (la firma)
        "dirs_parametros": [], # dirección local de cada parámetro, mismo orden
        "variables": {}, # tabla de variables: nombre -> {"tipo", "dir"}
        "inicio": None, # cuádruplo donde empieza el código de la función
        "recursos": {}, # direcciones usadas por segmento y tipo (tamaño para ERA)
        "dir_retorno": None, # dirección global donde se guarda lo que regresa
        "tiene_return": False, # para revisar que una función no void tenga return
    }

# Agrega una variable a la tabla de una función y le asigna dirección
def agregar_variable(funcion, nombre, tipo):
    tabla = directorio[funcion]["variables"] # acceso directo a la tabla de esa tarjeta

    # ya existe en esta misma tarjeta
    if nombre in tabla:
        raise Exception(f"Error semántico: variable '{nombre}' doblemente declarada")

    # las de la tarjeta global van a memoria global, las demás a local
    segmento = "global" if funcion == "global" else "local"
    direccion = nueva_direccion(segmento, tipo)

    tabla[nombre] = {"tipo": tipo, "dir": direccion}
    return direccion

# Agrega un parámetro: es una variable local más, y además forma parte de la firma
def agregar_parametro(funcion, nombre, tipo):
    direccion = agregar_variable(funcion, nombre, tipo) # también revisa duplicados
    directorio[funcion]["recibe"].append(tipo)          # append respeta el orden
    directorio[funcion]["dirs_parametros"].append(direccion)

# Busca una variable, primero en la tabla local y luego en la global
# Regresa la pareja (tipo, dirección)
def buscar_variable(funcion, nombre):
    tabla_local = directorio[funcion]["variables"]
    if nombre in tabla_local:
        return tabla_local[nombre]["tipo"], tabla_local[nombre]["dir"]

    tabla_global = directorio["global"]["variables"]
    if nombre in tabla_global:
        return tabla_global[nombre]["tipo"], tabla_global[nombre]["dir"]

    # no está en ninguna de las dos: no fue declarada
    raise Exception(f"Error semántico: variable '{nombre}' no declarada")

# Imprime cada tarjeta con sus variables y direcciones (para pruebas y documentación)
def imprimir_directorio():
    print("--- DIRECTORIO DE FUNCIONES ---")
    for nombre, tarjeta in directorio.items():
        print(f"{nombre}: regresa {tarjeta['regresa']}, recibe {tarjeta['recibe']}, "
              f"inicio {tarjeta['inicio']}, retorno en {tarjeta['dir_retorno']}")
        print(f"    recursos: {tarjeta['recursos']}")
        for var, datos in tarjeta["variables"].items():
            print(f"    {var}: {datos['tipo']} -> {datos['dir']}")
    print("---" * 4)