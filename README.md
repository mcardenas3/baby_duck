# BabyDuck - Compilador

Analizador léxico y sintáctico del lenguaje BabyDuck, implementado en Python con [PLY](https://www.dabeaz.com/ply/).

## Estructura

- `lexer.py` - analizador léxico (tokens y palabras reservadas)
- `parser.py` - analizador sintáctico (gramática) y puntos neurálgicos que llenan el directorio
- `cubo_semantico.py` - cubo semántico: tipo resultante de cada operación entre tipos
- `directorio.py` - directorio de funciones y tablas de variables, con la validación de doble declaración
- `codigos_de_preuba/` - programas de prueba válidos e inválidos
- `test_01.py` - pruebas del análisis léxico y sintáctico
- `test02.py` - pruebas del análisis semántico (directorio y cubo semántico)

## Uso

```bash
pip install ply
python test_01.py # pruebas léxicas y sintácticas
python test02.py # pruebas semánticas
```
