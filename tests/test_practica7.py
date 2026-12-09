"""Práctica 7, apartado 2.3: equivalencia entre gramáticas y autómatas de pila (src/equivalencia.py).

Se comprueba, sin abrir la interfaz:

* la lectura de una gramática y el rechazo de las que no son independientes del contexto;
* el analizador: aceptación, rechazo, λ y que la derivación que entrega es correcta;
* la conversión de gramática a autómata de pila: una transición por producción, las de
  lectura, la inicial y la salida, y que coincide con la que exporta JFLAP;
* la conversión inversa por tripletas, con los dos criterios de aceptación;
* la comparación de modelos: acepta, rechaza, inconcluso y discrepancia;
* que el software coincide con JFLAP en cada cadena de cada caso (evidencias/practica7/jflap/).
"""

import csv
import pathlib

import pytest

from automata import AutomataInvalido
from equivalencia import (
    ACEPTA,
    COINCIDEN,
    DISCREPANCIA,
    INCONCLUSO,
    INICIO,
    LECTURA,
    PRODUCCION,
    RECHAZA,
    SALIDA,
    SIN_COMPARAR,
    GramaticaInvalida,
    analizar,
    color_de,
    comparar,
    escribir_gramatica,
    forma_jflap,
    gramatica_a_pila,
    leer_cadenas,
    leer_gramatica,
    pila_a_gramatica,
    preparar_para_tripletas,
    procesar,
)
from gramaticas import leer_jff as leer_gramatica_jff, lenguaje
from pila import (
    ESTADO_FINAL,
    PILA_VACIA,
    AutomataDePila,
    Transicion,
    a_estado_final,
    a_pila_vacia,
    cargar,
    ejemplo_anexo1,
    leer_transiciones,
    palabras,
)
from practica7_catalogo import CASOS, DE_AUTOMATA, DE_GRAMATICA, GRAMATICAS, PILAS

RAIZ = pathlib.Path(__file__).resolve().parent.parent
JFLAP = RAIZ / "evidencias" / "practica7" / "jflap"
N_AUTOMATA = [c.nombre for c in DE_AUTOMATA]
N_GRAMATICA = [c.nombre for c in DE_GRAMATICA]
ANBN = "S -> aSb | λ"


def visible(w):
    return w or "λ"


# ----------------------------------------------------------------------
# Lectura de la gramática
# ----------------------------------------------------------------------

def test_leer_gramatica():
    g = leer_gramatica("S -> aSb | λ\nA → b ; B ::= ε  # comentario")
    assert g.inicial == "S"
    assert g.producciones == [("S", "aSb"), ("S", ""), ("A", "b"), ("B", "")]
    assert g.terminales == ["a", "b"]
    assert leer_gramatica(escribir_gramatica(g)).producciones == g.producciones


@pytest.mark.parametrize("texto", ["aS -> b", "AB -> a", "s -> a", "S a", "S -> a -> b", "", "S -> aλb", " -> a"])
def test_gramaticas_invalidas(texto):
    with pytest.raises(GramaticaInvalida):
        leer_gramatica(texto)


def test_el_error_dice_que_el_lado_izquierdo_es_una_sola_variable():
    with pytest.raises(GramaticaInvalida, match="una sola variable"):
        leer_gramatica("S -> aSb\nSa -> b")


def test_leer_cadenas():
    assert leer_cadenas("λ, ab,aabb\nabab\n\n ab ") == ["", "ab", "aabb", "abab"]
    assert leer_cadenas("") == []


# ----------------------------------------------------------------------
# Analizador
# ----------------------------------------------------------------------

def comprobar_derivacion(g, a):
    """Cada paso sustituye la variable más a la izquierda con la producción indicada."""
    assert a.derivacion[0] == g.inicial and a.derivacion[-1] == a.cadena
    assert len(a.producciones) == len(a.derivacion) - 1
    for (variable, derecha), antes, despues in zip(a.producciones, a.derivacion, a.derivacion[1:]):
        assert (variable, derecha) in g.producciones
        k = next(i for i, s in enumerate(antes) if s.isupper())
        assert antes[k] == variable and despues == antes[:k] + derecha + antes[k + 1:]


def test_analizador_acepta_rechaza_y_lambda():
    g = leer_gramatica(ANBN)
    assert analizar(g, "").acepta and analizar(g, "").derivacion == ["S", ""]
    a = analizar(g, "aabb")
    assert a.acepta and a.derivacion == ["S", "aSb", "aaSbb", "aabb"]
    assert a.texto() == "S ⇒ aSb ⇒ aaSbb ⇒ aabb"
    for w in ("a", "ba", "abab", "aabbab"):
        r = analizar(g, w)
        assert not r.acepta and r.derivacion == [] and r.resultado == RECHAZA


def test_lambda_no_pertenece_si_la_gramatica_no_la_genera():
    assert not analizar(leer_gramatica("S -> aS | a"), "").acepta


@pytest.mark.parametrize("texto", [
    "S -> A\nA -> S | a",                    # ciclo de producciones unitarias
    "S -> Sa | a",                           # recursión por la izquierda
    "S -> AS | a\nA -> λ",                   # una variable anulable delante
    "S -> SS | (S) | λ",                     # ambigua
])
def test_analizador_termina_con_gramaticas_dificiles(texto):
    g = leer_gramatica(texto)
    dentro = lenguaje(g, 5)
    for w in palabras(sorted(g.terminales), 5):
        a = analizar(g, w)
        assert a.acepta == (w in dentro)
        if a.acepta:
            comprobar_derivacion(g, a)


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_analizador_coincide_con_el_lenguaje_de_la_gramatica(nombre):
    g = CASOS[nombre].gramatica()
    dentro = lenguaje(g, 6)
    for w in palabras(sorted(g.terminales), 6):
        a = analizar(g, w)
        assert a.acepta == (w in dentro), w
        if a.acepta:
            comprobar_derivacion(g, a)


# ----------------------------------------------------------------------
# De gramática a autómata de pila
# ----------------------------------------------------------------------

def test_conversion_de_anbn():
    c = gramatica_a_pila(leer_gramatica(ANBN))
    assert [str(p.transicion) for p in c.pasos] == [
        "δ(q0, λ, Z) ∋ (q1, SZ)",
        "δ(q1, λ, S) ∋ (q1, aSb)",
        "δ(q1, λ, S) ∋ (q1, λ)",
        "δ(q1, a, a) ∋ (q1, λ)",
        "δ(q1, b, b) ∋ (q1, λ)",
        "δ(q1, λ, Z) ∋ (q2, λ)",
    ]
    assert [p.tipo for p in c.pasos] == [INICIO, PRODUCCION, PRODUCCION, LECTURA, LECTURA, SALIDA]
    assert [p.numero for p in c.pasos] == [1, 2, 3, 4, 5, 6]
    pda = c.automata
    assert pda.criterio == ESTADO_FINAL and pda.aceptacion == {"q2"} and pda.simbolo_inicial == "Z"
    assert "estado final" in c.criterio and "pila vacía" in c.criterio


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_correspondencia_entre_producciones_y_transiciones(nombre):
    g = CASOS[nombre].gramatica()
    c = gramatica_a_pila(g)
    assert len(c.de_tipo(INICIO)) == 1 and len(c.de_tipo(SALIDA)) == 1
    # Una transición λ por producción, en el mismo orden: saca la variable y mete el lado derecho.
    assert [(p.transicion.saca, p.transicion.mete) for p in c.de_tipo(PRODUCCION)] == g.producciones
    assert all(p.transicion.lee == "" for p in c.de_tipo(PRODUCCION))
    # Una transición de lectura por terminal: lo lee y lo desapila.
    assert [(p.transicion.lee, p.transicion.saca, p.transicion.mete) for p in c.de_tipo(LECTURA)] == [
        (t, t, "") for t in g.terminales]
    assert [p.transicion for p in c.pasos] == c.automata.transiciones
    assert len({color_de(p.numero) for p in c.pasos}) == len(c.pasos)      # un color distinto por transición


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_el_automata_acepta_por_estado_final_y_por_pila_vacia_lo_mismo(nombre):
    caso = CASOS[nombre]
    pda = caso.conversion().automata
    for w in caso.dentro:
        assert pda.acepta(w) and pda.con_criterio(PILA_VACIA).acepta(w)


def test_si_la_gramatica_usa_z_el_fondo_cambia():
    c = gramatica_a_pila(leer_gramatica("S -> aZ | λ\nZ -> bS"))
    assert c.fondo != "Z" and c.avisos
    assert c.automata.acepta("abab") and not c.automata.acepta("aba")


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_equivalencia_de_la_gramatica_y_su_automata(nombre):
    """Todas las cadenas hasta longitud 5: nunca hay un resultado concluyente distinto."""
    caso = CASOS[nombre]
    g = caso.gramatica()
    pda = caso.conversion().automata
    dentro = lenguaje(g, 5)
    for w in palabras(sorted(g.terminales), 5):
        r = procesar(pda, w, limite=1500)
        if w in dentro:
            assert r.estado == ACEPTA, w
        else:
            assert r.estado in (RECHAZA, INCONCLUSO), w
            if nombre != "L6-380":      # sin recursión por la izquierda la exploración siempre termina
                assert r.estado == RECHAZA, w


# ----------------------------------------------------------------------
# De autómata de pila a gramática
# ----------------------------------------------------------------------

ESPERADAS = {
    "clase": "S -> aA | λ\nA -> aAb | b",
    "L6-368": "S -> 10 | 0A\nA -> 1BB\nB -> 0 | 1AC\nC -> 1 | 00A | 00B",        # la respuesta de la Lista 6
    "propio": "S -> aAS | bBS | λ\nA -> aAA | b\nB -> bBB | a",
}


@pytest.mark.parametrize("nombre", sorted(ESPERADAS))
def test_gramatica_obtenida(nombre):
    assert escribir_gramatica(CASOS[nombre].conversion().gramatica) == ESPERADAS[nombre]


@pytest.mark.parametrize("nombre", N_AUTOMATA)
def test_la_gramatica_genera_el_lenguaje_del_automata(nombre):
    caso = CASOS[nombre]
    pda, c = caso.automata(), caso.conversion()
    esperado = pda.lenguaje(8)
    assert lenguaje(c.gramatica, 8) == esperado
    assert all(w in esperado for w in caso.dentro) and not any(w in esperado for w in caso.fuera)
    # Sin sustituir las variables triviales el lenguaje es el mismo.
    sin_sustituir = pila_a_gramatica(c.original, sustituir=False)
    assert lenguaje(sin_sustituir.gramatica, 8) == esperado


@pytest.mark.parametrize("nombre", N_AUTOMATA)
def test_producciones_por_transicion(nombre):
    c = CASOS[nombre].conversion()
    n = len(c.preparado.estados)
    assert len(c.iniciales) == n
    for a in c.aportes:
        # Una transición que mete k símbolos aporta nᵏ producciones (una si desapila).
        assert len(a.producciones) == n ** len(a.transicion.mete)
        assert all(p[0][:2] == (a.transicion.origen, a.transicion.saca) for p in a.producciones)
        assert set(a.utiles) <= set(a.producciones)
    assert [a.numero for a in c.aportes] == list(range(1, len(c.aportes) + 1))


def test_368_tiene_22_producciones_y_369_tiene_28():
    """Los totales de la Lista 6: 22 y 28 producciones contando las dos iniciales."""
    assert len(CASOS["L6-368"].conversion().completas) == 22
    assert len(CASOS["L6-369"].conversion().completas) == 28
    assert sum(len(a.producciones) for a in CASOS["L6-368"].conversion().aportes) == 20   # + 2 iniciales = 22
    assert sum(len(a.producciones) for a in CASOS["L6-369"].conversion().aportes) == 26   # + 2 iniciales = 28


@pytest.mark.parametrize("nombre", ["clase", "propio"])
def test_forma_de_jflap_acepta_igual_por_los_dos_criterios(nombre):
    pda = CASOS[nombre].automata()
    assert pda.lenguaje(8) == pda.con_criterio(PILA_VACIA).lenguaje(8)


def test_criterio_de_estado_final_se_convierte_a_pila_vacia():
    """El Anexo 1 de la Práctica 6 acepta aⁿbⁿ (n ≥ 1) por estado final y deja X en la pila."""
    pda = ejemplo_anexo1()
    c = pila_a_gramatica(pda)
    assert c.preparado.criterio == PILA_VACIA and "estado final" in c.notas[0]
    assert lenguaje(c.gramatica, 8) == pda.lenguaje(8) == {"ab", "aabb", "aaabbb", "aaaabbbb"}
    assert escribir_gramatica(c.gramatica) == "S -> aA\nA -> aAb | b"


def test_criterio_de_pila_vacia_se_usa_directamente():
    c = CASOS["L6-368"].conversion()
    assert "ya acepta por pila vacía" in c.notas[0] and c.preparado.estados == ["A", "B"]


def test_a_pila_vacia():
    for pda in (ejemplo_anexo1(), a_estado_final(CASOS["L6-369"].automata())):
        v = a_pila_vacia(pda)
        assert v.criterio == PILA_VACIA and v.lenguaje(7) == pda.lenguaje(7)
    with pytest.raises(AutomataInvalido):
        a_pila_vacia(ejemplo_anexo1(), fondo="X")     # X ya es un símbolo de la pila


def test_transiciones_que_no_sacan_o_sacan_varios_simbolos():
    """a apila una A sin mirar el tope; b quita dos A de un golpe: L = {a²ⁿbⁿ} por pila vacía, con Z al final."""
    pda = AutomataDePila(["p", "q"], "p", [], leer_transiciones("""
        p, a, λ -> p, A
        p, b, AA -> q, λ
        q, b, AA -> q, λ
        q, λ, Z -> q, λ
        p, λ, Z -> p, λ"""), "Z", PILA_VACIA).validar()
    preparado, notas = preparar_para_tripletas(pda)
    assert all(len(t.saca) == 1 for t in preparado.transiciones) and len(notas) >= 2
    assert preparado.lenguaje(7, "ab") == pda.lenguaje(7, "ab")
    c = pila_a_gramatica(pda)
    assert lenguaje(c.gramatica, 7) == pda.lenguaje(7, "ab") == {"", "aab", "aaaabb"}


def test_lenguaje_vacio():
    pda = AutomataDePila(["p"], "p", [], [Transicion("p", "a", "Z", "ZZ", "p")], "Z", PILA_VACIA)
    c = pila_a_gramatica(pda)
    assert c.vacio and lenguaje(c.gramatica, 5) == set()


def test_alfabeto_con_mayusculas_no_se_convierte():
    pda = AutomataDePila(["p"], "p", [], [Transicion("p", "A", "Z", "", "p")], "Z", PILA_VACIA)
    with pytest.raises(AutomataInvalido):
        pila_a_gramatica(pda)


@pytest.mark.parametrize("nombre", ["L6-368", "L6-369"])
def test_forma_que_pide_jflap(nombre):
    pda = CASOS[nombre].automata()
    j = forma_jflap(pda)
    assert j.criterio == ESTADO_FINAL and len(j.aceptacion) == 1
    assert all(len(t.saca) == 1 and len(t.mete) in (0, 2) for t in j.transiciones)
    final = next(iter(j.aceptacion))
    assert all((t.saca, t.mete) == ("Z", "") for t in j.transiciones if t.destino == final)
    assert j.lenguaje(9) == pda.lenguaje(9)
    assert cargar(PILAS / f"{nombre}-JFLAP.jff") == j


def test_ida_y_vuelta():
    """Gramática → autómata → gramática conserva el lenguaje."""
    g = leer_gramatica("S -> aSb | SS | λ")
    vuelta = pila_a_gramatica(gramatica_a_pila(g).automata).gramatica
    assert lenguaje(vuelta, 8) == lenguaje(g, 8)


# ----------------------------------------------------------------------
# Comparación y reporte
# ----------------------------------------------------------------------

def test_ejemplo_de_clase_los_tres_modelos_coinciden():
    adp = CASOS["clase"].automata()
    gic = CASOS["clase"].conversion().gramatica
    adp2 = CASOS["clase-GIC"].conversion().automata
    r = comparar({"ADP": adp, "GIC": gic, "ADP de la GIC": adp2}, ["", "ab", "aabb", "abab", "aabbab"])
    assert [[f.resultados[m].estado for m in r.modelos] for f in r.filas] == [[ACEPTA] * 3] * 3 + [[RECHAZA] * 3] * 2
    assert all(f.comparacion == COINCIDEN for f in r.filas) and not r.refutada
    assert "respaldan" in r.conclusion()


def test_reporte_con_derivacion_y_recorrido():
    g = leer_gramatica(ANBN)
    r = comparar({"Gramática": g, "Autómata de pila": gramatica_a_pila(g).automata}, ["ab", "ab", "ba"])
    assert [f.cadena for f in r.filas] == ["ab", "ba"]          # sin repetidas
    fila = r.filas[0]
    assert fila.resultados["Gramática"].detalle == "S ⇒ aSb ⇒ ab"
    assert fila.resultados["Autómata de pila"].detalle.startswith("(q0, ab, Z) ⊢ (q1, ab, SZ)")
    assert fila.resultados["Autómata de pila"].detalle.endswith("(q2, λ, λ)")
    assert r.tabla()[0] == ["Cadena", "Gramática", "Autómata de pila", "Comparación"]
    assert r.tabla()[2] == ["ba", RECHAZA, RECHAZA, COINCIDEN]
    texto = r.a_markdown()
    assert "| ab | acepta | acepta | coinciden |" in texto and "S ⇒ aSb ⇒ ab" in texto


def test_una_discrepancia_refuta_la_equivalencia():
    """aⁿbⁿ con n ≥ 0 (gramática) contra n ≥ 1 (Anexo 1): difieren en λ."""
    r = comparar({"Gramática": leer_gramatica(ANBN), "Autómata de pila": ejemplo_anexo1()}, ["", "ab", "abab"])
    assert [f.comparacion for f in r.filas] == [DISCREPANCIA, COINCIDEN, COINCIDEN]
    assert r.refutada and [f.cadena for f in r.discrepancias] == [""]
    assert "REFUTADA" in r.conclusion() and "λ" in r.conclusion()


def test_inconcluso_no_es_rechazo_ni_discrepancia():
    """La recursión por la izquierda del 380 hace crecer la pila sin leer: la exploración llega al límite."""
    caso = CASOS["L6-380"]
    g, pda = caso.gramatica(), caso.conversion().automata
    r = comparar({"Gramática": g, "Autómata de pila": pda}, ["0101", "10"], limite=500)
    aceptada, otra = r.filas
    assert aceptada.comparacion == COINCIDEN
    assert otra.resultados["Gramática"].estado == RECHAZA                  # el analizador siempre concluye
    assert otra.resultados["Autómata de pila"].estado == INCONCLUSO
    assert otra.resultados["Autómata de pila"].configuraciones >= 500
    assert otra.comparacion == SIN_COMPARAR and not r.refutada
    assert [f.cadena for f in r.inconclusas] == ["10"] and "inconclusas" in r.conclusion()


def test_ciclo_de_unitarias_no_deja_inconcluso():
    """En el 378, S ⇒ E ⇒ S es un ciclo λ que no cambia la pila: la exploración no lo repite y concluye."""
    caso = CASOS["L6-378"]
    r = comparar({"g": caso.gramatica(), "p": caso.conversion().automata}, caso.cadenas)
    assert all(f.comparacion == COINCIDEN for f in r.filas)


# ----------------------------------------------------------------------
# Archivos del repositorio y comparación con JFLAP
# ----------------------------------------------------------------------

@pytest.mark.parametrize("nombre", N_AUTOMATA)
def test_archivos_de_los_automatas(nombre):
    caso = CASOS[nombre]
    assert cargar(PILAS / f"{nombre}.jff") == caso.automata()
    assert leer_gramatica_jff(GRAMATICAS / f"{nombre}-GIC.jff").producciones == caso.conversion().gramatica.producciones


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_archivos_de_las_gramaticas(nombre):
    caso = CASOS[nombre]
    archivo = "clase-GIC.jff" if nombre == "clase-GIC" else f"{nombre}.jff"
    guardada = leer_gramatica_jff(GRAMATICAS / archivo)
    assert guardada.inicial == caso.gramatica().inicial
    assert sorted(guardada.producciones) == sorted(caso.gramatica().producciones)
    assert cargar(PILAS / f"{nombre}-ADP.jff") == caso.conversion().automata


def filas_tsv(ruta, clave):
    with open(ruta, encoding="utf-8", newline="") as f:
        return [r for r in csv.reader(f, delimiter="\t") if r and r[0] == clave]


def de_jflap_pila(carpeta):
    """{cadena: Accept | Reject | Cancelled} de Input > Multiple Run."""
    with open(carpeta / "resultado.tsv", encoding="utf-8", newline="") as f:
        return {("" if r[0] == "λ" else r[0]): r[1] for r in list(csv.reader(f, delimiter="\t"))[1:]}


def de_jflap_gramatica(carpeta):
    """{cadena: Accept | Reject} del analizador por fuerza bruta de JFLAP."""
    return {("" if r[1] == "λ" else r[1]): r[2] for r in filas_tsv(carpeta / "analisis.tsv", "cadena")}


def comprobar_contra_jflap(modelo, de_jflap, caso):
    assert set(de_jflap) == set(caso.cadenas)
    for w, resultado in de_jflap.items():
        nuestro = procesar(modelo, w, limite=3000).estado
        if resultado == "Accept":
            assert nuestro == ACEPTA and w in caso.dentro, w
        elif resultado == "Reject":
            assert nuestro == RECHAZA and w in caso.fuera, w
        else:
            # JFLAP canceló al llegar a su tope de configuraciones: no concluyó. Aquí tampoco se acepta.
            assert resultado == "Cancelled" and nuestro in (RECHAZA, INCONCLUSO) and w in caso.fuera, w


@pytest.mark.parametrize("nombre", N_AUTOMATA)
def test_jflap_automata_de_partida_y_gramatica_obtenida(nombre):
    caso = CASOS[nombre]
    comprobar_contra_jflap(caso.automata(), de_jflap_pila(JFLAP / nombre / "partida"), caso)
    comprobar_contra_jflap(caso.conversion().gramatica, de_jflap_gramatica(JFLAP / nombre / "resultado"), caso)
    if not caso.vacia_tambien:
        comprobar_contra_jflap(caso.automata_jflap(), de_jflap_pila(JFLAP / nombre / "normalizado"), caso)


@pytest.mark.parametrize("nombre", N_AUTOMATA)
def test_jflap_convert_to_grammar_da_el_mismo_lenguaje(nombre):
    """La gramática que exporta JFLAP (Convert > Convert to Grammar) y la del software generan lo mismo."""
    caso = CASOS[nombre]
    de_jflap = leer_gramatica_jff(GRAMATICAS / "jflap" / f"{nombre}.jff")
    assert lenguaje(de_jflap, 8) == lenguaje(caso.conversion().gramatica, 8) == caso.automata().lenguaje(8)
    comprobar_contra_jflap(de_jflap, de_jflap_gramatica(JFLAP / nombre / "jflap"), caso)


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_jflap_gramatica_de_partida_y_automata_obtenido(nombre):
    caso = CASOS[nombre]
    comprobar_contra_jflap(caso.gramatica(), de_jflap_gramatica(JFLAP / nombre / "partida"), caso)
    comprobar_contra_jflap(caso.conversion().automata, de_jflap_pila(JFLAP / nombre / "resultado"), caso)
    assert de_jflap_pila(JFLAP / nombre / "resultado") == de_jflap_pila(JFLAP / nombre / "jflap")


@pytest.mark.parametrize("nombre", N_GRAMATICA)
def test_jflap_convert_cfg_to_pda_ll_da_el_mismo_automata(nombre):
    """El autómata que exporta JFLAP (Convert CFG to PDA (LL)) es, transición por transición, el del software."""
    nuestro = CASOS[nombre].conversion().automata
    de_jflap = cargar(PILAS / "jflap" / f"{nombre}.jff")
    assert set(de_jflap.transiciones) == set(nuestro.transiciones)
    assert de_jflap.inicial == nuestro.inicial and de_jflap.aceptacion == nuestro.aceptacion
    assert sorted(de_jflap.estados) == sorted(nuestro.estados)


@pytest.mark.parametrize("nombre", N_AUTOMATA + N_GRAMATICA)
def test_jflap_recorrido_de_la_cadena_aceptada(nombre):
    """Step by State: la configuración que JFLAP marca como aceptada es una de las que encuentra el software."""
    caso = CASOS[nombre]
    parte = "partida" if nombre in N_AUTOMATA else "resultado"
    pda = caso.automata() if nombre in N_AUTOMATA else caso.conversion().automata
    with open(JFLAP / nombre / parte / f"paso-{caso.paso}.tsv", encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f, delimiter="\t"))
    aceptadas = [r for r in filas if r["situacion"] == "acepta"]
    assert aceptadas
    ex = pda.explorar(caso.paso, detener_al_aceptar=True)
    nuestras = {(c.estado, visible(c.pendiente), visible(c.pila)) for c in ex.aceptadas}
    assert {(r["estado"], r["pendiente"], r["pila"]) for r in aceptadas} & nuestras
    assert int(aceptadas[0]["paso"]) == len(ex.niveles) - 1
