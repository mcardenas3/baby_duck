import ply.yacc as yacc
from lexer import tokens, lexer
from directorio import agregar_funcion, agregar_parametro, agregar_variable, reiniciar_directorio, directorio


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
    pass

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
    '''print_list : expresion COMMA print_list
                  | CTE_STRING COMMA print_list
                  | expresion
                  | CTE_STRING'''
    pass

def p_read(p):
    'read : READ LEFT_PAREN ID RIGHT_PAREN DOT_AND_COMA'
    pass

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
    pass

def p_operacion_relacion(p):
    '''operacion_relacion : GREATER_THAN
                          | LESS_THAN
                          | NOT_EQUAL'''
    pass

def p_exp(p):
    'exp : termino exp_aux'
    pass

def p_exp_aux(p):
    '''exp_aux : res_sum termino exp_aux
               | empty'''
    pass

def p_res_sum(p):
    '''res_sum : SUM
               | MINUS'''
    pass

def p_termino(p):
    'termino : factor termino_aux'
    pass

def p_termino_aux(p):
    '''termino_aux : div_mult factor termino_aux
                   | empty'''
    pass

def p_div_mult(p):
    '''div_mult : MULT
                | DIV'''
    pass

def p_factor(p):
    '''factor : LEFT_PAREN expresion RIGHT_PAREN
              | f_call
              | res_sum valor_aux
              | valor_aux'''
    pass

def p_valor_aux(p):
    '''valor_aux : ID
                 | cte'''
    pass

def p_cte(p):
    '''cte : CTE_INT
           | CTE_FLOAT'''
    pass

def p_empty(p):
    'empty :'
    pass

# Manejo de errores para poder mostrar mensajes de error más claros
def p_error(p):
    if p:
        raise SyntaxError(f"Error de sintaxis: token inesperado '{p.value}' en línea {p.lineno}")
    else:
        raise SyntaxError("Error de sintaxis: fin de archivo inesperado")

# Construcción del parser
parser = yacc.yacc()