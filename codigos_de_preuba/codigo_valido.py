validos = [
    # --- Estructura mínima del programa ---
    "program p; main { } end",                                   # programa vacío
    "program p;\n\nmain\n{\n}\nend",                              # saltos de línea y espacios no afectan

    # --- VARS ---
    "program p; var x : int; main { } end",                      # una variable
    "program p; var x, y, z : int; main { } end",                # lista de ids
    "program p; var x : int; y : float; main { } end",           # varias declaraciones en un solo var
    "program p; var a1, b_2 : float; main { } end",              # ids con números y guion bajo

    # --- Léxico: ids que empiezan como palabra reservada ---
    "program p; var iffy, program1, whilex : int; main { } end", # no deben confundirse con if/program/while

    # --- ASSIGN y expresiones ---
    "program p; var x : int; main { x = 5; } end",               # asignación simple
    "program p; var x : float; main { x = 3.14; } end",          # constante float
    "program p; var x : int; main { x = 1 + 2 * 3 - 4 / 2; } end",  # los 4 operadores aritméticos
    "program p; var x : int; main { x = (1 + 2) * (3 - 4); } end",  # paréntesis
    "program p; var x : int; main { x = ((((5)))); } end",       # paréntesis anidados
    "program p; var x : int; main { x = -5 + +3; } end",         # signo unario en constantes
    "program p; var x, y : int; main { x = -y; } end",           # signo unario en id

    # --- Operadores relacionales ---
    "program p; var x : int; main { x = 1 > 2; } end",           # mayor que
    "program p; var x : int; main { x = 1 < 2; } end",           # menor que
    "program p; var x : int; main { x = 1 != 2; } end",          # diferente

    # --- Print ---
    'program p; main { print("hola"); } end',                    # solo string
    "program p; var x : int; main { print(x + 1); } end",        # solo expresión
    'program p; var x : int; main { print("x vale", x, "fin"); } end',  # lista mezclada
    'program p; main { print("simbolos: +-*/ ;{}()"); } end',    # string con símbolos adentro

    # --- Read ---
    "program p; var x : int; main { read(x); } end",             # leer un id

    # --- CONDITION ---
    "program p; var x : int; main { if (x > 0) x = 1; ; } end",  # if sin else
    "program p; var x : int; main { if (x > 0) x = 1; else x = 2; ; } end",  # if con else
    "program p; var x : int; main { if (x > 0) [ x = 1; print(x); ] ; } end",  # if con bloque [ ]

    # --- CYCLE ---
    "program p; var x : int; main { while (x < 10) do x = x + 1; ; } end",  # while simple
    "program p; var x : int; main { while (x < 10) do [ x = x + 1; print(x); ] ; } end",  # while con bloque

    # --- Bloques [ ] ---
    "program p; main { [ ] } end",                               # bloque vacío
    "program p; var x : int; main { [ [ x = 1; ] ] } end",       # bloques anidados

    # --- FUNCS ---
    "program p; void f() [ { } ]; main { } end",                 # función void sin params
    "program p; void f(a : int) [ { } ]; main { } end",          # un parámetro
    "program p; void f(a : int, b : float) [ { } ]; main { } end",  # varios parámetros
    "program p; int suma(a : int, b : int) [ { return a + b; } ]; main { } end",  # función con tipo y return
    "program p; void f() [ var t : int; { t = 1; } ]; main { } end",  # variables locales en función
    "program p; void f() [ { } ]; void g() [ { } ]; main { } end",    # varias funciones
    "program p; var x : int; void f() [ { } ]; main { } end",    # VARS y FUNCS juntos (en orden)

    # --- F_Call como statement ---
    "program p; void f() [ { } ]; main { f(); } end",            # llamada sin argumentos
    "program p; void f(a : int, b : int) [ { } ]; main { f(1, 2 + 3); } end",  # llamada con expresiones

    # --- Programa completo ---
    """program completo;
    var i, n : int;
        r : float;
    void imprime(v : int) [
        { print("valor:", v); }
    ];
    main {
        read(n);
        i = 0;
        while (i < n) do [
            imprime(i);
            i = i + 1;
        ];
        if (n != 0) r = n / 2.0; else r = 0.0; ;
    }
    end""",
]