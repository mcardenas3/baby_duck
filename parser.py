import ply.yacc as yacc
from lexer import tokens, lexer
from directorio import agregar_funcion, agregar_parametro, agregar_variable, reiniciar_directorio, directorio
from cuadruplos import pila_o, pila_oper, pila_tipos, fila_cuadruplos, resolver_expresion, agregar_cuadruplo, reiniciar_cuadruplos
from cubo_semantico import cubo_semantico

# Definición de la gramática
# Start es el punto inicial de la gramática
start = 'program'

# Nombre de la tarjeta donde se están anotando las variables
funcion_actual = "global"

def p_program(p):
    '''program : PROGRAM ID DOT_AND_COMA np_crear_global vars_aux funcs_aux MAIN body END'''
    pass

# Después de program id ; crea la tarjeta global
def p_np_crear_global(p):
    '''np_crear_global :'''
    global funcion_actual # modifica la variable de afuera, no crea una nueva
    reiniciar_directorio() # empieza con el directorio vacío en cada programa
    reiniciar_cuadruplos()
    agregar_funcion("global", "void")
    funcion_actual = "global"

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

# agrega las variables a la tarjeta actual
def p_var_list(p):
    '''var_list : id_list DOUBLE_DOT type DOT_AND_COMA var_list
                | id_list DOUBLE_DOT type DOT_AND_COMA'''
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
    'funcs : func_header LEFT_BRACKET vars_aux body RIGHT_BRACKET DOT_AND_COMA'
    global funcion_actual
    funcion_actual = "global" # terminó la función, regresamos a global

# al terminar el encabezado crea la tarjeta de la función y agrega sus parámetros
def p_func_header(p):
    'func_header : func_type ID LEFT_PAREN func_params_aux RIGHT_PAREN'
    global funcion_actual
    agregar_funcion(p[2], p[1]) # nombre en p[2], lo que regresa en p[1]
    funcion_actual = p[2] # las variables locales van a esta tarjeta
    # recorre las tuplas en orden
    for nombre, tipo in p[4]: 
        agregar_parametro(p[2], nombre, tipo)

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
    destino = p[1]
    tipo_destino = buscar_variable(funcion_actual, destino)

    # Valor: el resultado de la expresión quedó en el tope de las pilas
    valor = pila_o.pop()
    tipo_valor = pila_tipos.pop()

    # Validación con el cubo: (destino, =, valor)
    if cubo_semantico.get((tipo_destino, "=", tipo_valor)) is None:
        raise Exception(f"Error semántico: no se puede asignar '{tipo_valor}' a la variable '{destino}' de tipo '{tipo_destino}'")

    agregar_cuadruplo("=", valor, None, destino)

def p_condition(p):
    'condition : IF LEFT_PAREN expresion RIGHT_PAREN statement else_aux DOT_AND_COMA'
    pass

def p_else_aux(p):
    '''else_aux : ELSE statement
                | empty'''
    pass

def p_cycle(p):
    'cycle : WHILE LEFT_PAREN expresion RIGHT_PAREN DO statement DOT_AND_COMA'
    pass

def p_print(p):
    'print : PRINT LEFT_PAREN print_list RIGHT_PAREN DOT_AND_COMA'
    pass

def p_print_list(p):
    '''print_list : print_elem COMMA print_list
                  | print_elem'''
    pass

# Cada elemento genera su cuádruplo en cuanto termina, de izquierda a derecha
def p_print_elem(p):
    '''print_elem : expresion
                  | CTE_STRING'''
    if p.slice[1].type == 'CTE_STRING':
        # Las comillas distinguen el texto de una variable con el mismo nombre
        agregar_cuadruplo("print", None, None, f'"{p[1]}"')
    else:
        # El resultado de la expresión quedó en el tope de las pilas
        valor = pila_o.pop()
        pila_tipos.pop()  # se saca para que las pilas sigan alineadas
        agregar_cuadruplo("print", None, None, valor)

def p_read(p):
    'read : READ LEFT_PAREN ID RIGHT_PAREN DOT_AND_COMA'
    
    variable = p[3]
    # verificamos que exista la variable
    buscar_variable(funcion_actual, variable)
    # el valor vendra del usuario 
    agregar_cuadruplo("read", None, None, variable)

def p_return(p):
    'return : RETURN expresion DOT_AND_COMA'
    pass

def p_f_call(p):
    '''f_call : ID LEFT_PAREN f_call_aux RIGHT_PAREN DOT_AND_COMA
              | ID LEFT_PAREN RIGHT_PAREN DOT_AND_COMA'''
    pass

def p_f_call_aux(p):
    '''f_call_aux : expresion COMMA f_call_aux
                  | expresion'''
    pass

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
              | f_call
              | signo_unario valor_aux
              | valor_aux'''

    # Punto 7: se cerró el paréntesis, sacamos el fondo falso
    if p.slice[1].type == 'LEFT_PAREN':
        pila_oper.pop()

    # Signo unario: -x se trata como x * -1
    elif p.slice[1].type == 'signo_unario':
        if p[1] == '-':
            pila_o.append(-1)
            pila_tipos.append('int')
            pila_oper.append('*')
            resolver_expresion(['*'])
    
def p_valor_aux(p):
    '''valor_aux : ID
                 | cte'''
    if p.slice[1].type == 'ID':
            tipo = buscar_variable(funcion_actual, p[1])
            pila_o.append(p[1])
            pila_tipos.append(tipo)

def p_cte(p):
    '''cte : CTE_INT
           | CTE_FLOAT'''
    # Verificar cual de los dos tipos de constante es
    if p.slice[1].type == 'CTE_INT':
        pila_o.append(p[1])
        pila_tipos.append('int')
    else:
        pila_o.append(p[1])
        pila_tipos.append('float')

def p_empty(p):
    'empty :'
    pass

# Nueva regla vacía
def p_np_resolver_factor(p):
    'np_resolver_factor :'
    resolver_expresion(['*', '/'])
    
def p_np_resolver_termino(p):
    'np_resolver_termino :'
    resolver_expresion(['+', '-'])
    
def p_np_fondo_falso(p):
    'np_fondo_falso :'
    pila_oper.append('(')

# Busca el tipo de una variable, primero en local y luego en global
def buscar_variable(funcion, nombre):
    # Buscamos en la tabla local
    tabla_local = directorio[funcion]["variables"]
    if nombre in tabla_local:
        return tabla_local[nombre]
    
    # Si no está en local, buscamos en la tabla global
    tabla_global = directorio["global"]["variables"]
    if nombre in tabla_global:
        return tabla_global[nombre]
    
    # Si no se encontró en ninguna tabla, no fue declarada
    raise Exception(f"Error semántico: variable '{nombre}' no declarada")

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