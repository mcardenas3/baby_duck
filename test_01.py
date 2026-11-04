from lexer import lexer
from parser import parser
from codigos_de_preuba.codigo_valido import validos
from codigos_de_preuba.codigo_invalido import invalidos

# Función para probar el código
def probar(codigo):
    lexer.lineno = 1 # Reiniciar el número de línea antes de cada prueba
    try:
        parser.parse(codigo, lexer=lexer) # Analizar el código con el lexer y parser
        return True
    # Capturar errores de sintaxis y mostrar el mensaje
    except SyntaxError as e:
        print(e)
        return False

print("--- Válidos ---")
for codigo in validos:
    print("Correcto: " if probar(codigo) else "MAL ", codigo)

print("--- Inválidos ---")
for codigo in invalidos:
    print("Incorrecto: " if not probar(codigo) else "MAL ", codigo)
