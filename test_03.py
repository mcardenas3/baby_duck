# Pruebas de resolver_expresion sin usar el parser.
# Cada prueba llena las pilas a mano, simulando lo que hará el parser,
# y revisa la fila y las pilas después de llamar la función.

from cuadruplos import (
    pila_o, pila_oper, pila_tipos, fila_cuadruplos,
    reiniciar_cuadruplos, resolver_expresion, imprimir_cuadruplos,
)

# Mete un operando y su tipo juntos, como lo hará el punto 1
def meter_operando(nombre, tipo):
    pila_o.append(nombre)
    pila_tipos.append(tipo)


# Caso 1: el tope sí le toca, genera el cuádruplo
def prueba_suma_normal():
    reiniciar_cuadruplos()
    meter_operando("a", "int")
    meter_operando("b", "float")
    pila_oper.append("+")

    resolver_expresion(["+", "-"])

    assert fila_cuadruplos == [("+", "a", "b", "t1")], fila_cuadruplos
    assert pila_o == ["t1"], pila_o              # el temporal tomó el lugar de a y b
    assert pila_tipos == ["float"], pila_tipos   # int + float -> float según el cubo
    assert pila_oper == [], pila_oper            # el + ya se consumió
    print("Caso 1 OK: suma normal")
    imprimir_cuadruplos()


# Caso 2: el tope no es de este nivel, no debe tocar nada
def prueba_no_le_toca():
    reiniciar_cuadruplos()
    meter_operando("a", "int")
    meter_operando("b", "float")
    pila_oper.append("+")

    # Copias de cómo estaban las pilas antes de llamar
    antes_o = list(pila_o)
    antes_tipos = list(pila_tipos)
    antes_oper = list(pila_oper)

    resolver_expresion(["*", "/"])  # como si acabara un factor

    assert fila_cuadruplos == [], fila_cuadruplos
    assert pila_o == antes_o, pila_o
    assert pila_tipos == antes_tipos, pila_tipos
    assert pila_oper == antes_oper, pila_oper
    print("Caso 2 OK: no le toca, pilas intactas")


# Caso 3: tipos incompatibles, debe lanzar error semántico
def prueba_error_tipos():
    reiniciar_cuadruplos()
    meter_operando("x", "bool")
    meter_operando("y", "int")
    pila_oper.append("+")

    try:
        resolver_expresion(["+", "-"])
    except Exception as e:
        assert "Error semántico" in str(e), str(e)
        assert fila_cuadruplos == [], fila_cuadruplos  # no debió generar nada
        print(f"Caso 3 OK: {e}")
        return

    raise AssertionError("Caso 3 falló: debía lanzar error y no lo hizo")


# Caso 4: el tope es el fondo falso, debe esperar
# Cambia "(" por la marca que tú elijas para el fondo falso
def prueba_fondo_falso():
    reiniciar_cuadruplos()
    meter_operando("a", "int")
    pila_oper.append("+")
    pila_oper.append("(")          # se abrió un paréntesis después del +
    meter_operando("b", "int")

    resolver_expresion(["+", "-"])

    assert fila_cuadruplos == [], fila_cuadruplos
    assert pila_oper == ["+", "("], pila_oper
    print("Caso 4 OK: fondo falso detiene la resolución")


# Caso 5: simula a + b * c paso a paso, como lo hará el parser
def prueba_precedencia():
    reiniciar_cuadruplos()
    meter_operando("a", "int")
    resolver_expresion(["*", "/"])   # fin del factor a
    resolver_expresion(["+", "-"])   # fin del término a
    pila_oper.append("+")
    meter_operando("b", "int")
    resolver_expresion(["*", "/"])   # fin del factor b: tope es +, no hace nada
    pila_oper.append("*")
    meter_operando("c", "float")
    resolver_expresion(["*", "/"])   # fin del factor c: resuelve b * c
    resolver_expresion(["+", "-"])   # fin del término b * c: resuelve a + t1

    assert fila_cuadruplos == [
        ("*", "b", "c", "t1"),
        ("+", "a", "t1", "t2"),
    ], fila_cuadruplos
    assert pila_o == ["t2"], pila_o
    assert pila_tipos == ["float"], pila_tipos
    print("Caso 5 OK: precedencia de a + b * c")
    imprimir_cuadruplos()


if __name__ == "__main__":
    prueba_suma_normal()
    prueba_no_le_toca()
    prueba_error_tipos()
    prueba_fondo_falso()
    prueba_precedencia()
    print("\nTodas las pruebas pasaron")