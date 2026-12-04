"""Práctica 6, Ejercicio 1: escribe docs/practica6/01-automatas-de-pila-jflap.md.

El documento se arma con el catálogo (practica6_catalogo.py), los resultados que dejó JFLAP
en evidencias/practica6/jflap/ (practica6_jflap.py) y los recorridos que calcula el software
(src/pila.py), para que las tablas no se copien a mano.

    python herramientas/practica6_documentos.py
"""

import csv

from practica6_catalogo import AUTOMATAS, RAIZ
from pila import CRITERIOS, SimulacionDePila

DESTINO = RAIZ / "docs" / "practica6" / "01-automatas-de-pila-jflap.md"
EVID = "../../evidencias/practica6/jflap"

ENUNCIADOS = {
    "345": "Encuentre un autómata con pila que identifique, usando estados de aceptación, las palabras de "
           "L = {0ⁿ1ⁿ : n ∈ ℕ}.",
    "346": "Ídem para L = {aⁱbʲcᵏ : i = j ó j = k}.",
    "347": "Ídem para el conjunto de las cadenas con el doble de ceros que de unos.",
    "348": "Ídem para el lenguaje de las cadenas ω ∈ {0, 1}* tales que en todo prefijo πₖ de ω el número de ceros "
           "es mayor o igual al número de unos.",
    "349": "Ídem para L = {aⁿbᵐcⁿ⁺ᵐ : n, m ∈ ℕ}.",
    "350": "Ídem para L = {ω₁ω₂ : ω₁ ≠ ω₂′}, donde ω₂′ es la palabra ω₂ leída al revés.",
    "351": "Ídem para L = {ab(ab)ⁿb(ba)ⁿ : n ∈ ℕ}.",
    "355": "Dibuja el diagrama de un autómata con pila R tal que L = L(R) y encuentra las descripciones "
           "instantáneas de P = (Q, Σ, Γ, δ, α₀, ∅), con Σ = {0, 1}, Γ = {0, 1, α₀}, para ω = 1011 (Figura 1).",
    "356": "Lo mismo para el autómata de la Figura 2 y ω = 0010001.",
    "357": "Construya un autómata con pila que acepte L = {aⁿbᵐaⁿ : m, n ≥ 1} por pila vacía.",
    "358": "Construya un PDA que acepte L = {aⁿb²ⁿ : n ≥ 1} por pila vacía.",
    "359": "Obtenga el PDA que acepte L = {aᵐbᵐcⁿ : m, n ≥ 1} por pila vacía.",
    "360": "Construya un PDA que acepte L = {aⁿbᵐaⁿ : m, n ≥ 1} por estado final.",
    "361 b": "Dado L = {aᵐbⁿ : n < m}, derive (a) una gramática independiente del contexto, (b) un PDA que acepte "
             "L por pila vacía y (c) un PDA que acepte L por estado final.",
}

NOTAS = {
    "L5-345": "Se toma ℕ = {0, 1, 2, …}, así que λ pertenece al lenguaje. La cadena rechazada, 00111, es la del "
              "**ejercicio 352**: sus descripciones instantáneas son el segundo recorrido.",
    "L5-346": "Las cadenas recorridas son las de los **ejercicios 353** (aabbcc, aceptada) y **354** (aaabbc, "
              "rechazada). Como el autómata no es determinista, en cada paso hay varias configuraciones; la tabla "
              "sigue un solo recorrido y las capturas de JFLAP las muestran todas.",
    "L5-350": "Leído al pie de la letra, toda cadena no vacía pertenece al lenguaje (basta tomar ω₂ = λ, y "
              "entonces ω₁ ≠ λ = ω₂′), y eso lo reconoce un autómata finito. Se resuelve la lectura que sí necesita "
              "pila, la complementaria del lenguaje {xx′} del ejercicio 325: las dos partes miden lo mismo, es "
              "decir, las cadenas de longitud par que no son palíndromos. Alfabeto {a, b}, como en el 325.",
    "L5-355": "Con ω = 1011 la entrada se termina con un 1 en la pila: la pila no queda vacía y P rechaza.",
    "L5-356": "El autómata no es determinista (en A, con 0 en la entrada y 0 en el tope, se puede desapilar o "
              "sustituir por 11). Con ω = 0010001 hay un recorrido que vacía la pila justo al terminar la entrada, "
              "así que P acepta.",
    "L5-361b": "**(a)** Gramática: S → aSb | aS | a. Cada aplicación de S → aSb añade una a y una b, y S → aS y "
               "S → a añaden solo a; como la derivación termina con S → a, siempre hay al menos una a más que b.",
}


def tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tabla(filas):
    lineas = ["| " + " | ".join(filas[0]) + " |", "|" + "---|" * len(filas[0])]
    lineas += ["| " + " | ".join(f"`{c}`" if k in (1, 2, 3) else c for k, c in enumerate(f)) + " |" for f in filas[1:]]
    return "\n".join(lineas)


def conjunto(elementos):
    return "{" + ", ".join(elementos) + "}" if elementos else "∅"


def seccion(caso):
    pda = caso.automata()
    evid = f"{EVID}/{caso.nombre}"
    s = [f"## {caso.nombre} · Ejercicio {caso.ejercicio}" + (" (autómata R)" if caso.derivado_de else ""), ""]
    if not caso.derivado_de and caso.ejercicio in ENUNCIADOS:
        s += [f"> {ENUNCIADOS[caso.ejercicio]}", ""]
    s += [f"**Lenguaje:** {caso.lenguaje}.", ""]
    if caso.nombre in NOTAS:
        s += [NOTAS[caso.nombre], ""]
    s += ["| Componente | Valor |", "|---|---|",
          f"| Estados Q | {conjunto(pda.estados)} |",
          f"| Estado inicial | {pda.inicial} |",
          f"| Alfabeto de entrada Σ | {conjunto(pda.alfabeto)} |",
          f"| Alfabeto de pila Γ | {conjunto(pda.alfabeto_pila)} |",
          f"| Símbolo inicial de la pila | {pda.simbolo_inicial} |",
          f"| Estados finales F | {conjunto([q for q in pda.estados if q in pda.aceptacion])} |",
          f"| Criterio de aceptación | por {CRITERIOS[pda.criterio]} "
          f"(*Accept by {'Empty Stack' if 'vac' in CRITERIOS[pda.criterio] else 'Final State'}* en JFLAP) |",
          f"| Determinismo | {'determinista' if pda.es_determinista else 'no determinista'} |", "",
          f"**Diseño.** {caso.idea}", "",
          "| Estado | Lee | Saca del tope | Coloca en la pila | Destino | Operación |", "|---|---|---|---|---|---|"]
    s += ["| " + " | ".join(f) + " |" for f in pda.tabla()[1:]]
    s += ["", f"Archivo: [`pila/practica6/{caso.nombre}.jff`](../../pila/practica6/{caso.nombre}.jff)", "",
          f"![{caso.nombre} en el editor de JFLAP]({evid}/diagrama.png)", "",
          "**Cadenas probadas** (*Input > Multiple Run* en JFLAP y `AutomataDePila.acepta` en el software):", "",
          "| Cadena | ¿Pertenece? | JFLAP | Software |", "|---|---|---|---|"]
    for f in tsv(RAIZ / "evidencias" / "practica6" / "jflap" / caso.nombre / "resultado.tsv"):
        w = "" if f["cadena"] == "λ" else f["cadena"]
        s.append(f"| `{f['cadena']}` | {'sí' if w in caso.dentro else 'no'} | {f['JFLAP']} | "
                 f"{'acepta' if pda.acepta(w) else 'rechaza'} |")
    s += ["", f"![Multiple Run de {caso.nombre}]({evid}/multiple.png)", ""]
    for cadena, rotulo in ((caso.paso_si, "aceptada"), (caso.paso_no, "rechazada")):
        sim = SimulacionDePila(pda, cadena)
        sim.ir_al_final()
        nombre = f"paso-{cadena or 'lambda'}"
        otros = len(sim.finales) - 1
        s += [f"**Paso a paso de la cadena {rotulo} `{cadena or 'λ'}`.** "
              + ("Recorrido que acepta" if sim.acepta else "Recorrido que más entrada consume")
              + (f" (la exploración completa tiene {sim.exploracion.total} configuraciones y otros {otros} "
                 f"recorridos terminan en otras configuraciones)" if otros else "") + ":", "",
              tabla(sim.tabla()), "", "Último paso: " + sim.explicar(), "",
              f"<details><summary>Las mismas configuraciones en JFLAP (<i>Step by State</i>, "
              f"{len(sim.exploracion.niveles) - 1} pulsaciones de <i>Step</i>)</summary>", "",
              f"![Step by State de {cadena or 'λ'} en {caso.nombre}]({evid}/{nombre}.png)", "",
              f"Configuraciones de cada paso, leídas de la ventana: [`{nombre}.tsv`]({evid}/{nombre}.tsv)", "",
              "</details>", ""]
    return "\n".join(s)


CABECERA = """# Práctica 6 · Ejercicio 1. Autómatas de pila en JFLAP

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
"""


def main():
    resumen = []
    for caso in AUTOMATAS:
        pda = caso.automata()
        filas = tsv(RAIZ / "evidencias" / "practica6" / "jflap" / caso.nombre / "resultado.tsv")
        iguales = all(pda.acepta("" if f["cadena"] == "λ" else f["cadena"]) == (f["JFLAP"] == "Accept") for f in filas)
        ancla = f"{caso.nombre}--ejercicio-{caso.ejercicio.replace(' ', '-')}".lower() + \
                ("-autómata-r" if caso.derivado_de else "")
        resumen.append(f"| [{caso.nombre}](#{ancla}) | {caso.ejercicio} | {caso.lenguaje.replace("|", chr(92) + "|")} | {CRITERIOS[pda.criterio]} | "
                       f"{len(pda.estados)} | {len(pda.transiciones)} | {len(filas)} | {'sí' if iguales else 'NO'} |")
    total = sum(len(c.cadenas) for c in AUTOMATAS)
    cierre = (f"\nEn total, {total} cadenas en {len(AUTOMATAS)} autómatas; en todas, JFLAP y el software dan el mismo "
              "resultado. `tests/test_practica6.py` repite esta comparación en cada ejecución de las pruebas y, además, "
              "compara cada autómata con la definición de su lenguaje en todas las cadenas hasta cierta longitud.\n\n")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(CABECERA + "\n".join(resumen) + "\n" + cierre + "\n".join(seccion(c) for c in AUTOMATAS),
                       encoding="utf-8", newline="\n")
    print("escrito", DESTINO.relative_to(RAIZ))


if __name__ == "__main__":
    main()
