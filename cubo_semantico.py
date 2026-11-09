cubo_semantico = {
    # SUM (+)
    ("int", "+", "int"): "int",
    ("int", "+", "float"): "float",
    ("float", "+", "int"): "float",
    ("float", "+", "float"): "float",
    # MINUS (-)
    ("int", "-", "int"): "int",
    ("int", "-", "float"): "float",
    ("float", "-", "int"): "float",
    ("float", "-", "float"): "float",
    # DIV (/)
    ("int", "/", "int"): "float",
    ("int", "/", "float"): "float",
    ("float", "/", "int"): "float",
    ("float", "/", "float"): "float",
    # MULT (*)
    ("int", "*", "int"): "int",
    ("int", "*", "float"): "float",
    ("float", "*", "int"): "float",
    ("float", "*", "float"): "float",   
    # GREATER_THAN (>) 
     ("int", ">", "int"): "bool",
    ("int", ">", "float"): "bool",
    ("float", ">", "int"): "bool",
    ("float", ">", "float"): "bool",      
    # LESS_THAN (<)
    ("int", "<", "int"): "bool",
    ("int", "<", "float"): "bool",
    ("float", "<", "int"): "bool",
    ("float", "<", "float"): "bool",      
    # NOT_EQUAL (!=)
    ("int", "!=", "int"): "bool",
    ("int", "!=", "float"): "bool",
    ("float", "!=", "int"): "bool",
    ("float", "!=", "float"): "bool",      
    # ASSIGN (=)
    ("int", "=", "int"): "ok",
    ("float", "=", "int"): "ok",
    ("float", "=", "float"): "ok",   
}

