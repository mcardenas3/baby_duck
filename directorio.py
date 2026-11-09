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
        "recibe": [], # tipos de los parámetros en orden
        "variables": {}, # tabla de variables: nombre -> tipo
    }

# Agrega una variable a la tabla de una función
def agregar_variable(funcion, nombre, tipo):
    tabla = directorio[funcion]["variables"] # acceso directo a la tabla de esa tarjeta
    
    # ya existe en esta misma tarjeta
    if nombre in tabla: 
        raise Exception(f"Error semántico: variable '{nombre}' doblemente declarada")
    
    tabla[nombre] = tipo

# Agrega un parámetro: su tipo a recibe y el parámetro a variables
def agregar_parametro(funcion, nombre, tipo):
    agregar_variable(funcion, nombre, tipo) # también revisa duplicados
    directorio[funcion]["recibe"].append(tipo) # append lo agrega al final, respeta el orden