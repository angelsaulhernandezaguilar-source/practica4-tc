# Práctica 7 · Ejercicio 2. Gramáticas y autómatas de pila en el software interactivo

[← Volver al índice](../../README.md)

El software de las prácticas anteriores se amplió con la pestaña **11. GIC ↔ autómata de pila**. Permite
escribir una gramática independiente del contexto, convertirla en un autómata de pila equivalente, procesar la
misma cadena con los dos modelos y generar un reporte que los compara. La simulación paso a paso del autómata
se hace en el lienzo y con el simulador de la Práctica 6 (pestaña 10), sin duplicarlos.

| Parte | Archivo |
|---|---|
| Conversiones, analizador de la gramática y reporte (sin interfaz) | [`src/equivalencia.py`](../../src/equivalencia.py) |
| Autómata de pila, exploración de configuraciones y simulación (Práctica 6) | [`src/pila.py`](../../src/pila.py) |
| Gramática (Práctica 5) | [`src/gramaticas.py`](../../src/gramaticas.py) |
| Pestaña 11: solo conecta controles con lo anterior | [`src/app.py`](../../src/app.py) |
| Pruebas | [`tests/test_practica7.py`](../../tests/test_practica7.py) |
| Capturas de este documento | [`evidencias/practica7/app/`](../../evidencias/practica7/app/) |

La lógica está separada de la interfaz: `equivalencia.py` no importa Flet y todas sus funciones se prueban con
`pytest` sin abrir una ventana. `app.py` no decide nada; pinta lo que el núcleo calcula.

## Convenciones

* Las **mayúsculas son variables** y cualquier otro carácter es un terminal (la convención de JFLAP). La
  variable inicial es la del primer renglón.
* Una producción se escribe `A -> α | β`; también se aceptan `→` y `::=`. `λ` (o `ε`) es el lado derecho vacío.
* Una transición del autómata es `δ(origen, lee, saca) ∋ (destino, mete)`; el primer símbolo de «mete» queda
  en el tope y la pila se escribe con el tope a la izquierda.
* Cada transición tiene un **número y un color**, que se repiten en todas las tablas.

## 2.1 Definición y conversión

### Introducir la gramática

La gramática se escribe en el cuadro de texto, una variable por renglón, o se carga de la lista *Gramáticas del
repositorio* (los `.jff` de `gramaticas/`). Al abrir la pestaña aparece `S -> aSb | λ` ya convertida.

![Pestaña 11 al abrir](../../evidencias/practica7/app/conversion-inicial.png)

`leer_gramatica` exige **una sola variable en el lado izquierdo** de cada producción. Si no se cumple, la
gramática no es independiente del contexto y se rechaza con un mensaje que dice en qué renglón está el problema:

![Gramática rechazada](../../evidencias/practica7/app/gramatica-error.png)

### Conversión a autómata de pila

*Convertir a autómata de pila* aplica la construcción que simula derivaciones por la izquierda, la misma de
JFLAP (*Convert CFG to PDA (LL)*). `gramatica_a_pila` devuelve el autómata y, para cada transición, de dónde
sale. La pantalla las muestra en cuatro grupos:

1. **Transición inicial**: `δ(q0, λ, Z) ∋ (q1, SZ)` apila la variable inicial sobre el fondo.
2. **Una transición λ por cada producción**: `A → α` da `δ(q1, λ, A) ∋ (q1, α)`. La correspondencia es uno a
   uno y en el mismo orden en que se escribieron las producciones.
3. **Transiciones de lectura**: una por terminal, `δ(q1, a, a) ∋ (q1, λ)`; son las únicas que consumen entrada.
4. **Salida**: `δ(q1, λ, Z) ∋ (q2, λ)` pasa al estado final cuando ya no queda nada por derivar.

Debajo se explica el **criterio de aceptación**: por estado final, y como a `q2` solo se llega desapilando el
fondo, el autómata acepta las mismas cadenas por pila vacía.

![Conversión de la gramática del reactivo 377](../../evidencias/practica7/app/377-conversion.png)

El autómata obtenido se dibuja en el lienzo de la Práctica 5 (los estados se pueden arrastrar):

![Diagrama del autómata obtenido](../../evidencias/practica7/app/377-diagrama.png)

Si la gramática usa la variable `Z`, el fondo de la pila toma otra letra y se avisa, porque en JFLAP el fondo
siempre es `Z`.

## 2.2 Simulación y comparación

### La misma cadena en los dos modelos

*Procesar la cadena* pasa la cadena por los dos modelos:

* **Analizador de la gramática** (`analizar`). Calcula, para cada variable, qué tramos de la cadena deriva, como
  un punto fijo: los tramos son finitos y solo se agregan, así que siempre termina, aunque haya producciones λ,
  unitarias o recursión por la izquierda. Si la gramática acepta, reconstruye el árbol y muestra **una
  derivación por la izquierda**, con la producción aplicada en cada paso.
* **Simulador de pila de la Práctica 6** (`AutomataDePila.explorar`). Explora en anchura todas las
  configuraciones (estado, entrada pendiente, pila). Cuando hay varias transiciones aplicables se siguen todas
  las alternativas; las transiciones λ se aplican sin consumir entrada. La cadena se acepta si **al menos un
  recorrido** consume toda la entrada y cumple el criterio de aceptación.

![aabbcc en la gramática y en el autómata del 377](../../evidencias/practica7/app/377-aabbcc.png)

Con una cadena que no pertenece, el analizador dice que no hay derivación y el autómata muestra el recorrido que
más entrada consumió antes de atascarse:

![abcc se rechaza en los dos modelos](../../evidencias/practica7/app/377-abcc.png)

### Avanzar y retroceder por transición en el lienzo

*Simular paso a paso en la pestaña 10* envía el autómata y la cadena al simulador de la Práctica 6. Ahí
*Transición siguiente* y *Transición anterior* recorren el camino elegido; en cada paso se resaltan el estado y
la transición usada y se muestran la **entrada pendiente**, el **tope** y el **contenido de la pila**, además de
las otras configuraciones posibles del mismo paso. Con el ejemplo de clase y `aabb`:

| Paso 0: configuración inicial | Paso 2: se aplicó la producción S → aA |
|---|---|
| ![Paso 0](../../evidencias/practica7/app/clase-pila-paso-0.png) | ![Paso 2](../../evidencias/practica7/app/clase-pila-paso-2.png) |

| Paso 5 | Retroceso al paso 4 |
|---|---|
| ![Paso 5](../../evidencias/practica7/app/clase-pila-paso-5.png) | ![Retroceso](../../evidencias/practica7/app/clase-pila-retroceso.png) |

Al llegar al final aparece el veredicto y la tabla completa del recorrido:

![Final de aabb](../../evidencias/practica7/app/clase-pila-final.png)

### Reporte de equivalencia

*Generar reporte* procesa cada cadena de la lista con los dos modelos (`comparar`) y distingue tres resultados:

| Resultado | Significado |
|---|---|
| **acepta** | Se encontró una derivación (gramática) o un recorrido que consume la entrada y cumple el criterio (autómata) |
| **rechaza** | Se agotaron todas las posibilidades y ninguna acepta |
| **inconcluso** | La exploración del autómata llegó al *Límite de configuraciones* sin aceptar: no se sabe |

y, para cada cadena, **coinciden**, **DISCREPANCIA** (dos resultados concluyentes distintos) o **sin comparar**
(alguno es inconcluso). *Guardar reporte (.md)* lo exporta en Markdown, con la derivación o el recorrido que
justifica cada resultado.

![Reporte del reactivo 377](../../evidencias/practica7/app/377-reporte.png)

El ejemplo de clase, con las cinco cadenas del enunciado:

![Reporte del ejemplo de clase](../../evidencias/practica7/app/clase-reporte.png)

**Inconcluso.** La gramática del reactivo 380 tiene `S → S0`, recursiva por la izquierda. En el autómata la
transición `λ, S / S0` se puede repetir sin leer nada y la pila crece sin límite: hay infinitas configuraciones
distintas. Con una cadena del lenguaje se encuentra pronto un recorrido que acepta; con una que no pertenece la
exploración no termina por sí sola y se corta en el límite. El reporte lo marca como inconcluso y no lo cuenta
como rechazo ni como discrepancia; la respuesta concluyente la da el analizador de la gramática.

![Reporte del reactivo 380 con resultados inconclusos](../../evidencias/practica7/app/380-reporte.png)

**Discrepancia.** *Autómata con el que se compara la gramática* permite comparar la gramática con el autómata
de la pestaña 10 en lugar del que se construye a partir de ella. Con `S -> aSb | λ` (aⁿbⁿ, n ≥ 0) y el autómata
del Anexo 1 de la Práctica 6 (aⁿbⁿ, n ≥ 1) los modelos difieren en `λ`, y esa sola cadena refuta la
equivalencia:

![Una discrepancia refuta la equivalencia](../../evidencias/practica7/app/discrepancia-reporte.png)

**Qué prueba el reporte.** Una discrepancia entre resultados concluyentes demuestra que los lenguajes son
distintos. Las coincidencias solo respaldan los casos probados: ninguna lista finita de cadenas demuestra que
dos lenguajes infinitos sean iguales. La equivalencia entre una gramática y el autómata construido a partir de
ella la justifica la construcción ([Ejercicio 1, «Por qué se conserva el lenguaje»](01-conversiones-jflap.md#por-qué-se-conserva-el-lenguaje)).
El texto de la conclusión del reporte lo dice así.

## 2.3 Pruebas automatizadas

[`tests/test_practica7.py`](../../tests/test_practica7.py) tiene 103 pruebas, todas sin interfaz:

| Qué se prueba | Casos |
|---|---|
| Lectura de la gramática | Formatos aceptados; rechazo de lados izquierdos con más de un símbolo, minúsculas, λ en medio, texto vacío |
| Analizador | Aceptación, rechazo y `λ`; que cada paso de la derivación aplica una producción a la variable más a la izquierda; gramáticas con ciclos unitarios, recursión por la izquierda, variables anulables y ambigüedad; coincidencia con el lenguaje de la gramática hasta longitud 6 |
| Gramática → autómata | Las seis transiciones de `S → aSb | λ`; una transición λ por producción y una de lectura por terminal en los cinco casos; criterio de aceptación; todas las cadenas hasta longitud 5 en gramática y autómata |
| Autómata → gramática | Las gramáticas esperadas (la del 368 es la respuesta de la lista); 22 y 28 producciones en 368 y 369; el lenguaje hasta longitud 8; criterio de estado final y de pila vacía; transiciones que no sacan o sacan varios símbolos; lenguaje vacío; ida y vuelta |
| Comparación y reporte | Los tres modelos del ejemplo de clase; discrepancia; inconcluso con un límite pequeño; el ciclo de unitarias del 378 no queda inconcluso; tabla y Markdown |
| Comparación con JFLAP | Cada cadena de cada caso contra *Multiple Run* y contra el analizador por fuerza bruta de JFLAP; el autómata que exporta *Convert CFG to PDA (LL)* es el mismo, transición por transición; la gramática que exporta *Convert to Grammar* genera el mismo lenguaje; la configuración de aceptación de *Step by State* |

Los resultados de JFLAP se leen de [`evidencias/practica7/jflap/`](../../evidencias/practica7/jflap/), donde los
dejó `herramientas/practica7_jflap.py`, así que la integración continua los compara sin necesitar JFLAP ni
Java. Las pruebas se ejecutan en cada *Pull Request* con Python 3.11, 3.12 y 3.13
([`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml)); la evidencia de la ejecución de la
entrega está en [`evidencias/practica7/ci/`](../../evidencias/practica7/ci/).

```bash
pytest -q tests/test_practica7.py      # solo esta práctica
pytest -q                               # todo el repositorio
```

## Puntaje adicional: conversión inversa, de autómata de pila a gramática

*Convertir el autómata de la pestaña 10 en gramática* toma el autómata de pila definido o cargado en la pestaña
10 y aplica la construcción por tripletas (`pila_a_gramatica`). Muestra, con el mismo número y color, las
producciones que aporta cada transición, las variables inútiles que se eliminan, las sustituciones y la
gramática final, que queda escrita en el cuadro de la gramática lista para compararse con ese autómata.

![Conversión inversa del autómata del reactivo 368](../../evidencias/practica7/app/368-inversa.png)

![Gramática obtenida del 368](../../evidencias/practica7/app/368-inversa-gramatica.png)

El reporte compara entonces la gramática obtenida con el autómata de partida:

![Reporte de la conversión inversa](../../evidencias/practica7/app/368-reporte.png)

### Cómo se trató el criterio de aceptación del autómata de entrada

La construcción por tripletas supone aceptación por **pila vacía**: `[p X q]` describe cómo desaparece un
símbolo de la pila, y `S → [q0 Z0 q]` pide que desaparezca el símbolo inicial. `preparar_para_tripletas` deja
cualquier autómata en esa forma y explica en pantalla lo que hizo:

* **Si el autómata acepta por pila vacía** se usa tal cual. Sus estados finales, si los tiene, se ignoran.
* **Si acepta por estado final** primero se convierte a pila vacía (`a_pila_vacia`, en `pila.py`):
  1. un estado inicial nuevo coloca un **fondo nuevo** debajo del símbolo inicial. Sin él, el autómata podría
     vaciar la pila en un estado que no es final y la cadena se aceptaría por accidente;
  2. de cada estado final sale una transición λ a un **estado vaciador**, que desapila todo, incluido el fondo.

  Así la pila queda vacía exactamente cuando el autómata original pasa por un estado final con la entrada
  consumida. Por ejemplo, el autómata del Anexo 1 de la Práctica 6 (aⁿbⁿ con n ≥ 1, por estado final y con `X`
  en la pila al terminar) da `S → aA`, `A → aAb | b`.
* **Normalización de las transiciones.** La construcción necesita que cada transición saque exactamente un
  símbolo. Una transición que no saca nada se repite para cada símbolo `X` de la pila (saca `X` y lo vuelve a
  meter debajo de lo que mete); una que saca varios se parte en una cadena de transiciones λ con estados
  intermedios. Si había transiciones que no sacan nada y el criterio era pila vacía, se agrega además un fondo
  propio, para no perder los movimientos que el autómata original podía hacer con la pila vacía.

Después se eliminan las variables que no generan cadenas o no se alcanzan desde `S`, se sustituyen las variables
con una sola producción de terminales y las producciones unitarias de `S`, y las tripletas se renombran con
letras. Ninguno de esos pasos cambia el lenguaje; las pruebas lo comprueban comparando el autómata y la
gramática con todas las cadenas hasta longitud 8.

`forma_jflap` hace además la normalización más estricta que exige JFLAP para su propia conversión (un estado
final al que se llega desapilando `Z`, y transiciones que meten cero o dos símbolos); se usó en el Ejercicio 1
para repetir los reactivos 368 y 369 con *Convert > Convert to Grammar*.

## Uso desde Python

Con `PYTHONPATH=src`:

```python
from equivalencia import analizar, comparar, gramatica_a_pila, leer_gramatica, pila_a_gramatica
from pila import cargar

g = leer_gramatica("S -> aSb | λ")
c = gramatica_a_pila(g)
for fila in c.tabla():                       # número, tipo, de dónde sale, transición y qué hace
    print(fila)
print(analizar(g, "aabb").texto())           # S ⇒ aSb ⇒ aaSbb ⇒ aabb
r = comparar({"Gramática": g, "Autómata de pila": c.automata}, ["", "ab", "aabb", "abab"])
print(r.tabla(), r.conclusion())

inversa = pila_a_gramatica(cargar("pila/practica7/L6-368.jff"))
print(inversa.notas, inversa.gramatica)      # cómo se trató el criterio y la gramática obtenida
```

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y
computación* (3.ª ed.). Pearson Educación.

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and
Bartlett.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
