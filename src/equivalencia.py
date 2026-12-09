"""
Práctica 7: equivalencia entre gramáticas independientes del contexto y autómatas de pila
(núcleo, sin Flet).

* ``leer_gramatica`` valida una GIC escrita por el usuario (una sola variable a la izquierda).
* ``analizar`` decide si la gramática genera una cadena y, si la genera, da una derivación
  por la izquierda.
* ``gramatica_a_pila`` construye el autómata de pila equivalente (la misma construcción de
  JFLAP, Convert > Convert CFG to PDA (LL)) y guarda qué transición sale de cada producción.
* ``pila_a_gramatica`` hace la conversión inversa por tripletas [p X q] y simplifica el
  resultado sin cambiar el lenguaje.
* ``comparar`` procesa las mismas cadenas en varios modelos y arma el reporte: acepta,
  rechaza o inconcluso (cuando la exploración del autómata llega a su límite).

La simulación del autómata es la de la Práctica 6 (pila.py); la interfaz (app.py) solo
muestra lo que aquí se calcula.

Convención de JFLAP: las mayúsculas son variables y cualquier otro carácter es un terminal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from itertools import product

from automata import AutomataInvalido
from gramaticas import Gramatica
from pila import (
    ESTADO_FINAL,
    LIMITE,
    PILA_VACIA,
    AutomataDePila,
    Transicion,
    _nuevo,
    a_pila_vacia,
)

ACEPTA = "acepta"
RECHAZA = "rechaza"
INCONCLUSO = "inconcluso"


def _l(texto: str) -> str:
    return texto if texto else "λ"


# Un color por número de transición: el mismo en el diagrama, en las tablas y en la explicación.
PALETA = ["#C62828", "#1565C0", "#2E7D32", "#EF6C00", "#6A1B9A", "#00838F", "#AD1457", "#827717",
          "#4E342E", "#283593", "#00695C", "#D84315", "#37474F", "#9E9D24", "#5D4037", "#0277BD"]


def color_de(numero: int) -> str:
    return PALETA[(numero - 1) % len(PALETA)]


# ----------------------------------------------------------------------
# Gramática escrita por el usuario
# ----------------------------------------------------------------------

class GramaticaInvalida(ValueError):
    """El texto no es una gramática independiente del contexto."""


_VACIOS = ("", "λ", "ε", "lambda", "!")


def leer_gramatica(texto: str) -> Gramatica:
    """«S -> aSb | λ», una variable por renglón (o separadas por «;»). # comenta.

    Cada lado izquierdo debe ser una sola variable (una letra mayúscula); así la
    gramática es independiente del contexto. La variable inicial es la del
    primer renglón.
    """
    producciones = []
    for linea in (texto or "").replace(";", "\n").splitlines():
        linea = linea.split("#", 1)[0].strip()
        if not linea:
            continue
        partes = re.split(r"->|→|::=", linea)
        if len(partes) != 2:
            raise GramaticaInvalida(f"«{linea}»: se esperaba «A -> α | β».")
        izquierda = partes[0].strip()
        if len(izquierda) != 1 or not izquierda.isupper():
            raise GramaticaInvalida(
                f"«{linea}»: el lado izquierdo debe ser una sola variable (una letra mayúscula) y se encontró "
                f"«{izquierda}». Con más de un símbolo a la izquierda la gramática no es independiente del contexto.")
        for derecha in partes[1].split("|"):
            derecha = "".join(derecha.split())
            if derecha in _VACIOS:
                derecha = ""
            elif "λ" in derecha or "ε" in derecha:
                raise GramaticaInvalida(f"«{linea}»: λ solo puede ser un lado derecho completo.")
            if (izquierda, derecha) not in producciones:
                producciones.append((izquierda, derecha))
    if not producciones:
        raise GramaticaInvalida("Escriba al menos una producción, por ejemplo «S -> aSb | λ».")
    return Gramatica(producciones[0][0], producciones)


def escribir_gramatica(g: Gramatica) -> str:
    """Lo inverso de ``leer_gramatica``: una variable por renglón, la inicial primero."""
    orden = [g.inicial] + [a for a in dict.fromkeys(a for a, _ in g.producciones) if a != g.inicial]
    return "\n".join(f"{a} -> {' | '.join(_l(d) for d in g.de(a))}" for a in orden)


def texto_produccion(p) -> str:
    return f"{p[0]} → {_l(p[1])}"


# ----------------------------------------------------------------------
# Analizador de la gramática
# ----------------------------------------------------------------------

@dataclass
class Analisis:
    """Resultado de ``analizar``: si la gramática genera la cadena y una derivación por la izquierda."""

    gramatica: Gramatica
    cadena: str
    acepta: bool
    derivacion: list = field(default_factory=list)    # formas sentenciales, de la inicial a la cadena
    producciones: list = field(default_factory=list)  # la producción aplicada en cada paso

    @property
    def resultado(self) -> str:
        return ACEPTA if self.acepta else RECHAZA

    def texto(self) -> str:
        return " ⇒ ".join(_l(f) for f in self.derivacion) if self.acepta else "no hay derivación"


def analizar(g: Gramatica, w: str) -> Analisis:
    """Decide si ``w`` ∈ L(G) y reconstruye una derivación por la izquierda.

    Para cada variable X se calcula qué tramos w[i:j] deriva, como el menor
    punto fijo de «X deriva w[i:j] si alguna producción X → s₁…sₖ se reparte
    en tramos consecutivos que derivan sus símbolos». Los tramos son finitos
    y solo se agregan, así que el cálculo siempre termina: el analizador nunca
    queda inconcluso, aunque la gramática tenga producciones λ, unitarias o
    recursión por la izquierda. Cada tramo recuerda en qué vuelta apareció;
    al reconstruir el árbol solo se usan tramos de vueltas anteriores, y eso
    evita los ciclos (A ⇒ B ⇒ A).
    """
    n = len(w)
    vuelta = {}                                     # (X, i, j) -> vuelta en que se encontró
    desde = {x: {} for x in g.variables}            # X -> {i: {j}}
    numero = 0
    cambio = True
    while cambio:
        cambio = False
        numero += 1
        nuevos = []
        for a, derecha in g.producciones:
            for i in range(n + 1):
                fines = {i}
                for s in derecha:
                    if s.isupper():
                        fines = {j for k in fines for j in desde[s].get(k, ())}
                    else:
                        fines = {k + 1 for k in fines if k < n and w[k] == s}
                    if not fines:
                        break
                nuevos += [(a, i, j) for j in fines if (a, i, j) not in vuelta]
        for a, i, j in nuevos:              # se agregan al final: cada vuelta usa solo las anteriores
            if (a, i, j) not in vuelta:
                vuelta[(a, i, j)] = numero
                desde[a].setdefault(i, set()).add(j)
                cambio = True
    if (g.inicial, 0, n) not in vuelta:
        return Analisis(g, w, False)

    def arbol(x, i, j):
        """[variable, producción, hijos] del tramo w[i:j] derivado por x."""
        tope = vuelta[(x, i, j)]

        def repartir(derecha, pos, k):
            if pos == len(derecha):
                return [] if k == j else None
            s = derecha[pos]
            if not s.isupper():
                if k < j and w[k] == s:
                    resto = repartir(derecha, pos + 1, k + 1)
                    return None if resto is None else [(s, k, k + 1)] + resto
                return None
            for m in sorted(desde[s].get(k, ())):
                if m <= j and vuelta[(s, k, m)] < tope:
                    resto = repartir(derecha, pos + 1, m)
                    if resto is not None:
                        return [(s, k, m)] + resto
            return None

        for derecha in g.de(x):
            partes = repartir(derecha, 0, i)
            if partes is not None:
                return [x, (x, derecha), [arbol(*p) if p[0].isupper() else [p[0], None, None] for p in partes]]
        raise AssertionError("tramo sin producción")  # no ocurre: cada tramo se agregó con una producción

    forma = [arbol(g.inicial, 0, n)]
    derivacion, usadas = [g.inicial], []
    while True:
        k = next((i for i, nodo in enumerate(forma) if nodo[1] is not None), None)
        if k is None:
            break
        usadas.append(forma[k][1])
        forma[k:k + 1] = forma[k][2]
        derivacion.append("".join(nodo[0] for nodo in forma))
    return Analisis(g, w, True, derivacion, usadas)


# ----------------------------------------------------------------------
# De gramática a autómata de pila
# ----------------------------------------------------------------------

INICIO, PRODUCCION, LECTURA, SALIDA = "inicio", "producción", "lectura", "salida"


@dataclass
class Paso:
    """Una transición del autómata construido y de dónde sale."""

    numero: int
    tipo: str               # INICIO, PRODUCCION, LECTURA o SALIDA
    origen: str             # «S → aSb», «terminal a»…
    transicion: Transicion
    explicacion: str


@dataclass
class ConversionAPila:
    gramatica: Gramatica
    automata: AutomataDePila
    pasos: list
    fondo: str
    avisos: list = field(default_factory=list)

    def de_tipo(self, tipo: str) -> list:
        return [p for p in self.pasos if p.tipo == tipo]

    @property
    def criterio(self) -> str:
        q = self.automata
        return (f"Aceptación por estado final: la cadena se acepta si algún recorrido consume toda la entrada y "
                f"llega a {next(iter(q.aceptacion))}. A ese estado solo se entra desapilando el fondo {self.fondo}, "
                f"es decir, cuando ya se emparejaron todos los símbolos de una forma sentencial; por eso en ese "
                f"momento la pila también queda vacía y el autómata acepta igual por pila vacía.")

    def tabla(self) -> list[list[str]]:
        filas = [["N.º", "Tipo", "Sale de", "Transición", "Qué hace"]]
        for p in self.pasos:
            filas.append([str(p.numero), p.tipo, p.origen, str(p.transicion), p.explicacion])
        return filas


def gramatica_a_pila(g: Gramatica, nombre: str = "") -> ConversionAPila:
    """Autómata de pila que acepta L(G) simulando derivaciones por la izquierda.

    Es la construcción de JFLAP (Convert CFG to PDA (LL)), con tres estados:

    1. inicio:      δ(q0, λ, Z) ∋ (q1, SZ)   apila la variable inicial sobre el fondo;
    2. producción:  δ(q1, λ, A) ∋ (q1, α)    una transición λ por cada producción A → α;
    3. lectura:     δ(q1, a, a) ∋ (q1, λ)    una por cada terminal: lo lee y lo desapila;
    4. salida:      δ(q1, λ, Z) ∋ (q2, λ)    con el fondo a la vista pasa al estado final.

    La pila guarda lo que falta por derivar de la forma sentencial, con el
    símbolo más a la izquierda en el tope.
    """
    if any(len(a) != 1 or not a.isupper() for a, _ in g.producciones):
        raise GramaticaInvalida("Cada producción debe tener una sola variable en el lado izquierdo.")
    simbolos = set(g.variables) | set(g.terminales)
    avisos = []
    fondo = "Z"
    if fondo in simbolos:
        fondo = _nuevo("XYWVUTRPNMLKJHGFEDCBA#$", simbolos)
        avisos.append(f"La gramática usa Z, así que el fondo de la pila es {fondo}. En JFLAP el fondo siempre es Z: "
                      f"para comparar con JFLAP cambie el nombre de esa variable.")
    q0, q1, q2 = "q0", "q1", "q2"
    pasos = [Paso(1, INICIO, f"variable inicial {g.inicial}", Transicion(q0, "", fondo, g.inicial + fondo, q1),
                  f"Sin leer entrada apila {g.inicial} sobre el fondo {fondo}: la derivación empieza en {g.inicial}.")]
    for a, derecha in g.producciones:
        hace = (f"Si el tope es {a}, lo sustituye por {derecha} (queda {derecha[0]} en el tope)" if derecha
                else f"Si el tope es {a}, lo desapila (la variable deriva λ)")
        pasos.append(Paso(len(pasos) + 1, PRODUCCION, texto_produccion((a, derecha)), Transicion(q1, "", a, derecha, q1),
                          hace + ". No consume entrada."))
    for t in g.terminales:
        pasos.append(Paso(len(pasos) + 1, LECTURA, f"terminal {t}", Transicion(q1, t, t, "", q1),
                          f"Si el tope es {t} y en la entrada sigue {t}, lo lee y lo desapila."))
    pasos.append(Paso(len(pasos) + 1, SALIDA, f"fondo {fondo}", Transicion(q1, "", fondo, "", q2),
                      f"Si en el tope está el fondo {fondo}, ya no queda nada por derivar: lo desapila y pasa al "
                      f"estado final {q2}."))
    pda = AutomataDePila([q0, q1, q2], q0, [q2], [p.transicion for p in pasos], fondo, ESTADO_FINAL,
                         nombre or "gic-a-adp").validar()
    return ConversionAPila(g, pda, pasos, fondo, avisos)


# ----------------------------------------------------------------------
# De autómata de pila a gramática (tripletas)
# ----------------------------------------------------------------------

S = ("S",)   # la variable inicial; las demás variables son tripletas (p, X, q)
_LETRAS = "ABCDEFGHIJKLMNOPQRTUVWXYZΓΔΘΛΞΠΣΦΨΩ"


def nombre_variable(v, nombres: dict | None = None) -> str:
    if nombres and v in nombres:
        return nombres[v]
    return "S" if v == S else "[" + " ".join(v) + "]"


def produccion_general(p, nombres: dict | None = None) -> str:
    """Una producción con tripletas como texto: «[A Z B] → 0 [A 0 B]»."""
    separador = "" if nombres else " "
    cuerpo = separador.join(nombre_variable(s, nombres) if isinstance(s, tuple) else s for s in p[1])
    return f"{nombre_variable(p[0], nombres)} → {cuerpo or 'λ'}"


@dataclass
class Aporte:
    """Las producciones que aporta una transición del autómata."""

    numero: int
    transicion: Transicion
    producciones: list
    utiles: list = field(default_factory=list)   # las que sobreviven al quitar los símbolos inútiles


@dataclass
class ConversionAGramatica:
    original: AutomataDePila
    preparado: AutomataDePila       # acepta por pila vacía y cada transición saca un solo símbolo
    notas: list                     # cómo se trató el criterio de aceptación y la normalización
    iniciales: list                 # S → [q0 Z0 q] para cada estado q
    aportes: list
    inutiles: list                  # variables eliminadas por no generar o no ser alcanzables
    utiles: list                    # producciones que quedan al quitar los símbolos inútiles
    simplificadas: list             # después de sustituir las variables triviales
    sustituciones: list             # texto de cada sustitución hecha
    nombres: dict                   # tripleta -> letra
    gramatica: Gramatica
    vacio: bool                     # el lenguaje es ∅

    @property
    def completas(self) -> list:
        return self.iniciales + [p for a in self.aportes for p in a.producciones]


def preparar_para_tripletas(pda: AutomataDePila) -> tuple[AutomataDePila, list]:
    """Deja el autómata como lo necesita la construcción por tripletas y explica cada cambio.

    La construcción supone aceptación por pila vacía y que cada transición
    saca exactamente un símbolo. Si el autómata acepta por estado final se
    convierte primero a pila vacía (fondo nuevo y estado vaciador). Una
    transición que no saca nada se repite para cada símbolo X de la pila
    (saca X y lo vuelve a meter debajo); una que saca varios se parte en una
    cadena de transiciones λ con estados intermedios.
    """
    pda.validar()
    notas = []
    if pda.criterio == ESTADO_FINAL:
        pda = a_pila_vacia(pda)
        fondo = pda.transiciones[0].mete[-1]
        notas.append(
            f"El autómata acepta por estado final y la construcción por tripletas necesita pila vacía. Se convirtió "
            f"así: el estado inicial nuevo {pda.inicial} coloca el fondo {fondo} debajo de {pda.simbolo_inicial} "
            f"(para que la pila no se vacíe fuera de un estado final) y de cada estado final sale una transición λ "
            f"al estado vaciador {pda.estados[-1]}, que desapila todo. El lenguaje aceptado es el mismo.")
    else:
        notas.append("El autómata ya acepta por pila vacía: sus estados finales no intervienen y la construcción se "
                     "aplica directamente.")
        if any(not t.saca for t in pda.transiciones):
            # Una transición que no saca nada puede usarse con la pila vacía; con un fondo propio eso no se pierde.
            gamma = pda.alfabeto_pila
            fondo = _nuevo("XYWVUTRPNMLKJHGFEDCBA#$", gamma)
            i = _nuevo(["i"] + [f"i{k}" for k in range(1, 50)], pda.estados)
            v = _nuevo(["v"] + [f"v{k}" for k in range(1, 50)], pda.estados)
            trans = [Transicion(i, "", pda.simbolo_inicial, pda.simbolo_inicial + fondo, pda.inicial)]
            trans += pda.transiciones + [Transicion(q, "", fondo, "", v) for q in pda.estados]
            pda = AutomataDePila([i] + pda.estados + [v], i, [], trans, pda.simbolo_inicial, PILA_VACIA,
                                 pda.nombre).validar()
            notas.append(f"Hay transiciones que no sacan ningún símbolo; se agregó el fondo {fondo} (estado inicial "
                         f"{i}) y el estado {v}, al que se pasa desapilando {fondo} cuando la pila original quedó "
                         f"vacía.")
    gamma = pda.alfabeto_pila
    estados, trans, intermedios = list(pda.estados), [], 0
    for t in pda.transiciones:
        if len(t.saca) == 1:
            trans.append(t)
        elif not t.saca:
            trans += [Transicion(t.origen, t.lee, x, t.mete + x, t.destino) for x in gamma]
        else:
            origen, lee = t.origen, t.lee
            for k, x in enumerate(t.saca):
                if k == len(t.saca) - 1:
                    trans.append(Transicion(origen, lee, x, t.mete, t.destino))
                else:
                    intermedios += 1
                    medio = _nuevo([f"m{n}" for n in range(intermedios, intermedios + 200)], estados)
                    estados.append(medio)
                    trans.append(Transicion(origen, lee, x, "", medio))
                    origen, lee = medio, ""
    if trans != pda.transiciones:
        notas.append("Se normalizaron las transiciones para que cada una saque exactamente un símbolo de la pila.")
    preparado = AutomataDePila(estados, pda.inicial, [], trans, pda.simbolo_inicial, PILA_VACIA, pda.nombre).validar()
    return preparado, notas


def forma_jflap(pda: AutomataDePila) -> AutomataDePila:
    """Autómata equivalente en la forma que exige JFLAP para Convert > Convert to Grammar.

    JFLAP pide un solo estado final, que a él solo se llegue desapilando Z y
    que cada transición saque un símbolo y meta cero o dos. A partir del
    autómata preparado para tripletas (pila vacía, un símbolo por transición):

    * Z queda reservado como fondo: si el autómata lo usaba, se renombra;
    * un estado inicial nuevo apila el símbolo inicial sobre Z, y desde cada
      estado se pasa al estado final nuevo desapilando Z (la pila original
      quedó vacía);
    * una transición que mete un solo símbolo Y mete «relleno Y» y pasa por un
      estado intermedio que desapila el relleno; una que mete más de dos se
      parte en transiciones λ que meten de dos en dos.

    El resultado acepta por estado final el mismo lenguaje.
    """
    base, _ = preparar_para_tripletas(pda)
    gamma = set(base.alfabeto_pila)
    otro = _nuevo("XYWVUTRPNMLKJHGFEDCBA#$", gamma) if "Z" in gamma else "Z"
    relleno = _nuevo("DRXYWVUTPNMLKJHGFECBA#$", gamma | {otro, "Z"})

    def ren(simbolos):
        return simbolos.replace("Z", otro)

    estados = list(base.estados)

    def nuevo_estado(prefijo):
        q = _nuevo([f"{prefijo}{k}" for k in range(1, 500)], estados)
        estados.append(q)
        return q

    inicial, final = nuevo_estado("i"), None
    trans = [Transicion(inicial, "", "Z", ren(base.simbolo_inicial) + "Z", base.inicial)]
    for t in base.transiciones:
        saca, mete = ren(t.saca), ren(t.mete)
        if len(mete) in (0, 2):
            trans.append(Transicion(t.origen, t.lee, saca, mete, t.destino))
        elif len(mete) == 1:
            medio = nuevo_estado("m")
            trans.append(Transicion(t.origen, t.lee, saca, relleno + mete, medio))
            trans.append(Transicion(medio, "", relleno, "", t.destino))
        else:
            # Mete Y₁…Yₖ: primero Yₖ₋₁Yₖ y después, de derecha a izquierda, cada Yⱼ sobre Yⱼ₊₁.
            origen, lee, tope = t.origen, t.lee, saca
            for j in range(len(mete) - 2, -1, -1):
                destino = t.destino if j == 0 else nuevo_estado("m")
                trans.append(Transicion(origen, lee, tope, mete[j:j + 2], destino))
                origen, lee, tope = destino, "", mete[j]
    final = nuevo_estado("f")
    trans += [Transicion(q, "", "Z", "", final) for q in base.estados]
    return AutomataDePila(estados, inicial, [final], trans, "Z", ESTADO_FINAL, f"{pda.nombre}-JFLAP").validar()


def _generadoras(producciones) -> set:
    listas = set()
    cambio = True
    while cambio:
        cambio = False
        for cabeza, cuerpo in producciones:
            if cabeza not in listas and all(s in listas for s in cuerpo if isinstance(s, tuple)):
                listas.add(cabeza)
                cambio = True
    return listas


def _alcanzables(producciones) -> list:
    orden, k = [S], 0
    while k < len(orden):
        for cabeza, cuerpo in producciones:
            if cabeza == orden[k]:
                orden += [s for s in dict.fromkeys(cuerpo) if isinstance(s, tuple) and s not in orden]
        k += 1
    return orden


def _sin_inutiles(producciones) -> list:
    buenas = _generadoras(producciones)
    producciones = [p for p in producciones
                    if p[0] in buenas and all(s in buenas for s in p[1] if isinstance(s, tuple))]
    vivas = set(_alcanzables(producciones))
    return list(dict.fromkeys(p for p in producciones if p[0] in vivas))


def _sustituir(producciones) -> tuple[list, list]:
    """Quita las variables triviales sin cambiar el lenguaje.

    Una variable distinta de S con una sola producción hecha solo de
    terminales se sustituye por esa cadena en todos los lados derechos; una
    producción unitaria S → V se sustituye por las producciones de V.
    """
    hechas = []
    while True:
        cuerpos = {}
        for cabeza, cuerpo in producciones:
            cuerpos.setdefault(cabeza, []).append(cuerpo)
        trivial = next((v for v, c in cuerpos.items() if v != S and len(c) == 1
                        and not any(isinstance(s, tuple) for s in c[0])), None)
        if trivial is not None:
            valor = cuerpos[trivial][0]
            hechas.append(f"{nombre_variable(trivial)} solo produce {''.join(valor) or 'λ'}: se sustituye")
            producciones = [(c, tuple(x for s in cuerpo for x in (valor if s == trivial else (s,))))
                            for c, cuerpo in producciones if c != trivial]
        else:
            unitaria = next((p for p in producciones if p[0] == S and len(p[1]) == 1
                             and isinstance(p[1][0], tuple) and p[1][0] != S), None)
            if unitaria is None:
                break
            v = unitaria[1][0]
            if len(cuerpos[S]) == 1:
                # S → V es la única producción de S: V y S generan lo mismo y V pasa a llamarse S.
                hechas.append(f"S → {nombre_variable(v)} es la única producción de S: {nombre_variable(v)} pasa a "
                              f"ser S")
                producciones = [(S if c == v else c, tuple(S if s == v else s for s in cuerpo))
                                for c, cuerpo in producciones if (c, cuerpo) != unitaria]
            else:
                hechas.append(f"S → {nombre_variable(v)} es unitaria: S toma las producciones de {nombre_variable(v)}")
                k = producciones.index(unitaria)
                producciones = producciones[:k] + [(S, c) for c in cuerpos.get(v, [])] + producciones[k + 1:]
        producciones = _sin_inutiles(list(dict.fromkeys(producciones)))
    return producciones, hechas


def pila_a_gramatica(pda: AutomataDePila, sustituir: bool = True) -> ConversionAGramatica:
    """Gramática independiente del contexto equivalente a ``pda`` (construcción por tripletas).

    La variable [p X q] genera las cadenas que llevan al autómata del estado p
    al estado q quitando, en total, el símbolo X de la pila. Entonces:

    * S → [q0 Z0 q] para cada estado q (la pila inicial Z0 debe desaparecer);
    * δ(p, a, X) ∋ (r, λ) aporta [p X r] → a;
    * δ(p, a, X) ∋ (r, Y₁…Yₖ) aporta, para cada elección de estados r₁…rₖ,
      [p X rₖ] → a [r Y₁ r₁][r₁ Y₂ r₂]…[rₖ₋₁ Yₖ rₖ].

    Después se eliminan las variables que no generan ninguna cadena o que no
    se alcanzan desde S y, si ``sustituir``, las variables triviales.
    """
    preparado, notas = preparar_para_tripletas(pda)
    if any(a.isupper() for a in preparado.alfabeto):
        raise AutomataInvalido("El alfabeto de entrada tiene mayúsculas, que en la gramática serían variables.")
    estados = preparado.estados
    iniciales = [(S, ((preparado.inicial, preparado.simbolo_inicial, q),)) for q in estados]
    aportes = []
    for n, t in enumerate(preparado.transiciones, 1):
        lee = tuple(t.lee)
        producciones = []
        if not t.mete:
            producciones.append(((t.origen, t.saca, t.destino), lee))
        else:
            for elegidos in product(estados, repeat=len(t.mete)):
                desde, cuerpo = t.destino, []
                for y, r in zip(t.mete, elegidos):
                    cuerpo.append((desde, y, r))
                    desde = r
                producciones.append(((t.origen, t.saca, elegidos[-1]), lee + tuple(cuerpo)))
        aportes.append(Aporte(n, t, producciones))
    completas = iniciales + [p for a in aportes for p in a.producciones]
    utiles = _sin_inutiles(completas)
    for a in aportes:
        a.utiles = [p for p in a.producciones if p in utiles]
    todas = list(dict.fromkeys(v for p in completas for v in (p[0],) + p[1] if isinstance(v, tuple) and v != S))
    vivas = {p[0] for p in utiles}
    inutiles = [v for v in todas if v not in vivas]
    simplificadas, hechas = _sustituir(utiles) if sustituir else (utiles, [])
    vacio = not any(p[0] == S for p in simplificadas)
    libres = [c for c in _LETRAS if c not in preparado.alfabeto]
    orden = [v for v in _alcanzables(simplificadas) if v != S]
    if len(orden) > len(libres):
        raise AutomataInvalido(f"La gramática necesita {len(orden)} variables y solo hay {len(libres)} letras libres.")
    nombres = {S: "S", **dict(zip(orden, libres))}
    if vacio:
        gramatica = Gramatica("S", [("S", "S")])   # S → S no genera ninguna cadena: L = ∅
    else:
        gramatica = Gramatica("S", [(nombres[c], "".join(nombres[s] if isinstance(s, tuple) else s for s in cuerpo))
                                    for c, cuerpo in simplificadas])
    return ConversionAGramatica(pda, preparado, notas, iniciales, aportes, inutiles, utiles, simplificadas, hechas,
                                nombres, gramatica, vacio)


# ----------------------------------------------------------------------
# Comparación de modelos
# ----------------------------------------------------------------------

@dataclass
class Resultado:
    """Lo que un modelo dice de una cadena."""

    estado: str                 # ACEPTA, RECHAZA o INCONCLUSO
    detalle: str = ""           # la derivación o el recorrido que lo justifica
    configuraciones: int = 0    # configuraciones exploradas (autómatas)

    @property
    def concluyente(self) -> bool:
        return self.estado != INCONCLUSO


def procesar(modelo, w: str, limite: int = LIMITE) -> Resultado:
    """Procesa ``w`` con una gramática (analizador) o con un autómata de pila (simulador de la Práctica 6)."""
    if isinstance(modelo, Gramatica):
        a = analizar(modelo, w)
        return Resultado(a.resultado, a.texto() if a.acepta else "")
    ex = modelo.explorar(w, limite, detener_al_aceptar=True)
    if ex.acepta:
        ruta = ex.recorrido(ex.aceptadas[0])
        return Resultado(ACEPTA, " ⊢ ".join(str(c) for _, c in ruta), ex.total)
    if ex.truncada:
        return Resultado(INCONCLUSO, f"se exploraron {ex.total} configuraciones sin encontrar aceptación", ex.total)
    return Resultado(RECHAZA, "", ex.total)


COINCIDEN, DISCREPANCIA, SIN_COMPARAR = "coinciden", "DISCREPANCIA", "sin comparar"


@dataclass
class Fila:
    cadena: str
    resultados: dict   # nombre del modelo -> Resultado

    @property
    def comparacion(self) -> str:
        concluyentes = {r.estado for r in self.resultados.values() if r.concluyente}
        if len(concluyentes) > 1:
            return DISCREPANCIA
        if len(concluyentes) == 1 and all(r.concluyente for r in self.resultados.values()):
            return COINCIDEN
        return SIN_COMPARAR


@dataclass
class Reporte:
    """El resultado de cada modelo para cada cadena."""

    modelos: list
    filas: list
    limite: int = LIMITE

    @property
    def discrepancias(self) -> list:
        return [f for f in self.filas if f.comparacion == DISCREPANCIA]

    @property
    def inconclusas(self) -> list:
        return [f for f in self.filas if any(not r.concluyente for r in f.resultados.values())]

    @property
    def refutada(self) -> bool:
        return bool(self.discrepancias)

    def conclusion(self) -> str:
        if self.refutada:
            cadenas = ", ".join(_l(f.cadena) for f in self.discrepancias)
            return (f"Equivalencia REFUTADA: los modelos dan resultados concluyentes distintos en {cadenas}. Basta "
                    f"una discrepancia para que los lenguajes no sean iguales.")
        probadas = len(self.filas) - len(self.inconclusas)
        texto = (f"Los modelos coinciden en las {probadas} cadenas con resultado concluyente. Las coincidencias "
                 f"respaldan los casos probados; la equivalencia para todas las cadenas la justifica la construcción.")
        if self.inconclusas:
            cadenas = ", ".join(_l(f.cadena) for f in self.inconclusas)
            texto += (f" Quedaron inconclusas {len(self.inconclusas)} ({cadenas}): la exploración del autómata llegó "
                      f"al límite de {self.limite} configuraciones sin aceptar, y eso no prueba ni refuta nada.")
        return texto

    def tabla(self) -> list[list[str]]:
        filas = [["Cadena"] + list(self.modelos) + ["Comparación"]]
        for f in self.filas:
            filas.append([_l(f.cadena)] + [f.resultados[m].estado for m in self.modelos] + [f.comparacion])
        return filas

    def a_markdown(self, titulo: str = "Reporte de equivalencia") -> str:
        tabla = self.tabla()
        lineas = [f"# {titulo}", "", "| " + " | ".join(tabla[0]) + " |", "|" + "---|" * len(tabla[0])]
        lineas += ["| " + " | ".join(fila) + " |" for fila in tabla[1:]]
        lineas += ["", self.conclusion(), "", "## Justificación de cada resultado", ""]
        for f in self.filas:
            for m in self.modelos:
                r = f.resultados[m]
                if r.detalle:
                    lineas.append(f"- `{_l(f.cadena)}` en {m} ({r.estado}): {r.detalle}")
        return "\n".join(lineas) + "\n"


def comparar(modelos: dict, cadenas, limite: int = LIMITE) -> Reporte:
    """Procesa cada cadena con cada modelo de ``modelos`` ({nombre: gramática o autómata de pila})."""
    cadenas = list(dict.fromkeys(cadenas))
    return Reporte(list(modelos), [Fila(w, {n: procesar(m, w, limite) for n, m in modelos.items()}) for w in cadenas],
                   limite)


def leer_cadenas(texto: str) -> list[str]:
    """Cadenas separadas por comas o saltos de línea; λ (o un renglón «λ») es la cadena vacía."""
    cadenas = []
    for parte in re.split(r"[,\n]", texto or ""):
        parte = parte.strip()
        if parte:
            cadenas.append("" if parte in _VACIOS else parte)
    return list(dict.fromkeys(cadenas))
