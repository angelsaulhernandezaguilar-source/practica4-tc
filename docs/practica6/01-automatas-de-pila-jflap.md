# Práctica 6 · Ejercicio 1. Autómatas de pila en JFLAP

[← Volver al índice](../../README.md)

Se resuelve la sección *Autómatas con Pila* de la Lista 5: los ejercicios 345 a 351 (aceptación por estado
final), 355 y 356 (autómatas dados, por pila vacía, y su equivalente R por estado final), 357 a 360 y 361. Los
ejercicios 352, 353 y 354 piden las descripciones instantáneas de palabras concretas en los autómatas 345 y
346: son los recorridos paso a paso de esas secciones.

Los autómatas están en [`pila/practica6/`](../../pila/practica6/) en el formato `.jff` de JFLAP 7.1 y se abren
con *File > Open*. Las capturas son de la ventana de JFLAP y están en
[`evidencias/practica6/jflap/`](../../evidencias/practica6/jflap/), una carpeta por autómata con:

| Archivo | Contenido |
|---|---|
| `diagrama.png` | El autómata en el editor |
| `multiple.png` y `resultado.tsv` | *Input > Multiple Run* con todas las cadenas, y la columna *Result* leída de esa tabla |
| `paso-cadena.png` y `paso-cadena.tsv` | *Input > Step by State* con una cadena aceptada y una rechazada: la vista de cada pulsación de *Step* y las configuraciones (estado, entrada pendiente y pila) que JFLAP muestra en cada una |

Para no repetir a mano los mismos clics en los 17 autómatas, las transiciones se escriben una vez en
[`herramientas/practica6_catalogo.py`](../../herramientas/practica6_catalogo.py), que genera los `.jff`, y
[`herramientas/JflapPila.java`](../../herramientas/JflapPila.java) abre cada uno en la ventana de JFLAP, elige
las opciones del menú, responde el diálogo *Accept by* con el criterio del ejercicio y guarda las capturas; se
ejecuta con `python herramientas/practica6_jflap.py`. Este documento lo escribe
`herramientas/practica6_documentos.py` a partir de esos resultados.

## Convenciones

* **Etiqueta de una transición.** JFLAP la escribe `lee , saca ; coloca`; en las tablas y en el software se
  escribe `lee, saca / coloca`. λ indica que no se lee entrada, que no se retira nada del tope o que no se
  coloca nada.
* **Orden de la pila.** Como en JFLAP, la pila se escribe con **el tope a la izquierda**, y el primer símbolo
  de lo que se coloca queda en el tope: `0, Z / AZ` apila una A sobre Z, `1, A / λ` desapila una A y
  `λ, Z / Z` no modifica la pila. (El Anexo 1 del enunciado la escribe al revés, con el tope a la derecha.)
* **Símbolo inicial de la pila.** En JFLAP siempre es `Z`; por eso en los autómatas 355 y 356 `Z` ocupa el
  lugar de α₀.
* **Criterio de aceptación.** JFLAP lo pregunta al simular (*Accept by Final State* o *Empty Stack*). En los
  dos casos hay que consumir toda la entrada; por pila vacía, además, la pila debe quedar sin ningún símbolo
  (también sin Z).
* **Configuración** (descripción instantánea): (estado, entrada pendiente, pila).

## Resumen

| Autómata | Ejercicio | Lenguaje | Criterio | Estados | Transiciones | Cadenas probadas | JFLAP = software |
|---|---|---|---|---|---|---|---|
| [L5-345](#l5-345--ejercicio-345) | 345 | L = {0ⁿ1ⁿ : n ≥ 0} | estado final | 3 | 6 | 11 | sí |
| [L5-346](#l5-346--ejercicio-346) | 346 | L = {aⁱbʲcᵏ : i = j o j = k} | estado final | 8 | 15 | 16 | sí |
| [L5-347](#l5-347--ejercicio-347) | 347 | L = {w ∈ {0,1}* : \|w\|₀ = 2\|w\|₁} | estado final | 3 | 9 | 12 | sí |
| [L5-348](#l5-348--ejercicio-348) | 348 | L = {w ∈ {0,1}* : en todo prefijo de w hay al menos tantos ceros como unos} | estado final | 1 | 3 | 11 | sí |
| [L5-349](#l5-349--ejercicio-349) | 349 | L = {aⁿbᵐcⁿ⁺ᵐ : n, m ≥ 0} | estado final | 4 | 6 | 12 | sí |
| [L5-350](#l5-350--ejercicio-350) | 350 | L = {ω₁ω₂ : \|ω₁\| = \|ω₂\|, ω₁ ≠ ω₂ᴿ} sobre {a, b} | estado final | 4 | 12 | 13 | sí |
| [L5-351](#l5-351--ejercicio-351) | 351 | L = {ab(ab)ⁿb(ba)ⁿ : n ≥ 0} | estado final | 7 | 8 | 9 | sí |
| [L5-355](#l5-355--ejercicio-355) | 355 | Autómata P de la Figura 1 (un estado, acepta por pila vacía) | pila vacía | 1 | 6 | 9 | sí |
| [L5-355-R](#l5-355-r--ejercicio-355-autómata-r) | 355 | Autómata R con L(R) = L(P), por estado final | estado final | 3 | 8 | 9 | sí |
| [L5-356](#l5-356--ejercicio-356) | 356 | Autómata P de la Figura 2 (dos estados, acepta por pila vacía) | pila vacía | 2 | 11 | 12 | sí |
| [L5-356-R](#l5-356-r--ejercicio-356-autómata-r) | 356 | Autómata R con L(R) = L(P), por estado final | estado final | 4 | 14 | 12 | sí |
| [L5-357](#l5-357--ejercicio-357) | 357 | L = {aⁿbᵐaⁿ : m, n ≥ 1}, por pila vacía | pila vacía | 3 | 7 | 11 | sí |
| [L5-358](#l5-358--ejercicio-358) | 358 | L = {aⁿb²ⁿ : n ≥ 1}, por pila vacía | pila vacía | 2 | 5 | 9 | sí |
| [L5-359](#l5-359--ejercicio-359) | 359 | L = {aᵐbᵐcⁿ : m, n ≥ 1}, por pila vacía | pila vacía | 4 | 7 | 10 | sí |
| [L5-360](#l5-360--ejercicio-360) | 360 | L = {aⁿbᵐaⁿ : m, n ≥ 1}, por estado final | estado final | 4 | 7 | 11 | sí |
| [L5-361b](#l5-361b--ejercicio-361-b) | 361 b | L = {aᵐbⁿ : n < m}, por pila vacía | pila vacía | 3 | 8 | 12 | sí |
| [L5-361c](#l5-361c--ejercicio-361-c) | 361 c | L = {aᵐbⁿ : n < m}, por estado final | estado final | 3 | 6 | 12 | sí |

En total, 191 cadenas en 17 autómatas; en todas, JFLAP y el software dan el mismo resultado. `tests/test_practica6.py` repite esta comparación en cada ejecución de las pruebas y, además, compara cada autómata con la definición de su lenguaje en todas las cadenas hasta cierta longitud.

## L5-345 · Ejercicio 345

> Encuentre un autómata con pila que identifique, usando estados de aceptación, las palabras de L = {0ⁿ1ⁿ : n ∈ ℕ}.

**Lenguaje:** L = {0ⁿ1ⁿ : n ≥ 0}.

Se toma ℕ = {0, 1, 2, …}, así que λ pertenece al lenguaje. La cadena rechazada, 00111, es la del **ejercicio 352**: sus descripciones instantáneas son el segundo recorrido.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q2} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** Cada 0 apila una A y cada 1 desapila una. Solo cuando vuelve a verse Z (tantos unos como ceros) se pasa con λ al estado final q2, del que no sale ninguna transición.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | 0 | Z | AZ | q0 | apila A sobre Z |
| q0 | 0 | A | AA | q0 | apila A sobre A |
| q0 | 1 | A | λ | q1 | desapila A |
| q1 | 1 | A | λ | q1 | desapila A |
| q0 | λ | Z | Z | q2 | no modifica la pila (el tope es Z) |
| q1 | λ | Z | Z | q2 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-345.jff`](../../pila/practica6/L5-345.jff)

![L5-345 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-345/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `λ` | sí | Accept | acepta |
| `01` | sí | Accept | acepta |
| `0011` | sí | Accept | acepta |
| `000111` | sí | Accept | acepta |
| `0` | no | Reject | rechaza |
| `1` | no | Reject | rechaza |
| `10` | no | Reject | rechaza |
| `001` | no | Reject | rechaza |
| `011` | no | Reject | rechaza |
| `00111` | no | Reject | rechaza |
| `0101` | no | Reject | rechaza |

![Multiple Run de L5-345](../../evidencias/practica6/jflap/L5-345/multiple.png)

**Paso a paso de la cadena aceptada `0011`.** Recorrido que acepta (la exploración completa tiene 7 configuraciones y otros 1 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `0011` | `Z` | configuración inicial |
| 1 | `q0` | `011` | `AZ` | 0, Z / AZ: apila A sobre Z |
| 2 | `q0` | `11` | `AAZ` | 0, A / AA: apila A sobre A |
| 3 | `q1` | `1` | `AZ` | 1, A / λ: desapila A |
| 4 | `q1` | `λ` | `Z` | 1, A / λ: desapila A |
| 5 | `q2` | `λ` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q1, λ, Z) ∋ (q2, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q2, λ, Z). No queda entrada y q2 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0011 en L5-345](../../evidencias/practica6/jflap/L5-345/paso-0011.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0011.tsv`](../../evidencias/practica6/jflap/L5-345/paso-0011.tsv)

</details>

**Paso a paso de la cadena rechazada `00111`.** Recorrido que más entrada consume (la exploración completa tiene 7 configuraciones y otros 1 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `00111` | `Z` | configuración inicial |
| 1 | `q0` | `0111` | `AZ` | 0, Z / AZ: apila A sobre Z |
| 2 | `q0` | `111` | `AAZ` | 0, A / AA: apila A sobre A |
| 3 | `q1` | `11` | `AZ` | 1, A / λ: desapila A |
| 4 | `q1` | `1` | `Z` | 1, A / λ: desapila A |
| 5 | `q2` | `1` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q1, λ, Z) ∋ (q2, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q2, 1, Z). No hay transición aplicable en q2 con entrada 1 y tope Z: este recorrido se atasca; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de 00111 en L5-345](../../evidencias/practica6/jflap/L5-345/paso-00111.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-00111.tsv`](../../evidencias/practica6/jflap/L5-345/paso-00111.tsv)

</details>

## L5-346 · Ejercicio 346

> Ídem para L = {aⁱbʲcᵏ : i = j ó j = k}.

**Lenguaje:** L = {aⁱbʲcᵏ : i = j o j = k}.

Las cadenas recorridas son las de los **ejercicios 353** (aabbcc, aceptada) y **354** (aaabbc, rechazada). Como el autómata no es determinista, en cada paso hay varias configuraciones; la tabla sigue un solo recorrido y las capturas de JFLAP las muestran todas.

| Componente | Valor |
|---|---|
| Estados Q | {q0, p0, r0, p1, p2, r1, r2, r3} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de pila Γ | {A, B, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {p2, r3} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** No determinista: al inicio se elige con λ qué igualdad se comprueba. La rama p cuenta las a con A y las empareja con las b (i = j), y después lee cualquier número de c. La rama r deja pasar las a, cuenta las b con B y las empareja con las c (j = k).

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | λ | Z | Z | p0 | no modifica la pila (el tope es Z) |
| q0 | λ | Z | Z | r0 | no modifica la pila (el tope es Z) |
| p0 | a | Z | AZ | p0 | apila A sobre Z |
| p0 | a | A | AA | p0 | apila A sobre A |
| p0 | λ | λ | λ | p1 | no modifica la pila |
| p1 | b | A | λ | p1 | desapila A |
| p1 | λ | Z | Z | p2 | no modifica la pila (el tope es Z) |
| p2 | c | Z | Z | p2 | no modifica la pila (el tope es Z) |
| r0 | a | Z | Z | r0 | no modifica la pila (el tope es Z) |
| r0 | λ | Z | Z | r1 | no modifica la pila (el tope es Z) |
| r1 | b | Z | BZ | r1 | apila B sobre Z |
| r1 | b | B | BB | r1 | apila B sobre B |
| r1 | λ | λ | λ | r2 | no modifica la pila |
| r2 | c | B | λ | r2 | desapila B |
| r2 | λ | Z | Z | r3 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-346.jff`](../../pila/practica6/L5-346.jff)

![L5-346 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-346/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `λ` | sí | Accept | acepta |
| `a` | sí | Accept | acepta |
| `c` | sí | Accept | acepta |
| `ab` | sí | Accept | acepta |
| `bc` | sí | Accept | acepta |
| `abc` | sí | Accept | acepta |
| `aabbc` | sí | Accept | acepta |
| `abbcc` | sí | Accept | acepta |
| `aabbcc` | sí | Accept | acepta |
| `b` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `aab` | no | Reject | rechaza |
| `bcc` | no | Reject | rechaza |
| `acb` | no | Reject | rechaza |
| `abbc` | no | Reject | rechaza |
| `aaabbc` | no | Reject | rechaza |

![Multiple Run de L5-346](../../evidencias/practica6/jflap/L5-346/multiple.png)

**Paso a paso de la cadena aceptada `aabbcc`.** Recorrido que acepta (la exploración completa tiene 32 configuraciones y otros 7 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabbcc` | `Z` | configuración inicial |
| 1 | `p0` | `aabbcc` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |
| 2 | `p0` | `abbcc` | `AZ` | a, Z / AZ: apila A sobre Z |
| 3 | `p0` | `bbcc` | `AAZ` | a, A / AA: apila A sobre A |
| 4 | `p1` | `bbcc` | `AAZ` | λ, λ / λ: no modifica la pila |
| 5 | `p1` | `bcc` | `AZ` | b, A / λ: desapila A |
| 6 | `p1` | `cc` | `Z` | b, A / λ: desapila A |
| 7 | `p2` | `cc` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |
| 8 | `p2` | `c` | `Z` | c, Z / Z: no modifica la pila (el tope es Z) |
| 9 | `p2` | `λ` | `Z` | c, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(p2, c, Z) ∋ (p2, Z): se lee c y no modifica la pila (el tope es Z). Queda (p2, λ, Z). En este paso hay otra configuración posible. No queda entrada y p2 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 10 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabbcc en L5-346](../../evidencias/practica6/jflap/L5-346/paso-aabbcc.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabbcc.tsv`](../../evidencias/practica6/jflap/L5-346/paso-aabbcc.tsv)

</details>

**Paso a paso de la cadena rechazada `aaabbc`.** Recorrido que más entrada consume (la exploración completa tiene 33 configuraciones y otros 9 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aaabbc` | `Z` | configuración inicial |
| 1 | `r0` | `aaabbc` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |
| 2 | `r0` | `aabbc` | `Z` | a, Z / Z: no modifica la pila (el tope es Z) |
| 3 | `r0` | `abbc` | `Z` | a, Z / Z: no modifica la pila (el tope es Z) |
| 4 | `r0` | `bbc` | `Z` | a, Z / Z: no modifica la pila (el tope es Z) |
| 5 | `r1` | `bbc` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |
| 6 | `r1` | `bc` | `BZ` | b, Z / BZ: apila B sobre Z |
| 7 | `r1` | `c` | `BBZ` | b, B / BB: apila B sobre B |
| 8 | `r2` | `c` | `BBZ` | λ, λ / λ: no modifica la pila |
| 9 | `r2` | `λ` | `BZ` | c, B / λ: desapila B |

Último paso: δ(r2, c, B) ∋ (r2, λ): se lee c y desapila B. Queda (r2, λ, BZ). No queda entrada, pero r2 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 9 pulsaciones de <i>Step</i>)</summary>

![Step by State de aaabbc en L5-346](../../evidencias/practica6/jflap/L5-346/paso-aaabbc.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aaabbc.tsv`](../../evidencias/practica6/jflap/L5-346/paso-aaabbc.tsv)

</details>

## L5-347 · Ejercicio 347

> Ídem para el conjunto de las cadenas con el doble de ceros que de unos.

**Lenguaje:** L = {w ∈ {0,1}* : |w|₀ = 2|w|₁}.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {C, U, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q2} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** La pila guarda la diferencia: una C por cada cero que aún no tiene su uno y una U por cada cero que falta. Un 1 vale por dos ceros: si hay ceros de sobra quita dos C (la segunda en q1, con λ; si solo había una, queda debiendo una U); si no, apila UU. Se acepta cuando la diferencia es cero (tope Z).

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | 0 | Z | CZ | q0 | apila C sobre Z |
| q0 | 0 | C | CC | q0 | apila C sobre C |
| q0 | 0 | U | λ | q0 | desapila U |
| q0 | 1 | Z | UUZ | q0 | apila UU sobre Z |
| q0 | 1 | U | UUU | q0 | apila UU sobre U |
| q0 | 1 | C | λ | q1 | desapila C |
| q1 | λ | C | λ | q0 | desapila C |
| q1 | λ | Z | UZ | q0 | apila U sobre Z |
| q0 | λ | Z | Z | q2 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-347.jff`](../../pila/practica6/L5-347.jff)

![L5-347 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-347/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `λ` | sí | Accept | acepta |
| `001` | sí | Accept | acepta |
| `010` | sí | Accept | acepta |
| `100` | sí | Accept | acepta |
| `001001` | sí | Accept | acepta |
| `100010` | sí | Accept | acepta |
| `0` | no | Reject | rechaza |
| `1` | no | Reject | rechaza |
| `01` | no | Reject | rechaza |
| `000` | no | Reject | rechaza |
| `0011` | no | Reject | rechaza |
| `0001` | no | Reject | rechaza |

![Multiple Run de L5-347](../../evidencias/practica6/jflap/L5-347/multiple.png)

**Paso a paso de la cadena aceptada `010`.** Recorrido que acepta (la exploración completa tiene 7 configuraciones y otros 1 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `010` | `Z` | configuración inicial |
| 1 | `q0` | `10` | `CZ` | 0, Z / CZ: apila C sobre Z |
| 2 | `q1` | `0` | `Z` | 1, C / λ: desapila C |
| 3 | `q0` | `0` | `UZ` | λ, Z / UZ: apila U sobre Z |
| 4 | `q0` | `λ` | `Z` | 0, U / λ: desapila U |
| 5 | `q2` | `λ` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q0, λ, Z) ∋ (q2, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q2, λ, Z). No queda entrada y q2 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de 010 en L5-347](../../evidencias/practica6/jflap/L5-347/paso-010.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-010.tsv`](../../evidencias/practica6/jflap/L5-347/paso-010.tsv)

</details>

**Paso a paso de la cadena rechazada `0011`.** Recorrido que más entrada consume (la exploración completa tiene 8 configuraciones y otros 2 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `0011` | `Z` | configuración inicial |
| 1 | `q0` | `011` | `CZ` | 0, Z / CZ: apila C sobre Z |
| 2 | `q0` | `11` | `CCZ` | 0, C / CC: apila C sobre C |
| 3 | `q1` | `1` | `CZ` | 1, C / λ: desapila C |
| 4 | `q0` | `1` | `Z` | λ, C / λ: desapila C |
| 5 | `q0` | `λ` | `UUZ` | 1, Z / UUZ: apila UU sobre Z |

Último paso: δ(q0, 1, Z) ∋ (q0, UUZ): se lee 1 y apila UU sobre Z. Queda (q0, λ, UUZ). En este paso hay otra configuración posible. No queda entrada, pero q0 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0011 en L5-347](../../evidencias/practica6/jflap/L5-347/paso-0011.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0011.tsv`](../../evidencias/practica6/jflap/L5-347/paso-0011.tsv)

</details>

## L5-348 · Ejercicio 348

> Ídem para el lenguaje de las cadenas ω ∈ {0, 1}* tales que en todo prefijo πₖ de ω el número de ceros es mayor o igual al número de unos.

**Lenguaje:** L = {w ∈ {0,1}* : en todo prefijo de w hay al menos tantos ceros como unos}.

| Componente | Valor |
|---|---|
| Estados Q | {q0} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q0} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | determinista |

**Diseño.** Un solo estado, que es inicial y final. Cada 0 apila una A y cada 1 desapila una: las A son los ceros de ventaja del prefijo leído. Si llega un 1 sin ventaja (tope Z) no hay transición y la cadena no termina de leerse.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | 0 | Z | AZ | q0 | apila A sobre Z |
| q0 | 0 | A | AA | q0 | apila A sobre A |
| q0 | 1 | A | λ | q0 | desapila A |

Archivo: [`pila/practica6/L5-348.jff`](../../pila/practica6/L5-348.jff)

![L5-348 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-348/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `λ` | sí | Accept | acepta |
| `0` | sí | Accept | acepta |
| `01` | sí | Accept | acepta |
| `001` | sí | Accept | acepta |
| `0011` | sí | Accept | acepta |
| `0101` | sí | Accept | acepta |
| `1` | no | Reject | rechaza |
| `10` | no | Reject | rechaza |
| `011` | no | Reject | rechaza |
| `0110` | no | Reject | rechaza |
| `01101` | no | Reject | rechaza |

![Multiple Run de L5-348](../../evidencias/practica6/jflap/L5-348/multiple.png)

**Paso a paso de la cadena aceptada `0101`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `0101` | `Z` | configuración inicial |
| 1 | `q0` | `101` | `AZ` | 0, Z / AZ: apila A sobre Z |
| 2 | `q0` | `01` | `Z` | 1, A / λ: desapila A |
| 3 | `q0` | `1` | `AZ` | 0, Z / AZ: apila A sobre Z |
| 4 | `q0` | `λ` | `Z` | 1, A / λ: desapila A |

Último paso: δ(q0, 1, A) ∋ (q0, λ): se lee 1 y desapila A. Queda (q0, λ, Z). No queda entrada y q0 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0101 en L5-348](../../evidencias/practica6/jflap/L5-348/paso-0101.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0101.tsv`](../../evidencias/practica6/jflap/L5-348/paso-0101.tsv)

</details>

**Paso a paso de la cadena rechazada `011`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `011` | `Z` | configuración inicial |
| 1 | `q0` | `11` | `AZ` | 0, Z / AZ: apila A sobre Z |
| 2 | `q0` | `1` | `Z` | 1, A / λ: desapila A |

Último paso: δ(q0, 1, A) ∋ (q0, λ): se lee 1 y desapila A. Queda (q0, 1, Z). No hay transición aplicable en q0 con entrada 1 y tope Z: este recorrido se atasca; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 2 pulsaciones de <i>Step</i>)</summary>

![Step by State de 011 en L5-348](../../evidencias/practica6/jflap/L5-348/paso-011.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-011.tsv`](../../evidencias/practica6/jflap/L5-348/paso-011.tsv)

</details>

## L5-349 · Ejercicio 349

> Ídem para L = {aⁿbᵐcⁿ⁺ᵐ : n, m ∈ ℕ}.

**Lenguaje:** L = {aⁿbᵐcⁿ⁺ᵐ : n, m ≥ 0}.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q3} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** Cada a y cada b apilan una A; cada c desapila una. Los cambios de bloque (de las a a las b y de las b a las c) son transiciones λ que no tocan la pila.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | λ | A | q0 | apila A |
| q0 | λ | λ | λ | q1 | no modifica la pila |
| q1 | b | λ | A | q1 | apila A |
| q1 | λ | λ | λ | q2 | no modifica la pila |
| q2 | c | A | λ | q2 | desapila A |
| q2 | λ | Z | Z | q3 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-349.jff`](../../pila/practica6/L5-349.jff)

![L5-349 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-349/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `λ` | sí | Accept | acepta |
| `ac` | sí | Accept | acepta |
| `bc` | sí | Accept | acepta |
| `abcc` | sí | Accept | acepta |
| `bbcc` | sí | Accept | acepta |
| `aabccc` | sí | Accept | acepta |
| `a` | no | Reject | rechaza |
| `cc` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `abc` | no | Reject | rechaza |
| `acb` | no | Reject | rechaza |
| `abccc` | no | Reject | rechaza |

![Multiple Run de L5-349](../../evidencias/practica6/jflap/L5-349/multiple.png)

**Paso a paso de la cadena aceptada `abcc`.** Recorrido que acepta (la exploración completa tiene 12 configuraciones y otros 2 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `abcc` | `Z` | configuración inicial |
| 1 | `q0` | `bcc` | `AZ` | a, λ / A: apila A |
| 2 | `q1` | `bcc` | `AZ` | λ, λ / λ: no modifica la pila |
| 3 | `q1` | `cc` | `AAZ` | b, λ / A: apila A |
| 4 | `q2` | `cc` | `AAZ` | λ, λ / λ: no modifica la pila |
| 5 | `q2` | `c` | `AZ` | c, A / λ: desapila A |
| 6 | `q2` | `λ` | `Z` | c, A / λ: desapila A |
| 7 | `q3` | `λ` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q2, λ, Z) ∋ (q3, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q3, λ, Z). No queda entrada y q3 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 7 pulsaciones de <i>Step</i>)</summary>

![Step by State de abcc en L5-349](../../evidencias/practica6/jflap/L5-349/paso-abcc.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-abcc.tsv`](../../evidencias/practica6/jflap/L5-349/paso-abcc.tsv)

</details>

**Paso a paso de la cadena rechazada `abc`.** Recorrido que más entrada consume (la exploración completa tiene 10 configuraciones y otros 2 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `abc` | `Z` | configuración inicial |
| 1 | `q0` | `bc` | `AZ` | a, λ / A: apila A |
| 2 | `q1` | `bc` | `AZ` | λ, λ / λ: no modifica la pila |
| 3 | `q1` | `c` | `AAZ` | b, λ / A: apila A |
| 4 | `q2` | `c` | `AAZ` | λ, λ / λ: no modifica la pila |
| 5 | `q2` | `λ` | `AZ` | c, A / λ: desapila A |

Último paso: δ(q2, c, A) ∋ (q2, λ): se lee c y desapila A. Queda (q2, λ, AZ). No queda entrada, pero q2 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de abc en L5-349](../../evidencias/practica6/jflap/L5-349/paso-abc.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-abc.tsv`](../../evidencias/practica6/jflap/L5-349/paso-abc.tsv)

</details>

## L5-350 · Ejercicio 350

> Ídem para L = {ω₁ω₂ : ω₁ ≠ ω₂′}, donde ω₂′ es la palabra ω₂ leída al revés.

**Lenguaje:** L = {ω₁ω₂ : |ω₁| = |ω₂|, ω₁ ≠ ω₂ᴿ} sobre {a, b}.

Leído al pie de la letra, toda cadena no vacía pertenece al lenguaje (basta tomar ω₂ = λ, y entonces ω₁ ≠ λ = ω₂′), y eso lo reconoce un autómata finito. Se resuelve la lectura que sí necesita pila, la complementaria del lenguaje {xx′} del ejercicio 325: las dos partes miden lo mismo, es decir, las cadenas de longitud par que no son palíndromos. Alfabeto {a, b}, como en el 325.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, B, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q3} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** No determinista: q0 apila la primera mitad y adivina con λ dónde termina. q1 compara la segunda mitad con la pila mientras coinciden; la primera diferencia lleva a q2, que ya solo descuenta. Se llega a q3 si hubo al menos una diferencia y las dos mitades miden lo mismo.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | λ | A | q0 | apila A |
| q0 | b | λ | B | q0 | apila B |
| q0 | λ | λ | λ | q1 | no modifica la pila |
| q1 | a | A | λ | q1 | desapila A |
| q1 | b | B | λ | q1 | desapila B |
| q1 | a | B | λ | q2 | desapila B |
| q1 | b | A | λ | q2 | desapila A |
| q2 | a | A | λ | q2 | desapila A |
| q2 | a | B | λ | q2 | desapila B |
| q2 | b | A | λ | q2 | desapila A |
| q2 | b | B | λ | q2 | desapila B |
| q2 | λ | Z | Z | q3 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-350.jff`](../../pila/practica6/L5-350.jff)

![L5-350 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-350/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `ab` | sí | Accept | acepta |
| `ba` | sí | Accept | acepta |
| `aaab` | sí | Accept | acepta |
| `abab` | sí | Accept | acepta |
| `bbab` | sí | Accept | acepta |
| `aababb` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `a` | no | Reject | rechaza |
| `aa` | no | Reject | rechaza |
| `bb` | no | Reject | rechaza |
| `aba` | no | Reject | rechaza |
| `abba` | no | Reject | rechaza |
| `baab` | no | Reject | rechaza |

![Multiple Run de L5-350](../../evidencias/practica6/jflap/L5-350/multiple.png)

**Paso a paso de la cadena aceptada `abab`.** Recorrido que acepta (la exploración completa tiene 16 configuraciones y otros 4 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `abab` | `Z` | configuración inicial |
| 1 | `q0` | `bab` | `AZ` | a, λ / A: apila A |
| 2 | `q0` | `ab` | `BAZ` | b, λ / B: apila B |
| 3 | `q1` | `ab` | `BAZ` | λ, λ / λ: no modifica la pila |
| 4 | `q2` | `b` | `AZ` | a, B / λ: desapila B |
| 5 | `q2` | `λ` | `Z` | b, A / λ: desapila A |
| 6 | `q3` | `λ` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q2, λ, Z) ∋ (q3, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q3, λ, Z). No queda entrada y q3 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 6 pulsaciones de <i>Step</i>)</summary>

![Step by State de abab en L5-350](../../evidencias/practica6/jflap/L5-350/paso-abab.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-abab.tsv`](../../evidencias/practica6/jflap/L5-350/paso-abab.tsv)

</details>

**Paso a paso de la cadena rechazada `abba`.** Recorrido que más entrada consume (la exploración completa tiene 15 configuraciones y otros 4 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `abba` | `Z` | configuración inicial |
| 1 | `q0` | `bba` | `AZ` | a, λ / A: apila A |
| 2 | `q0` | `ba` | `BAZ` | b, λ / B: apila B |
| 3 | `q0` | `a` | `BBAZ` | b, λ / B: apila B |
| 4 | `q0` | `λ` | `ABBAZ` | a, λ / A: apila A |
| 5 | `q1` | `λ` | `ABBAZ` | λ, λ / λ: no modifica la pila |

Último paso: δ(q0, λ, λ) ∋ (q1, λ): transición λ (no se consume entrada) y no modifica la pila. Queda (q1, λ, ABBAZ). En este paso hay otras 2 configuraciones posibles. No queda entrada, pero q1 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de abba en L5-350](../../evidencias/practica6/jflap/L5-350/paso-abba.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-abba.tsv`](../../evidencias/practica6/jflap/L5-350/paso-abba.tsv)

</details>

## L5-351 · Ejercicio 351

> Ídem para L = {ab(ab)ⁿb(ba)ⁿ : n ∈ ℕ}.

**Lenguaje:** L = {ab(ab)ⁿb(ba)ⁿ : n ≥ 0}.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3, q4, q5, q6} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q6} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | determinista |

**Diseño.** q0 y q1 leen el prefijo ab. El ciclo q2–q3 lee cada ab y apila una A; la b central lleva a q4, y el ciclo q4–q5 lee cada ba y desapila una A.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | Z | q1 | no modifica la pila (el tope es Z) |
| q1 | b | Z | Z | q2 | no modifica la pila (el tope es Z) |
| q2 | a | λ | A | q3 | apila A |
| q3 | b | λ | λ | q2 | no modifica la pila |
| q2 | b | λ | λ | q4 | no modifica la pila |
| q4 | b | A | λ | q5 | desapila A |
| q5 | a | λ | λ | q4 | no modifica la pila |
| q4 | λ | Z | Z | q6 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-351.jff`](../../pila/practica6/L5-351.jff)

![L5-351 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-351/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `abb` | sí | Accept | acepta |
| `ababbba` | sí | Accept | acepta |
| `abababbbaba` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `abbb` | no | Reject | rechaza |
| `ababb` | no | Reject | rechaza |
| `abbba` | no | Reject | rechaza |
| `ababbbaba` | no | Reject | rechaza |

![Multiple Run de L5-351](../../evidencias/practica6/jflap/L5-351/multiple.png)

**Paso a paso de la cadena aceptada `ababbba`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `ababbba` | `Z` | configuración inicial |
| 1 | `q1` | `babbba` | `Z` | a, Z / Z: no modifica la pila (el tope es Z) |
| 2 | `q2` | `abbba` | `Z` | b, Z / Z: no modifica la pila (el tope es Z) |
| 3 | `q3` | `bbba` | `AZ` | a, λ / A: apila A |
| 4 | `q2` | `bba` | `AZ` | b, λ / λ: no modifica la pila |
| 5 | `q4` | `ba` | `AZ` | b, λ / λ: no modifica la pila |
| 6 | `q5` | `a` | `Z` | b, A / λ: desapila A |
| 7 | `q4` | `λ` | `Z` | a, λ / λ: no modifica la pila |
| 8 | `q6` | `λ` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q4, λ, Z) ∋ (q6, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q6, λ, Z). No queda entrada y q6 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 8 pulsaciones de <i>Step</i>)</summary>

![Step by State de ababbba en L5-351](../../evidencias/practica6/jflap/L5-351/paso-ababbba.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-ababbba.tsv`](../../evidencias/practica6/jflap/L5-351/paso-ababbba.tsv)

</details>

**Paso a paso de la cadena rechazada `ababb`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `ababb` | `Z` | configuración inicial |
| 1 | `q1` | `babb` | `Z` | a, Z / Z: no modifica la pila (el tope es Z) |
| 2 | `q2` | `abb` | `Z` | b, Z / Z: no modifica la pila (el tope es Z) |
| 3 | `q3` | `bb` | `AZ` | a, λ / A: apila A |
| 4 | `q2` | `b` | `AZ` | b, λ / λ: no modifica la pila |
| 5 | `q4` | `λ` | `AZ` | b, λ / λ: no modifica la pila |

Último paso: δ(q2, b, λ) ∋ (q4, λ): se lee b y no modifica la pila. Queda (q4, λ, AZ). No queda entrada, pero q4 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de ababb en L5-351](../../evidencias/practica6/jflap/L5-351/paso-ababb.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-ababb.tsv`](../../evidencias/practica6/jflap/L5-351/paso-ababb.tsv)

</details>

## L5-355 · Ejercicio 355

> Dibuja el diagrama de un autómata con pila R tal que L = L(R) y encuentra las descripciones instantáneas de P = (Q, Σ, Γ, δ, α₀, ∅), con Σ = {0, 1}, Γ = {0, 1, α₀}, para ω = 1011 (Figura 1).

**Lenguaje:** Autómata P de la Figura 1 (un estado, acepta por pila vacía).

Con ω = 1011 la entrada se termina con un 1 en la pila: la pila no queda vacía y P rechaza.

| Componente | Valor |
|---|---|
| Estados Q | {A} |
| Estado inicial | A |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {0, 1, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | ∅ |
| Criterio de aceptación | por pila vacía (*Accept by Empty Stack* en JFLAP) |
| Determinismo | determinista |

**Diseño.** Es el autómata del enunciado, con Z en el lugar de α₀ (en JFLAP el símbolo inicial de la pila siempre es Z). El primer símbolo cambia Z por dos copias suyas; después, un símbolo igual al tope lo desapila y uno distinto lo sustituye.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| A | 0 | Z | 00 | A | sustituye Z por 00 |
| A | 1 | Z | 11 | A | sustituye Z por 11 |
| A | 0 | 0 | λ | A | desapila 0 |
| A | 0 | 1 | 0 | A | sustituye 1 por 0 |
| A | 1 | 0 | 1 | A | sustituye 0 por 1 |
| A | 1 | 1 | λ | A | desapila 1 |

Archivo: [`pila/practica6/L5-355.jff`](../../pila/practica6/L5-355.jff)

![L5-355 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-355/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `000` | sí | Accept | acepta |
| `111` | sí | Accept | acepta |
| `01000` | sí | Accept | acepta |
| `10111` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `0` | no | Reject | rechaza |
| `00` | no | Reject | rechaza |
| `0101` | no | Reject | rechaza |
| `1011` | no | Reject | rechaza |

![Multiple Run de L5-355](../../evidencias/practica6/jflap/L5-355/multiple.png)

**Paso a paso de la cadena aceptada `10111`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `A` | `10111` | `Z` | configuración inicial |
| 1 | `A` | `0111` | `11` | 1, Z / 11: sustituye Z por 11 |
| 2 | `A` | `111` | `01` | 0, 1 / 0: sustituye 1 por 0 |
| 3 | `A` | `11` | `11` | 1, 0 / 1: sustituye 0 por 1 |
| 4 | `A` | `1` | `1` | 1, 1 / λ: desapila 1 |
| 5 | `A` | `λ` | `λ` | 1, 1 / λ: desapila 1 |

Último paso: δ(A, 1, 1) ∋ (A, λ): se lee 1 y desapila 1. Queda (A, λ, λ). No queda entrada y la pila quedó vacía: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de 10111 en L5-355](../../evidencias/practica6/jflap/L5-355/paso-10111.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-10111.tsv`](../../evidencias/practica6/jflap/L5-355/paso-10111.tsv)

</details>

**Paso a paso de la cadena rechazada `1011`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `A` | `1011` | `Z` | configuración inicial |
| 1 | `A` | `011` | `11` | 1, Z / 11: sustituye Z por 11 |
| 2 | `A` | `11` | `01` | 0, 1 / 0: sustituye 1 por 0 |
| 3 | `A` | `1` | `11` | 1, 0 / 1: sustituye 0 por 1 |
| 4 | `A` | `λ` | `1` | 1, 1 / λ: desapila 1 |

Último paso: δ(A, 1, 1) ∋ (A, λ): se lee 1 y desapila 1. Queda (A, λ, 1). No queda entrada, pero la pila no está vacía (1); ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de 1011 en L5-355](../../evidencias/practica6/jflap/L5-355/paso-1011.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-1011.tsv`](../../evidencias/practica6/jflap/L5-355/paso-1011.tsv)

</details>

## L5-355-R · Ejercicio 355 (autómata R)

**Lenguaje:** Autómata R con L(R) = L(P), por estado final.

| Componente | Valor |
|---|---|
| Estados Q | {i, A, f} |
| Estado inicial | i |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {0, 1, X, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {f} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | determinista |

**Diseño.** Se obtiene de P con la construcción usual: el estado inicial nuevo i coloca el fondo X debajo de Z, y cuando P vacía su pila queda X en el tope y se pasa con λ al estado final f.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| i | λ | Z | ZX | A | sustituye Z por ZX |
| A | 0 | Z | 00 | A | sustituye Z por 00 |
| A | 1 | Z | 11 | A | sustituye Z por 11 |
| A | 0 | 0 | λ | A | desapila 0 |
| A | 0 | 1 | 0 | A | sustituye 1 por 0 |
| A | 1 | 0 | 1 | A | sustituye 0 por 1 |
| A | 1 | 1 | λ | A | desapila 1 |
| A | λ | X | X | f | no modifica la pila (el tope es X) |

Archivo: [`pila/practica6/L5-355-R.jff`](../../pila/practica6/L5-355-R.jff)

![L5-355-R en el editor de JFLAP](../../evidencias/practica6/jflap/L5-355-R/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `000` | sí | Accept | acepta |
| `111` | sí | Accept | acepta |
| `01000` | sí | Accept | acepta |
| `10111` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `0` | no | Reject | rechaza |
| `00` | no | Reject | rechaza |
| `0101` | no | Reject | rechaza |
| `1011` | no | Reject | rechaza |

![Multiple Run de L5-355-R](../../evidencias/practica6/jflap/L5-355-R/multiple.png)

**Paso a paso de la cadena aceptada `10111`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `i` | `10111` | `Z` | configuración inicial |
| 1 | `A` | `10111` | `ZX` | λ, Z / ZX: sustituye Z por ZX |
| 2 | `A` | `0111` | `11X` | 1, Z / 11: sustituye Z por 11 |
| 3 | `A` | `111` | `01X` | 0, 1 / 0: sustituye 1 por 0 |
| 4 | `A` | `11` | `11X` | 1, 0 / 1: sustituye 0 por 1 |
| 5 | `A` | `1` | `1X` | 1, 1 / λ: desapila 1 |
| 6 | `A` | `λ` | `X` | 1, 1 / λ: desapila 1 |
| 7 | `f` | `λ` | `X` | λ, X / X: no modifica la pila (el tope es X) |

Último paso: δ(A, λ, X) ∋ (f, X): transición λ (no se consume entrada) y no modifica la pila (el tope es X). Queda (f, λ, X). No queda entrada y f es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 7 pulsaciones de <i>Step</i>)</summary>

![Step by State de 10111 en L5-355-R](../../evidencias/practica6/jflap/L5-355-R/paso-10111.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-10111.tsv`](../../evidencias/practica6/jflap/L5-355-R/paso-10111.tsv)

</details>

**Paso a paso de la cadena rechazada `1011`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `i` | `1011` | `Z` | configuración inicial |
| 1 | `A` | `1011` | `ZX` | λ, Z / ZX: sustituye Z por ZX |
| 2 | `A` | `011` | `11X` | 1, Z / 11: sustituye Z por 11 |
| 3 | `A` | `11` | `01X` | 0, 1 / 0: sustituye 1 por 0 |
| 4 | `A` | `1` | `11X` | 1, 0 / 1: sustituye 0 por 1 |
| 5 | `A` | `λ` | `1X` | 1, 1 / λ: desapila 1 |

Último paso: δ(A, 1, 1) ∋ (A, λ): se lee 1 y desapila 1. Queda (A, λ, 1X). No queda entrada, pero A no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de 1011 en L5-355-R](../../evidencias/practica6/jflap/L5-355-R/paso-1011.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-1011.tsv`](../../evidencias/practica6/jflap/L5-355-R/paso-1011.tsv)

</details>

## L5-356 · Ejercicio 356

> Lo mismo para el autómata de la Figura 2 y ω = 0010001.

**Lenguaje:** Autómata P de la Figura 2 (dos estados, acepta por pila vacía).

El autómata no es determinista (en A, con 0 en la entrada y 0 en el tope, se puede desapilar o sustituir por 11). Con ω = 0010001 hay un recorrido que vacía la pila justo al terminar la entrada, así que P acepta.

| Componente | Valor |
|---|---|
| Estados Q | {A, B} |
| Estado inicial | A |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {0, 1, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | ∅ |
| Criterio de aceptación | por pila vacía (*Accept by Empty Stack* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** Es el autómata del enunciado, con Z en el lugar de α₀. Las etiquetas se leyeron de la Figura 2 así: sobre A, las cinco de su columna; de A a B, «1, 1/00» y «0, 1/λ»; sobre B, «1, 1/11» y «0, 0/1»; de B a A, «0, 0/00» y «0, 1/λ».

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| A | 0 | Z | 0 | A | sustituye Z por 0 |
| A | 1 | Z | 1 | A | sustituye Z por 1 |
| A | 0 | 0 | λ | A | desapila 0 |
| A | 0 | 0 | 11 | A | sustituye 0 por 11 |
| A | 1 | 1 | λ | A | desapila 1 |
| A | 1 | 1 | 00 | B | sustituye 1 por 00 |
| A | 0 | 1 | λ | B | desapila 1 |
| B | 1 | 1 | 11 | B | apila 1 sobre 1 |
| B | 0 | 0 | 1 | B | sustituye 0 por 1 |
| B | 0 | 0 | 00 | A | apila 0 sobre 0 |
| B | 0 | 1 | λ | A | desapila 1 |

Archivo: [`pila/practica6/L5-356.jff`](../../pila/practica6/L5-356.jff)

![L5-356 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-356/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `00` | sí | Accept | acepta |
| `10` | sí | Accept | acepta |
| `11` | sí | Accept | acepta |
| `0000` | sí | Accept | acepta |
| `0010` | sí | Accept | acepta |
| `0010001` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `0` | no | Reject | rechaza |
| `01` | no | Reject | rechaza |
| `111` | no | Reject | rechaza |
| `0100` | no | Reject | rechaza |
| `00110` | no | Reject | rechaza |

![Multiple Run de L5-356](../../evidencias/practica6/jflap/L5-356/multiple.png)

**Paso a paso de la cadena aceptada `0010001`.** Recorrido que acepta (la exploración completa tiene 24 configuraciones y otros 9 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `A` | `0010001` | `Z` | configuración inicial |
| 1 | `A` | `010001` | `0` | 0, Z / 0: sustituye Z por 0 |
| 2 | `A` | `10001` | `11` | 0, 0 / 11: sustituye 0 por 11 |
| 3 | `B` | `0001` | `001` | 1, 1 / 00: sustituye 1 por 00 |
| 4 | `B` | `001` | `101` | 0, 0 / 1: sustituye 0 por 1 |
| 5 | `A` | `01` | `01` | 0, 1 / λ: desapila 1 |
| 6 | `A` | `1` | `1` | 0, 0 / λ: desapila 0 |
| 7 | `A` | `λ` | `λ` | 1, 1 / λ: desapila 1 |

Último paso: δ(A, 1, 1) ∋ (A, λ): se lee 1 y desapila 1. Queda (A, λ, λ). En este paso hay otras 6 configuraciones posibles. No queda entrada y la pila quedó vacía: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 7 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0010001 en L5-356](../../evidencias/practica6/jflap/L5-356/paso-0010001.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0010001.tsv`](../../evidencias/practica6/jflap/L5-356/paso-0010001.tsv)

</details>

**Paso a paso de la cadena rechazada `0100`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `A` | `0100` | `Z` | configuración inicial |
| 1 | `A` | `100` | `0` | 0, Z / 0: sustituye Z por 0 |

Último paso: δ(A, 0, Z) ∋ (A, 0): se lee 0 y sustituye Z por 0. Queda (A, 100, 0). No hay transición aplicable en A con entrada 100 y tope 0: este recorrido se atasca; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 1 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0100 en L5-356](../../evidencias/practica6/jflap/L5-356/paso-0100.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0100.tsv`](../../evidencias/practica6/jflap/L5-356/paso-0100.tsv)

</details>

## L5-356-R · Ejercicio 356 (autómata R)

**Lenguaje:** Autómata R con L(R) = L(P), por estado final.

| Componente | Valor |
|---|---|
| Estados Q | {i, A, B, f} |
| Estado inicial | i |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {0, 1, X, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {f} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** La misma construcción del 355 aplicada al autómata de la Figura 2.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| i | λ | Z | ZX | A | sustituye Z por ZX |
| A | 0 | Z | 0 | A | sustituye Z por 0 |
| A | 1 | Z | 1 | A | sustituye Z por 1 |
| A | 0 | 0 | λ | A | desapila 0 |
| A | 0 | 0 | 11 | A | sustituye 0 por 11 |
| A | 1 | 1 | λ | A | desapila 1 |
| A | 1 | 1 | 00 | B | sustituye 1 por 00 |
| A | 0 | 1 | λ | B | desapila 1 |
| B | 1 | 1 | 11 | B | apila 1 sobre 1 |
| B | 0 | 0 | 1 | B | sustituye 0 por 1 |
| B | 0 | 0 | 00 | A | apila 0 sobre 0 |
| B | 0 | 1 | λ | A | desapila 1 |
| A | λ | X | X | f | no modifica la pila (el tope es X) |
| B | λ | X | X | f | no modifica la pila (el tope es X) |

Archivo: [`pila/practica6/L5-356-R.jff`](../../pila/practica6/L5-356-R.jff)

![L5-356-R en el editor de JFLAP](../../evidencias/practica6/jflap/L5-356-R/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `00` | sí | Accept | acepta |
| `10` | sí | Accept | acepta |
| `11` | sí | Accept | acepta |
| `0000` | sí | Accept | acepta |
| `0010` | sí | Accept | acepta |
| `0010001` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `0` | no | Reject | rechaza |
| `01` | no | Reject | rechaza |
| `111` | no | Reject | rechaza |
| `0100` | no | Reject | rechaza |
| `00110` | no | Reject | rechaza |

![Multiple Run de L5-356-R](../../evidencias/practica6/jflap/L5-356-R/multiple.png)

**Paso a paso de la cadena aceptada `0010001`.** Recorrido que acepta (la exploración completa tiene 28 configuraciones y otros 9 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `i` | `0010001` | `Z` | configuración inicial |
| 1 | `A` | `0010001` | `ZX` | λ, Z / ZX: sustituye Z por ZX |
| 2 | `A` | `010001` | `0X` | 0, Z / 0: sustituye Z por 0 |
| 3 | `A` | `10001` | `11X` | 0, 0 / 11: sustituye 0 por 11 |
| 4 | `B` | `0001` | `001X` | 1, 1 / 00: sustituye 1 por 00 |
| 5 | `B` | `001` | `101X` | 0, 0 / 1: sustituye 0 por 1 |
| 6 | `A` | `01` | `01X` | 0, 1 / λ: desapila 1 |
| 7 | `A` | `1` | `1X` | 0, 0 / λ: desapila 0 |
| 8 | `A` | `λ` | `X` | 1, 1 / λ: desapila 1 |
| 9 | `f` | `λ` | `X` | λ, X / X: no modifica la pila (el tope es X) |

Último paso: δ(A, λ, X) ∋ (f, X): transición λ (no se consume entrada) y no modifica la pila (el tope es X). Queda (f, λ, X). No queda entrada y f es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 9 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0010001 en L5-356-R](../../evidencias/practica6/jflap/L5-356-R/paso-0010001.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0010001.tsv`](../../evidencias/practica6/jflap/L5-356-R/paso-0010001.tsv)

</details>

**Paso a paso de la cadena rechazada `0100`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `i` | `0100` | `Z` | configuración inicial |
| 1 | `A` | `0100` | `ZX` | λ, Z / ZX: sustituye Z por ZX |
| 2 | `A` | `100` | `0X` | 0, Z / 0: sustituye Z por 0 |

Último paso: δ(A, 0, Z) ∋ (A, 0): se lee 0 y sustituye Z por 0. Queda (A, 100, 0X). No hay transición aplicable en A con entrada 100 y tope 0: este recorrido se atasca; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 2 pulsaciones de <i>Step</i>)</summary>

![Step by State de 0100 en L5-356-R](../../evidencias/practica6/jflap/L5-356-R/paso-0100.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-0100.tsv`](../../evidencias/practica6/jflap/L5-356-R/paso-0100.tsv)

</details>

## L5-357 · Ejercicio 357

> Construya un autómata con pila que acepte L = {aⁿbᵐaⁿ : m, n ≥ 1} por pila vacía.

**Lenguaje:** L = {aⁿbᵐaⁿ : m, n ≥ 1}, por pila vacía.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | ∅ |
| Criterio de aceptación | por pila vacía (*Accept by Empty Stack* en JFLAP) |
| Determinismo | determinista |

**Diseño.** q0 apila una A por cada a; las b no tocan la pila (q1); en q2 cada a desapila una A. Cuando reaparece Z se desapila con λ y la pila queda vacía; si aún queda entrada, ya no hay transición posible.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | AZ | q0 | apila A sobre Z |
| q0 | a | A | AA | q0 | apila A sobre A |
| q0 | b | A | A | q1 | no modifica la pila (el tope es A) |
| q1 | b | A | A | q1 | no modifica la pila (el tope es A) |
| q1 | a | A | λ | q2 | desapila A |
| q2 | a | A | λ | q2 | desapila A |
| q2 | λ | Z | λ | q2 | desapila Z |

Archivo: [`pila/practica6/L5-357.jff`](../../pila/practica6/L5-357.jff)

![L5-357 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-357/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `aba` | sí | Accept | acepta |
| `abba` | sí | Accept | acepta |
| `aabaa` | sí | Accept | acepta |
| `aabbbaa` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `aa` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `abaa` | no | Reject | rechaza |
| `aaba` | no | Reject | rechaza |
| `abab` | no | Reject | rechaza |

![Multiple Run de L5-357](../../evidencias/practica6/jflap/L5-357/multiple.png)

**Paso a paso de la cadena aceptada `aabaa`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabaa` | `Z` | configuración inicial |
| 1 | `q0` | `abaa` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `baa` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `aa` | `AAZ` | b, A / A: no modifica la pila (el tope es A) |
| 4 | `q2` | `a` | `AZ` | a, A / λ: desapila A |
| 5 | `q2` | `λ` | `Z` | a, A / λ: desapila A |
| 6 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

Último paso: δ(q2, λ, Z) ∋ (q2, λ): transición λ (no se consume entrada) y desapila Z. Queda (q2, λ, λ). No queda entrada y la pila quedó vacía: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 6 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabaa en L5-357](../../evidencias/practica6/jflap/L5-357/paso-aabaa.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabaa.tsv`](../../evidencias/practica6/jflap/L5-357/paso-aabaa.tsv)

</details>

**Paso a paso de la cadena rechazada `aaba`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aaba` | `Z` | configuración inicial |
| 1 | `q0` | `aba` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `ba` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `a` | `AAZ` | b, A / A: no modifica la pila (el tope es A) |
| 4 | `q2` | `λ` | `AZ` | a, A / λ: desapila A |

Último paso: δ(q1, a, A) ∋ (q2, λ): se lee a y desapila A. Queda (q2, λ, AZ). No queda entrada, pero la pila no está vacía (AZ); ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de aaba en L5-357](../../evidencias/practica6/jflap/L5-357/paso-aaba.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aaba.tsv`](../../evidencias/practica6/jflap/L5-357/paso-aaba.tsv)

</details>

## L5-358 · Ejercicio 358

> Construya un PDA que acepte L = {aⁿb²ⁿ : n ≥ 1} por pila vacía.

**Lenguaje:** L = {aⁿb²ⁿ : n ≥ 1}, por pila vacía.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | ∅ |
| Criterio de aceptación | por pila vacía (*Accept by Empty Stack* en JFLAP) |
| Determinismo | determinista |

**Diseño.** Cada a apila dos A y cada b desapila una; al final se desapila Z con λ.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | AAZ | q0 | apila AA sobre Z |
| q0 | a | A | AAA | q0 | apila AA sobre A |
| q0 | b | A | λ | q1 | desapila A |
| q1 | b | A | λ | q1 | desapila A |
| q1 | λ | Z | λ | q1 | desapila Z |

Archivo: [`pila/practica6/L5-358.jff`](../../pila/practica6/L5-358.jff)

![L5-358 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-358/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `abb` | sí | Accept | acepta |
| `aabbbb` | sí | Accept | acepta |
| `aaabbbbbb` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `abbb` | no | Reject | rechaza |
| `aabb` | no | Reject | rechaza |
| `abbab` | no | Reject | rechaza |

![Multiple Run de L5-358](../../evidencias/practica6/jflap/L5-358/multiple.png)

**Paso a paso de la cadena aceptada `aabbbb`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabbbb` | `Z` | configuración inicial |
| 1 | `q0` | `abbbb` | `AAZ` | a, Z / AAZ: apila AA sobre Z |
| 2 | `q0` | `bbbb` | `AAAAZ` | a, A / AAA: apila AA sobre A |
| 3 | `q1` | `bbb` | `AAAZ` | b, A / λ: desapila A |
| 4 | `q1` | `bb` | `AAZ` | b, A / λ: desapila A |
| 5 | `q1` | `b` | `AZ` | b, A / λ: desapila A |
| 6 | `q1` | `λ` | `Z` | b, A / λ: desapila A |
| 7 | `q1` | `λ` | `λ` | λ, Z / λ: desapila Z |

Último paso: δ(q1, λ, Z) ∋ (q1, λ): transición λ (no se consume entrada) y desapila Z. Queda (q1, λ, λ). No queda entrada y la pila quedó vacía: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 7 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabbbb en L5-358](../../evidencias/practica6/jflap/L5-358/paso-aabbbb.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabbbb.tsv`](../../evidencias/practica6/jflap/L5-358/paso-aabbbb.tsv)

</details>

**Paso a paso de la cadena rechazada `aabb`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabb` | `Z` | configuración inicial |
| 1 | `q0` | `abb` | `AAZ` | a, Z / AAZ: apila AA sobre Z |
| 2 | `q0` | `bb` | `AAAAZ` | a, A / AAA: apila AA sobre A |
| 3 | `q1` | `b` | `AAAZ` | b, A / λ: desapila A |
| 4 | `q1` | `λ` | `AAZ` | b, A / λ: desapila A |

Último paso: δ(q1, b, A) ∋ (q1, λ): se lee b y desapila A. Queda (q1, λ, AAZ). No queda entrada, pero la pila no está vacía (AAZ); ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabb en L5-358](../../evidencias/practica6/jflap/L5-358/paso-aabb.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabb.tsv`](../../evidencias/practica6/jflap/L5-358/paso-aabb.tsv)

</details>

## L5-359 · Ejercicio 359

> Obtenga el PDA que acepte L = {aᵐbᵐcⁿ : m, n ≥ 1} por pila vacía.

**Lenguaje:** L = {aᵐbᵐcⁿ : m, n ≥ 1}, por pila vacía.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | ∅ |
| Criterio de aceptación | por pila vacía (*Accept by Empty Stack* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** Las a apilan, las b desapilan y las c solo se pueden leer con Z en el tope, es decir, cuando ya hubo tantas b como a. Después de al menos una c se desapila Z con λ hacia q3, que no tiene transiciones.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | AZ | q0 | apila A sobre Z |
| q0 | a | A | AA | q0 | apila A sobre A |
| q0 | b | A | λ | q1 | desapila A |
| q1 | b | A | λ | q1 | desapila A |
| q1 | c | Z | Z | q2 | no modifica la pila (el tope es Z) |
| q2 | c | Z | Z | q2 | no modifica la pila (el tope es Z) |
| q2 | λ | Z | λ | q3 | desapila Z |

Archivo: [`pila/practica6/L5-359.jff`](../../pila/practica6/L5-359.jff)

![L5-359 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-359/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `abc` | sí | Accept | acepta |
| `abcc` | sí | Accept | acepta |
| `aabbc` | sí | Accept | acepta |
| `aabbccc` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `ac` | no | Reject | rechaza |
| `aabc` | no | Reject | rechaza |
| `abbc` | no | Reject | rechaza |
| `abca` | no | Reject | rechaza |

![Multiple Run de L5-359](../../evidencias/practica6/jflap/L5-359/multiple.png)

**Paso a paso de la cadena aceptada `aabbc`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabbc` | `Z` | configuración inicial |
| 1 | `q0` | `abbc` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `bbc` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `bc` | `AZ` | b, A / λ: desapila A |
| 4 | `q1` | `c` | `Z` | b, A / λ: desapila A |
| 5 | `q2` | `λ` | `Z` | c, Z / Z: no modifica la pila (el tope es Z) |
| 6 | `q3` | `λ` | `λ` | λ, Z / λ: desapila Z |

Último paso: δ(q2, λ, Z) ∋ (q3, λ): transición λ (no se consume entrada) y desapila Z. Queda (q3, λ, λ). No queda entrada y la pila quedó vacía: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 6 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabbc en L5-359](../../evidencias/practica6/jflap/L5-359/paso-aabbc.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabbc.tsv`](../../evidencias/practica6/jflap/L5-359/paso-aabbc.tsv)

</details>

**Paso a paso de la cadena rechazada `aabc`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabc` | `Z` | configuración inicial |
| 1 | `q0` | `abc` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `bc` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `c` | `AZ` | b, A / λ: desapila A |

Último paso: δ(q0, b, A) ∋ (q1, λ): se lee b y desapila A. Queda (q1, c, AZ). No hay transición aplicable en q1 con entrada c y tope A: este recorrido se atasca; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 3 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabc en L5-359](../../evidencias/practica6/jflap/L5-359/paso-aabc.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabc.tsv`](../../evidencias/practica6/jflap/L5-359/paso-aabc.tsv)

</details>

## L5-360 · Ejercicio 360

> Construya un PDA que acepte L = {aⁿbᵐaⁿ : m, n ≥ 1} por estado final.

**Lenguaje:** L = {aⁿbᵐaⁿ : m, n ≥ 1}, por estado final.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2, q3} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q3} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | determinista |

**Diseño.** El mismo del 357, pero al reaparecer Z se pasa con λ al estado final q3 sin tocar la pila.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | AZ | q0 | apila A sobre Z |
| q0 | a | A | AA | q0 | apila A sobre A |
| q0 | b | A | A | q1 | no modifica la pila (el tope es A) |
| q1 | b | A | A | q1 | no modifica la pila (el tope es A) |
| q1 | a | A | λ | q2 | desapila A |
| q2 | a | A | λ | q2 | desapila A |
| q2 | λ | Z | Z | q3 | no modifica la pila (el tope es Z) |

Archivo: [`pila/practica6/L5-360.jff`](../../pila/practica6/L5-360.jff)

![L5-360 en el editor de JFLAP](../../evidencias/practica6/jflap/L5-360/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `aba` | sí | Accept | acepta |
| `abba` | sí | Accept | acepta |
| `aabaa` | sí | Accept | acepta |
| `aabbbaa` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `aa` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `abaa` | no | Reject | rechaza |
| `aaba` | no | Reject | rechaza |
| `abab` | no | Reject | rechaza |

![Multiple Run de L5-360](../../evidencias/practica6/jflap/L5-360/multiple.png)

**Paso a paso de la cadena aceptada `aabaa`.** Recorrido que acepta:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabaa` | `Z` | configuración inicial |
| 1 | `q0` | `abaa` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `baa` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `aa` | `AAZ` | b, A / A: no modifica la pila (el tope es A) |
| 4 | `q2` | `a` | `AZ` | a, A / λ: desapila A |
| 5 | `q2` | `λ` | `Z` | a, A / λ: desapila A |
| 6 | `q3` | `λ` | `Z` | λ, Z / Z: no modifica la pila (el tope es Z) |

Último paso: δ(q2, λ, Z) ∋ (q3, Z): transición λ (no se consume entrada) y no modifica la pila (el tope es Z). Queda (q3, λ, Z). No queda entrada y q3 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 6 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabaa en L5-360](../../evidencias/practica6/jflap/L5-360/paso-aabaa.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabaa.tsv`](../../evidencias/practica6/jflap/L5-360/paso-aabaa.tsv)

</details>

**Paso a paso de la cadena rechazada `aaba`.** Recorrido que más entrada consume:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aaba` | `Z` | configuración inicial |
| 1 | `q0` | `aba` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `ba` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `a` | `AAZ` | b, A / A: no modifica la pila (el tope es A) |
| 4 | `q2` | `λ` | `AZ` | a, A / λ: desapila A |

Último paso: δ(q1, a, A) ∋ (q2, λ): se lee a y desapila A. Queda (q2, λ, AZ). No queda entrada, pero q2 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de aaba en L5-360](../../evidencias/practica6/jflap/L5-360/paso-aaba.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aaba.tsv`](../../evidencias/practica6/jflap/L5-360/paso-aaba.tsv)

</details>

## L5-361b · Ejercicio 361 b

> Dado L = {aᵐbⁿ : n < m}, derive (a) una gramática independiente del contexto, (b) un PDA que acepte L por pila vacía y (c) un PDA que acepte L por estado final.

**Lenguaje:** L = {aᵐbⁿ : n < m}, por pila vacía.

**(a)** Gramática: S → aSb | aS | a. Cada aplicación de S → aSb añade una a y una b, y S → aS y S → a añaden solo a; como la derivación termina con S → a, siempre hay al menos una a más que b.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | ∅ |
| Criterio de aceptación | por pila vacía (*Accept by Empty Stack* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** Las a apilan y las b desapilan. Para vaciar la pila hay que pasar a q2 con λ desapilando una A: eso solo es posible si sobra al menos una a. En q2 se desapila el resto y al final Z.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | AZ | q0 | apila A sobre Z |
| q0 | a | A | AA | q0 | apila A sobre A |
| q0 | b | A | λ | q1 | desapila A |
| q1 | b | A | λ | q1 | desapila A |
| q0 | λ | A | λ | q2 | desapila A |
| q1 | λ | A | λ | q2 | desapila A |
| q2 | λ | A | λ | q2 | desapila A |
| q2 | λ | Z | λ | q2 | desapila Z |

Archivo: [`pila/practica6/L5-361b.jff`](../../pila/practica6/L5-361b.jff)

![L5-361b en el editor de JFLAP](../../evidencias/practica6/jflap/L5-361b/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `a` | sí | Accept | acepta |
| `aa` | sí | Accept | acepta |
| `aab` | sí | Accept | acepta |
| `aaabb` | sí | Accept | acepta |
| `aaab` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `b` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `abb` | no | Reject | rechaza |
| `aabb` | no | Reject | rechaza |
| `aaba` | no | Reject | rechaza |

![Multiple Run de L5-361b](../../evidencias/practica6/jflap/L5-361b/multiple.png)

**Paso a paso de la cadena aceptada `aab`.** Recorrido que acepta (la exploración completa tiene 11 configuraciones y otros 2 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aab` | `Z` | configuración inicial |
| 1 | `q0` | `ab` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `b` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `λ` | `AZ` | b, A / λ: desapila A |
| 4 | `q2` | `λ` | `Z` | λ, A / λ: desapila A |
| 5 | `q2` | `λ` | `λ` | λ, Z / λ: desapila Z |

Último paso: δ(q2, λ, Z) ∋ (q2, λ): transición λ (no se consume entrada) y desapila Z. Queda (q2, λ, λ). En este paso hay otra configuración posible. No queda entrada y la pila quedó vacía: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de aab en L5-361b](../../evidencias/practica6/jflap/L5-361b/paso-aab.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aab.tsv`](../../evidencias/practica6/jflap/L5-361b/paso-aab.tsv)

</details>

**Paso a paso de la cadena rechazada `aabb`.** Recorrido que más entrada consume (la exploración completa tiene 12 configuraciones y otros 3 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabb` | `Z` | configuración inicial |
| 1 | `q0` | `abb` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `bb` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `b` | `AZ` | b, A / λ: desapila A |
| 4 | `q1` | `λ` | `Z` | b, A / λ: desapila A |

Último paso: δ(q1, b, A) ∋ (q1, λ): se lee b y desapila A. Queda (q1, λ, Z). En este paso hay otras 2 configuraciones posibles. No queda entrada, pero la pila no está vacía (Z); ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 5 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabb en L5-361b](../../evidencias/practica6/jflap/L5-361b/paso-aabb.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabb.tsv`](../../evidencias/practica6/jflap/L5-361b/paso-aabb.tsv)

</details>

## L5-361c · Ejercicio 361 c

**Lenguaje:** L = {aᵐbⁿ : n < m}, por estado final.

| Componente | Valor |
|---|---|
| Estados Q | {q0, q1, q2} |
| Estado inicial | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {A, Z} |
| Símbolo inicial de la pila | Z |
| Estados finales F | {q2} |
| Criterio de aceptación | por estado final (*Accept by Final State* en JFLAP) |
| Determinismo | no determinista |

**Diseño.** Igual que el anterior, pero basta comprobar que el tope es una A (sobra una a) para pasar con λ al estado final q2.

| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | AZ | q0 | apila A sobre Z |
| q0 | a | A | AA | q0 | apila A sobre A |
| q0 | b | A | λ | q1 | desapila A |
| q1 | b | A | λ | q1 | desapila A |
| q0 | λ | A | A | q2 | no modifica la pila (el tope es A) |
| q1 | λ | A | A | q2 | no modifica la pila (el tope es A) |

Archivo: [`pila/practica6/L5-361c.jff`](../../pila/practica6/L5-361c.jff)

![L5-361c en el editor de JFLAP](../../evidencias/practica6/jflap/L5-361c/diagrama.png)

**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):

| Cadena | ¿Pertenece? | JFLAP | Software |
|---|---|---|---|
| `a` | sí | Accept | acepta |
| `aa` | sí | Accept | acepta |
| `aab` | sí | Accept | acepta |
| `aaabb` | sí | Accept | acepta |
| `aaab` | sí | Accept | acepta |
| `λ` | no | Reject | rechaza |
| `b` | no | Reject | rechaza |
| `ab` | no | Reject | rechaza |
| `ba` | no | Reject | rechaza |
| `abb` | no | Reject | rechaza |
| `aabb` | no | Reject | rechaza |
| `aaba` | no | Reject | rechaza |

![Multiple Run de L5-361c](../../evidencias/practica6/jflap/L5-361c/multiple.png)

**Paso a paso de la cadena aceptada `aab`.** Recorrido que acepta (la exploración completa tiene 7 configuraciones y otros 2 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aab` | `Z` | configuración inicial |
| 1 | `q0` | `ab` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `b` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `λ` | `AZ` | b, A / λ: desapila A |
| 4 | `q2` | `λ` | `AZ` | λ, A / A: no modifica la pila (el tope es A) |

Último paso: δ(q1, λ, A) ∋ (q2, A): transición λ (no se consume entrada) y no modifica la pila (el tope es A). Queda (q2, λ, AZ). No queda entrada y q2 es estado de aceptación: se acepta.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de aab en L5-361c](../../evidencias/practica6/jflap/L5-361c/paso-aab.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aab.tsv`](../../evidencias/practica6/jflap/L5-361c/paso-aab.tsv)

</details>

**Paso a paso de la cadena rechazada `aabb`.** Recorrido que más entrada consume (la exploración completa tiene 8 configuraciones y otros 3 recorridos terminan en otras configuraciones):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición y operación |
|---|---|---|---|---|
| 0 | `q0` | `aabb` | `Z` | configuración inicial |
| 1 | `q0` | `abb` | `AZ` | a, Z / AZ: apila A sobre Z |
| 2 | `q0` | `bb` | `AAZ` | a, A / AA: apila A sobre A |
| 3 | `q1` | `b` | `AZ` | b, A / λ: desapila A |
| 4 | `q1` | `λ` | `Z` | b, A / λ: desapila A |

Último paso: δ(q1, b, A) ∋ (q1, λ): se lee b y desapila A. Queda (q1, λ, Z). En este paso hay otra configuración posible. No queda entrada, pero q1 no es estado de aceptación; ningún otro recorrido acepta: se rechaza.

<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, 4 pulsaciones de <i>Step</i>)</summary>

![Step by State de aabb en L5-361c](../../evidencias/practica6/jflap/L5-361c/paso-aabb.png)

Configuraciones de cada paso, leídas de la ventana: [`paso-aabb.tsv`](../../evidencias/practica6/jflap/L5-361c/paso-aabb.tsv)

</details>
