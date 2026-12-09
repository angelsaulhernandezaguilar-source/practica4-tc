"""Práctica 7, Ejercicio 1: los casos de la Lista 6 (equivalencia entre GIC y autómatas de pila).

``DE_AUTOMATA`` son los autómatas de pila que se convierten en gramática (ejemplo de clase,
reactivos 368 y 369 y un autómata propio para el puntaje adicional). ``DE_GRAMATICA`` son las
gramáticas que se convierten en autómata de pila (la del ejemplo de clase y los reactivos 377
a 380). Las conversiones las calcula src/equivalencia.py; aquí solo están los datos de partida
y las cadenas con las que se prueban el modelo de partida y el resultado.

Convenciones de JFLAP: el símbolo inicial de la pila es Z (el α₀ de la lista) y en
«q, lee, saca -> destino, mete» el primer símbolo de ``mete`` queda en el tope.

    python herramientas/practica7_catalogo.py      # escribe pila/practica7 y gramaticas/practica7
"""

import pathlib
import sys
from dataclasses import dataclass

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from equivalencia import (  # noqa: E402
    ConversionAGramatica,
    ConversionAPila,
    escribir_gramatica,
    forma_jflap,
    gramatica_a_pila,
    leer_gramatica,
    pila_a_gramatica,
)
from gramaticas import Gramatica, a_jff  # noqa: E402
from pila import ESTADO_FINAL, PILA_VACIA, AutomataDePila, guardar, leer_transiciones  # noqa: E402
from visualizacion import posiciones_rotuladas  # noqa: E402

PILAS = RAIZ / "pila" / "practica7"
GRAMATICAS = RAIZ / "gramaticas" / "practica7"


def _estados(texto):
    vistos = []
    for t in leer_transiciones(texto):
        for q in (t.origen, t.destino):
            if q not in vistos:
                vistos.append(q)
    return vistos


@dataclass
class DeAutomata:
    """Un autómata de pila que se convierte en gramática."""

    nombre: str
    ejercicio: str
    titulo: str
    enunciado: str
    lenguaje: str
    criterio: str
    finales: list
    transiciones: str
    dentro: list
    fuera: list
    paso: str            # cadena aceptada de la que se muestra la derivación y el recorrido
    idea: str = ""
    # El estado final solo se alcanza desapilando el fondo: el autómata acepta lo mismo por
    # estado final (como lo simula JFLAP) que por pila vacía (como lo usa la construcción).
    vacia_tambien: bool = False

    @property
    def para_jflap(self) -> str:
        """El .jff que se le da a JFLAP en Convert to Grammar: el mismo autómata o su forma normalizada."""
        return self.nombre if self.vacia_tambien else f"{self.nombre}-JFLAP"

    def automata_jflap(self) -> AutomataDePila:
        return self.automata() if self.vacia_tambien else forma_jflap(self.automata())

    def automata(self) -> AutomataDePila:
        return AutomataDePila(_estados(self.transiciones), _estados(self.transiciones)[0], self.finales,
                              leer_transiciones(self.transiciones), "Z", self.criterio, self.nombre).validar()

    def conversion(self) -> ConversionAGramatica:
        pda = self.automata()
        return pila_a_gramatica(pda.con_criterio(PILA_VACIA) if self.vacia_tambien else pda)

    @property
    def cadenas(self) -> list:
        return self.dentro + self.fuera


@dataclass
class DeGramatica:
    """Una gramática que se convierte en autómata de pila."""

    nombre: str
    ejercicio: str
    titulo: str
    enunciado: str
    texto: str
    lenguaje: str
    dentro: list
    fuera: list
    paso: str
    nota: str = ""

    def gramatica(self) -> Gramatica:
        return leer_gramatica(self.texto)

    def conversion(self) -> ConversionAPila:
        return gramatica_a_pila(self.gramatica(), f"{self.nombre}-ADP")

    @property
    def cadenas(self) -> list:
        return self.dentro + self.fuera


CLASE = ["", "ab", "aabb", "aaabbb"], ["abab", "aabbab", "a", "b", "ba", "aab", "abb"]

DE_AUTOMATA = [
    DeAutomata(
        "clase", "ejemplo de clase", "Ejemplo de clase: L = {aⁿbⁿ : n ≥ 0}",
        "Convertir en gramática el autómata de pila de L = {aⁿbⁿ : n ≥ 0} y comprobar que el autómata, la "
        "gramática y el autómata que se obtiene de la gramática aceptan λ, ab y aabb y rechazan abab y aabbab.",
        "L = {aⁿbⁿ : n ≥ 0}", ESTADO_FINAL, ["q2"], """
            q0, a, Z -> q0, AZ
            q0, a, A -> q0, AA
            q0, b, A -> q1, λ
            q1, b, A -> q1, λ
            q1, λ, Z -> q2, λ
            q0, λ, Z -> q2, λ""",
        *CLASE, "aabb",
        "Cada a apila una A y cada b desapila una. Cuando vuelve a verse Z (tantas b como a, o ninguna letra) se "
        "desapila y se pasa a q2. El autómata ya está en la forma que pide JFLAP para convertirlo: un solo estado "
        "final, cada transición saca un símbolo y mete cero o dos, y al final se llega desapilando Z.",
        vacia_tambien=True),
    DeAutomata(
        "L6-368", "368", "Reactivo 368: autómata de la Figura 1",
        "Encuentre una gramática independiente del contexto G tal que L(A) = L(G) para el autómata con pila de la "
        "Figura 1 (acepta por pila vacía; α₀ se escribe Z).",
        "N(A), el lenguaje que el autómata de la Figura 1 acepta por pila vacía", PILA_VACIA, [], """
            A, 0, Z -> A, 0
            A, 1, Z -> A, 1
            A, 0, 1 -> A, λ
            A, 1, 0 -> B, 00
            A, 0, 1 -> B, λ
            B, 0, 0 -> B, λ
            B, 1, 1 -> B, λ
            B, 0, 1 -> A, 10
            B, 1, 0 -> A, 01""",
        ["10", "0100", "01011001", "01110010"], ["", "0", "1", "01", "00", "100", "0101", "0110", "1010", "010"],
        "0100",
        "La primera transición sustituye el fondo Z por el símbolo leído, así que la pila sí puede vaciarse. Todas "
        "las transiciones sacan exactamente un símbolo: no hace falta normalizar para la construcción por tripletas."),
    DeAutomata(
        "L6-369", "369", "Reactivo 369: autómata de la Figura 2",
        "Encuentre una gramática independiente del contexto G tal que L(A) = L(G) para el autómata con pila de la "
        "Figura 2 (acepta por pila vacía; α₀ se escribe Z).",
        "N(A), el lenguaje que el autómata de la Figura 2 acepta por pila vacía", PILA_VACIA, [], """
            A, 0, Z -> A, 0
            A, 1, Z -> A, 1
            A, 1, 1 -> A, λ
            A, 0, 0 -> A, λ
            A, 1, 0 -> B, 00
            A, 0, 1 -> B, 11
            B, 1, 0 -> B, 1
            B, 0, 1 -> B, 0
            B, 1, 1 -> A, 11
            B, 0, 0 -> A, 00""",
        ["00", "11", "010000", "101111", "0111110", "1000001"], ["", "0", "1", "01", "10", "000", "0100", "0101",
                                                                  "1111", "01000"],
        "010000",
        "Solo las transiciones del estado A desapilan; por eso ninguna tripleta que termine en B genera cadenas y "
        "la simplificación las elimina todas."),
    DeAutomata(
        "propio", "puntaje adicional", "Autómata propio: igual número de a que de b",
        "Puntaje adicional: repetir la conversión manual con un autómata original distinto del ejemplo de clase. "
        "Se eligió L = {w ∈ {a, b}* : w tiene tantas a como b}, que no obliga a que las a vayan antes que las b.",
        "L = {w ∈ {a, b}* : nₐ(w) = n_b(w)}", ESTADO_FINAL, ["q1"], """
            q0, a, Z -> q0, AZ
            q0, b, Z -> q0, BZ
            q0, a, A -> q0, AA
            q0, b, B -> q0, BB
            q0, b, A -> q0, λ
            q0, a, B -> q0, λ
            q0, λ, Z -> q1, λ""",
        ["", "ab", "ba", "abba", "baab", "aabbab", "bbaaba"], ["a", "b", "aa", "aab", "abb", "aba", "ababa", "bbbaa"],
        "abba",
        "La pila guarda lo que sobra: A por cada a sin pareja y B por cada b sin pareja. Una letra del otro tipo "
        "desapila; del mismo tipo apila. Con Z a la vista no sobra nada y se puede pasar a q1 desapilándola.",
        vacia_tambien=True),
]


def _gramatica_de_clase() -> str:
    return escribir_gramatica(DE_AUTOMATA[0].conversion().gramatica)


DE_GRAMATICA = [
    DeGramatica(
        "clase-GIC", "ejemplo de clase", "Ejemplo de clase: la gramática obtenida, de vuelta a autómata",
        "Convertir en autómata de pila la gramática que se obtuvo del autómata del ejemplo de clase.",
        _gramatica_de_clase(), "L = {aⁿbⁿ : n ≥ 0}", *CLASE, "aabb",
        "Es el tercer modelo del ejemplo de clase: debe aceptar y rechazar lo mismo que el autómata de partida y "
        "que la gramática."),
    DeGramatica(
        "L6-377", "377", "Reactivo 377: gramática en Forma Normal de Greibach",
        "Obtenga el AP correspondiente a la gramática G = ({a, b, c, d}, {S, A, B}, S, P): "
        "S ::= aSB | bA | b | d, A ::= bA | b, B ::= c.",
        "S -> aSB | bA | b | d\nA -> bA | b\nB -> c", "L = {aⁿ x cⁿ : n ≥ 0, x ∈ b⁺ ∪ {d}}",
        ["b", "d", "bb", "abc", "adc", "aabbcc"], ["", "a", "c", "ab", "bc", "db", "abcc", "aabc", "abd"], "aabbcc",
        "La gramática está en Forma Normal de Greibach, pero la construcción general no lo necesita: se aplica igual "
        "que a cualquier otra gramática."),
    DeGramatica(
        "L6-378", "378", "Reactivo 378",
        "Convierte la gramática S → 0S1 | E, E → 1E0 | S | ε en un AP que acepte por pila vacía, donde S es el "
        "inicial.",
        "S -> 0S1 | E\nE -> 1E0 | S | λ", "cadenas formadas por bloques anidados 0…1 y 1…0",
        ["", "01", "10", "0011", "0101", "1010", "1100", "011001"], ["0", "1", "00", "11", "010", "0110", "1001",
                                                                     "0100"],
        "0101",
        "Tiene una producción λ y un ciclo de producciones unitarias (S ⇒ E ⇒ S). En el autómata ese ciclo es un "
        "ciclo de transiciones λ que no cambia la pila, y la exploración no lo repite."),
    DeGramatica(
        "L6-379", "379", "Reactivo 379",
        "Convierte la gramática S → aEE, E → aE | bE | a en un AP que acepte por pila vacía.",
        "S -> aEE\nE -> aE | bE | a", "cadenas que empiezan con a, terminan con a y tienen otra a intermedia",
        ["aaa", "abaa", "aaba", "aaaa", "ababa", "abbaa"], ["", "a", "b", "aa", "ab", "aab", "aba", "baa", "abab"],
        "abaa"),
    DeGramatica(
        "L6-380", "380", "Reactivo 380",
        "Convierte la gramática S → E1 | S0 | 1S0, E → 0F0 | 1E | 1, F → 1 | 0 | SE en un AP que acepte por pila "
        "vacía.",
        "S -> E1 | S0 | 1S0\nE -> 0F0 | 1E | 1\nF -> 1 | 0 | SE", "L(G) (no tiene una descripción corta)",
        ["11", "110", "111", "0001", "0101", "1110", "1100"], ["", "0", "1", "00", "01", "10", "010", "1010", "0011"],
        "0101",
        "S → S0 es recursiva por la izquierda: la transición λ, S / S0 se puede repetir sin leer nada y la pila "
        "crece sin límite. Con una cadena del lenguaje el autómata encuentra pronto un recorrido que acepta; con "
        "una que no pertenece, la exploración nunca termina por sí sola y se corta en el límite: el resultado del "
        "autómata es «inconcluso», no «rechaza»."),
]

CASOS = {c.nombre: c for c in DE_AUTOMATA + DE_GRAMATICA}


def main():
    PILAS.mkdir(parents=True, exist_ok=True)
    GRAMATICAS.mkdir(parents=True, exist_ok=True)

    def escribir_pila(pda, nombre):
        pda.nombre = nombre
        guardar(pda, PILAS / f"{nombre}.jff", posiciones_rotuladas(pda.esqueleto()))

    def escribir_gramatica_jff(g, nombre):
        (GRAMATICAS / f"{nombre}.jff").write_text(a_jff(g), encoding="utf-8", newline="\n")

    for caso in DE_AUTOMATA:
        c = caso.conversion()
        escribir_pila(caso.automata(), caso.nombre)
        escribir_gramatica_jff(c.gramatica, f"{caso.nombre}-GIC")
        if not caso.vacia_tambien:
            escribir_pila(caso.automata_jflap(), caso.para_jflap)
        print(f"{caso.nombre}: {len(c.completas)} producciones, {len(c.gramatica.producciones)} al simplificar")
    for caso in DE_GRAMATICA:
        c = caso.conversion()
        if caso.nombre != "clase-GIC":      # esa gramática ya la escribió el ejemplo de clase
            escribir_gramatica_jff(caso.gramatica(), caso.nombre)
        escribir_pila(c.automata, f"{caso.nombre}-ADP")
        print(f"{caso.nombre}: autómata con {len(c.automata.transiciones)} transiciones")


if __name__ == "__main__":
    main()
