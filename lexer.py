import ply.lex as lex

# Palabras reservadas
reserved = {
    'program': 'PROGRAM',
    'main': 'MAIN',
    'if': 'IF',
    'var': 'VAR',
    'end': 'END',
    'do': 'DO',
    'int': 'INT',
    'float': 'FLOAT',
    'else': 'ELSE',
    'print': 'PRINT',
    'while': 'WHILE',
    'void': 'VOID',
    'read': 'READ',
    'return': 'RETURN',
}

# Lista de los tokens
tokens = [
    'ID', 'CTE_INT', 'CTE_FLOAT', 'CTE_STRING',
    'SUM', 'MINUS', 'MULT', 'DIV',
    'GREATER_THAN', 'LESS_THAN', 'ASSIGN',
    'DOT_AND_COMA', 'DOUBLE_DOT', 'COMMA',
    'LEFT_PAREN', 'RIGHT_PAREN', 'LEFT_BRACKET', 'RIGHT_BRACKET', 
    'LEFT_BRACE', 'RIGHT_BRACE', 'NOT_EQUAL'
] + list(reserved.values())

# Tokens simples
t_SUM = r'\+'
t_MINUS = r'-'
t_MULT = r'\*'
t_DIV = r'/'
t_GREATER_THAN = r'>'
t_LESS_THAN = r'<'
t_ASSIGN = r'='
t_DOT_AND_COMA = r';'
t_DOUBLE_DOT = r':'
t_COMMA = r','
t_LEFT_PAREN = r'\('
t_RIGHT_PAREN = r'\)'
t_LEFT_BRACKET = r'\['
t_RIGHT_BRACKET = r'\]'
t_LEFT_BRACE = r'\{'
t_RIGHT_BRACE = r'\}'
t_NOT_EQUAL = r'!='

# Expresiones regulares para los tokens con función
def t_CTE_FLOAT(t):
    r'\d+\.\d+'
    t.value = float(t.value) # Convertir a float
    return t

def t_CTE_INT(t):
    r'\d+'
    t.value = int(t.value) # Convertir a int
    return t

def t_CTE_STRING(t):
    r'"[^"\n]*"'
    t.value = t.value[1:-1] # Eliminar las comillas
    return t

def t_ID(t):
    r'[a-zA-Z][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID') # Verificar si es una palabra reservada
    return t

t_ignore = ' \t\r'

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value) # Actualizar el número de línea

def t_error(t):
    raise SyntaxError(f"Error léxico: carácter ilegal '{t.value[0]}' en línea {t.lexer.lineno}")

lexer = lex.lex()