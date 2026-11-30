import ply.yacc as yacc
from lexer import tokens, lexer
from directorio import (agregar_funcion, agregar_parametro, agregar_variable,
                        buscar_variable, reiniciar_directorio, directorio)
from cuadruplos import (pila_o, pila_oper, pila_tipos, pila_saltos, pila_llamadas,
                        resolver_expresion, agregar_cuadruplo, reiniciar_cuadruplos,
                        rellenar, contador, generar_temporal)
from memoria import (reiniciar_memoria, reiniciar_segmento, nueva_direccion,
                     direccion_constante, contar)
from cubo_semantico import cubo_semantico

# Start es el punto inicial de la gramática
start = 'program'

# Nombre de la tarjeta donde se están anotando las variables
funcion_actual = "global"

def p_program(p):
    '''program : PROGRAM ID DOT_AND_COMA np_crear_global vars_aux funcs_aux MAIN np_main body END'''
    agregar_cuadruplo("END", None, None, None)
    # recursos de main: sus globales y sus temporales
    directorio["global"]["recursos"] = {"global": contar("global"),
                                        "temporal": contar("temporal")}

# después de program id ; crea la tarjeta global y el GOTO a main
def p_np_crear_global(p):
    '''np_crear_global :'''
    global funcion_actual # modifica la variable de afuera
    reiniciar_directorio() # empieza con todo vacío en cada programa
    reiniciar_cuadruplos()
    reiniciar_memoria()
    agregar_funcion("global", "void")
    funcion_actual = "global"

    # Las funciones se compilan antes que main, así que el primer cuádruplo debe saltarlas.
    agregar_cuadruplo("GOTO", None, None, None)
    pila_saltos.append(contador() - 1)

# llegamos a main, ya sabemos a dónde salta el cuádruplo 0
def p_np_main(p):
    '''np_main :'''
    global funcion_actual
    funcion_actual = "global"
    rellenar(pila_saltos.pop(), contador())
    directorio["global"]["inicio"] = contador()
    # main tiene su propia memoria temporal, empieza de cero
    reiniciar_segmento("temporal")

def p_vars_aux(p):
    '''vars_aux : vars
                | empty'''
    pass

def p_vars(p):
    'vars : VAR var_list'
    pass

def p_funcs_aux(p):
    '''funcs_aux : funcs funcs_aux
                 | empty'''
    pass

def p_var_list(p):
    '''var_list : var_decl var_list
                | var_decl'''
    pass

# agrega las variables de una línea a la tarjeta actual
def p_var_decl(p):
    'var_decl : id_list DOUBLE_DOT type DOT_AND_COMA'
    # p[1] es la lista de nombres y p[3] el tipo
    for nombre in p[1]:
        agregar_variable(funcion_actual, nombre, p[3])

def p_id_list(p):
    '''id_list : ID COMMA id_list
               | ID'''
    # caso de solo ID p[0] y p[1]
    if len(p) == 2:
        p[0] = [p[1]]
    # caso de ID COMMA id_list
    else:
        p[0] = [p[1]] + p[3]

def p_type(p):
    '''type : INT
            | FLOAT'''
    p[0] = p[1] # pasa hacia arriba int o float


def p_funcs(p):
    'funcs : func_header LEFT_BRACKET vars_aux np_inicio_func body RIGHT_BRACKET DOT_AND_COMA'
    global funcion_actual
    tarjeta = directorio[funcion_actual]

    # una función que regresa algo debe tener al menos un return
    if tarjeta["regresa"] != "void" and not tarjeta["tiene_return"]:
        raise Exception(f"Error semántico: la función '{funcion_actual}' debe tener return")

    agregar_cuadruplo("ENDFUNC", None, None, None)

    # Los parámetros ya van incluidos en "local" porque son variables locales
    tarjeta["recursos"] = {"local": contar("local"), "temporal": contar("temporal")}

    funcion_actual = "global" # terminó la función, regresamos a global

# al terminar el encabezado crea la tarjeta y agrega sus parámetros
def p_func_header(p):
    'func_header : func_type ID LEFT_PAREN func_params_aux RIGHT_PAREN'
    global funcion_actual
    nombre, tipo = p[2], p[1]

    agregar_funcion(nombre, tipo) 
    funcion_actual = nombre

    # cada función tiene su propia memoria local y temporal: contadores en cero
    reiniciar_segmento("local")
    reiniciar_segmento("temporal")

    # recorre las tuplas en orden, cada parámetro recibe dirección local
    for nombre_param, tipo_param in p[4]:
        agregar_parametro(nombre, nombre_param, tipo_param)

    # Si regresa algo, reservamos una dirección GLOBAL para el valor de retorno
    if tipo != "void":
        directorio[nombre]["dir_retorno"] = nueva_direccion("global", tipo)

# Aquí empieza el código de la función (después de sus vars)
def p_np_inicio_func(p):
    'np_inicio_func :'
    directorio[funcion_actual]["inicio"] = contador()

def p_func_params_aux(p):
    '''func_params_aux : func_params
                       | empty'''
    # la función no tiene parámetros
    if p[1] is None:
        p[0] = []
    # pasa la lista de parámetros como esta
    else:
        p[0] = p[1]

def p_func_type(p):
    '''func_type : VOID
                 | type'''
    p[0] = p[1] # pasa hacia arriba void, int o float

def p_func_params(p):
    '''func_params : ID DOUBLE_DOT type COMMA func_params
                   | ID DOUBLE_DOT type'''
    # un solo parámetro
    if len(p) == 4:
        p[0] = [(p[1], p[3])]
    # parámetro, coma y el resto
    else:
        p[0] = [(p[1], p[3])] + p[5]

def p_body(p):
    'body : LEFT_BRACE statement_aux RIGHT_BRACE'
    pass

def p_statement(p):
    '''statement : return
                 | assign
                 | condition
                 | cycle
                 | f_call
                 | print
                 | read
                 | LEFT_BRACKET statement_aux RIGHT_BRACKET'''
    pass

def p_statement_aux(p):
    '''statement_aux : statement statement_aux
                     | empty'''
    pass

def p_assign(p):
    'assign : ID ASSIGN expresion DOT_AND_COMA'
    # Destino: la variable que recibe el valor
    tipo_destino, dir_destino = buscar_variable(funcion_actual, p[1])

    # El resultado de la expresión quedó en el tope de las pilas
    valor = pila_o.pop()
    tipo_valor = pila_tipos.pop()

    # Validación con el cubo: (destino, =, valor)
    if cubo_semantico.get((tipo_destino, "=", tipo_valor)) is None:
        raise Exception(f"Error semántico: no se puede asignar '{tipo_valor}' a la variable '{p[1]}' de tipo '{tipo_destino}'")

    agregar_cuadruplo("=", valor, None, dir_destino)


# Terminar todo el if, el salto pendiente apunta a lo que sigue
def p_condition(p):
    'condition : IF LEFT_PAREN expresion RIGHT_PAREN np_gotof statement else_aux DOT_AND_COMA'
    fin = pila_saltos.pop()
    rellenar(fin, contador())

def p_else_aux(p):
    '''else_aux : ELSE np_goto_else statement
                | empty'''
    pass

# La expresión ya se evaluó, generamos GOTOF
def p_np_gotof(p):
    'np_gotof :'
    tipo = pila_tipos.pop()
    resultado = pila_o.pop()

    # la condición de un if o while debe ser bool (resultado de > < !=)
    if tipo != "bool":
        raise Exception(f"Error semántico: se esperaba una expresión bool y se recibió '{tipo}'")

    # el destino queda en blanco: todavía no sabemos dónde termina el bloque
    agregar_cuadruplo("GOTOF", resultado, None, None)
    pila_saltos.append(contador() - 1)

# Terminó la parte verdadera, empieza el else
def p_np_goto_else(p):
    'np_goto_else :'
    # la parte verdadera debe brincarse el else: GOTO con destino pendiente
    agregar_cuadruplo("GOTO", None, None, None)
    falso = pila_saltos.pop() # el GOTOF del if
    pila_saltos.append(contador() - 1) # ahora el pendiente es este GOTO
    rellenar(falso, contador()) # si era falso, salta al inicio del else


# Termina el while, regresa a evaluar la condición
def p_cycle(p):
    'cycle : WHILE np_inicio_while LEFT_PAREN expresion RIGHT_PAREN np_gotof DO statement DOT_AND_COMA'
    fin = pila_saltos.pop() # el GOTOF del while
    regreso = pila_saltos.pop()  # dónde empieza la condición
    agregar_cuadruplo("GOTO", None, None, regreso)
    rellenar(fin, contador()) # si es falso, sale del ciclo

# Recordamos dónde empieza la condición para volver a ella
def p_np_inicio_while(p):
    'np_inicio_while :'
    pila_saltos.append(contador())


def p_print(p):
    'print : PRINT LEFT_PAREN print_list RIGHT_PAREN DOT_AND_COMA'
    # todos los elementos salen en la misma línea; este cuádruplo la termina
    agregar_cuadruplo("println", None, None, None)

def p_print_list(p):
    '''print_list : print_elem COMMA print_list
                  | print_elem'''
    pass

# Cada elemento genera su cuádruplo en cuanto termina, de izquierda a derecha
def p_print_elem(p):
    '''print_elem : expresion
                  | CTE_STRING'''
    if p.slice[1].type == 'CTE_STRING':
        # el texto ahora vive en la memoria de constantes string
        agregar_cuadruplo("print", None, None, direccion_constante(p[1], "string"))
    else:
        # El resultado de la expresión quedó en el tope de las pilas
        valor = pila_o.pop()
        pila_tipos.pop()  # se saca para que las pilas sigan alineadas
        agregar_cuadruplo("print", None, None, valor)

def p_read(p):
    'read : READ LEFT_PAREN ID RIGHT_PAREN DOT_AND_COMA'
    # verificamos que exista la variable y usamos su dirección
    _, direccion = buscar_variable(funcion_actual, p[3])
    # el valor vendrá del usuario
    agregar_cuadruplo("read", None, None, direccion)


# Guarda el valor en la dirección de retorno y termina la función
def p_return(p):
    'return : RETURN expresion DOT_AND_COMA'
    valor = pila_o.pop()
    tipo_valor = pila_tipos.pop()

    # return solo tiene sentido dentro de una función
    if funcion_actual == "global":
        raise Exception("Error semántico: return fuera de una función")

    tarjeta = directorio[funcion_actual]

    # una función void no regresa nada
    if tarjeta["regresa"] == "void":
        raise Exception(f"Error semántico: la función void '{funcion_actual}' no puede tener return")

    # lo que regresa debe caber en el tipo de la función (mismas reglas que =)
    if cubo_semantico.get((tarjeta["regresa"], "=", tipo_valor)) is None:
        raise Exception(f"Error semántico: la función '{funcion_actual}' regresa '{tarjeta['regresa']}' y se intentó regresar '{tipo_valor}'")

    agregar_cuadruplo("RETURN", valor, None, tarjeta["dir_retorno"])
    tarjeta["tiene_return"] = True

# Llamada como estatuto: lleva ; y solo se permite con funciones void
def p_f_call(p):
    'f_call : llamada DOT_AND_COMA'
    nombre = p[1]
    if directorio[nombre]["regresa"] != "void":
        raise Exception(f"Error semántico: la función '{nombre}' regresa un valor, solo puede usarse dentro de una expresión")

# La llamada en sí, sin ; (la usan el estatuto f_call y FACTOR)
def p_llamada(p):
    '''llamada : ID np_era LEFT_PAREN f_call_aux RIGHT_PAREN
               | ID np_era LEFT_PAREN RIGHT_PAREN'''
    llamada = pila_llamadas.pop()
    nombre = llamada["nombre"]
    tarjeta = directorio[nombre]

    if llamada["k"] != len(tarjeta["recibe"]):
        raise Exception(f"Error semántico: '{nombre}' espera {len(tarjeta['recibe'])} argumentos y recibió {llamada['k']}")

    pila_oper.pop() # saca el fondo falso que puso np_era

    agregar_cuadruplo("GOSUB", nombre, None, tarjeta["inicio"])
    p[0] = nombre # sube el nombre para que f_call o factor sepan qué se llamó

def p_np_era(p):
    'np_era :'
    nombre = p[-1] # en una regla vacía, p[-1] es el símbolo anterior: el ID

    if nombre == "global" or nombre not in directorio:
        raise Exception(f"Error semántico: función '{nombre}' no declarada")

    agregar_cuadruplo("ERA", None, None, nombre)
    pila_llamadas.append({"nombre": nombre, "k": 0}) # k = parámetros recibidos

    # fondo falso: los argumentos no deben resolver operadores de afuera
    pila_oper.append("(")

def p_f_call_aux(p):
    '''f_call_aux : expresion np_param COMMA f_call_aux
                  | expresion np_param'''
    pass

def p_np_param(p):
    'np_param :'
    llamada = pila_llamadas[-1] # la llamada más reciente (puede haber anidadas)
    tarjeta = directorio[llamada["nombre"]]

    argumento = pila_o.pop()
    tipo_argumento = pila_tipos.pop()
    k = llamada["k"]

    # más argumentos que parámetros
    if k >= len(tarjeta["recibe"]):
        raise Exception(f"Error semántico: '{llamada['nombre']}' recibe solo {len(tarjeta['recibe'])} argumentos")

    tipo_parametro = tarjeta["recibe"][k]
    if cubo_semantico.get((tipo_parametro, "=", tipo_argumento)) is None:
        raise Exception(f"Error semántico: el argumento {k + 1} de '{llamada['nombre']}' debe ser '{tipo_parametro}' y se recibió '{tipo_argumento}'")

    agregar_cuadruplo("PARAM", argumento, None, k + 1)
    llamada["k"] += 1

def p_expresion(p):
    'expresion : exp expresion_aux'
    pass

def p_expresion_aux(p):
    '''expresion_aux : operacion_relacion exp
                     | empty'''
    if len(p) == 3:
        resolver_expresion(['>', '<', '!='])

def p_operacion_relacion(p):
    '''operacion_relacion : GREATER_THAN
                          | LESS_THAN
                          | NOT_EQUAL'''
    pila_oper.append(p[1])

def p_exp(p):
    'exp : termino np_resolver_termino exp_aux'
    pass

def p_exp_aux(p):
    '''exp_aux : res_sum termino np_resolver_termino exp_aux
               | empty'''
    pass

def p_res_sum(p):
    '''res_sum : SUM
               | MINUS'''
    pila_oper.append(p[1])

def p_termino(p):
    'termino : factor np_resolver_factor termino_aux'
    pass

def p_termino_aux(p):
    '''termino_aux : div_mult factor np_resolver_factor termino_aux
                   | empty'''
    pass

def p_div_mult(p):
    '''div_mult : MULT
                | DIV'''
    pila_oper.append(p[1])

def p_factor(p):
    '''factor : LEFT_PAREN np_fondo_falso expresion RIGHT_PAREN
              | llamada
              | signo_unario valor_aux
              | valor_aux'''

    if p.slice[1].type == 'LEFT_PAREN':
        pila_oper.pop()

    # Llamada dentro de una expresión: su valor se copia a un temporal
    elif p.slice[1].type == 'llamada':
        nombre = p[1]
        tarjeta = directorio[nombre]

        # una función void no tiene valor que usar
        if tarjeta["regresa"] == "void":
            raise Exception(f"Error semántico: la función void '{nombre}' no puede usarse en una expresión")

        # se copia de inmediato: si se vuelve a llamar (recursión) no se pierde
        temporal = generar_temporal(tarjeta["regresa"])
        agregar_cuadruplo("=", tarjeta["dir_retorno"], None, temporal)
        pila_o.append(temporal)
        pila_tipos.append(tarjeta["regresa"])

    # Signo unario: -x se trata como x * -1
    elif p.slice[1].type == 'signo_unario':
        if p[1] == '-':
            pila_o.append(direccion_constante(-1, 'int')) # el -1 también es constante
            pila_tipos.append('int')
            pila_oper.append('*')
            resolver_expresion(['*'])

def p_valor_aux(p):
    '''valor_aux : ID
                 | cte'''
    if p.slice[1].type == 'ID':
        # ahora se mete la dirección de la variable, no su nombre
        tipo, direccion = buscar_variable(funcion_actual, p[1])
        pila_o.append(direccion)
        pila_tipos.append(tipo)

def p_cte(p):
    '''cte : CTE_INT
           | CTE_FLOAT'''
    # Verificar cual de los dos tipos de constante es y meter su dirección
    if p.slice[1].type == 'CTE_INT':
        pila_o.append(direccion_constante(p[1], 'int'))
        pila_tipos.append('int')
    else:
        pila_o.append(direccion_constante(p[1], 'float'))
        pila_tipos.append('float')

def p_empty(p):
    'empty :'
    pass

def p_np_resolver_factor(p):
    'np_resolver_factor :'
    resolver_expresion(['*', '/'])

def p_np_resolver_termino(p):
    'np_resolver_termino :'
    resolver_expresion(['+', '-'])

def p_np_fondo_falso(p):
    'np_fondo_falso :'
    pila_oper.append('(')

# Pasar el valor para saber cual es el signo
def p_signo_unario(p):
    '''signo_unario : SUM
                    | MINUS'''
    p[0] = p[1] # solo guarda el signo

# Manejo de errores para poder mostrar mensajes de error más claros
def p_error(p):
    if p:
        raise SyntaxError(f"Error de sintaxis: token inesperado '{p.value}' en línea {p.lineno}")
    else:
        raise SyntaxError("Error de sintaxis: fin de archivo inesperado")

# Construcción del parser
parser = yacc.yacc()