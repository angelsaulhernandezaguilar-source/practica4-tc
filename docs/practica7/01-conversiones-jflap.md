# Práctica 7 · Ejercicio 1. Equivalencia entre gramáticas y autómatas de pila en JFLAP

[← Volver al índice](../../README.md)

Se resuelven, con la numeración de la Lista 6 de 2027-1, los reactivos **368 y 369** (autómata de pila a
gramática) y **377 a 380** (gramática a autómata de pila), además del ejemplo de clase y de un autómata propio
para el puntaje adicional. En cada caso la conversión se hace paso a paso, se guarda en `.jff`, se repite con
el menú *Convert* de JFLAP 7.1 y se prueban las mismas cadenas en el modelo de partida y en el resultado.

| Caso | Dirección | Sección |
|---|---|---|
| Ejemplo de clase, L = {aⁿbⁿ : n ≥ 0} | ADP → GIC → ADP | [ADP a GIC](#ejemplo-de-clase-l--aⁿbⁿ--n--0), [GIC a ADP](#ejemplo-de-clase-la-gramática-obtenida-de-vuelta-a-autómata), [los tres modelos](#ejemplo-de-clase-los-tres-modelos-con-las-mismas-cadenas) |
| Reactivo 368 | ADP → GIC | [368](#reactivo-368-autómata-de-la-figura-1) |
| Reactivo 369 | ADP → GIC | [369](#reactivo-369-autómata-de-la-figura-2) |
| Autómata propio (puntaje adicional) | ADP → GIC | [propio](#autómata-propio-igual-número-de-a-que-de-b) |
| Reactivos 377, 378, 379 y 380 | GIC → ADP | [377](#reactivo-377-gramática-en-forma-normal-de-greibach), [378](#reactivo-378), [379](#reactivo-379), [380](#reactivo-380) |

> **Nota sobre el ejemplo de clase.** La presentación `Conversion_ADP_GIC_2027-1.pptx` y el paquete de ejemplos
> de JFLAP no estaban disponibles al preparar la entrega. El ejemplo se reconstruyó a partir de lo que pide el
> enunciado: un autómata de pila cuyo lenguaje acepta `λ`, `ab` y `aabb` y rechaza `abab` y `aabbab`, es decir,
> L = {aⁿbⁿ : n ≥ 0}.

## Archivos y evidencias

| Qué | Dónde |
|---|---|
| Autómatas de pila (`.jff`): los de partida, los obtenidos (`-ADP`), los normalizados (`-JFLAP`) y los que exporta JFLAP (`jflap/`) | [`pila/practica7/`](../../pila/practica7/) |
| Gramáticas (`.jff`): las de partida, las obtenidas (`-GIC`) y las que exporta JFLAP (`jflap/`) | [`gramaticas/practica7/`](../../gramaticas/practica7/) |
| Capturas y resultados de JFLAP, una carpeta por caso | [`evidencias/practica7/jflap/`](../../evidencias/practica7/jflap/) |
| Diagramas con las transiciones numeradas y coloreadas | [`docs/practica7/img/`](img/) |

En la carpeta de cada caso, `conversion/` tiene las capturas del menú *Convert* (`antes.png`, `conversion.png`,
`exportado.png`) y lo que JFLAP generó (`conversion.tsv`); `partida/`, `resultado/`, `normalizado/` y `jflap/`
tienen las pruebas del modelo de partida, del resultado de la conversión, del autómata normalizado y del modelo
que exportó JFLAP: `multiple.png` y `resultado.tsv` (*Multiple Run*), `paso-cadena.png` y `paso-cadena.tsv`
(*Step by State*) para los autómatas, y `analisis.tsv` (analizador por fuerza bruta) para las gramáticas.

Los datos de partida se escriben una sola vez en
[`herramientas/practica7_catalogo.py`](../../herramientas/practica7_catalogo.py), que genera los `.jff`;
[`herramientas/JflapEquivalencia.java`](../../herramientas/JflapEquivalencia.java) y
[`herramientas/JflapPila.java`](../../herramientas/JflapPila.java) abren cada archivo en la ventana de JFLAP,
eligen las opciones del menú y guardan las capturas (`python herramientas/practica7_jflap.py`). Este documento lo
escribe `herramientas/practica7_documentos.py` con esos resultados.

## Convenciones

* **Etiqueta de una transición.** JFLAP escribe `lee , saca ; mete`; aquí se escribe `lee, saca / mete`. El
  primer símbolo de «mete» queda en el tope. λ indica que no se lee, no se saca o no se mete nada.
* **Fondo de la pila.** En JFLAP la pila siempre empieza con `Z`; es el α₀ de la lista.
* **Gramáticas.** Las mayúsculas son variables, cualquier otro carácter es un terminal y la variable inicial es
  la del primer renglón.
* **Números y colores.** Cada transición tiene un número y un color, que son los mismos en el diagrama, en las
  tablas y en las producciones o pasos que le corresponden.

## Por qué se conserva el lenguaje

**De autómata de pila a gramática (tripletas).** La variable `[p X q]` se define para que genere exactamente
las cadenas w tales que el autómata, en el estado p y con X en el tope, puede leer w y llegar a q habiendo
quitado esa X (y todo lo que se apiló encima de ella), sin tocar lo que había debajo. Una transición
δ(p, a, X) ∋ (r, Y₁…Yₖ) lee a y cambia X por k símbolos; para deshacerse de X hay que deshacerse después de
Y₁, luego de Y₂, …, pasando por estados intermedios r₁, …, rₖ que no se conocen de antemano: de ahí la
producción `[p X rₖ] → a [r Y₁ r₁][r₁ Y₂ r₂]…[rₖ₋₁ Yₖ rₖ]` para cada elección de esos estados. Si k = 0 la
transición ya quitó X y la producción es `[p X r] → a`. Por inducción sobre el número de movimientos (en un
sentido) y sobre el número de pasos de la derivación (en el otro), `[p X q] ⇒* w` si y solo si
(p, w, X) ⊢* (q, λ, λ). Como el autómata acepta w por pila vacía cuando (q₀, w, Z) ⊢* (q, λ, λ) para algún q,
las producciones `S → [q₀ Z q]` hacen que L(G) sea el lenguaje del autómata.

**De gramática a autómata de pila.** El autómata guarda en la pila lo que falta por derivar de una forma
sentencial de una derivación por la izquierda. Si en el tope hay una variable A, una transición λ la sustituye
por el lado derecho de alguna producción A → α (un paso de la derivación); si hay un terminal, debe coincidir
con el siguiente símbolo de la entrada y ambos se consumen. Por inducción, S ⇒* w por la izquierda si y solo
si (q₁, w, SZ) ⊢* (q₁, λ, Z), y en ese momento la transición de salida lleva al estado final. El no
determinismo del autómata corresponde a la elección de la producción.

Las pruebas con cadenas no demuestran la equivalencia: una discrepancia la refutaría, y las coincidencias solo
respaldan los casos probados. Lo que la justifica para todas las cadenas es la construcción.

---

# Parte A. De autómata de pila a gramática

## Ejemplo de clase: L = {aⁿbⁿ : n ≥ 0}

**Enunciado.** Convertir en gramática el autómata de pila de L = {aⁿbⁿ : n ≥ 0} y comprobar que el autómata, la gramática y el autómata que se obtiene de la gramática aceptan λ, ab y aabb y rechazan abab y aabbab.

**Lenguaje.** L = {aⁿbⁿ : n ≥ 0}. Criterio de aceptación en JFLAP: por estado final.

**Archivos.** Autómata de partida: [`pila/practica7/clase.jff`](../../pila/practica7/clase.jff). Gramática obtenida: [`gramaticas/practica7/clase-GIC.jff`](../../gramaticas/practica7/clase-GIC.jff). Gramática que exporta JFLAP: [`gramaticas/practica7/jflap/clase.jff`](../../gramaticas/practica7/jflap/clase.jff).

### Paso 1. El autómata con sus transiciones numeradas y coloreadas

![Autómata clase](img/clase.svg)

| N.º | Transición | Etiqueta | Operación sobre la pila |
|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(q0, a, Z) ∋ (q0, AZ)` | `a, Z / AZ` | apila A sobre Z |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(q0, a, A) ∋ (q0, AA)` | `a, A / AA` | apila A sobre A |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(q0, b, A) ∋ (q1, λ)` | `b, A / λ` | desapila A |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(q1, b, A) ∋ (q1, λ)` | `b, A / λ` | desapila A |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(q1, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | desapila Z |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(q0, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | desapila Z |

Cada a apila una A y cada b desapila una. Cuando vuelve a verse Z (tantas b como a, o ninguna letra) se desapila y se pasa a q2. El autómata ya está en la forma que pide JFLAP para convertirlo: un solo estado final, cada transición saca un símbolo y mete cero o dos, y al final se llega desapilando Z.

### Paso 2. Normalización y criterio de aceptación

La construcción por tripletas trabaja con aceptación por **pila vacía**. Este autómata acepta por estado final, pero a `q2` solo se llega con la transición <img src="img/n06.svg" width="22" height="22" alt="6"> o la <img src="img/n05.svg" width="22" height="22" alt="5">, que desapila el fondo `Z`, y de `q2` no sale ninguna transición. Por eso llegar a `q2` y dejar la pila vacía son el mismo suceso: el autómata acepta exactamente las mismas cadenas con los dos criterios (se comprueba en las pruebas para todas las cadenas hasta longitud 8) y la construcción se aplica tal cual. Además ya cumple lo que pide JFLAP en *Convert > Convert to Grammar*: un solo estado final, cada transición saca un símbolo y mete cero o dos, y al estado final se llega desapilando `Z`.

### Paso 3. Símbolo inicial

La variable `[p X q]` genera las cadenas que llevan al autómata del estado `p` al estado `q` quitando en total el símbolo `X` de la pila. La pila empieza con `Z` en el estado `q0` y debe vaciarse, sin importar en qué estado termine; por eso el símbolo inicial `S` tiene una producción por cada uno de los 3 estados:

```
S → [q0 Z q0]
S → [q0 Z q1]
S → [q0 Z q2]
```

### Paso 4. Producciones que aporta cada transición

Una transición que desapila aporta una producción; una que deja k símbolos aporta 3ᵏ, una por cada elección de los estados intermedios. En total son **25 producciones** contando las iniciales. En **negrita**, las que sobreviven a la simplificación del paso 5; ~~tachadas~~, las que se eliminan.

| N.º | Transición | Producciones que aporta |
|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(q0, a, Z) ∋ (q0, AZ)` | ~~`[q0 Z q0] → a [q0 A q0] [q0 Z q0]`~~<br>~~`[q0 Z q1] → a [q0 A q0] [q0 Z q1]`~~<br>~~`[q0 Z q2] → a [q0 A q0] [q0 Z q2]`~~<br>~~`[q0 Z q0] → a [q0 A q1] [q1 Z q0]`~~<br>~~`[q0 Z q1] → a [q0 A q1] [q1 Z q1]`~~<br>**`[q0 Z q2] → a [q0 A q1] [q1 Z q2]`**<br>~~`[q0 Z q0] → a [q0 A q2] [q2 Z q0]`~~<br>~~`[q0 Z q1] → a [q0 A q2] [q2 Z q1]`~~<br>~~`[q0 Z q2] → a [q0 A q2] [q2 Z q2]`~~ |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(q0, a, A) ∋ (q0, AA)` | ~~`[q0 A q0] → a [q0 A q0] [q0 A q0]`~~<br>~~`[q0 A q1] → a [q0 A q0] [q0 A q1]`~~<br>~~`[q0 A q2] → a [q0 A q0] [q0 A q2]`~~<br>~~`[q0 A q0] → a [q0 A q1] [q1 A q0]`~~<br>**`[q0 A q1] → a [q0 A q1] [q1 A q1]`**<br>~~`[q0 A q2] → a [q0 A q1] [q1 A q2]`~~<br>~~`[q0 A q0] → a [q0 A q2] [q2 A q0]`~~<br>~~`[q0 A q1] → a [q0 A q2] [q2 A q1]`~~<br>~~`[q0 A q2] → a [q0 A q2] [q2 A q2]`~~ |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(q0, b, A) ∋ (q1, λ)` | **`[q0 A q1] → b`** |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(q1, b, A) ∋ (q1, λ)` | **`[q1 A q1] → b`** |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(q1, λ, Z) ∋ (q2, λ)` | **`[q1 Z q2] → λ`** |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(q0, λ, Z) ∋ (q2, λ)` | **`[q0 Z q2] → λ`** |

### Paso 5. Simplificación sin cambiar el lenguaje

**Símbolos inútiles.** Las variables `[q0 Z q0]`, `[q0 Z q1]`, `[q0 A q0]`, `[q1 Z q0]`, `[q1 Z q1]`, `[q0 A q2]`, `[q2 Z q0]`, `[q2 Z q1]`, `[q2 Z q2]`, `[q1 A q0]`, `[q1 A q2]`, `[q2 A q0]`, `[q2 A q1]`, `[q2 A q2]` no generan ninguna cadena de terminales o no se alcanzan desde `S`. Quitarlas, junto con toda producción que las use, no cambia el lenguaje, porque ninguna derivación que termine puede pasar por ellas. Quedan:

```
S → [q0 Z q2]
[q0 Z q2] → a [q0 A q1] [q1 Z q2]
[q0 A q1] → a [q0 A q1] [q1 A q1]
[q0 A q1] → b
[q1 A q1] → b
[q1 Z q2] → λ
[q0 Z q2] → λ
```

**Sustituciones.** Tampoco cambian el lenguaje, porque solo adelantan un paso obligado de la derivación:

* [q1 A q1] solo produce b: se sustituye;
* [q1 Z q2] solo produce λ: se sustituye;
* S → [q0 Z q2] es la única producción de S: [q0 Z q2] pasa a ser S.

**Variables renombradas.** `A` = `[q0 A q1]`.

**Gramática obtenida:**

```
S → aA | λ
A → aAb | b
```

### Comprobación con JFLAP

En JFLAP se abrió el autómata y se eligió *Convert > Convert to Grammar*, *Show All* y *Export*:

![Convert to Grammar en JFLAP](../../evidencias/practica7/jflap/clase/conversion/conversion.png)

JFLAP genera las producciones de todas las tripletas y al exportar elimina las inútiles. La gramática que exporta es:

```
S → aCA
S → λ
C → b
G → b
C → aCG
A → λ
```

![Gramática exportada por JFLAP](../../evidencias/practica7/jflap/clase/conversion/exportado.png)

JFLAP nombra las variables a su manera y no hace las sustituciones del paso 5, así que su gramática no es idéntica letra por letra; lo que debe coincidir es el lenguaje. Las pruebas automatizadas comprueban que la gramática de JFLAP, la obtenida aquí y el autómata de partida aceptan exactamente las mismas cadenas hasta longitud 8.

### Pruebas de equivalencia

Las mismas cadenas en el modelo de partida y en el resultado de la conversión. Los autómatas se probaron en JFLAP con *Input > Multiple Run* y las gramáticas con el analizador por fuerza bruta de JFLAP (*Input > Brute Force Parse*).

| Cadena | ADP de partida (JFLAP) | GIC obtenida (JFLAP) | GIC exportada por JFLAP | Software: ADP | Software: GIC | Comparación |
|---|---|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `ab` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aabb` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aaabbb` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aabbab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `ba` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `abb` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata de partida](../../evidencias/practica7/jflap/clase/partida/multiple.png)

### Derivación y recorrido de `aabb`

**Derivación por la izquierda en la gramática obtenida:** `S ⇒ aA ⇒ aaAb ⇒ aabb`

**Recorrido en el autómata de partida** (la pila se escribe con el tope a la izquierda):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabb` | `Z` | configuración inicial |
| 1 | `q0` | `abb` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `bb` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `b` | `AZ` | b, A / λ: desapila A |
| 4 | `q1` | `λ` | `Z` | b, A / λ: desapila A |
| 5 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata de partida)</summary>

![Step by State de aabb](../../evidencias/practica7/jflap/clase/partida/paso-aabb.png)

Configuraciones de cada paso, leídas de la ventana (8 renglones): [`paso-aabb.tsv`](../../evidencias/practica7/jflap/clase/partida/paso-aabb.tsv)

</details>

---

## Reactivo 368: autómata de la Figura 1

**Enunciado.** Encuentre una gramática independiente del contexto G tal que L(A) = L(G) para el autómata con pila de la Figura 1 (acepta por pila vacía; α₀ se escribe Z).

**Lenguaje.** N(A), el lenguaje que el autómata de la Figura 1 acepta por pila vacía. Criterio de aceptación en JFLAP: por pila vacía.

**Archivos.** Autómata de partida: [`pila/practica7/L6-368.jff`](../../pila/practica7/L6-368.jff). Gramática obtenida: [`gramaticas/practica7/L6-368-GIC.jff`](../../gramaticas/practica7/L6-368-GIC.jff). Gramática que exporta JFLAP: [`gramaticas/practica7/jflap/L6-368.jff`](../../gramaticas/practica7/jflap/L6-368.jff).

### Paso 1. El autómata con sus transiciones numeradas y coloreadas

![Autómata L6-368](img/L6-368.svg)

| N.º | Transición | Etiqueta | Operación sobre la pila |
|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(A, 0, Z) ∋ (A, 0)` | `0, Z / 0` | sustituye Z por 0 |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(A, 1, Z) ∋ (A, 1)` | `1, Z / 1` | sustituye Z por 1 |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(A, 0, 1) ∋ (A, λ)` | `0, 1 / λ` | desapila 1 |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(A, 1, 0) ∋ (B, 00)` | `1, 0 / 00` | apila 0 sobre 0 |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(A, 0, 1) ∋ (B, λ)` | `0, 1 / λ` | desapila 1 |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(B, 0, 0) ∋ (B, λ)` | `0, 0 / λ` | desapila 0 |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `δ(B, 1, 1) ∋ (B, λ)` | `1, 1 / λ` | desapila 1 |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `δ(B, 0, 1) ∋ (A, 10)` | `0, 1 / 10` | sustituye 1 por 10 |
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `δ(B, 1, 0) ∋ (A, 01)` | `1, 0 / 01` | sustituye 0 por 01 |

La primera transición sustituye el fondo Z por el símbolo leído, así que la pila sí puede vaciarse. Todas las transiciones sacan exactamente un símbolo: no hace falta normalizar para la construcción por tripletas.

### Paso 2. Normalización y criterio de aceptación

El autómata acepta por **pila vacía** y todas sus transiciones sacan exactamente un símbolo, así que la construcción por tripletas se aplica directamente, sin normalizar.

JFLAP es más estricto: *Convert > Convert to Grammar* solo admite autómatas con un único estado final al que se llega desapilando `Z`, y transiciones que sacan un símbolo y meten cero o dos. Para comprobar la conversión también con JFLAP se normalizó el autómata ([`pila/practica7/L6-368-JFLAP.jff`](../../pila/practica7/L6-368-JFLAP.jff), 6 estados y 14 transiciones):

* `Z` queda reservado como fondo: el símbolo inicial del autómata se renombra `X` y un estado inicial nuevo, `i1`, lo apila sobre `Z` (`λ, Z / XZ`);
* cada transición que mete un solo símbolo `Y` se sustituye por dos: una que mete `DY` (con `D` de relleno) hacia un estado intermedio y otra `λ, D / λ` que quita el relleno;
* cuando la pila original queda vacía aparece `Z` en el tope: desde `A` y desde `B` se pasa con `λ, Z / λ` al único estado final, `f1`.

El autómata normalizado acepta por estado final el mismo lenguaje que el original por pila vacía (columna «normalizado» de la tabla de pruebas).

<details><summary>Transiciones del autómata normalizado</summary>

```
δ(i1, λ, Z) ∋ (A, XZ)
δ(A, 0, X) ∋ (m1, D0)
δ(m1, λ, D) ∋ (A, λ)
δ(A, 1, X) ∋ (m2, D1)
δ(m2, λ, D) ∋ (A, λ)
δ(A, 0, 1) ∋ (A, λ)
δ(A, 1, 0) ∋ (B, 00)
δ(A, 0, 1) ∋ (B, λ)
δ(B, 0, 0) ∋ (B, λ)
δ(B, 1, 1) ∋ (B, λ)
δ(B, 0, 1) ∋ (A, 10)
δ(B, 1, 0) ∋ (A, 01)
δ(A, λ, Z) ∋ (f1, λ)
δ(B, λ, Z) ∋ (f1, λ)
```

![Autómata normalizado en JFLAP](../../evidencias/practica7/jflap/L6-368/normalizado/diagrama.png)

</details>

### Paso 3. Símbolo inicial

La variable `[p X q]` genera las cadenas que llevan al autómata del estado `p` al estado `q` quitando en total el símbolo `X` de la pila. La pila empieza con `Z` en el estado `A` y debe vaciarse, sin importar en qué estado termine; por eso el símbolo inicial `S` tiene una producción por cada uno de los 2 estados:

```
S → [A Z A]
S → [A Z B]
```

### Paso 4. Producciones que aporta cada transición

Una transición que desapila aporta una producción; una que deja k símbolos aporta 2ᵏ, una por cada elección de los estados intermedios. En total son **22 producciones** contando las iniciales. En **negrita**, las que sobreviven a la simplificación del paso 5; ~~tachadas~~, las que se eliminan.

| N.º | Transición | Producciones que aporta |
|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(A, 0, Z) ∋ (A, 0)` | ~~`[A Z A] → 0 [A 0 A]`~~<br>**`[A Z B] → 0 [A 0 B]`** |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(A, 1, Z) ∋ (A, 1)` | **`[A Z A] → 1 [A 1 A]`**<br>**`[A Z B] → 1 [A 1 B]`** |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(A, 0, 1) ∋ (A, λ)` | **`[A 1 A] → 0`** |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(A, 1, 0) ∋ (B, 00)` | ~~`[A 0 A] → 1 [B 0 A] [A 0 A]`~~<br>~~`[A 0 B] → 1 [B 0 A] [A 0 B]`~~<br>~~`[A 0 A] → 1 [B 0 B] [B 0 A]`~~<br>**`[A 0 B] → 1 [B 0 B] [B 0 B]`** |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(A, 0, 1) ∋ (B, λ)` | **`[A 1 B] → 0`** |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(B, 0, 0) ∋ (B, λ)` | **`[B 0 B] → 0`** |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `δ(B, 1, 1) ∋ (B, λ)` | **`[B 1 B] → 1`** |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `δ(B, 0, 1) ∋ (A, 10)` | ~~`[B 1 A] → 0 [A 1 A] [A 0 A]`~~<br>**`[B 1 B] → 0 [A 1 A] [A 0 B]`**<br>~~`[B 1 A] → 0 [A 1 B] [B 0 A]`~~<br>**`[B 1 B] → 0 [A 1 B] [B 0 B]`** |
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `δ(B, 1, 0) ∋ (A, 01)` | ~~`[B 0 A] → 1 [A 0 A] [A 1 A]`~~<br>~~`[B 0 B] → 1 [A 0 A] [A 1 B]`~~<br>~~`[B 0 A] → 1 [A 0 B] [B 1 A]`~~<br>**`[B 0 B] → 1 [A 0 B] [B 1 B]`** |

### Paso 5. Simplificación sin cambiar el lenguaje

**Símbolos inútiles.** Las variables `[A 0 A]`, `[B 0 A]`, `[B 1 A]` no generan ninguna cadena de terminales o no se alcanzan desde `S`. Quitarlas, junto con toda producción que las use, no cambia el lenguaje, porque ninguna derivación que termine puede pasar por ellas. Quedan:

```
S → [A Z A]
S → [A Z B]
[A Z B] → 0 [A 0 B]
[A Z A] → 1 [A 1 A]
[A Z B] → 1 [A 1 B]
[A 1 A] → 0
[A 0 B] → 1 [B 0 B] [B 0 B]
[A 1 B] → 0
[B 0 B] → 0
[B 1 B] → 1
[B 1 B] → 0 [A 1 A] [A 0 B]
[B 1 B] → 0 [A 1 B] [B 0 B]
[B 0 B] → 1 [A 0 B] [B 1 B]
```

**Sustituciones.** Tampoco cambian el lenguaje, porque solo adelantan un paso obligado de la derivación:

* [A 1 A] solo produce 0: se sustituye;
* [A Z A] solo produce 10: se sustituye;
* [A 1 B] solo produce 0: se sustituye;
* S → [A Z B] es unitaria: S toma las producciones de [A Z B].

**Variables renombradas.** `A` = `[A 0 B]`, `B` = `[B 0 B]`, `C` = `[B 1 B]`.

**Gramática obtenida:**

```
S → 10 | 0A
A → 1BB
B → 0 | 1AC
C → 1 | 00A | 00B
```

### Comprobación con JFLAP

En JFLAP se abrió el autómata normalizado y se eligió *Convert > Convert to Grammar*, *Show All* y *Export*:

![Convert to Grammar en JFLAP](../../evidencias/practica7/jflap/L6-368/conversion/conversion.png)

JFLAP genera las producciones de todas las tripletas y al exportar elimina las inútiles (aviso: «Your list of rules has been trimmed.»). La gramática que exporta es:

```
S → FJ
S → ED
A → 0
B → 1
C → 0
D → λ
B → 0CQ
B → 0GA
A → 1QB
Q → 1AA
G → 0
J → λ
E → 0IQ
I → λ
H → λ
F → 1HC
E → 1HG
```

![Gramática exportada por JFLAP](../../evidencias/practica7/jflap/L6-368/conversion/exportado.png)

JFLAP nombra las variables a su manera y no hace las sustituciones del paso 5, así que su gramática no es idéntica letra por letra; lo que debe coincidir es el lenguaje. Las pruebas automatizadas comprueban que la gramática de JFLAP, la obtenida aquí y el autómata de partida aceptan exactamente las mismas cadenas hasta longitud 8.

### Pruebas de equivalencia

Las mismas cadenas en el modelo de partida y en el resultado de la conversión. Los autómatas se probaron en JFLAP con *Input > Multiple Run* y las gramáticas con el analizador por fuerza bruta de JFLAP (*Input > Brute Force Parse*).

| Cadena | ADP de partida (JFLAP) | ADP normalizado (JFLAP) | GIC obtenida (JFLAP) | GIC exportada por JFLAP | Software: ADP | Software: GIC | Comparación |
|---|---|---|---|---|---|---|---|
| `10` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0100` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `01011001` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `01110010` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `0` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `1` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `01` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `00` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `100` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `0101` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `0110` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `1010` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `010` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata de partida](../../evidencias/practica7/jflap/L6-368/partida/multiple.png)

### Derivación y recorrido de `0100`

**Derivación por la izquierda en la gramática obtenida:** `S ⇒ 0A ⇒ 01BB ⇒ 010B ⇒ 0100`

**Recorrido en el autómata de partida** (la pila se escribe con el tope a la izquierda):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `A` | `0100` | `Z` | configuración inicial |
| 1 | `A` | `100` | `0` | 0, Z / 0: sustituye Z por 0 |
| 2 | `B` | `00` | `00` | 1, 0 / 00: apila 0 sobre 0 |
| 3 | `B` | `0` | `0` | 0, 0 / λ: desapila 0 |
| 4 | `B` | `λ` | `λ` | 0, 0 / λ: desapila 0 |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata de partida)</summary>

![Step by State de 0100](../../evidencias/practica7/jflap/L6-368/partida/paso-0100.png)

Configuraciones de cada paso, leídas de la ventana (5 renglones): [`paso-0100.tsv`](../../evidencias/practica7/jflap/L6-368/partida/paso-0100.tsv)

</details>

---

## Reactivo 369: autómata de la Figura 2

**Enunciado.** Encuentre una gramática independiente del contexto G tal que L(A) = L(G) para el autómata con pila de la Figura 2 (acepta por pila vacía; α₀ se escribe Z).

**Lenguaje.** N(A), el lenguaje que el autómata de la Figura 2 acepta por pila vacía. Criterio de aceptación en JFLAP: por pila vacía.

**Archivos.** Autómata de partida: [`pila/practica7/L6-369.jff`](../../pila/practica7/L6-369.jff). Gramática obtenida: [`gramaticas/practica7/L6-369-GIC.jff`](../../gramaticas/practica7/L6-369-GIC.jff). Gramática que exporta JFLAP: [`gramaticas/practica7/jflap/L6-369.jff`](../../gramaticas/practica7/jflap/L6-369.jff).

### Paso 1. El autómata con sus transiciones numeradas y coloreadas

![Autómata L6-369](img/L6-369.svg)

| N.º | Transición | Etiqueta | Operación sobre la pila |
|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(A, 0, Z) ∋ (A, 0)` | `0, Z / 0` | sustituye Z por 0 |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(A, 1, Z) ∋ (A, 1)` | `1, Z / 1` | sustituye Z por 1 |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(A, 1, 1) ∋ (A, λ)` | `1, 1 / λ` | desapila 1 |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(A, 0, 0) ∋ (A, λ)` | `0, 0 / λ` | desapila 0 |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(A, 1, 0) ∋ (B, 00)` | `1, 0 / 00` | apila 0 sobre 0 |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(A, 0, 1) ∋ (B, 11)` | `0, 1 / 11` | apila 1 sobre 1 |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `δ(B, 1, 0) ∋ (B, 1)` | `1, 0 / 1` | sustituye 0 por 1 |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `δ(B, 0, 1) ∋ (B, 0)` | `0, 1 / 0` | sustituye 1 por 0 |
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `δ(B, 1, 1) ∋ (A, 11)` | `1, 1 / 11` | apila 1 sobre 1 |
| <img src="img/n10.svg" width="22" height="22" alt="10"> | `δ(B, 0, 0) ∋ (A, 00)` | `0, 0 / 00` | apila 0 sobre 0 |

Solo las transiciones del estado A desapilan; por eso ninguna tripleta que termine en B genera cadenas y la simplificación las elimina todas.

### Paso 2. Normalización y criterio de aceptación

El autómata acepta por **pila vacía** y todas sus transiciones sacan exactamente un símbolo, así que la construcción por tripletas se aplica directamente, sin normalizar.

JFLAP es más estricto: *Convert > Convert to Grammar* solo admite autómatas con un único estado final al que se llega desapilando `Z`, y transiciones que sacan un símbolo y meten cero o dos. Para comprobar la conversión también con JFLAP se normalizó el autómata ([`pila/practica7/L6-369-JFLAP.jff`](../../pila/practica7/L6-369-JFLAP.jff), 8 estados y 17 transiciones):

* `Z` queda reservado como fondo: el símbolo inicial del autómata se renombra `X` y un estado inicial nuevo, `i1`, lo apila sobre `Z` (`λ, Z / XZ`);
* cada transición que mete un solo símbolo `Y` se sustituye por dos: una que mete `DY` (con `D` de relleno) hacia un estado intermedio y otra `λ, D / λ` que quita el relleno;
* cuando la pila original queda vacía aparece `Z` en el tope: desde `A` y desde `B` se pasa con `λ, Z / λ` al único estado final, `f1`.

El autómata normalizado acepta por estado final el mismo lenguaje que el original por pila vacía (columna «normalizado» de la tabla de pruebas).

<details><summary>Transiciones del autómata normalizado</summary>

```
δ(i1, λ, Z) ∋ (A, XZ)
δ(A, 0, X) ∋ (m1, D0)
δ(m1, λ, D) ∋ (A, λ)
δ(A, 1, X) ∋ (m2, D1)
δ(m2, λ, D) ∋ (A, λ)
δ(A, 1, 1) ∋ (A, λ)
δ(A, 0, 0) ∋ (A, λ)
δ(A, 1, 0) ∋ (B, 00)
δ(A, 0, 1) ∋ (B, 11)
δ(B, 1, 0) ∋ (m3, D1)
δ(m3, λ, D) ∋ (B, λ)
δ(B, 0, 1) ∋ (m4, D0)
δ(m4, λ, D) ∋ (B, λ)
δ(B, 1, 1) ∋ (A, 11)
δ(B, 0, 0) ∋ (A, 00)
δ(A, λ, Z) ∋ (f1, λ)
δ(B, λ, Z) ∋ (f1, λ)
```

![Autómata normalizado en JFLAP](../../evidencias/practica7/jflap/L6-369/normalizado/diagrama.png)

</details>

### Paso 3. Símbolo inicial

La variable `[p X q]` genera las cadenas que llevan al autómata del estado `p` al estado `q` quitando en total el símbolo `X` de la pila. La pila empieza con `Z` en el estado `A` y debe vaciarse, sin importar en qué estado termine; por eso el símbolo inicial `S` tiene una producción por cada uno de los 2 estados:

```
S → [A Z A]
S → [A Z B]
```

### Paso 4. Producciones que aporta cada transición

Una transición que desapila aporta una producción; una que deja k símbolos aporta 2ᵏ, una por cada elección de los estados intermedios. En total son **28 producciones** contando las iniciales. En **negrita**, las que sobreviven a la simplificación del paso 5; ~~tachadas~~, las que se eliminan.

| N.º | Transición | Producciones que aporta |
|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(A, 0, Z) ∋ (A, 0)` | **`[A Z A] → 0 [A 0 A]`**<br>~~`[A Z B] → 0 [A 0 B]`~~ |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(A, 1, Z) ∋ (A, 1)` | **`[A Z A] → 1 [A 1 A]`**<br>~~`[A Z B] → 1 [A 1 B]`~~ |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(A, 1, 1) ∋ (A, λ)` | **`[A 1 A] → 1`** |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(A, 0, 0) ∋ (A, λ)` | **`[A 0 A] → 0`** |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(A, 1, 0) ∋ (B, 00)` | **`[A 0 A] → 1 [B 0 A] [A 0 A]`**<br>~~`[A 0 B] → 1 [B 0 A] [A 0 B]`~~<br>~~`[A 0 A] → 1 [B 0 B] [B 0 A]`~~<br>~~`[A 0 B] → 1 [B 0 B] [B 0 B]`~~ |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(A, 0, 1) ∋ (B, 11)` | **`[A 1 A] → 0 [B 1 A] [A 1 A]`**<br>~~`[A 1 B] → 0 [B 1 A] [A 1 B]`~~<br>~~`[A 1 A] → 0 [B 1 B] [B 1 A]`~~<br>~~`[A 1 B] → 0 [B 1 B] [B 1 B]`~~ |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `δ(B, 1, 0) ∋ (B, 1)` | **`[B 0 A] → 1 [B 1 A]`**<br>~~`[B 0 B] → 1 [B 1 B]`~~ |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `δ(B, 0, 1) ∋ (B, 0)` | **`[B 1 A] → 0 [B 0 A]`**<br>~~`[B 1 B] → 0 [B 0 B]`~~ |
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `δ(B, 1, 1) ∋ (A, 11)` | **`[B 1 A] → 1 [A 1 A] [A 1 A]`**<br>~~`[B 1 B] → 1 [A 1 A] [A 1 B]`~~<br>~~`[B 1 A] → 1 [A 1 B] [B 1 A]`~~<br>~~`[B 1 B] → 1 [A 1 B] [B 1 B]`~~ |
| <img src="img/n10.svg" width="22" height="22" alt="10"> | `δ(B, 0, 0) ∋ (A, 00)` | **`[B 0 A] → 0 [A 0 A] [A 0 A]`**<br>~~`[B 0 B] → 0 [A 0 A] [A 0 B]`~~<br>~~`[B 0 A] → 0 [A 0 B] [B 0 A]`~~<br>~~`[B 0 B] → 0 [A 0 B] [B 0 B]`~~ |

### Paso 5. Simplificación sin cambiar el lenguaje

**Símbolos inútiles.** Las variables `[A Z B]`, `[A 0 B]`, `[A 1 B]`, `[B 0 B]`, `[B 1 B]` no generan ninguna cadena de terminales o no se alcanzan desde `S`. Quitarlas, junto con toda producción que las use, no cambia el lenguaje, porque ninguna derivación que termine puede pasar por ellas. Quedan:

```
S → [A Z A]
[A Z A] → 0 [A 0 A]
[A Z A] → 1 [A 1 A]
[A 1 A] → 1
[A 0 A] → 0
[A 0 A] → 1 [B 0 A] [A 0 A]
[A 1 A] → 0 [B 1 A] [A 1 A]
[B 0 A] → 1 [B 1 A]
[B 1 A] → 0 [B 0 A]
[B 1 A] → 1 [A 1 A] [A 1 A]
[B 0 A] → 0 [A 0 A] [A 0 A]
```

**Sustituciones.** Tampoco cambian el lenguaje, porque solo adelantan un paso obligado de la derivación:

* S → [A Z A] es la única producción de S: [A Z A] pasa a ser S.

**Variables renombradas.** `A` = `[A 0 A]`, `B` = `[A 1 A]`, `C` = `[B 0 A]`, `D` = `[B 1 A]`.

**Gramática obtenida:**

```
S → 0A | 1B
B → 1 | 0DB
A → 0 | 1CA
C → 1D | 0AA
D → 0C | 1BB
```

### Comprobación con JFLAP

En JFLAP se abrió el autómata normalizado y se eligió *Convert > Convert to Grammar*, *Show All* y *Export*:

![Convert to Grammar en JFLAP](../../evidencias/practica7/jflap/L6-369/conversion/conversion.png)

JFLAP genera las producciones de todas las tripletas y al exportar elimina las inútiles (aviso: «Your list of rules has been trimmed.»). La gramática que exporta es:

```
S → DJ
A → 1
B → 0
C → 1EF
E → λ
D → 1HA
J → λ
H → λ
F → 0GC
I → λ
D → 0IB
B → 1CB
A → 0FA
G → λ
F → 1AA
C → 0BB
```

![Gramática exportada por JFLAP](../../evidencias/practica7/jflap/L6-369/conversion/exportado.png)

JFLAP nombra las variables a su manera y no hace las sustituciones del paso 5, así que su gramática no es idéntica letra por letra; lo que debe coincidir es el lenguaje. Las pruebas automatizadas comprueban que la gramática de JFLAP, la obtenida aquí y el autómata de partida aceptan exactamente las mismas cadenas hasta longitud 8.

### Pruebas de equivalencia

Las mismas cadenas en el modelo de partida y en el resultado de la conversión. Los autómatas se probaron en JFLAP con *Input > Multiple Run* y las gramáticas con el analizador por fuerza bruta de JFLAP (*Input > Brute Force Parse*).

| Cadena | ADP de partida (JFLAP) | ADP normalizado (JFLAP) | GIC obtenida (JFLAP) | GIC exportada por JFLAP | Software: ADP | Software: GIC | Comparación |
|---|---|---|---|---|---|---|---|
| `00` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `11` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `010000` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `101111` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0111110` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `1000001` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `0` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `1` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `01` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `10` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `000` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `0100` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `0101` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `1111` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `01000` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata de partida](../../evidencias/practica7/jflap/L6-369/partida/multiple.png)

### Derivación y recorrido de `010000`

**Derivación por la izquierda en la gramática obtenida:** `S ⇒ 0A ⇒ 01CA ⇒ 010AAA ⇒ 0100AA ⇒ 01000A ⇒ 010000`

**Recorrido en el autómata de partida** (la pila se escribe con el tope a la izquierda):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `A` | `010000` | `Z` | configuración inicial |
| 1 | `A` | `10000` | `0` | 0, Z / 0: sustituye Z por 0 |
| 2 | `B` | `0000` | `00` | 1, 0 / 00: apila 0 sobre 0 |
| 3 | `A` | `000` | `000` | 0, 0 / 00: apila 0 sobre 0 |
| 4 | `A` | `00` | `00` | 0, 0 / λ: desapila 0 |
| 5 | `A` | `0` | `0` | 0, 0 / λ: desapila 0 |
| 6 | `A` | `λ` | `λ` | 0, 0 / λ: desapila 0 |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata de partida)</summary>

![Step by State de 010000](../../evidencias/practica7/jflap/L6-369/partida/paso-010000.png)

Configuraciones de cada paso, leídas de la ventana (7 renglones): [`paso-010000.tsv`](../../evidencias/practica7/jflap/L6-369/partida/paso-010000.tsv)

</details>

---

## Autómata propio: igual número de a que de b

**Enunciado.** Puntaje adicional: repetir la conversión manual con un autómata original distinto del ejemplo de clase. Se eligió L = {w ∈ {a, b}* : w tiene tantas a como b}, que no obliga a que las a vayan antes que las b.

**Lenguaje.** L = {w ∈ {a, b}* : nₐ(w) = n_b(w)}. Criterio de aceptación en JFLAP: por estado final.

**Archivos.** Autómata de partida: [`pila/practica7/propio.jff`](../../pila/practica7/propio.jff). Gramática obtenida: [`gramaticas/practica7/propio-GIC.jff`](../../gramaticas/practica7/propio-GIC.jff). Gramática que exporta JFLAP: [`gramaticas/practica7/jflap/propio.jff`](../../gramaticas/practica7/jflap/propio.jff).

### Paso 1. El autómata con sus transiciones numeradas y coloreadas

![Autómata propio](img/propio.svg)

| N.º | Transición | Etiqueta | Operación sobre la pila |
|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(q0, a, Z) ∋ (q0, AZ)` | `a, Z / AZ` | apila A sobre Z |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(q0, b, Z) ∋ (q0, BZ)` | `b, Z / BZ` | apila B sobre Z |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(q0, a, A) ∋ (q0, AA)` | `a, A / AA` | apila A sobre A |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(q0, b, B) ∋ (q0, BB)` | `b, B / BB` | apila B sobre B |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(q0, b, A) ∋ (q0, λ)` | `b, A / λ` | desapila A |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(q0, a, B) ∋ (q0, λ)` | `a, B / λ` | desapila B |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `δ(q0, λ, Z) ∋ (q1, λ)` | `λ, Z / λ` | desapila Z |

La pila guarda lo que sobra: A por cada a sin pareja y B por cada b sin pareja. Una letra del otro tipo desapila; del mismo tipo apila. Con Z a la vista no sobra nada y se puede pasar a q1 desapilándola.

### Paso 2. Normalización y criterio de aceptación

La construcción por tripletas trabaja con aceptación por **pila vacía**. Este autómata acepta por estado final, pero a `q1` solo se llega con la transición <img src="img/n07.svg" width="22" height="22" alt="7">, que desapila el fondo `Z`, y de `q1` no sale ninguna transición. Por eso llegar a `q1` y dejar la pila vacía son el mismo suceso: el autómata acepta exactamente las mismas cadenas con los dos criterios (se comprueba en las pruebas para todas las cadenas hasta longitud 8) y la construcción se aplica tal cual. Además ya cumple lo que pide JFLAP en *Convert > Convert to Grammar*: un solo estado final, cada transición saca un símbolo y mete cero o dos, y al estado final se llega desapilando `Z`.

### Paso 3. Símbolo inicial

La variable `[p X q]` genera las cadenas que llevan al autómata del estado `p` al estado `q` quitando en total el símbolo `X` de la pila. La pila empieza con `Z` en el estado `q0` y debe vaciarse, sin importar en qué estado termine; por eso el símbolo inicial `S` tiene una producción por cada uno de los 2 estados:

```
S → [q0 Z q0]
S → [q0 Z q1]
```

### Paso 4. Producciones que aporta cada transición

Una transición que desapila aporta una producción; una que deja k símbolos aporta 2ᵏ, una por cada elección de los estados intermedios. En total son **21 producciones** contando las iniciales. En **negrita**, las que sobreviven a la simplificación del paso 5; ~~tachadas~~, las que se eliminan.

| N.º | Transición | Producciones que aporta |
|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `δ(q0, a, Z) ∋ (q0, AZ)` | ~~`[q0 Z q0] → a [q0 A q0] [q0 Z q0]`~~<br>**`[q0 Z q1] → a [q0 A q0] [q0 Z q1]`**<br>~~`[q0 Z q0] → a [q0 A q1] [q1 Z q0]`~~<br>~~`[q0 Z q1] → a [q0 A q1] [q1 Z q1]`~~ |
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `δ(q0, b, Z) ∋ (q0, BZ)` | ~~`[q0 Z q0] → b [q0 B q0] [q0 Z q0]`~~<br>**`[q0 Z q1] → b [q0 B q0] [q0 Z q1]`**<br>~~`[q0 Z q0] → b [q0 B q1] [q1 Z q0]`~~<br>~~`[q0 Z q1] → b [q0 B q1] [q1 Z q1]`~~ |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `δ(q0, a, A) ∋ (q0, AA)` | **`[q0 A q0] → a [q0 A q0] [q0 A q0]`**<br>~~`[q0 A q1] → a [q0 A q0] [q0 A q1]`~~<br>~~`[q0 A q0] → a [q0 A q1] [q1 A q0]`~~<br>~~`[q0 A q1] → a [q0 A q1] [q1 A q1]`~~ |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `δ(q0, b, B) ∋ (q0, BB)` | **`[q0 B q0] → b [q0 B q0] [q0 B q0]`**<br>~~`[q0 B q1] → b [q0 B q0] [q0 B q1]`~~<br>~~`[q0 B q0] → b [q0 B q1] [q1 B q0]`~~<br>~~`[q0 B q1] → b [q0 B q1] [q1 B q1]`~~ |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `δ(q0, b, A) ∋ (q0, λ)` | **`[q0 A q0] → b`** |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `δ(q0, a, B) ∋ (q0, λ)` | **`[q0 B q0] → a`** |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `δ(q0, λ, Z) ∋ (q1, λ)` | **`[q0 Z q1] → λ`** |

### Paso 5. Simplificación sin cambiar el lenguaje

**Símbolos inútiles.** Las variables `[q0 Z q0]`, `[q0 A q1]`, `[q1 Z q0]`, `[q1 Z q1]`, `[q0 B q1]`, `[q1 A q0]`, `[q1 A q1]`, `[q1 B q0]`, `[q1 B q1]` no generan ninguna cadena de terminales o no se alcanzan desde `S`. Quitarlas, junto con toda producción que las use, no cambia el lenguaje, porque ninguna derivación que termine puede pasar por ellas. Quedan:

```
S → [q0 Z q1]
[q0 Z q1] → a [q0 A q0] [q0 Z q1]
[q0 Z q1] → b [q0 B q0] [q0 Z q1]
[q0 A q0] → a [q0 A q0] [q0 A q0]
[q0 B q0] → b [q0 B q0] [q0 B q0]
[q0 A q0] → b
[q0 B q0] → a
[q0 Z q1] → λ
```

**Sustituciones.** Tampoco cambian el lenguaje, porque solo adelantan un paso obligado de la derivación:

* S → [q0 Z q1] es la única producción de S: [q0 Z q1] pasa a ser S.

**Variables renombradas.** `A` = `[q0 A q0]`, `B` = `[q0 B q0]`.

**Gramática obtenida:**

```
S → aAS | bBS | λ
A → aAA | b
B → bBB | a
```

### Comprobación con JFLAP

En JFLAP se abrió el autómata y se eligió *Convert > Convert to Grammar*, *Show All* y *Export*:

![Convert to Grammar en JFLAP](../../evidencias/practica7/jflap/propio/conversion/conversion.png)

JFLAP genera las producciones de todas las tripletas y al exportar elimina las inútiles (aviso: «Your list of rules has been trimmed.»). La gramática que exporta es:

```
S → bBS
S → aFS
S → λ
B → a
F → b
B → bBB
F → aFF
```

![Gramática exportada por JFLAP](../../evidencias/practica7/jflap/propio/conversion/exportado.png)

JFLAP nombra las variables a su manera y no hace las sustituciones del paso 5, así que su gramática no es idéntica letra por letra; lo que debe coincidir es el lenguaje. Las pruebas automatizadas comprueban que la gramática de JFLAP, la obtenida aquí y el autómata de partida aceptan exactamente las mismas cadenas hasta longitud 8.

### Pruebas de equivalencia

Las mismas cadenas en el modelo de partida y en el resultado de la conversión. Los autómatas se probaron en JFLAP con *Input > Multiple Run* y las gramáticas con el analizador por fuerza bruta de JFLAP (*Input > Brute Force Parse*).

| Cadena | ADP de partida (JFLAP) | GIC obtenida (JFLAP) | GIC exportada por JFLAP | Software: ADP | Software: GIC | Comparación |
|---|---|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `ab` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `ba` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abba` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `baab` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aabbab` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `bbaaba` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `a` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aa` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `abb` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aba` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `ababa` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `bbbaa` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata de partida](../../evidencias/practica7/jflap/propio/partida/multiple.png)

### Derivación y recorrido de `abba`

**Derivación por la izquierda en la gramática obtenida:** `S ⇒ aAS ⇒ abS ⇒ abbBS ⇒ abbaS ⇒ abba`

**Recorrido en el autómata de partida** (la pila se escribe con el tope a la izquierda):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `abba` | `Z` | configuración inicial |
| 1 | `q0` | `bba` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `ba` | `Z` | b, A / λ: desapila A |
| 3 | `q0` | `a` | `BZ` | b, Z / BZ: apila B sobre Z |
| 4 | `q0` | `λ` | `Z` | a, B / λ: desapila B |
| 5 | `q1` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata de partida)</summary>

![Step by State de abba](../../evidencias/practica7/jflap/propio/partida/paso-abba.png)

Configuraciones de cada paso, leídas de la ventana (10 renglones): [`paso-abba.tsv`](../../evidencias/practica7/jflap/propio/partida/paso-abba.tsv)

</details>

---

# Parte B. De gramática a autómata de pila

## Ejemplo de clase: la gramática obtenida, de vuelta a autómata

**Enunciado.** Convertir en autómata de pila la gramática que se obtuvo del autómata del ejemplo de clase.

**Lenguaje.** L = {aⁿbⁿ : n ≥ 0}.

**Archivos.** Gramática de partida: [`gramaticas/practica7/clase-GIC.jff`](../../gramaticas/practica7/clase-GIC.jff). Autómata obtenido: [`pila/practica7/clase-GIC-ADP.jff`](../../pila/practica7/clase-GIC-ADP.jff). Autómata que exporta JFLAP: [`pila/practica7/jflap/clase-GIC.jff`](../../pila/practica7/jflap/clase-GIC.jff).

**Gramática de partida:**

```
S → aA | λ
A → aAb | b
```

Es el tercer modelo del ejemplo de clase: debe aceptar y rechazar lo mismo que el autómata de partida y que la gramática.

### Paso 1. Transición inicial

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `variable inicial S` | `δ(q0, λ, Z) ∋ (q1, SZ)` | `λ, Z / SZ` | Sin leer entrada apila S sobre el fondo Z: la derivación empieza en S. |

### Paso 2. Una transición λ por cada producción

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `S → aA` | `δ(q1, λ, S) ∋ (q1, aA)` | `λ, S / aA` | Si el tope es S, lo sustituye por aA (queda a en el tope). No consume entrada. |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `S → λ` | `δ(q1, λ, S) ∋ (q1, λ)` | `λ, S / λ` | Si el tope es S, lo desapila (la variable deriva λ). No consume entrada. |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `A → aAb` | `δ(q1, λ, A) ∋ (q1, aAb)` | `λ, A / aAb` | Si el tope es A, lo sustituye por aAb (queda a en el tope). No consume entrada. |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `A → b` | `δ(q1, λ, A) ∋ (q1, b)` | `λ, A / b` | Si el tope es A, lo sustituye por b (queda b en el tope). No consume entrada. |

### Paso 3. Transiciones que consumen terminales

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `terminal a` | `δ(q1, a, a) ∋ (q1, λ)` | `a, a / λ` | Si el tope es a y en la entrada sigue a, lo lee y lo desapila. |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `terminal b` | `δ(q1, b, b) ∋ (q1, λ)` | `b, b / λ` | Si el tope es b y en la entrada sigue b, lo lee y lo desapila. |

### Paso 4. Salida

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `fondo Z` | `δ(q1, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | Si en el tope está el fondo Z, ya no queda nada por derivar: lo desapila y pasa al estado final q2. |

### Autómata obtenido

![Autómata clase-GIC-ADP](img/clase-GIC-ADP.svg)

**Criterio de aceptación.** Aceptación por estado final: la cadena se acepta si algún recorrido consume toda la entrada y llega a q2. A ese estado solo se entra desapilando el fondo Z, es decir, cuando ya se emparejaron todos los símbolos de una forma sentencial; por eso en ese momento la pila también queda vacía y el autómata acepta igual por pila vacía.

### Comprobación con JFLAP

En JFLAP se abrió la gramática y se eligió *Convert > Convert CFG to PDA (LL)*, *Show All* y *Export*:

![Convert CFG to PDA (LL) en JFLAP](../../evidencias/practica7/jflap/clase-GIC/conversion/conversion.png)

El autómata que exporta JFLAP tiene 8 transiciones y son exactamente las 8 de las tablas anteriores, con los mismos tres estados (lo comprueba una prueba automatizada, transición por transición).

### Pruebas de equivalencia

Las mismas cadenas en la gramática de partida y en el autómata obtenido. «cancelado» significa que JFLAP generó miles de configuraciones sin aceptar y se respondió «No» a *Should we continue?*; «inconcluso» es el resultado equivalente en el software (la exploración llegó a su límite).

| Cadena | GIC de partida (JFLAP) | ADP obtenido (JFLAP) | ADP exportado por JFLAP | Software: GIC | Software: ADP | Comparación |
|---|---|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `ab` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aabb` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aaabbb` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aabbab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `ba` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `abb` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata obtenido](../../evidencias/practica7/jflap/clase-GIC/resultado/multiple.png)

### Derivación y recorrido de `aabb`

**Derivación por la izquierda:** `S ⇒ aA ⇒ aaAb ⇒ aabb`

**Recorrido en el autómata obtenido.** Cada transición λ de producción reproduce un paso de la derivación y cada lectura empareja un terminal:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabb` | `Z` | configuración inicial |
| 1 | `q1` | `aabb` | `SZ` | λ, Z / SZ: apila S sobre Z |
| 2 | `q1` | `aabb` | `aAZ` | λ, S / aA: sustituye S por aA |
| 3 | `q1` | `abb` | `AZ` | a, a / λ: desapila a |
| 4 | `q1` | `abb` | `aAbZ` | λ, A / aAb: sustituye A por aAb |
| 5 | `q1` | `bb` | `AbZ` | a, a / λ: desapila a |
| 6 | `q1` | `bb` | `bbZ` | λ, A / b: sustituye A por b |
| 7 | `q1` | `b` | `bZ` | b, b / λ: desapila b |
| 8 | `q1` | `λ` | `Z` | b, b / λ: desapila b |
| 9 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata obtenido)</summary>

![Step by State de aabb](../../evidencias/practica7/jflap/clase-GIC/resultado/paso-aabb.png)

Configuraciones de cada paso, leídas de la ventana (17 renglones): [`paso-aabb.tsv`](../../evidencias/practica7/jflap/clase-GIC/resultado/paso-aabb.tsv)

</details>

---

## Ejemplo de clase: los tres modelos con las mismas cadenas

El autómata de partida, la gramática que se obtuvo de él y el autómata que se obtuvo de esa gramática deben aceptar `λ`, `ab` y `aabb` y rechazar `abab` y `aabbab`:

| Cadena | ADP de partida (JFLAP) | GIC (JFLAP) | ADP de la GIC (JFLAP) | Software: ADP | Software: GIC | Software: ADP de la GIC | Comparación |
|---|---|---|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `ab` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aabb` | acepta | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abab` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aabbab` | rechaza | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

Los tres modelos coinciden en las cinco cadenas, en JFLAP y en el software.

---

## Reactivo 377: gramática en Forma Normal de Greibach

**Enunciado.** Obtenga el AP correspondiente a la gramática G = ({a, b, c, d}, {S, A, B}, S, P): S ::= aSB | bA | b | d, A ::= bA | b, B ::= c.

**Lenguaje.** L = {aⁿ x cⁿ : n ≥ 0, x ∈ b⁺ ∪ {d}}.

**Archivos.** Gramática de partida: [`gramaticas/practica7/L6-377.jff`](../../gramaticas/practica7/L6-377.jff). Autómata obtenido: [`pila/practica7/L6-377-ADP.jff`](../../pila/practica7/L6-377-ADP.jff). Autómata que exporta JFLAP: [`pila/practica7/jflap/L6-377.jff`](../../pila/practica7/jflap/L6-377.jff).

**Gramática de partida:**

```
S → aSB | bA | b | d
A → bA | b
B → c
```

La gramática está en Forma Normal de Greibach, pero la construcción general no lo necesita: se aplica igual que a cualquier otra gramática.

### Paso 1. Transición inicial

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `variable inicial S` | `δ(q0, λ, Z) ∋ (q1, SZ)` | `λ, Z / SZ` | Sin leer entrada apila S sobre el fondo Z: la derivación empieza en S. |

### Paso 2. Una transición λ por cada producción

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `S → aSB` | `δ(q1, λ, S) ∋ (q1, aSB)` | `λ, S / aSB` | Si el tope es S, lo sustituye por aSB (queda a en el tope). No consume entrada. |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `S → bA` | `δ(q1, λ, S) ∋ (q1, bA)` | `λ, S / bA` | Si el tope es S, lo sustituye por bA (queda b en el tope). No consume entrada. |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `S → b` | `δ(q1, λ, S) ∋ (q1, b)` | `λ, S / b` | Si el tope es S, lo sustituye por b (queda b en el tope). No consume entrada. |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `S → d` | `δ(q1, λ, S) ∋ (q1, d)` | `λ, S / d` | Si el tope es S, lo sustituye por d (queda d en el tope). No consume entrada. |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `A → bA` | `δ(q1, λ, A) ∋ (q1, bA)` | `λ, A / bA` | Si el tope es A, lo sustituye por bA (queda b en el tope). No consume entrada. |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `A → b` | `δ(q1, λ, A) ∋ (q1, b)` | `λ, A / b` | Si el tope es A, lo sustituye por b (queda b en el tope). No consume entrada. |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `B → c` | `δ(q1, λ, B) ∋ (q1, c)` | `λ, B / c` | Si el tope es B, lo sustituye por c (queda c en el tope). No consume entrada. |

### Paso 3. Transiciones que consumen terminales

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `terminal a` | `δ(q1, a, a) ∋ (q1, λ)` | `a, a / λ` | Si el tope es a y en la entrada sigue a, lo lee y lo desapila. |
| <img src="img/n10.svg" width="22" height="22" alt="10"> | `terminal b` | `δ(q1, b, b) ∋ (q1, λ)` | `b, b / λ` | Si el tope es b y en la entrada sigue b, lo lee y lo desapila. |
| <img src="img/n11.svg" width="22" height="22" alt="11"> | `terminal d` | `δ(q1, d, d) ∋ (q1, λ)` | `d, d / λ` | Si el tope es d y en la entrada sigue d, lo lee y lo desapila. |
| <img src="img/n12.svg" width="22" height="22" alt="12"> | `terminal c` | `δ(q1, c, c) ∋ (q1, λ)` | `c, c / λ` | Si el tope es c y en la entrada sigue c, lo lee y lo desapila. |

### Paso 4. Salida

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n13.svg" width="22" height="22" alt="13"> | `fondo Z` | `δ(q1, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | Si en el tope está el fondo Z, ya no queda nada por derivar: lo desapila y pasa al estado final q2. |

### Autómata obtenido

![Autómata L6-377-ADP](img/L6-377-ADP.svg)

**Criterio de aceptación.** Aceptación por estado final: la cadena se acepta si algún recorrido consume toda la entrada y llega a q2. A ese estado solo se entra desapilando el fondo Z, es decir, cuando ya se emparejaron todos los símbolos de una forma sentencial; por eso en ese momento la pila también queda vacía y el autómata acepta igual por pila vacía.

### Comprobación con JFLAP

En JFLAP se abrió la gramática y se eligió *Convert > Convert CFG to PDA (LL)*, *Show All* y *Export*:

![Convert CFG to PDA (LL) en JFLAP](../../evidencias/practica7/jflap/L6-377/conversion/conversion.png)

El autómata que exporta JFLAP tiene 13 transiciones y son exactamente las 13 de las tablas anteriores, con los mismos tres estados (lo comprueba una prueba automatizada, transición por transición).

### Pruebas de equivalencia

Las mismas cadenas en la gramática de partida y en el autómata obtenido. «cancelado» significa que JFLAP generó miles de configuraciones sin aceptar y se respondió «No» a *Should we continue?*; «inconcluso» es el resultado equivalente en el software (la exploración llegó a su límite).

| Cadena | GIC de partida (JFLAP) | ADP obtenido (JFLAP) | ADP exportado por JFLAP | Software: GIC | Software: ADP | Comparación |
|---|---|---|---|---|---|---|
| `b` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `d` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `bb` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abc` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `adc` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aabbcc` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `c` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `ab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `bc` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `db` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `abcc` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aabc` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `abd` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata obtenido](../../evidencias/practica7/jflap/L6-377/resultado/multiple.png)

### Derivación y recorrido de `aabbcc`

**Derivación por la izquierda:** `S ⇒ aSB ⇒ aaSBB ⇒ aabABB ⇒ aabbBB ⇒ aabbcB ⇒ aabbcc`

**Recorrido en el autómata obtenido.** Cada transición λ de producción reproduce un paso de la derivación y cada lectura empareja un terminal:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabbcc` | `Z` | configuración inicial |
| 1 | `q1` | `aabbcc` | `SZ` | λ, Z / SZ: apila S sobre Z |
| 2 | `q1` | `aabbcc` | `aSBZ` | λ, S / aSB: sustituye S por aSB |
| 3 | `q1` | `abbcc` | `SBZ` | a, a / λ: desapila a |
| 4 | `q1` | `abbcc` | `aSBBZ` | λ, S / aSB: sustituye S por aSB |
| 5 | `q1` | `bbcc` | `SBBZ` | a, a / λ: desapila a |
| 6 | `q1` | `bbcc` | `bABBZ` | λ, S / bA: sustituye S por bA |
| 7 | `q1` | `bcc` | `ABBZ` | b, b / λ: desapila b |
| 8 | `q1` | `bcc` | `bBBZ` | λ, A / b: sustituye A por b |
| 9 | `q1` | `cc` | `BBZ` | b, b / λ: desapila b |
| 10 | `q1` | `cc` | `cBZ` | λ, B / c: sustituye B por c |
| 11 | `q1` | `c` | `BZ` | c, c / λ: desapila c |
| 12 | `q1` | `c` | `cZ` | λ, B / c: sustituye B por c |
| 13 | `q1` | `λ` | `Z` | c, c / λ: desapila c |
| 14 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata obtenido)</summary>

![Step by State de aabbcc](../../evidencias/practica7/jflap/L6-377/resultado/paso-aabbcc.png)

Configuraciones de cada paso, leídas de la ventana (41 renglones): [`paso-aabbcc.tsv`](../../evidencias/practica7/jflap/L6-377/resultado/paso-aabbcc.tsv)

</details>

---

## Reactivo 378

**Enunciado.** Convierte la gramática S → 0S1 | E, E → 1E0 | S | ε en un AP que acepte por pila vacía, donde S es el inicial.

**Lenguaje.** cadenas formadas por bloques anidados 0…1 y 1…0.

**Archivos.** Gramática de partida: [`gramaticas/practica7/L6-378.jff`](../../gramaticas/practica7/L6-378.jff). Autómata obtenido: [`pila/practica7/L6-378-ADP.jff`](../../pila/practica7/L6-378-ADP.jff). Autómata que exporta JFLAP: [`pila/practica7/jflap/L6-378.jff`](../../pila/practica7/jflap/L6-378.jff).

**Gramática de partida:**

```
S → 0S1 | E
E → 1E0 | S | λ
```

Tiene una producción λ y un ciclo de producciones unitarias (S ⇒ E ⇒ S). En el autómata ese ciclo es un ciclo de transiciones λ que no cambia la pila, y la exploración no lo repite.

### Paso 1. Transición inicial

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `variable inicial S` | `δ(q0, λ, Z) ∋ (q1, SZ)` | `λ, Z / SZ` | Sin leer entrada apila S sobre el fondo Z: la derivación empieza en S. |

### Paso 2. Una transición λ por cada producción

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `S → 0S1` | `δ(q1, λ, S) ∋ (q1, 0S1)` | `λ, S / 0S1` | Si el tope es S, lo sustituye por 0S1 (queda 0 en el tope). No consume entrada. |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `S → E` | `δ(q1, λ, S) ∋ (q1, E)` | `λ, S / E` | Si el tope es S, lo sustituye por E (queda E en el tope). No consume entrada. |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `E → 1E0` | `δ(q1, λ, E) ∋ (q1, 1E0)` | `λ, E / 1E0` | Si el tope es E, lo sustituye por 1E0 (queda 1 en el tope). No consume entrada. |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `E → S` | `δ(q1, λ, E) ∋ (q1, S)` | `λ, E / S` | Si el tope es E, lo sustituye por S (queda S en el tope). No consume entrada. |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `E → λ` | `δ(q1, λ, E) ∋ (q1, λ)` | `λ, E / λ` | Si el tope es E, lo desapila (la variable deriva λ). No consume entrada. |

### Paso 3. Transiciones que consumen terminales

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `terminal 0` | `δ(q1, 0, 0) ∋ (q1, λ)` | `0, 0 / λ` | Si el tope es 0 y en la entrada sigue 0, lo lee y lo desapila. |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `terminal 1` | `δ(q1, 1, 1) ∋ (q1, λ)` | `1, 1 / λ` | Si el tope es 1 y en la entrada sigue 1, lo lee y lo desapila. |

### Paso 4. Salida

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `fondo Z` | `δ(q1, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | Si en el tope está el fondo Z, ya no queda nada por derivar: lo desapila y pasa al estado final q2. |

### Autómata obtenido

![Autómata L6-378-ADP](img/L6-378-ADP.svg)

**Criterio de aceptación.** Aceptación por estado final: la cadena se acepta si algún recorrido consume toda la entrada y llega a q2. A ese estado solo se entra desapilando el fondo Z, es decir, cuando ya se emparejaron todos los símbolos de una forma sentencial; por eso en ese momento la pila también queda vacía y el autómata acepta igual por pila vacía.

El enunciado pide aceptación por pila vacía: es este mismo autómata simulado con ese criterio. Si se quiere la versión de un solo estado de los apuntes, basta quedarse con `q1`, tomar `S` como símbolo inicial de la pila y quitar la transición inicial y la de salida, que solo ponen y quitan el fondo `Z` que JFLAP coloca siempre.

### Comprobación con JFLAP

En JFLAP se abrió la gramática y se eligió *Convert > Convert CFG to PDA (LL)*, *Show All* y *Export*:

![Convert CFG to PDA (LL) en JFLAP](../../evidencias/practica7/jflap/L6-378/conversion/conversion.png)

El autómata que exporta JFLAP tiene 9 transiciones y son exactamente las 9 de las tablas anteriores, con los mismos tres estados (lo comprueba una prueba automatizada, transición por transición).

### Pruebas de equivalencia

Las mismas cadenas en la gramática de partida y en el autómata obtenido. «cancelado» significa que JFLAP generó miles de configuraciones sin aceptar y se respondió «No» a *Should we continue?*; «inconcluso» es el resultado equivalente en el software (la exploración llegó a su límite).

| Cadena | GIC de partida (JFLAP) | ADP obtenido (JFLAP) | ADP exportado por JFLAP | Software: GIC | Software: ADP | Comparación |
|---|---|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `01` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `10` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0011` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0101` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `1010` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `1100` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `011001` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `1` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `00` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `11` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `010` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `0110` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `1001` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |
| `0100` | rechaza | cancelado | cancelado | rechaza | rechaza | coinciden |

![Multiple Run del autómata obtenido](../../evidencias/practica7/jflap/L6-378/resultado/multiple.png)

**Por qué JFLAP cancela y el software rechaza.** La gramática tiene el ciclo de producciones unitarias S ⇒ E ⇒ S, que en el autómata es un ciclo de transiciones λ que deja la pila igual. JFLAP cuenta cada vuelta como una configuración nueva y nunca termina; el simulador de la Práctica 6 reconoce que (estado, entrada pendiente, pila) ya se visitó, no la repite y agota todas las configuraciones: por eso puede afirmar que la cadena se rechaza.

### Derivación y recorrido de `0101`

**Derivación por la izquierda:** `S ⇒ 0S1 ⇒ 0E1 ⇒ 01E01 ⇒ 0101`

**Recorrido en el autómata obtenido.** Cada transición λ de producción reproduce un paso de la derivación y cada lectura empareja un terminal:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `0101` | `Z` | configuración inicial |
| 1 | `q1` | `0101` | `SZ` | λ, Z / SZ: apila S sobre Z |
| 2 | `q1` | `0101` | `0S1Z` | λ, S / 0S1: sustituye S por 0S1 |
| 3 | `q1` | `101` | `S1Z` | 0, 0 / λ: desapila 0 |
| 4 | `q1` | `101` | `E1Z` | λ, S / E: sustituye S por E |
| 5 | `q1` | `101` | `1E01Z` | λ, E / 1E0: sustituye E por 1E0 |
| 6 | `q1` | `01` | `E01Z` | 1, 1 / λ: desapila 1 |
| 7 | `q1` | `01` | `01Z` | λ, E / λ: desapila E |
| 8 | `q1` | `1` | `1Z` | 0, 0 / λ: desapila 0 |
| 9 | `q1` | `λ` | `Z` | 1, 1 / λ: desapila 1 |
| 10 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata obtenido)</summary>

![Step by State de 0101](../../evidencias/practica7/jflap/L6-378/resultado/paso-0101.png)

Configuraciones de cada paso, leídas de la ventana (134 renglones): [`paso-0101.tsv`](../../evidencias/practica7/jflap/L6-378/resultado/paso-0101.tsv)

</details>

---

## Reactivo 379

**Enunciado.** Convierte la gramática S → aEE, E → aE | bE | a en un AP que acepte por pila vacía.

**Lenguaje.** cadenas que empiezan con a, terminan con a y tienen otra a intermedia.

**Archivos.** Gramática de partida: [`gramaticas/practica7/L6-379.jff`](../../gramaticas/practica7/L6-379.jff). Autómata obtenido: [`pila/practica7/L6-379-ADP.jff`](../../pila/practica7/L6-379-ADP.jff). Autómata que exporta JFLAP: [`pila/practica7/jflap/L6-379.jff`](../../pila/practica7/jflap/L6-379.jff).

**Gramática de partida:**

```
S → aEE
E → aE | bE | a
```

### Paso 1. Transición inicial

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `variable inicial S` | `δ(q0, λ, Z) ∋ (q1, SZ)` | `λ, Z / SZ` | Sin leer entrada apila S sobre el fondo Z: la derivación empieza en S. |

### Paso 2. Una transición λ por cada producción

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `S → aEE` | `δ(q1, λ, S) ∋ (q1, aEE)` | `λ, S / aEE` | Si el tope es S, lo sustituye por aEE (queda a en el tope). No consume entrada. |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `E → aE` | `δ(q1, λ, E) ∋ (q1, aE)` | `λ, E / aE` | Si el tope es E, lo sustituye por aE (queda a en el tope). No consume entrada. |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `E → bE` | `δ(q1, λ, E) ∋ (q1, bE)` | `λ, E / bE` | Si el tope es E, lo sustituye por bE (queda b en el tope). No consume entrada. |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `E → a` | `δ(q1, λ, E) ∋ (q1, a)` | `λ, E / a` | Si el tope es E, lo sustituye por a (queda a en el tope). No consume entrada. |

### Paso 3. Transiciones que consumen terminales

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `terminal a` | `δ(q1, a, a) ∋ (q1, λ)` | `a, a / λ` | Si el tope es a y en la entrada sigue a, lo lee y lo desapila. |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `terminal b` | `δ(q1, b, b) ∋ (q1, λ)` | `b, b / λ` | Si el tope es b y en la entrada sigue b, lo lee y lo desapila. |

### Paso 4. Salida

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `fondo Z` | `δ(q1, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | Si en el tope está el fondo Z, ya no queda nada por derivar: lo desapila y pasa al estado final q2. |

### Autómata obtenido

![Autómata L6-379-ADP](img/L6-379-ADP.svg)

**Criterio de aceptación.** Aceptación por estado final: la cadena se acepta si algún recorrido consume toda la entrada y llega a q2. A ese estado solo se entra desapilando el fondo Z, es decir, cuando ya se emparejaron todos los símbolos de una forma sentencial; por eso en ese momento la pila también queda vacía y el autómata acepta igual por pila vacía.

El enunciado pide aceptación por pila vacía: es este mismo autómata simulado con ese criterio. Si se quiere la versión de un solo estado de los apuntes, basta quedarse con `q1`, tomar `S` como símbolo inicial de la pila y quitar la transición inicial y la de salida, que solo ponen y quitan el fondo `Z` que JFLAP coloca siempre.

### Comprobación con JFLAP

En JFLAP se abrió la gramática y se eligió *Convert > Convert CFG to PDA (LL)*, *Show All* y *Export*:

![Convert CFG to PDA (LL) en JFLAP](../../evidencias/practica7/jflap/L6-379/conversion/conversion.png)

El autómata que exporta JFLAP tiene 8 transiciones y son exactamente las 8 de las tablas anteriores, con los mismos tres estados (lo comprueba una prueba automatizada, transición por transición).

### Pruebas de equivalencia

Las mismas cadenas en la gramática de partida y en el autómata obtenido. «cancelado» significa que JFLAP generó miles de configuraciones sin aceptar y se respondió «No» a *Should we continue?*; «inconcluso» es el resultado equivalente en el software (la exploración llegó a su límite).

| Cadena | GIC de partida (JFLAP) | ADP obtenido (JFLAP) | ADP exportado por JFLAP | Software: GIC | Software: ADP | Comparación |
|---|---|---|---|---|---|---|
| `aaa` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abaa` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aaba` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `aaaa` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `ababa` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `abbaa` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aa` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `ab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `aba` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `baa` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |
| `abab` | rechaza | rechaza | rechaza | rechaza | rechaza | coinciden |

![Multiple Run del autómata obtenido](../../evidencias/practica7/jflap/L6-379/resultado/multiple.png)

### Derivación y recorrido de `abaa`

**Derivación por la izquierda:** `S ⇒ aEE ⇒ abEE ⇒ abaE ⇒ abaa`

**Recorrido en el autómata obtenido.** Cada transición λ de producción reproduce un paso de la derivación y cada lectura empareja un terminal:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `abaa` | `Z` | configuración inicial |
| 1 | `q1` | `abaa` | `SZ` | λ, Z / SZ: apila S sobre Z |
| 2 | `q1` | `abaa` | `aEEZ` | λ, S / aEE: sustituye S por aEE |
| 3 | `q1` | `baa` | `EEZ` | a, a / λ: desapila a |
| 4 | `q1` | `baa` | `bEEZ` | λ, E / bE: apila b sobre E |
| 5 | `q1` | `aa` | `EEZ` | b, b / λ: desapila b |
| 6 | `q1` | `aa` | `aEZ` | λ, E / a: sustituye E por a |
| 7 | `q1` | `a` | `EZ` | a, a / λ: desapila a |
| 8 | `q1` | `a` | `aZ` | λ, E / a: sustituye E por a |
| 9 | `q1` | `λ` | `Z` | a, a / λ: desapila a |
| 10 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata obtenido)</summary>

![Step by State de abaa](../../evidencias/practica7/jflap/L6-379/resultado/paso-abaa.png)

Configuraciones de cada paso, leídas de la ventana (38 renglones): [`paso-abaa.tsv`](../../evidencias/practica7/jflap/L6-379/resultado/paso-abaa.tsv)

</details>

---

## Reactivo 380

**Enunciado.** Convierte la gramática S → E1 | S0 | 1S0, E → 0F0 | 1E | 1, F → 1 | 0 | SE en un AP que acepte por pila vacía.

**Lenguaje.** L(G) (no tiene una descripción corta).

**Archivos.** Gramática de partida: [`gramaticas/practica7/L6-380.jff`](../../gramaticas/practica7/L6-380.jff). Autómata obtenido: [`pila/practica7/L6-380-ADP.jff`](../../pila/practica7/L6-380-ADP.jff). Autómata que exporta JFLAP: [`pila/practica7/jflap/L6-380.jff`](../../pila/practica7/jflap/L6-380.jff).

**Gramática de partida:**

```
S → E1 | S0 | 1S0
E → 0F0 | 1E | 1
F → 1 | 0 | SE
```

S → S0 es recursiva por la izquierda: la transición λ, S / S0 se puede repetir sin leer nada y la pila crece sin límite. Con una cadena del lenguaje el autómata encuentra pronto un recorrido que acepta; con una que no pertenece, la exploración nunca termina por sí sola y se corta en el límite: el resultado del autómata es «inconcluso», no «rechaza».

### Paso 1. Transición inicial

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n01.svg" width="22" height="22" alt="1"> | `variable inicial S` | `δ(q0, λ, Z) ∋ (q1, SZ)` | `λ, Z / SZ` | Sin leer entrada apila S sobre el fondo Z: la derivación empieza en S. |

### Paso 2. Una transición λ por cada producción

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n02.svg" width="22" height="22" alt="2"> | `S → E1` | `δ(q1, λ, S) ∋ (q1, E1)` | `λ, S / E1` | Si el tope es S, lo sustituye por E1 (queda E en el tope). No consume entrada. |
| <img src="img/n03.svg" width="22" height="22" alt="3"> | `S → S0` | `δ(q1, λ, S) ∋ (q1, S0)` | `λ, S / S0` | Si el tope es S, lo sustituye por S0 (queda S en el tope). No consume entrada. |
| <img src="img/n04.svg" width="22" height="22" alt="4"> | `S → 1S0` | `δ(q1, λ, S) ∋ (q1, 1S0)` | `λ, S / 1S0` | Si el tope es S, lo sustituye por 1S0 (queda 1 en el tope). No consume entrada. |
| <img src="img/n05.svg" width="22" height="22" alt="5"> | `E → 0F0` | `δ(q1, λ, E) ∋ (q1, 0F0)` | `λ, E / 0F0` | Si el tope es E, lo sustituye por 0F0 (queda 0 en el tope). No consume entrada. |
| <img src="img/n06.svg" width="22" height="22" alt="6"> | `E → 1E` | `δ(q1, λ, E) ∋ (q1, 1E)` | `λ, E / 1E` | Si el tope es E, lo sustituye por 1E (queda 1 en el tope). No consume entrada. |
| <img src="img/n07.svg" width="22" height="22" alt="7"> | `E → 1` | `δ(q1, λ, E) ∋ (q1, 1)` | `λ, E / 1` | Si el tope es E, lo sustituye por 1 (queda 1 en el tope). No consume entrada. |
| <img src="img/n08.svg" width="22" height="22" alt="8"> | `F → 1` | `δ(q1, λ, F) ∋ (q1, 1)` | `λ, F / 1` | Si el tope es F, lo sustituye por 1 (queda 1 en el tope). No consume entrada. |
| <img src="img/n09.svg" width="22" height="22" alt="9"> | `F → 0` | `δ(q1, λ, F) ∋ (q1, 0)` | `λ, F / 0` | Si el tope es F, lo sustituye por 0 (queda 0 en el tope). No consume entrada. |
| <img src="img/n10.svg" width="22" height="22" alt="10"> | `F → SE` | `δ(q1, λ, F) ∋ (q1, SE)` | `λ, F / SE` | Si el tope es F, lo sustituye por SE (queda S en el tope). No consume entrada. |

### Paso 3. Transiciones que consumen terminales

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n11.svg" width="22" height="22" alt="11"> | `terminal 1` | `δ(q1, 1, 1) ∋ (q1, λ)` | `1, 1 / λ` | Si el tope es 1 y en la entrada sigue 1, lo lee y lo desapila. |
| <img src="img/n12.svg" width="22" height="22" alt="12"> | `terminal 0` | `δ(q1, 0, 0) ∋ (q1, λ)` | `0, 0 / λ` | Si el tope es 0 y en la entrada sigue 0, lo lee y lo desapila. |

### Paso 4. Salida

| N.º | Sale de | Transición | Etiqueta | Qué hace |
|---|---|---|---|---|
| <img src="img/n13.svg" width="22" height="22" alt="13"> | `fondo Z` | `δ(q1, λ, Z) ∋ (q2, λ)` | `λ, Z / λ` | Si en el tope está el fondo Z, ya no queda nada por derivar: lo desapila y pasa al estado final q2. |

### Autómata obtenido

![Autómata L6-380-ADP](img/L6-380-ADP.svg)

**Criterio de aceptación.** Aceptación por estado final: la cadena se acepta si algún recorrido consume toda la entrada y llega a q2. A ese estado solo se entra desapilando el fondo Z, es decir, cuando ya se emparejaron todos los símbolos de una forma sentencial; por eso en ese momento la pila también queda vacía y el autómata acepta igual por pila vacía.

El enunciado pide aceptación por pila vacía: es este mismo autómata simulado con ese criterio. Si se quiere la versión de un solo estado de los apuntes, basta quedarse con `q1`, tomar `S` como símbolo inicial de la pila y quitar la transición inicial y la de salida, que solo ponen y quitan el fondo `Z` que JFLAP coloca siempre.

### Comprobación con JFLAP

En JFLAP se abrió la gramática y se eligió *Convert > Convert CFG to PDA (LL)*, *Show All* y *Export*:

![Convert CFG to PDA (LL) en JFLAP](../../evidencias/practica7/jflap/L6-380/conversion/conversion.png)

El autómata que exporta JFLAP tiene 13 transiciones y son exactamente las 13 de las tablas anteriores, con los mismos tres estados (lo comprueba una prueba automatizada, transición por transición).

### Pruebas de equivalencia

Las mismas cadenas en la gramática de partida y en el autómata obtenido. «cancelado» significa que JFLAP generó miles de configuraciones sin aceptar y se respondió «No» a *Should we continue?*; «inconcluso» es el resultado equivalente en el software (la exploración llegó a su límite).

| Cadena | GIC de partida (JFLAP) | ADP obtenido (JFLAP) | ADP exportado por JFLAP | Software: GIC | Software: ADP | Comparación |
|---|---|---|---|---|---|---|
| `11` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `110` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `111` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0001` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `0101` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `1110` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `1100` | acepta | acepta | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `0` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `1` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `00` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `01` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `10` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `010` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `1010` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |
| `0011` | rechaza | cancelado | cancelado | rechaza | inconcluso | sin comparar |

![Multiple Run del autómata obtenido](../../evidencias/practica7/jflap/L6-380/resultado/multiple.png)

**Por qué queda inconcluso.** Con `λ, S / S0` la pila crece sin leer entrada (`S`, `S0`, `S00`, …): son configuraciones distintas y hay infinitas, así que ni JFLAP ni el software pueden agotar la búsqueda. Que no se haya encontrado un recorrido que acepte no demuestra que no exista; por eso el resultado del autómata no se cuenta como rechazo ni como discrepancia. La respuesta concluyente la da el analizador de la gramática, que siempre termina.

### Derivación y recorrido de `0101`

**Derivación por la izquierda:** `S ⇒ E1 ⇒ 0F01 ⇒ 0101`

**Recorrido en el autómata obtenido.** Cada transición λ de producción reproduce un paso de la derivación y cada lectura empareja un terminal:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `0101` | `Z` | configuración inicial |
| 1 | `q1` | `0101` | `SZ` | λ, Z / SZ: apila S sobre Z |
| 2 | `q1` | `0101` | `E1Z` | λ, S / E1: sustituye S por E1 |
| 3 | `q1` | `0101` | `0F01Z` | λ, E / 0F0: sustituye E por 0F0 |
| 4 | `q1` | `101` | `F01Z` | 0, 0 / λ: desapila 0 |
| 5 | `q1` | `101` | `101Z` | λ, F / 1: sustituye F por 1 |
| 6 | `q1` | `01` | `01Z` | 1, 1 / λ: desapila 1 |
| 7 | `q1` | `1` | `1Z` | 0, 0 / λ: desapila 0 |
| 8 | `q1` | `λ` | `Z` | 1, 1 / λ: desapila 1 |
| 9 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en el autómata obtenido)</summary>

![Step by State de 0101](../../evidencias/practica7/jflap/L6-380/resultado/paso-0101.png)

Configuraciones de cada paso, leídas de la ventana (184 renglones): [`paso-0101.tsv`](../../evidencias/practica7/jflap/L6-380/resultado/paso-0101.tsv)

</details>

---

## Conclusiones

* Las dos conversiones son mecánicas. De gramática a autómata se obtiene siempre el mismo esquema de tres
  estados: lo único que cambia de un reactivo a otro es el lazo de `q1`, con una transición λ por producción y
  una de lectura por terminal. De autómata a gramática el número de producciones crece con el número de
  estados elevado a los símbolos que mete cada transición (22 y 28 en los reactivos 368 y 369), pero la mayoría
  usa variables inútiles y desaparece al simplificar.
* Numerar y colorear las transiciones permite seguir de dónde sale cada producción y cada transición; con ese
  rastro los errores se localizan en un renglón de la tabla y no en la gramática completa.
* En los nueve casos el modelo de partida y el resultado coinciden en todas las cadenas con resultado
  concluyente, tanto en JFLAP como en el software, y el autómata que exporta *Convert CFG to PDA (LL)* es,
  transición por transición, el que se construyó a mano.
* Simular un autómata no siempre da una respuesta. Con la recursión por la izquierda del reactivo 380 la pila
  crece sin leer entrada y la búsqueda de un recorrido que acepte no termina: JFLAP la cancela y el software la
  marca como inconclusa. En el 378, en cambio, el ciclo de producciones unitarias no cambia la pila; el
  software lo detecta y concluye, mientras que JFLAP lo recorre sin fin. Por eso conviene tener los dos
  modelos: el analizador de la gramática siempre termina.
* JFLAP solo convierte autómatas en una forma muy restringida. Normalizar (fondo `Z` propio, un estado final,
  meter cero o dos símbolos) no cambia el lenguaje, pero agrega estados y multiplica las producciones; la
  construcción hecha a mano no lo necesita.

## Referencias

Hopcroft, J. E., Motwani, R., y Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y
computación* (3.ª ed.). Pearson Educación.

Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed.). Jones & Bartlett Learning.

Rodger, S. H., y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones and
Bartlett.

Rodger, S. H. (2018). *JFLAP* (versión 7.1) [Software]. Duke University. https://www.jflap.org/

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
