"""Práctica 7, Ejercicio 1: escribe docs/practica7/01-conversiones-jflap.md y sus diagramas.

El documento se arma con el catálogo (practica7_catalogo.py), las conversiones que calcula
src/equivalencia.py y los resultados que dejó JFLAP en evidencias/practica7/jflap/
(practica7_jflap.py), para que ninguna tabla se copie a mano. Los diagramas se dibujan con la
misma geometría del lienzo de la aplicación (src/visualizacion.py) y se guardan en SVG, con
cada transición numerada y de un color; las fichas img/nNN.svg repiten ese número y ese color
en las tablas.

    python herramientas/practica7_documentos.py
"""

import csv
import math

from practica7_catalogo import CASOS, DE_AUTOMATA, DE_GRAMATICA, RAIZ
from automata import Automata
from equivalencia import (
    INICIO,
    LECTURA,
    PRODUCCION,
    SALIDA,
    analizar,
    color_de,
    comparar,
    escribir_gramatica,
    nombre_variable,
    produccion_general,
)
from pila import CRITERIOS, PILA_VACIA, SimulacionDePila
from visualizacion import ALTO_RENGLON, RADIO, RADIO_LAZO, construir_escena_rotulada

DOCS = RAIZ / "docs" / "practica7"
IMG = DOCS / "img"
DESTINO = DOCS / "01-conversiones-jflap.md"
EVID = "../../evidencias/practica7/jflap"
JFLAP = RAIZ / "evidencias" / "practica7" / "jflap"
GRIS = "#455A64"


def visible(w):
    return w or "λ"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ----------------------------------------------------------------------
# Diagramas y fichas
# ----------------------------------------------------------------------

def ficha_svg(n: int) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44">'
            f'<circle cx="22" cy="22" r="21" fill="{color_de(n)}"/>'
            f'<text x="22" y="30" font-family="Arial, Helvetica, sans-serif" font-size="22" font-weight="bold" '
            f'fill="#FFFFFF" text-anchor="middle">{n}</text></svg>\n')


def ficha(n: int) -> str:
    return f'<img src="img/n{n:02d}.svg" width="22" height="22" alt="{n}">'


def diagrama_svg(pda, numeros: list) -> str:
    """El autómata con cada transición numerada y de su color (``numeros`` va en el orden de las transiciones)."""
    etiquetas = [f"{n:>2}: {t.etiqueta}" for n, t in zip(numeros, pda.transiciones)]
    aut = Automata(list(dict.fromkeys(etiquetas)), pda.estados, pda.inicial, pda.aceptacion,
                   [(t.origen, e, t.destino) for t, e in zip(pda.transiciones, etiquetas)], pda.nombre)
    escena = construir_escena_rotulada(aut)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{escena.ancho:.0f}" height="{escena.alto:.0f}" '
         f'viewBox="0 0 {escena.ancho:.0f} {escena.alto:.0f}" font-family="Arial, Helvetica, sans-serif">',
         f'<rect width="100%" height="100%" fill="#FFFFFF"/>']

    def punta(x, y, ang):
        puntos = [(x, y), (x - 11 * math.cos(ang - 0.38), y - 11 * math.sin(ang - 0.38)),
                  (x - 11 * math.cos(ang + 0.38), y - 11 * math.sin(ang + 0.38))]
        return '<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in puntos) + f'" fill="{GRIS}"/>'

    for arco in escena.arcos:
        trazo = f'fill="none" stroke="{GRIS}" stroke-width="1.6"'
        if arco.tipo == "lazo":
            p.append(f'<circle cx="{arco.control[0]:.1f}" cy="{arco.control[1]:.1f}" r="{RADIO_LAZO}" {trazo}/>')
        elif arco.tipo == "curva":
            p.append(f'<path d="M {arco.inicio[0]:.1f} {arco.inicio[1]:.1f} Q {arco.control[0]:.1f} '
                     f'{arco.control[1]:.1f} {arco.fin[0]:.1f} {arco.fin[1]:.1f}" {trazo}/>')
        else:
            p.append(f'<line x1="{arco.inicio[0]:.1f}" y1="{arco.inicio[1]:.1f}" x2="{arco.fin[0]:.1f}" '
                     f'y2="{arco.fin[1]:.1f}" {trazo}/>')
        p.append(punta(arco.punta[0], arco.punta[1], arco.angulo))
        renglones = sorted(arco.simbolos, key=lambda s: int(s.split(":")[0]))
        arriba = arco.etiqueta_en[1] - (len(renglones) - 1) * ALTO_RENGLON / 2
        for k, renglon in enumerate(renglones):
            n, texto = renglon.split(":", 1)
            p.append(f'<text x="{arco.etiqueta_en[0]:.1f}" y="{arriba + k * ALTO_RENGLON + 4:.1f}" font-size="12" '
                     f'text-anchor="middle" fill="{color_de(int(n))}"><tspan font-weight="bold">{int(n)}:</tspan>'
                     f'{esc(texto)}</text>')
    for n in escena.nodos:
        p.append(f'<circle cx="{n.x:.1f}" cy="{n.y:.1f}" r="{RADIO}" fill="#FFFFFF" stroke="{GRIS}" '
                 f'stroke-width="1.6"/>')
        if n.aceptacion:
            p.append(f'<circle cx="{n.x:.1f}" cy="{n.y:.1f}" r="{RADIO - 4.5}" fill="none" stroke="{GRIS}" '
                     f'stroke-width="1.6"/>')
        if n.inicial:
            p.append(f'<line x1="{n.x - RADIO - 30:.1f}" y1="{n.y:.1f}" x2="{n.x - RADIO:.1f}" y2="{n.y:.1f}" '
                     f'stroke="{GRIS}" stroke-width="1.6"/>')
            p.append(punta(n.x - RADIO, n.y, 0.0))
        p.append(f'<text x="{n.x:.1f}" y="{n.y + 4:.1f}" font-size="12" font-weight="bold" text-anchor="middle">'
                 f'{esc(n.rotulo)}</text>')
    return "\n".join(p + ["</svg>", ""])


def guardar_diagrama(pda, numeros, nombre) -> str:
    (IMG / f"{nombre}.svg").write_text(diagrama_svg(pda, numeros), encoding="utf-8", newline="\n")
    return f"img/{nombre}.svg"


# ----------------------------------------------------------------------
# Resultados de JFLAP
# ----------------------------------------------------------------------

ES = {"Accept": "acepta", "Reject": "rechaza", "Cancelled": "cancelado", "Sin respuesta": "sin respuesta"}


def tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="\t"))


def jflap_pila(nombre, parte) -> dict:
    return {r[0]: ES.get(r[1], r[1]) for r in tsv(JFLAP / nombre / parte / "resultado.tsv")[1:]}


def jflap_gramatica(nombre, parte) -> dict:
    return {r[1]: ES.get(r[2], r[2]) for r in tsv(JFLAP / nombre / parte / "analisis.tsv") if r[0] == "cadena"}


def de_conversion(nombre, clave) -> list:
    return [r[1:] for r in tsv(JFLAP / nombre / "conversion" / "conversion.tsv") if r[0] == clave]


def tabla(encabezado, filas) -> list:
    return ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)] + [
        "| " + " | ".join(f) + " |" for f in filas]


def recorrido(pda, w) -> list:
    sim = SimulacionDePila(pda, w)
    filas = sim.tabla()
    return tabla(filas[0], [[f[0]] + [f"`{c}`" for c in f[1:4]] + [f[4]] for f in filas[1:]])


def paso_jflap(nombre, parte, w, titulo) -> list:
    archivo = f"paso-{w or 'lambda'}"
    n = len(tsv(JFLAP / nombre / parte / f"{archivo}.tsv"))
    return ["", f"<details><summary>El mismo recorrido en JFLAP (<i>Step by State</i> en {titulo})</summary>", "",
            f"![Step by State de {visible(w)}]({EVID}/{nombre}/{parte}/{archivo}.png)", "",
            f"Configuraciones de cada paso, leídas de la ventana ({n - 1} renglones): "
            f"[`{archivo}.tsv`]({EVID}/{nombre}/{parte}/{archivo}.tsv)", "", "</details>", ""]


# ----------------------------------------------------------------------
# Autómata de pila → gramática
# ----------------------------------------------------------------------

def seccion_automata(caso) -> list:
    pda, c = caso.automata(), caso.conversion()
    nombre = caso.nombre
    numeros = list(range(1, len(pda.transiciones) + 1))
    L = [f"## {caso.titulo}", "", f"**Enunciado.** {caso.enunciado}", "",
         f"**Lenguaje.** {caso.lenguaje}. Criterio de aceptación en JFLAP: por {CRITERIOS[caso.criterio]}.", "",
         f"**Archivos.** Autómata de partida: [`pila/practica7/{nombre}.jff`](../../pila/practica7/{nombre}.jff). "
         f"Gramática obtenida: [`gramaticas/practica7/{nombre}-GIC.jff`](../../gramaticas/practica7/{nombre}-GIC.jff). "
         f"Gramática que exporta JFLAP: "
         f"[`gramaticas/practica7/jflap/{nombre}.jff`](../../gramaticas/practica7/jflap/{nombre}.jff).", ""]

    L += ["### Paso 1. El autómata con sus transiciones numeradas y coloreadas", "",
          f"![Autómata {nombre}]({guardar_diagrama(pda, numeros, nombre)})", ""]
    L += tabla(["N.º", "Transición", "Etiqueta", "Operación sobre la pila"],
               [[ficha(n), f"`{t}`", f"`{t.etiqueta}`", t.operacion] for n, t in zip(numeros, pda.transiciones)])
    L += ["", caso.idea, ""]

    L += ["### Paso 2. Normalización y criterio de aceptación", ""]
    if caso.vacia_tambien:
        final = caso.finales[0]
        L += [f"La construcción por tripletas trabaja con aceptación por **pila vacía**. Este autómata acepta por "
              f"estado final, pero a `{final}` solo se llega con la transición {ficha(len(numeros))}"
              + (f" o la {ficha(len(numeros) - 1)}" if nombre == "clase" else "")
              + f", que desapila el fondo `Z`, y de `{final}` no sale ninguna transición. Por eso llegar a "
              f"`{final}` y dejar la pila vacía son el mismo suceso: el autómata acepta exactamente las mismas "
              f"cadenas con los dos criterios (se comprueba en las pruebas para todas las cadenas hasta longitud 8) "
              f"y la construcción se aplica tal cual. Además ya cumple lo que pide JFLAP en *Convert > Convert to "
              f"Grammar*: un solo estado final, cada transición saca un símbolo y mete cero o dos, y al estado "
              f"final se llega desapilando `Z`.", ""]
    else:
        j = caso.automata_jflap()
        L += [f"El autómata acepta por **pila vacía** y todas sus transiciones sacan exactamente un símbolo, así que "
              f"la construcción por tripletas se aplica directamente, sin normalizar.", "",
              f"JFLAP es más estricto: *Convert > Convert to Grammar* solo admite autómatas con un único estado "
              f"final al que se llega desapilando `Z`, y transiciones que sacan un símbolo y meten cero o dos. Para "
              f"comprobar la conversión también con JFLAP se normalizó el autómata "
              f"([`pila/practica7/{caso.para_jflap}.jff`](../../pila/practica7/{caso.para_jflap}.jff), "
              f"{len(j.estados)} estados y {len(j.transiciones)} transiciones):", "",
              f"* `Z` queda reservado como fondo: el símbolo inicial del autómata se renombra `X` y un estado "
              f"inicial nuevo, `{j.inicial}`, lo apila sobre `Z` (`λ, Z / XZ`);",
              f"* cada transición que mete un solo símbolo `Y` se sustituye por dos: una que mete `DY` (con `D` de "
              f"relleno) hacia un estado intermedio y otra `λ, D / λ` que quita el relleno;",
              f"* cuando la pila original queda vacía aparece `Z` en el tope: desde `A` y desde `B` se pasa con "
              f"`λ, Z / λ` al único estado final, `{next(iter(j.aceptacion))}`.", "",
              f"El autómata normalizado acepta por estado final el mismo lenguaje que el original por pila vacía "
              f"(columna «normalizado» de la tabla de pruebas).", "",
              "<details><summary>Transiciones del autómata normalizado</summary>", "", "```",
              *[str(t) for t in j.transiciones], "```", "",
              f"![Autómata normalizado en JFLAP]({EVID}/{nombre}/normalizado/diagrama.png)", "", "</details>", ""]

    estados = c.preparado.estados
    L += ["### Paso 3. Símbolo inicial", "",
          f"La variable `[p X q]` genera las cadenas que llevan al autómata del estado `p` al estado `q` quitando "
          f"en total el símbolo `X` de la pila. La pila empieza con `Z` en el estado `{c.preparado.inicial}` y debe "
          f"vaciarse, sin importar en qué estado termine; por eso el símbolo inicial `S` tiene una producción por "
          f"cada uno de los {len(estados)} estados:", "", "```",
          *[produccion_general(p) for p in c.iniciales], "```", ""]

    L += ["### Paso 4. Producciones que aporta cada transición", "",
          f"Una transición que desapila aporta una producción; una que deja k símbolos aporta "
          f"{len(estados)}ᵏ, una por cada elección de los estados intermedios. En total son "
          f"**{len(c.completas)} producciones** contando las iniciales. En **negrita**, las que sobreviven a la "
          f"simplificación del paso 5; ~~tachadas~~, las que se eliminan.", ""]
    filas = []
    for a in c.aportes:
        textos = [f"**`{produccion_general(p)}`**" if p in a.utiles else f"~~`{produccion_general(p)}`~~"
                  for p in a.producciones]
        filas.append([ficha(a.numero), f"`{a.transicion}`", "<br>".join(textos)])
    L += tabla(["N.º", "Transición", "Producciones que aporta"], filas) + [""]

    L += ["### Paso 5. Simplificación sin cambiar el lenguaje", ""]
    if c.inutiles:
        L += [f"**Símbolos inútiles.** Las variables "
              + ", ".join(f"`{nombre_variable(v)}`" for v in c.inutiles)
              + " no generan ninguna cadena de terminales o no se alcanzan desde `S`. Quitarlas, junto con toda "
                "producción que las use, no cambia el lenguaje, porque ninguna derivación que termine puede pasar "
                "por ellas. Quedan:", ""]
    L += ["```", *[produccion_general(p) for p in c.utiles], "```", ""]
    if c.sustituciones:
        L += ["**Sustituciones.** Tampoco cambian el lenguaje, porque solo adelantan un paso obligado de la "
              "derivación:", "", *[f"* {s};" for s in c.sustituciones[:-1]], f"* {c.sustituciones[-1]}.", ""]
    renombres = [f"`{letra}` = `{nombre_variable(v)}`" for v, letra in c.nombres.items() if letra != "S"]
    if renombres:
        L += ["**Variables renombradas.** " + ", ".join(renombres) + ".", ""]
    L += ["**Gramática obtenida:**", "", "```", str(c.gramatica), "```", ""]

    L += ["### Comprobación con JFLAP", "",
          f"En JFLAP se abrió " + ("el autómata" if caso.vacia_tambien else "el autómata normalizado")
          + " y se eligió *Convert > Convert to Grammar*, *Show All* y *Export*:", "",
          f"![Convert to Grammar en JFLAP]({EVID}/{nombre}/conversion/conversion.png)", ""]
    aviso = de_conversion(nombre, "aviso-exportar")
    exportada = de_conversion(nombre, "gramatica")[0][0]
    L += [f"JFLAP genera las producciones de todas las tripletas y al exportar elimina las inútiles"
          + (f" (aviso: «{aviso[0][0].split(': ', 1)[-1]}»)" if aviso else "") + ". La gramática que exporta es:", "",
          "```", exportada.replace(" ", "\n").replace("→", " → "), "```", "",
          f"![Gramática exportada por JFLAP]({EVID}/{nombre}/conversion/exportado.png)", "",
          "JFLAP nombra las variables a su manera y no hace las sustituciones del paso 5, así que su gramática no es "
          "idéntica letra por letra; lo que debe coincidir es el lenguaje. Las pruebas automatizadas comprueban que "
          "la gramática de JFLAP, la obtenida aquí y el autómata de partida aceptan exactamente las mismas cadenas "
          "hasta longitud 8.", ""]

    L += ["### Pruebas de equivalencia", "",
          "Las mismas cadenas en el modelo de partida y en el resultado de la conversión. Los autómatas se probaron "
          "en JFLAP con *Input > Multiple Run* y las gramáticas con el analizador por fuerza bruta de JFLAP (*Input > "
          "Brute Force Parse*).", ""]
    partida, gic, gic_jflap = jflap_pila(nombre, "partida"), jflap_gramatica(nombre, "resultado"), \
        jflap_gramatica(nombre, "jflap")
    normalizado = None if caso.vacia_tambien else jflap_pila(nombre, "normalizado")
    r = comparar({"adp": pda, "gic": c.gramatica}, caso.cadenas)
    encabezado = ["Cadena", "ADP de partida (JFLAP)"] + (["ADP normalizado (JFLAP)"] if normalizado else []) + [
        "GIC obtenida (JFLAP)", "GIC exportada por JFLAP", "Software: ADP", "Software: GIC", "Comparación"]
    filas = []
    for f in r.filas:
        w = visible(f.cadena)
        filas.append([f"`{w}`", partida[w]] + ([normalizado[w]] if normalizado else []) + [
            gic[w], gic_jflap[w], f.resultados["adp"].estado, f.resultados["gic"].estado, f.comparacion])
    L += tabla(encabezado, filas)
    L += ["", f"![Multiple Run del autómata de partida]({EVID}/{nombre}/partida/multiple.png)", ""]

    a = analizar(c.gramatica, caso.paso)
    L += [f"### Derivación y recorrido de `{visible(caso.paso)}`", "",
          f"**Derivación por la izquierda en la gramática obtenida:** `{a.texto()}`", "",
          f"**Recorrido en el autómata de partida** (la pila se escribe con el tope a la izquierda):", ""]
    L += recorrido(pda, caso.paso)
    L += paso_jflap(nombre, "partida", caso.paso, "el autómata de partida")
    return L


# ----------------------------------------------------------------------
# Gramática → autómata de pila
# ----------------------------------------------------------------------

def seccion_gramatica(caso) -> list:
    g, c = caso.gramatica(), caso.conversion()
    pda, nombre = c.automata, caso.nombre
    archivo = "clase-GIC" if nombre == "clase-GIC" else nombre
    L = [f"## {caso.titulo}", "", f"**Enunciado.** {caso.enunciado}", "",
         f"**Lenguaje.** {caso.lenguaje}.", "",
         f"**Archivos.** Gramática de partida: "
         f"[`gramaticas/practica7/{archivo}.jff`](../../gramaticas/practica7/{archivo}.jff). Autómata obtenido: "
         f"[`pila/practica7/{nombre}-ADP.jff`](../../pila/practica7/{nombre}-ADP.jff). Autómata que exporta JFLAP: "
         f"[`pila/practica7/jflap/{nombre}.jff`](../../pila/practica7/jflap/{nombre}.jff).", "",
         "**Gramática de partida:**", "", "```", str(g), "```", ""]
    if caso.nota:
        L += [caso.nota, ""]
    titulos = [(INICIO, "Paso 1. Transición inicial"),
               (PRODUCCION, "Paso 2. Una transición λ por cada producción"),
               (LECTURA, "Paso 3. Transiciones que consumen terminales"),
               (SALIDA, "Paso 4. Salida")]
    for tipo, titulo in titulos:
        L += [f"### {titulo}", ""]
        L += tabla(["N.º", "Sale de", "Transición", "Etiqueta", "Qué hace"],
                   [[ficha(p.numero), f"`{p.origen}`", f"`{p.transicion}`", f"`{p.transicion.etiqueta}`",
                     p.explicacion] for p in c.de_tipo(tipo)]) + [""]
    L += ["### Autómata obtenido", "",
          f"![Autómata {nombre}-ADP]({guardar_diagrama(pda, [p.numero for p in c.pasos], nombre + '-ADP')})", "",
          f"**Criterio de aceptación.** {c.criterio}", ""]
    if "pila vacía" in caso.enunciado:
        L += ["El enunciado pide aceptación por pila vacía: es este mismo autómata simulado con ese criterio. Si se "
              "quiere la versión de un solo estado de los apuntes, basta quedarse con `q1`, tomar `S` como símbolo "
              "inicial de la pila y quitar la transición inicial y la de salida, que solo ponen y quitan el fondo "
              "`Z` que JFLAP coloca siempre.", ""]

    transiciones = de_conversion(nombre, "transicion")
    L += ["### Comprobación con JFLAP", "",
          "En JFLAP se abrió la gramática y se eligió *Convert > Convert CFG to PDA (LL)*, *Show All* y *Export*:", "",
          f"![Convert CFG to PDA (LL) en JFLAP]({EVID}/{nombre}/conversion/conversion.png)", "",
          f"El autómata que exporta JFLAP tiene {len(transiciones)} transiciones y son exactamente las "
          f"{len(pda.transiciones)} de las tablas anteriores, con los mismos tres estados (lo comprueba una prueba "
          f"automatizada, transición por transición).", ""]

    L += ["### Pruebas de equivalencia", "",
          "Las mismas cadenas en la gramática de partida y en el autómata obtenido. «cancelado» significa que JFLAP "
          "generó miles de configuraciones sin aceptar y se respondió «No» a *Should we continue?*; «inconcluso» es "
          "el resultado equivalente en el software (la exploración llegó a su límite).", ""]
    gic, adp, adp_jflap = jflap_gramatica(nombre, "partida"), jflap_pila(nombre, "resultado"), \
        jflap_pila(nombre, "jflap")
    r = comparar({"gic": g, "adp": pda}, caso.cadenas)
    filas = []
    for f in r.filas:
        w = visible(f.cadena)
        filas.append([f"`{w}`", gic[w], adp[w], adp_jflap[w], f.resultados["gic"].estado,
                      f.resultados["adp"].estado, f.comparacion])
    L += tabla(["Cadena", "GIC de partida (JFLAP)", "ADP obtenido (JFLAP)", "ADP exportado por JFLAP",
                "Software: GIC", "Software: ADP", "Comparación"], filas)
    L += ["", f"![Multiple Run del autómata obtenido]({EVID}/{nombre}/resultado/multiple.png)", ""]
    cancelados = [w for w, v in adp.items() if v == "cancelado"]
    inconclusos = [visible(f.cadena) for f in r.inconclusas]
    if cancelados and not inconclusos:
        L += ["**Por qué JFLAP cancela y el software rechaza.** La gramática tiene el ciclo de producciones "
              "unitarias S ⇒ E ⇒ S, que en el autómata es un ciclo de transiciones λ que deja la pila igual. JFLAP "
              "cuenta cada vuelta como una configuración nueva y nunca termina; el simulador de la Práctica 6 "
              "reconoce que (estado, entrada pendiente, pila) ya se visitó, no la repite y agota todas las "
              "configuraciones: por eso puede afirmar que la cadena se rechaza.", ""]
    if inconclusos:
        L += ["**Por qué queda inconcluso.** Con `λ, S / S0` la pila crece sin leer entrada (`S`, `S0`, `S00`, …): "
              "son configuraciones distintas y hay infinitas, así que ni JFLAP ni el software pueden agotar la "
              "búsqueda. Que no se haya encontrado un recorrido que acepte no demuestra que no exista; por eso el "
              "resultado del autómata no se cuenta como rechazo ni como discrepancia. La respuesta concluyente la "
              "da el analizador de la gramática, que siempre termina.", ""]

    a = analizar(g, caso.paso)
    L += [f"### Derivación y recorrido de `{visible(caso.paso)}`", "",
          f"**Derivación por la izquierda:** `{a.texto()}`", "",
          "**Recorrido en el autómata obtenido.** Cada transición λ de producción reproduce un paso de la "
          "derivación y cada lectura empareja un terminal:", ""]
    L += recorrido(pda, caso.paso)
    L += paso_jflap(nombre, "resultado", caso.paso, "el autómata obtenido")
    return L


def tres_modelos() -> list:
    adp = CASOS["clase"].automata()
    gic = CASOS["clase"].conversion().gramatica
    adp2 = CASOS["clase-GIC"].conversion().automata
    cadenas = ["", "ab", "aabb", "abab", "aabbab"]
    r = comparar({"a": adp, "g": gic, "b": adp2}, cadenas)
    j1, j2, j3 = jflap_pila("clase", "partida"), jflap_gramatica("clase", "resultado"), \
        jflap_pila("clase-GIC", "resultado")
    filas = []
    for f in r.filas:
        w = visible(f.cadena)
        filas.append([f"`{w}`", j1[w], j2[w], j3[w]] + [f.resultados[m].estado for m in "agb"] + [f.comparacion])
    L = ["## Ejemplo de clase: los tres modelos con las mismas cadenas", "",
         "El autómata de partida, la gramática que se obtuvo de él y el autómata que se obtuvo de esa gramática deben "
         "aceptar `λ`, `ab` y `aabb` y rechazar `abab` y `aabbab`:", ""]
    L += tabla(["Cadena", "ADP de partida (JFLAP)", "GIC (JFLAP)", "ADP de la GIC (JFLAP)", "Software: ADP",
                "Software: GIC", "Software: ADP de la GIC", "Comparación"], filas)
    L += ["", "Los tres modelos coinciden en las cinco cadenas, en JFLAP y en el software.", ""]
    return L


INTRODUCCION = """# Práctica 7 · Ejercicio 1. Equivalencia entre gramáticas y autómatas de pila en JFLAP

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

"""

CIERRE = """## Conclusiones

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
"""


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    mayor = max([len(c.automata().transiciones) for c in DE_AUTOMATA]
                + [len(c.conversion().pasos) for c in DE_GRAMATICA])
    for n in range(1, mayor + 1):
        (IMG / f"n{n:02d}.svg").write_text(ficha_svg(n), encoding="utf-8", newline="\n")
    lineas = [INTRODUCCION.rstrip("\n"), "", "---", "", "# Parte A. De autómata de pila a gramática", ""]
    for caso in DE_AUTOMATA:
        lineas += seccion_automata(caso) + ["---", ""]
    lineas += ["# Parte B. De gramática a autómata de pila", ""]
    for caso in DE_GRAMATICA:
        lineas += seccion_gramatica(caso) + ["---", ""]
        if caso.nombre == "clase-GIC":
            lineas += tres_modelos() + ["---", ""]
    lineas.append(CIERRE.rstrip("\n"))
    DESTINO.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
    print(f"{DESTINO.relative_to(RAIZ)}: {len(lineas)} renglones")


if __name__ == "__main__":
    main()
