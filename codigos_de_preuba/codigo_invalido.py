invalidos = [
    # --- Errores léxicos (caracteres o tokens mal formados) ---
    "program p; var x : int; main { x = 5 @ 3; } end",           # caracter inválido @
    "program p; var x : int; main { x = 5 # 3; } end",           # caracter inválido #
    "program p; var 1x : int; main { } end",                     # id no puede empezar con número
    "program p; var x : float; main { x = .5; } end",            # float sin parte entera
    "program p; var x : float; main { x = 5.; } end",            # float sin decimales
    'program p; main { print("hola); } end',                     # string sin cerrar
    "program p; var x : int; main { x = 1 == 2; } end",          # == no existe en el lenguaje
    "program p; var x : int; main { x = 1 >= 2; } end",          # >= no existe
    "program p; var x : int; main { x = 1 && 2; } end",          # && no existe

    # --- Estructura del programa ---
    "p; main { } end",                                           # falta 'program'
    "program ; main { } end",                                    # falta el id del programa
    "program p main { } end",                                    # falta ; después del id
    "program p; main { }",                                       # falta 'end'
    "program p; { } end",                                        # falta 'main'
    "program p; main end",                                       # falta el Body { }
    "Program p; main { } end",                                   # mayúscula: 'Program' es id, no palabra reservada
    "program p; main { } end extra",                             # tokens después de 'end'
    "program p; void f() [ { } ]; var x : int; main { } end",    # FUNCS antes de VARS (orden incorrecto)

    # --- VARS ---
    "program p; var x int; main { } end",                        # falta ':'
    "program p; var x : ; main { } end",                         # falta el tipo
    "program p; var x : string; main { } end",                   # tipo inexistente
    "program p; var x : int main { } end",                       # falta ; al final
    "program p; var : int; main { } end",                        # falta el id
    "program p; var x, : int; main { } end",                     # coma sin id después
    "program p; var; main { } end",                              # var sin declaraciones
    "program p; var if : int; main { } end",                     # palabra reservada como id
    "program p; main { var x : int; } end",                      # VARS no se permite dentro del Body

    # --- ASSIGN y expresiones ---
    "program p; var x : int; main { x = 5 } end",                # falta ;
    "program p; var x : int; main { x = ; } end",                # falta la expresión
    "program p; var x : int; main { 5 = x; } end",               # no se puede asignar a constante
    "program p; var x : int; main { x = (1 + 2; } end",          # paréntesis sin cerrar
    "program p; var x : int; main { x = 1 + 2); } end",          # paréntesis de más
    "program p; var x : int; main { x = 1 + ; } end",            # operador sin operando derecho
    "program p; var x : int; main { x = * 2; } end",             # operador sin operando izquierdo
    "program p; var x : int; main { x = --5; } end",             # doble signo unario
    "program p; var x : int; main { x = 1 < 2 < 3; } end",       # relacional encadenado (solo uno permitido)

    # --- Print ---
    "program p; main { print(); } end",                          # print vacío
    'program p; main { print("a",); } end',                      # coma sin elemento después
    'program p; main { print("a") } end',                        # falta ;
    'program p; main { print "a"; } end',                        # faltan paréntesis

    # --- Read ---
    "program p; main { read(5); } end",                          # read solo acepta id
    "program p; var x, y : int; main { read(x, y); } end",       # read solo acepta un id
    "program p; main { read(); } end",                           # read vacío

    # --- CONDITION ---
    "program p; var x : int; main { if x > 0 x = 1; ; } end",    # faltan paréntesis
    "program p; var x : int; main { if () x = 1; ; } end",       # condición vacía
    "program p; var x : int; main { if (x > 0) x = 1; } end",    # falta ; al final del if
    "program p; var x : int; main { else x = 1; ; } end",        # else sin if

    # --- CYCLE ---
    "program p; var x : int; main { while (x < 10) x = 1; ; } end",   # falta 'do'
    "program p; var x : int; main { while (x < 10) do x = 1; } end",  # falta ; al final del while
    "program p; var x : int; main { while do x = 1; ; } end",         # falta la condición

    # --- Bloques [ ] ---
    "program p; var x : int; main { [ x = 1; } end",             # corchete sin cerrar

    # --- FUNCS ---
    "program p; void f() [ { } ] main { } end",                  # falta ; después de ]
    "program p; void f() { } ; main { } end",                    # faltan los corchetes [ ]
    "program p; void f(a) [ { } ]; main { } end",                # parámetro sin tipo
    "program p; void f(a : int,) [ { } ]; main { } end",         # coma de más en parámetros
    "program p; f() [ { } ]; main { } end",                      # falta el tipo de retorno
    "program p; void () [ { } ]; main { } end",                  # falta el nombre de la función
    "program p; void f() [ ]; main { } end",                     # función sin Body

    # --- F_Call ---
    "program p; void f() [ { } ]; main { f() } end",             # falta ;
    "program p; void f(a : int) [ { } ]; main { f(1,); } end",   # coma sin argumento
    "program p; void f(a : int) [ { } ]; main { f(1; } end",     # paréntesis sin cerrar

    # --- Return ---
    "program p; int f() [ { return; } ]; main { } end",          # return sin expresión
    "program p; int f() [ { return 1 } ]; main { } end",         # falta ;
]