# Práctica 6 · Ejercicio 2. Simulación de autómatas de pila en el software interactivo

[← Volver al índice](../../README.md)

El software es el de las prácticas anteriores con una pestaña más, **10. Autómata de pila**. Como en la
Práctica 5, lo que se decide está separado de lo que se pinta:

| Archivo | Qué contiene | ¿Importa Flet? |
|---|---|---|
| [`src/pila.py`](../../src/pila.py) | **La lógica**: el autómata P = (Q, Σ, Γ, δ, q0, Z0, F) y su criterio de aceptación, la lectura y escritura del `.jff` de JFLAP, la exploración de todas las configuraciones de una cadena y los cuadros de la simulación paso a paso | No |
| [`src/visualizacion.py`](../../src/visualizacion.py) | **El cálculo del dibujo**, el de la Práctica 5, con una función nueva (`construir_escena_rotulada`) para etiquetas de varios renglones | No |
| [`src/app.py`](../../src/app.py) | **La interfaz**: la pestaña 10 conecta los campos y botones con `pila.py` y reutiliza el lienzo (`Lienzo`, `figuras`) de la Práctica 5 | Sí |

Por esa separación todo se prueba con pytest sin abrir una ventana (apartado 2.3).

## Convenciones

Son las de JFLAP, para poder comparar los resultados (ver el [Ejercicio 1](01-automatas-de-pila-jflap.md)):

* Una transición es `origen, lee, saca -> destino, mete`. λ indica que no se lee entrada, que no se retira
  nada del tope o que no se coloca nada.
* La pila se escribe con **el tope a la izquierda** y el primer símbolo de `mete` queda en el tope. En la
  interfaz, además, la pila se dibuja en vertical con el tope arriba, así que no hay ambigüedad. El Anexo 1
  del enunciado la escribe con el tope a la derecha: su `XYY` es aquí `YYX`.
* Una **configuración** es (estado, entrada pendiente, pila).

## 2.1 Definición y dibujo del autómata

En la pestaña 10 se escriben los estados, el estado inicial, los estados finales, el **símbolo inicial de la
pila**, el **criterio de aceptación** (por estado final o por pila vacía) y las transiciones, una por línea.
Σ y Γ se deducen de las transiciones. *Aplicar definición* valida todo y dibuja el autómata. También se puede
cargar cualquiera de los autómatas del Ejercicio 1 (lista *Autómatas de pila del repositorio*), abrir un
`.jff` hecho en JFLAP o guardar el autómata actual como `.jff`.

Al abrir la pestaña aparece el autómata del Anexo 1, L = {aⁿbⁿ : n ≥ 1}, con X como símbolo inicial de la pila:

![Definición y dibujo del autómata del Anexo 1](../../evidencias/practica6/app/definicion-anexo1.png)

| Elemento | Cómo se representa |
|---|---|
| Estado inicial | Flecha de entrada por la izquierda |
| Estado final | Doble círculo |
| Transición | En la etiqueta de su flecha, un renglón `lee, saca / mete`: la lectura y la operación sobre la pila |
| Varias transiciones entre los mismos estados | Una sola flecha con un renglón por transición |
| Ciclos y transiciones en ambos sentidos | Lazos y curvas, como en la Práctica 5 |

El dibujo es el mismo de la Práctica 5: `AutomataDePila.esqueleto()` entrega el diagrama como un autómata
cuyo «símbolo» es la etiqueta de cada transición, y con él se calculan las posiciones de los estados y la
geometría de las flechas con las funciones que ya existían. Lo nuevo es `construir_escena_rotulada`, que
separa un poco más los estados, pone cada transición en su renglón y aleja el bloque de la flecha lo
necesario para que no la tape. Los estados se pueden **arrastrar** y *Reacomodar estados* vuelve a las
posiciones calculadas.

El autómata no determinista del ejercicio 346 y el del 350, con varios renglones por etiqueta:

![Dibujo del autómata 346](../../evidencias/practica6/app/dibujo-346.png)

![Dibujo del autómata 350](../../evidencias/practica6/app/dibujo-350.png)

Una definición mal formada no se aplica; se indica el motivo (estado inicial que no está en Q, estado final
desconocido, transición con un estado que no existe, símbolo inicial de más de un carácter o línea mal
escrita, con su número):

![Error de definición](../../evidencias/practica6/app/definicion-error.png)

## 2.2 Simulación gráfica

Se escribe la cadena y se avanza con *Transición siguiente* o se retrocede con *Transición anterior*
(*Reiniciar* y *Hasta el final* van a los extremos). Cada paso es **una transición**. En cada uno se ve:

* la **cinta**, con lo ya leído en verde y el siguiente símbolo en amarillo (la entrada pendiente);
* el **estado** actual en amarillo y la **flecha** de la transición usada en naranja; dentro de su etiqueta
  solo se resalta el renglón de esa transición;
* la **pila** dibujada en vertical, con el **tope** arriba y resaltado, y debajo el texto con el estado, la
  entrada pendiente, el tope y el contenido completo;
* una explicación de la transición y de la operación (apila, desapila, sustituye o no modifica);
* la tabla del recorrido hasta ese paso, con las mismas columnas del Anexo 1.

Simulación de `aabb` en el autómata del Anexo 1: configuración inicial, después de leer `aa` (dos Y apiladas),
al leer la primera `b` (se desapila una Y), un retroceso y el final:

![Configuración inicial](../../evidencias/practica6/app/anexo1-aabb-paso-0.png)

![Después de dos transiciones](../../evidencias/practica6/app/anexo1-aabb-paso-2.png)

![Tercera transición: se desapila Y](../../evidencias/practica6/app/anexo1-aabb-paso-3.png)

![Retroceso a la segunda transición](../../evidencias/practica6/app/anexo1-aabb-retroceso.png)

![Final: aabb aceptada](../../evidencias/practica6/app/anexo1-aabb-final.png)

El recorrido completo coincide con la tabla del Anexo 1 (allá con el tope a la derecha):

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | En el Anexo 1 | Transición y operación |
|---|---|---|---|---|---|
| 0 | `q0` | `aabb` | `X` | `X` | configuración inicial |
| 1 | `q0` | `abb` | `YX` | `XY` | a, X / YX: apila Y sobre X |
| 2 | `q0` | `bb` | `YYX` | `XYY` | a, Y / YY: apila Y sobre Y |
| 3 | `q1` | `b` | `YX` | `XY` | b, Y / λ: desapila Y |
| 4 | `q1` | `λ` | `X` | `X` | b, Y / λ: desapila Y |
| 5 | `q2` | `λ` | `X` | `X` | λ, X / X: no modifica la pila (el tope es X) |

Una cadena rechazada, `aab`: la entrada se termina en q1, que no es final, con una Y sin emparejar.

![aab rechazada](../../evidencias/practica6/app/anexo1-aab-final.png)

### Transiciones λ

Una transición λ cambia de estado (y quizá la pila) **sin consumir entrada**: la cinta no avanza. En el
autómata 346 la primera transición es λ y elige la rama. En el 347, al leer un 1 con una C en el tope se pasa
a q1 (segunda captura), y desde ahí una transición λ termina de descontar los dos ceros que vale ese 1:

![Transición λ inicial en el 346](../../evidencias/practica6/app/346-aabbcc-paso-1.png)

![El 347 en q1, justo antes de su transición λ](../../evidencias/practica6/app/347-010-paso-2.png)

### Varias transiciones aplicables

Cuando hay más de una transición aplicable el autómata se ramifica. `AutomataDePila.explorar` recorre **en
anchura** todas las configuraciones alcanzables; dos recorridos que llegan al mismo estado con la misma
entrada pendiente y la misma pila son la misma configuración y solo se continúa una vez. La interfaz muestra
un recorrido y, en la tabla *Configuraciones después de k transiciones*, todas las que existen en ese paso,
cada una con su estado, su entrada pendiente y su pila:

![Paso 4 de aabbcc en el 346: cuatro configuraciones](../../evidencias/practica6/app/346-aabbcc-paso-4.png)

La lista *Recorrido que se sigue* permite elegir cuál se muestra: primero los que aceptan y después los que
se atascan o terminan sin cumplir el criterio. Por omisión se sigue el primero que acepta o, si ninguno
acepta, el que más entrada consume.

### Aceptación

La cadena se **acepta** si al menos un recorrido consume toda la cadena y termina cumpliendo el criterio del
autómata: un estado de F (estado final) o la pila sin ningún símbolo (pila vacía). Se **rechaza** cuando se
exploraron todas las configuraciones y ninguna lo cumple.

| Caso | Captura |
|---|---|
| 346, `aabbcc`: aceptada por estado final | ![346 aabbcc](../../evidencias/practica6/app/346-aabbcc-final.png) |
| 346, `aaabbc`: rechazada, ningún recorrido acepta | ![346 aaabbc](../../evidencias/practica6/app/346-aaabbc-final.png) |
| 358, `aabbbb`: aceptada por pila vacía (cada a apila dos A) | ![358 aabbbb paso 2](../../evidencias/practica6/app/358-aabbbb-paso-2.png) ![358 aabbbb](../../evidencias/practica6/app/358-aabbbb-final.png) |
| 358, `aabb`: rechazada, quedan símbolos en la pila | ![358 aabb](../../evidencias/practica6/app/358-aabb-final.png) |
| 356, `0010001`: no determinista, aceptada por pila vacía | ![356 paso 3](../../evidencias/practica6/app/356-0010001-paso-3.png) ![356 final](../../evidencias/practica6/app/356-0010001-final.png) |
| 350, `abab`: aceptada, la primera mitad no es el reverso de la segunda | ![350 abab](../../evidencias/practica6/app/350-abab-final.png) |

Un ciclo de transiciones λ que no cambia la pila no cuelga la simulación, porque repite configuraciones. Uno
que hace crecer la pila sin fin genera configuraciones siempre nuevas: la exploración se corta en 20 000
configuraciones y, si para entonces no se encontró aceptación, el resultado se informa como **SIN DECIDIR**
en lugar de afirmar que la cadena se rechaza.

### De pila vacía a estado final

`pila.a_estado_final(P)` construye el autómata R de los ejercicios 355 y 356: un estado inicial nuevo coloca
un fondo X debajo de Z, y cuando P vacía su pila queda X en el tope y se pasa con λ al estado final. Las
pruebas comprueban que R y P aceptan las mismas cadenas hasta longitud 8.

## 2.3 Pruebas automatizadas

[`tests/test_practica6.py`](../../tests/test_practica6.py) tiene 144 pruebas. Se ejecutan con `pytest -q` y,
en la integración continua, con Python 3.11, 3.12 y 3.13.

| Qué se verifica | Pruebas |
|---|---|
| **Operaciones de pila**: apilar, desapilar, sustituir, no modificar, sacar varios símbolos; el primer símbolo que se coloca queda en el tope; una transición solo se aplica con su tope y su lectura | `test_cada_operacion_deja_la_pila_esperada` (8 casos), `test_el_primer_simbolo_que_se_mete_queda_en_el_tope`, `test_una_transicion_solo_se_aplica_con_su_tope_y_su_lectura`, `test_se_pueden_sacar_varios_simbolos_a_la_vez` |
| **Transiciones λ**: no consumen entrada; se siguen antes de leer; un ciclo λ termina; uno que hace crecer la pila queda sin decidir; λ se acepta solo con transiciones λ | `test_una_transicion_lambda_no_consume_entrada`, `test_las_lambda_iniciales_se_siguen_antes_de_leer`, `test_un_ciclo_lambda_…` (2), `test_la_cadena_vacia_se_acepta_solo_con_transiciones_lambda` |
| **Aceptación y rechazo**: cada autómata contra la definición de su lenguaje, en **todas** las cadenas hasta longitud 7 a 11 según el alfabeto; el recorrido del Anexo 1; las palabras de los ejercicios 352 a 356; el criterio cambia el lenguaje; aceptar exige consumir toda la cadena | `test_el_automata_acepta_exactamente_su_lenguaje` (13 autómatas), `test_el_recorrido_del_anexo_1`, `test_las_palabras_de_los_ejercicios_352_a_356`, `test_el_criterio_cambia_el_lenguaje`, `test_aceptar_exige_consumir_toda_la_cadena`, `test_el_automata_r_…` |
| **Comparación con JFLAP**: el resultado de cada cadena de *Multiple Run* y las configuraciones de cada paso de *Step by State*, leídos de `evidencias/practica6/jflap/` | `test_el_resultado_de_cada_cadena_coincide_con_jflap` y `test_las_configuraciones_de_cada_paso_coinciden_con_jflap` (17 autómatas cada una) |
| **No determinismo**: las configuraciones se distinguen por estado, entrada pendiente y pila; basta un recorrido que acepte; cada cuadro lista las otras configuraciones del paso | `test_determinismo`, `test_las_configuraciones_se_distinguen_por_estado_entrada_y_pila`, `test_basta_un_recorrido_que_acepte`, `test_cada_cuadro_lista_las_otras_configuraciones_del_paso`, `test_el_356_…` |
| **Simulación paso a paso**: avanzar y retroceder; cada cuadro sale del anterior con su transición; la tabla del recorrido | `test_avanzar_y_retroceder_por_transicion`, `test_cada_cuadro_sale_del_anterior_con_su_transicion`, `test_la_tabla_del_recorrido_…` |
| **Definición y archivos**: definición escrita por el usuario y sus errores; ida y vuelta del `.jff` | `test_definicion_escrita_por_el_usuario`, `test_una_definicion_mal_formada_se_rechaza` (5), `test_el_jff_es_de_jflap_…` (17) |
| **Dibujo**: cada transición es un renglón de su flecha; solo se resalta el renglón usado; el arrastre se respeta | `test_cada_transicion_es_un_renglon_…` (17), `test_solo_se_resalta_el_renglon_de_la_transicion_usada`, `test_las_posiciones_se_respetan_al_arrastrar` |

### Comparación con JFLAP

JFLAP y el software dan el mismo resultado en las 191 cadenas de los 17 autómatas (la tabla de cada uno está
en el [Ejercicio 1](01-automatas-de-pila-jflap.md)). La comparación paso a paso es más fina: el botón *Step*
de JFLAP avanza todas las configuraciones a la vez, de modo que su paso k son las configuraciones alcanzables
con k transiciones, que es justo un nivel de la exploración en anchura del software. La prueba comprueba que
cada nivel del software aparece en el paso correspondiente de JFLAP, que JFLAP no muestra ninguna
configuración que el software no haya alcanzado y que el número de pasos es el mismo.

La integración continua de esta entrega está en [`evidencias/practica6/ci/`](../../evidencias/practica6/ci/).

## Puntaje adicional (Android)

No se hizo: el software no se empaquetó como aplicación Android.

## Referencias

Hopcroft, Motwani y Ullman (2007, cap. 6) para la definición del autómata de pila, las descripciones
instantáneas y la equivalencia entre la aceptación por estado final y por pila vacía; Rodger y Finley (2006)
para el uso de JFLAP. Las fichas completas están en la [bibliografía](../bibliografia.md).
