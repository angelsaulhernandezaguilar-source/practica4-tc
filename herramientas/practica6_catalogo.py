"""Práctica 6, Ejercicio 1: los autómatas de pila de la Lista 5 (sección «Autómatas con Pila»).

Cada entrada de AUTOMATAS define un autómata con las convenciones de JFLAP: el
símbolo inicial de la pila es Z y en «q, lee, saca -> destino, mete» el primer
símbolo de ``mete`` queda en el tope. ``dentro`` y ``fuera`` son las cadenas
que se prueban en JFLAP y en el software; ``paso_si`` y ``paso_no`` las que se
recorren paso a paso (una aceptada y una rechazada).

    python herramientas/practica6_catalogo.py      # escribe pila/practica6/*.jff
"""

import pathlib
import sys
from dataclasses import dataclass

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from pila import ESTADO_FINAL, PILA_VACIA, AutomataDePila, a_estado_final, guardar, leer_transiciones  # noqa: E402
from visualizacion import posiciones_rotuladas  # noqa: E402

CARPETA = RAIZ / "pila" / "practica6"


@dataclass
class Caso:
    nombre: str
    ejercicio: str
    lenguaje: str
    criterio: str
    finales: list
    transiciones: str
    dentro: list
    fuera: list
    paso_si: str
    paso_no: str
    idea: str = ""
    derivado_de: str = ""

    def automata(self) -> AutomataDePila:
        if self.derivado_de:
            r = a_estado_final(CASOS[self.derivado_de].automata())
            r.nombre = self.nombre
            return r
        return AutomataDePila(_estados(self.transiciones), _estados(self.transiciones)[0], self.finales,
                              leer_transiciones(self.transiciones), "Z", self.criterio, self.nombre).validar()

    @property
    def cadenas(self) -> list:
        return self.dentro + self.fuera


def _estados(texto):
    vistos = []
    for t in leer_transiciones(texto):
        for q in (t.origen, t.destino):
            if q not in vistos:
                vistos.append(q)
    return vistos


AUTOMATAS = [
    Caso("L5-345", "345", "L = {0ⁿ1ⁿ : n ≥ 0}", ESTADO_FINAL, ["q2"], """
            q0, 0, Z -> q0, AZ
            q0, 0, A -> q0, AA
            q0, 1, A -> q1, λ
            q1, 1, A -> q1, λ
            q0, λ, Z -> q2, Z
            q1, λ, Z -> q2, Z""",
         ["", "01", "0011", "000111"], ["0", "1", "10", "001", "011", "00111", "0101"], "0011", "00111",
         "Cada 0 apila una A y cada 1 desapila una. Solo cuando vuelve a verse Z (tantos unos como ceros) se "
         "pasa con λ al estado final q2, del que no sale ninguna transición."),
    Caso("L5-346", "346", "L = {aⁱbʲcᵏ : i = j o j = k}", ESTADO_FINAL, ["p2", "r3"], """
            q0, λ, Z -> p0, Z
            q0, λ, Z -> r0, Z
            p0, a, Z -> p0, AZ
            p0, a, A -> p0, AA
            p0, λ, λ -> p1, λ
            p1, b, A -> p1, λ
            p1, λ, Z -> p2, Z
            p2, c, Z -> p2, Z
            r0, a, Z -> r0, Z
            r0, λ, Z -> r1, Z
            r1, b, Z -> r1, BZ
            r1, b, B -> r1, BB
            r1, λ, λ -> r2, λ
            r2, c, B -> r2, λ
            r2, λ, Z -> r3, Z""",
         ["", "a", "c", "ab", "bc", "abc", "aabbc", "abbcc", "aabbcc"], ["b", "ba", "aab", "bcc", "acb", "abbc", "aaabbc"],
         "aabbcc", "aaabbc",
         "No determinista: al inicio se elige con λ qué igualdad se comprueba. La rama p cuenta las a con A y las "
         "empareja con las b (i = j), y después lee cualquier número de c. La rama r deja pasar las a, cuenta las b "
         "con B y las empareja con las c (j = k)."),
    Caso("L5-347", "347", "L = {w ∈ {0,1}* : |w|₀ = 2|w|₁}", ESTADO_FINAL, ["q2"], """
            q0, 0, Z -> q0, CZ
            q0, 0, C -> q0, CC
            q0, 0, U -> q0, λ
            q0, 1, Z -> q0, UUZ
            q0, 1, U -> q0, UUU
            q0, 1, C -> q1, λ
            q1, λ, C -> q0, λ
            q1, λ, Z -> q0, UZ
            q0, λ, Z -> q2, Z""",
         ["", "001", "010", "100", "001001", "100010"], ["0", "1", "01", "000", "0011", "0001"], "010", "0011",
         "La pila guarda la diferencia: una C por cada cero que aún no tiene su uno y una U por cada cero que falta. "
         "Un 1 vale por dos ceros: si hay ceros de sobra quita dos C (la segunda en q1, con λ; si solo había una, "
         "queda debiendo una U); si no, apila UU. Se acepta cuando la diferencia es cero (tope Z)."),
    Caso("L5-348", "348", "L = {w ∈ {0,1}* : en todo prefijo de w hay al menos tantos ceros como unos}", ESTADO_FINAL,
         ["q0"], """
            q0, 0, Z -> q0, AZ
            q0, 0, A -> q0, AA
            q0, 1, A -> q0, λ""",
         ["", "0", "01", "001", "0011", "0101"], ["1", "10", "011", "0110", "01101"], "0101", "011",
         "Un solo estado, que es inicial y final. Cada 0 apila una A y cada 1 desapila una: las A son los ceros de "
         "ventaja del prefijo leído. Si llega un 1 sin ventaja (tope Z) no hay transición y la cadena no termina de "
         "leerse."),
    Caso("L5-349", "349", "L = {aⁿbᵐcⁿ⁺ᵐ : n, m ≥ 0}", ESTADO_FINAL, ["q3"], """
            q0, a, λ -> q0, A
            q0, λ, λ -> q1, λ
            q1, b, λ -> q1, A
            q1, λ, λ -> q2, λ
            q2, c, A -> q2, λ
            q2, λ, Z -> q3, Z""",
         ["", "ac", "bc", "abcc", "bbcc", "aabccc"], ["a", "cc", "ba", "abc", "acb", "abccc"], "abcc", "abc",
         "Cada a y cada b apilan una A; cada c desapila una. Los cambios de bloque (de las a a las b y de las b a las "
         "c) son transiciones λ que no tocan la pila."),
    Caso("L5-350", "350", "L = {ω₁ω₂ : |ω₁| = |ω₂|, ω₁ ≠ ω₂ᴿ} sobre {a, b}", ESTADO_FINAL, ["q3"], """
            q0, a, λ -> q0, A
            q0, b, λ -> q0, B
            q0, λ, λ -> q1, λ
            q1, a, A -> q1, λ
            q1, b, B -> q1, λ
            q1, a, B -> q2, λ
            q1, b, A -> q2, λ
            q2, a, A -> q2, λ
            q2, a, B -> q2, λ
            q2, b, A -> q2, λ
            q2, b, B -> q2, λ
            q2, λ, Z -> q3, Z""",
         ["ab", "ba", "aaab", "abab", "bbab", "aababb"], ["", "a", "aa", "bb", "aba", "abba", "baab"], "abab", "abba",
         "No determinista: q0 apila la primera mitad y adivina con λ dónde termina. q1 compara la segunda mitad con "
         "la pila mientras coinciden; la primera diferencia lleva a q2, que ya solo descuenta. Se llega a q3 si hubo "
         "al menos una diferencia y las dos mitades miden lo mismo."),
    Caso("L5-351", "351", "L = {ab(ab)ⁿb(ba)ⁿ : n ≥ 0}", ESTADO_FINAL, ["q6"], """
            q0, a, Z -> q1, Z
            q1, b, Z -> q2, Z
            q2, a, λ -> q3, A
            q3, b, λ -> q2, λ
            q2, b, λ -> q4, λ
            q4, b, A -> q5, λ
            q5, a, λ -> q4, λ
            q4, λ, Z -> q6, Z""",
         ["abb", "ababbba", "abababbbaba"], ["", "ab", "abbb", "ababb", "abbba", "ababbbaba"], "ababbba", "ababb",
         "q0 y q1 leen el prefijo ab. El ciclo q2–q3 lee cada ab y apila una A; la b central lleva a q4, y el ciclo "
         "q4–q5 lee cada ba y desapila una A."),
    Caso("L5-355", "355", "Autómata P de la Figura 1 (un estado, acepta por pila vacía)", PILA_VACIA, [], """
            A, 0, Z -> A, 00
            A, 1, Z -> A, 11
            A, 0, 0 -> A, λ
            A, 0, 1 -> A, 0
            A, 1, 0 -> A, 1
            A, 1, 1 -> A, λ""",
         ["000", "111", "01000", "10111"], ["", "0", "00", "0101", "1011"], "10111", "1011",
         "Es el autómata del enunciado, con Z en el lugar de α₀ (en JFLAP el símbolo inicial de la pila siempre es "
         "Z). El primer símbolo cambia Z por dos copias suyas; después, un símbolo igual al tope lo desapila y uno "
         "distinto lo sustituye."),
    Caso("L5-355-R", "355", "Autómata R con L(R) = L(P), por estado final", ESTADO_FINAL, ["f"], "",
         ["000", "111", "01000", "10111"], ["", "0", "00", "0101", "1011"], "10111", "1011",
         "Se obtiene de P con la construcción usual: el estado inicial nuevo i coloca el fondo X debajo de Z, y "
         "cuando P vacía su pila queda X en el tope y se pasa con λ al estado final f.", "L5-355"),
    Caso("L5-356", "356", "Autómata P de la Figura 2 (dos estados, acepta por pila vacía)", PILA_VACIA, [], """
            A, 0, Z -> A, 0
            A, 1, Z -> A, 1
            A, 0, 0 -> A, λ
            A, 0, 0 -> A, 11
            A, 1, 1 -> A, λ
            A, 1, 1 -> B, 00
            A, 0, 1 -> B, λ
            B, 1, 1 -> B, 11
            B, 0, 0 -> B, 1
            B, 0, 0 -> A, 00
            B, 0, 1 -> A, λ""",
         [], [], "0010001", "",
         "Es el autómata del enunciado, con Z en el lugar de α₀. Las etiquetas se leyeron de la Figura 2 así: sobre "
         "A, las cinco de su columna; de A a B, «1, 1/00» y «0, 1/λ»; sobre B, «1, 1/11» y «0, 0/1»; de B a A, "
         "«0, 0/00» y «0, 1/λ»."),
    Caso("L5-356-R", "356", "Autómata R con L(R) = L(P), por estado final", ESTADO_FINAL, ["f"], "",
         [], [], "0010001", "",
         "La misma construcción del 355 aplicada al autómata de la Figura 2.", "L5-356"),
    Caso("L5-357", "357", "L = {aⁿbᵐaⁿ : m, n ≥ 1}, por pila vacía", PILA_VACIA, [], """
            q0, a, Z -> q0, AZ
            q0, a, A -> q0, AA
            q0, b, A -> q1, A
            q1, b, A -> q1, A
            q1, a, A -> q2, λ
            q2, a, A -> q2, λ
            q2, λ, Z -> q2, λ""",
         ["aba", "abba", "aabaa", "aabbbaa"], ["", "aa", "ab", "ba", "abaa", "aaba", "abab"], "aabaa", "aaba",
         "q0 apila una A por cada a; las b no tocan la pila (q1); en q2 cada a desapila una A. Cuando reaparece Z se "
         "desapila con λ y la pila queda vacía; si aún queda entrada, ya no hay transición posible."),
    Caso("L5-358", "358", "L = {aⁿb²ⁿ : n ≥ 1}, por pila vacía", PILA_VACIA, [], """
            q0, a, Z -> q0, AAZ
            q0, a, A -> q0, AAA
            q0, b, A -> q1, λ
            q1, b, A -> q1, λ
            q1, λ, Z -> q1, λ""",
         ["abb", "aabbbb", "aaabbbbbb"], ["", "ab", "ba", "abbb", "aabb", "abbab"], "aabbbb", "aabb",
         "Cada a apila dos A y cada b desapila una; al final se desapila Z con λ."),
    Caso("L5-359", "359", "L = {aᵐbᵐcⁿ : m, n ≥ 1}, por pila vacía", PILA_VACIA, [], """
            q0, a, Z -> q0, AZ
            q0, a, A -> q0, AA
            q0, b, A -> q1, λ
            q1, b, A -> q1, λ
            q1, c, Z -> q2, Z
            q2, c, Z -> q2, Z
            q2, λ, Z -> q3, λ""",
         ["abc", "abcc", "aabbc", "aabbccc"], ["", "ab", "ac", "aabc", "abbc", "abca"], "aabbc", "aabc",
         "Las a apilan, las b desapilan y las c solo se pueden leer con Z en el tope, es decir, cuando ya hubo tantas "
         "b como a. Después de al menos una c se desapila Z con λ hacia q3, que no tiene transiciones."),
    Caso("L5-360", "360", "L = {aⁿbᵐaⁿ : m, n ≥ 1}, por estado final", ESTADO_FINAL, ["q3"], """
            q0, a, Z -> q0, AZ
            q0, a, A -> q0, AA
            q0, b, A -> q1, A
            q1, b, A -> q1, A
            q1, a, A -> q2, λ
            q2, a, A -> q2, λ
            q2, λ, Z -> q3, Z""",
         ["aba", "abba", "aabaa", "aabbbaa"], ["", "aa", "ab", "ba", "abaa", "aaba", "abab"], "aabaa", "aaba",
         "El mismo del 357, pero al reaparecer Z se pasa con λ al estado final q3 sin tocar la pila."),
    Caso("L5-361b", "361 b", "L = {aᵐbⁿ : n < m}, por pila vacía", PILA_VACIA, [], """
            q0, a, Z -> q0, AZ
            q0, a, A -> q0, AA
            q0, b, A -> q1, λ
            q1, b, A -> q1, λ
            q0, λ, A -> q2, λ
            q1, λ, A -> q2, λ
            q2, λ, A -> q2, λ
            q2, λ, Z -> q2, λ""",
         ["a", "aa", "aab", "aaabb", "aaab"], ["", "b", "ab", "ba", "abb", "aabb", "aaba"], "aab", "aabb",
         "Las a apilan y las b desapilan. Para vaciar la pila hay que pasar a q2 con λ desapilando una A: eso solo es "
         "posible si sobra al menos una a. En q2 se desapila el resto y al final Z."),
    Caso("L5-361c", "361 c", "L = {aᵐbⁿ : n < m}, por estado final", ESTADO_FINAL, ["q2"], """
            q0, a, Z -> q0, AZ
            q0, a, A -> q0, AA
            q0, b, A -> q1, λ
            q1, b, A -> q1, λ
            q0, λ, A -> q2, A
            q1, λ, A -> q2, A""",
         ["a", "aa", "aab", "aaabb", "aaab"], ["", "b", "ab", "ba", "abb", "aabb", "aaba"], "aab", "aabb",
         "Igual que el anterior, pero basta comprobar que el tope es una A (sobra una a) para pasar con λ al estado "
         "final q2."),
]
CASOS = {c.nombre: c for c in AUTOMATAS}


def _completar_356():
    """Las cadenas de prueba del 356 se toman del lenguaje que el propio autómata acepta (hasta longitud 5)."""
    p = CASOS["L5-356"].automata()
    lenguaje = sorted(p.lenguaje(5, "01"), key=lambda w: (len(w), w))
    dentro = lenguaje[:5] + ["0010001"]
    fuera = [w for w in ("", "0", "01", "111", "0100", "0011000"[:5]) if w not in lenguaje]
    for nombre in ("L5-356", "L5-356-R"):
        CASOS[nombre].dentro, CASOS[nombre].fuera = dentro, fuera
        CASOS[nombre].paso_si, CASOS[nombre].paso_no = "0010001", "0100"


_completar_356()


def main():
    CARPETA.mkdir(parents=True, exist_ok=True)
    for caso in AUTOMATAS:
        pda = caso.automata()
        guardar(pda, CARPETA / f"{caso.nombre}.jff", posiciones_rotuladas(pda.esqueleto()))
        print(f"{caso.nombre}: {len(pda.estados)} estados, {len(pda.transiciones)} transiciones, {pda.tipo}")


if __name__ == "__main__":
    main()
