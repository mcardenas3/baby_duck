# BabyDuck - Compilador

Compilador y máquina virtual del lenguaje BabyDuck, implementado en Python con [PLY](https://www.dabeaz.com/ply/).

## Estructura

- `lexer.py` - analizador léxico (tokens y palabras reservadas)
- `parser.py` - analizador sintáctico (gramática) y puntos neurálgicos
- `cubo_semantico.py` - cubo semántico: tipo resultante de cada operación entre tipos
- `directorio.py` - directorio de funciones y tablas de variables
- `memoria.py` - direcciones virtuales y tabla de constantes
- `cuadruplos.py` - generación de cuádruplos
- `maquina_virtual.py` - máquina virtual que ejecuta los cuádruplos
- `baby_duck.py` - programa principal: compila y ejecuta un archivo `.bd`
- `correr_pruebas.py` - ejecuta todos los programas de `pruebas/`
- `pruebas/` - programas de prueba (factorial, fibonacci, control de flujo, contextos)

## Uso

```bash
pip install ply
python baby_duck.py pruebas/06_fibonacci_recursivo.bd      # solo ejecuta
python baby_duck.py pruebas/06_fibonacci_recursivo.bd -v   # muestra directorio, constantes y cuádruplos
python correr_pruebas.py                                   # corre todas las pruebas
```
