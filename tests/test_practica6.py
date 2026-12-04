"""Práctica 6, apartado 2.3: autómatas de pila (src/pila.py).

Se comprueba, sin abrir la interfaz:

* las operaciones de pila (apilar, desapilar, sustituir y no modificar);
* las transiciones λ: no consumen entrada, y un ciclo de ellas no cuelga la exploración;
* la aceptación y el rechazo de cada autómata de la Lista 5 contra la definición de su lenguaje;
* que el software coincide con JFLAP: en el resultado de cada cadena (Multiple Run) y en las
  configuraciones de cada paso (Step by State), leídos de evidencias/practica6/jflap/;
* el no determinismo: las configuraciones se distinguen por estado, entrada pendiente y pila;
* la simulación paso a paso (avanzar y retroceder) y lo que se resalta en el dibujo.
"""

import csv
import pathlib
import re

import pytest

from automata import AutomataInvalido
from pila import (
    ESTADO_FINAL,
    PILA_VACIA,
    AutomataDePila,
    Configuracion,
    FormatoDePilaInvalido,
    SimulacionDePila,
    Transicion,
    a_estado_final,
    cargar,
    desde_definicion,
    ejemplo_anexo1,
    escribir_jff,
    escribir_transiciones,
    leer_jff,
    leer_transiciones,
    mostrar_pila,
    palabras,
)
from practica6_catalogo import AUTOMATAS, CASOS
from visualizacion import ALTO_RENGLON, RADIO, construir_escena_rotulada, posiciones_rotuladas

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "pila" / "practica6"
JFLAP = RAIZ / "evidencias" / "practica6" / "jflap"
NOMBRES = [c.nombre for c in AUTOMATAS]


def pda(nombre) -> AutomataDePila:
    return cargar(CARPETA / f"{nombre}.jff")


def bloques(w, patron):
    """Las longitudes de los grupos de ``patron`` si ``w`` lo cumple completo; None si no."""
    m = re.fullmatch(patron, w)
    return None if m is None else [len(g) for g in m.groups()]


def en_345(w):
    b = bloques(w, "(0*)(1*)")
    return b is not None and b[0] == b[1]


def en_346(w):
    b = bloques(w, "(a*)(b*)(c*)")
    return b is not None and (b[0] == b[1] or b[1] == b[2])


def en_347(w):
    return w.count("0") == 2 * w.count("1")


def en_348(w):
    return all(w[:k].count("0") >= w[:k].count("1") for k in range(1, len(w) + 1))


def en_349(w):
    b = bloques(w, "(a*)(b*)(c*)")
    return b is not None and b[2] == b[0] + b[1]


def en_350(w):
    mitad = len(w) // 2
    return len(w) % 2 == 0 and w[:mitad] != w[mitad:][::-1]


def en_351(w):
    m = re.fullmatch("ab((?:ab)*)b((?:ba)*)", w)
    return m is not None and len(m.group(1)) == len(m.group(2))


def en_357(w):
    b = bloques(w, "(a+)(b+)(a+)")
    return b is not None and b[0] == b[2]


def en_358(w):
    b = bloques(w, "(a+)(b+)")
    return b is not None and b[1] == 2 * b[0]


def en_359(w):
    b = bloques(w, "(a+)(b+)(c+)")
    return b is not None and b[0] == b[1]


def en_361(w):
    b = bloques(w, "(a*)(b*)")
    return b is not None and b[1] < b[0]


# nombre: (definición del lenguaje, alfabeto, longitud hasta la que se comparan todas las cadenas)
LENGUAJES = {
    "L5-345": (en_345, "01", 10),
    "L5-346": (en_346, "abc", 7),
    "L5-347": (en_347, "01", 9),
    "L5-348": (en_348, "01", 10),
    "L5-349": (en_349, "abc", 7),
    "L5-350": (en_350, "ab", 9),
    "L5-351": (en_351, "ab", 11),
    "L5-357": (en_357, "ab", 10),
    "L5-358": (en_358, "ab", 10),
    "L5-359": (en_359, "abc", 7),
    "L5-360": (en_357, "ab", 10),
    "L5-361b": (en_361, "ab", 10),
    "L5-361c": (en_361, "ab", 10),
}


# ----------------------------------------------------------------------
# Operaciones de pila
# ----------------------------------------------------------------------

@pytest.mark.parametrize("saca, mete, pila, esperada, operacion", [
    ("Z", "AZ", "Z", "AZ", "apila A sobre Z"),
    ("", "A", "BZ", "ABZ", "apila A"),
    ("A", "", "AAZ", "AZ", "desapila A"),
    ("Z", "Z", "Z", "Z", "no modifica la pila (el tope es Z)"),
    ("", "", "AZ", "AZ", "no modifica la pila"),
    ("1", "0", "1Z", "0Z", "sustituye 1 por 0"),
    ("Z", "UUZ", "Z", "UUZ", "apila UU sobre Z"),
    ("Z", "", "Z", "", "desapila Z"),
])
def test_cada_operacion_deja_la_pila_esperada(saca, mete, pila, esperada, operacion):
    t = Transicion("p", "a", saca, mete, "q")
    antes = Configuracion("p", "ab", pila)
    despues = AutomataDePila.aplicar(antes, t)
    assert despues == Configuracion("q", "b", esperada)
    assert t.operacion == operacion


def test_el_primer_simbolo_que_se_mete_queda_en_el_tope():
    c = AutomataDePila.aplicar(Configuracion("p", "", "Z"), Transicion("p", "", "Z", "ABZ", "p"))
    assert c.tope == "A" and c.pila == "ABZ"
    assert Configuracion("p", "", "").tope == "" and mostrar_pila("") == "λ"


def test_una_transicion_solo_se_aplica_con_su_tope_y_su_lectura():
    p = pda("L5-345")
    assert [t.etiqueta for t in p.aplicables(Configuracion("q0", "01", "Z"))] == ["0, Z / AZ", "λ, Z / Z"]
    assert [t.etiqueta for t in p.aplicables(Configuracion("q0", "1", "AZ"))] == ["1, A / λ"]
    assert p.aplicables(Configuracion("q0", "1", "Z")) == [p.transiciones[4]]  # solo la λ hacia q2
    assert p.aplicables(Configuracion("q1", "0", "AZ")) == []
    assert p.aplicables(Configuracion("q0", "0", "")) == []  # con la pila vacía no hay nada que sacar


def test_se_pueden_sacar_varios_simbolos_a_la_vez():
    p = AutomataDePila(["p"], "p", [], [("p", "a", "AB", "C", "p")])
    assert p.aplicables(Configuracion("p", "a", "ABZ")) and not p.aplicables(Configuracion("p", "a", "BAZ"))
    assert AutomataDePila.aplicar(Configuracion("p", "a", "ABZ"), p.transiciones[0]).pila == "CZ"


# ----------------------------------------------------------------------
# Transiciones λ
# ----------------------------------------------------------------------

def test_una_transicion_lambda_no_consume_entrada():
    sim = SimulacionDePila(ejemplo_anexo1(), "ab")
    ultimo = sim.cuadros[-1]
    penultimo = sim.cuadros[-2]
    assert ultimo.transicion.lee == "" and ultimo.config.pendiente == penultimo.config.pendiente == ""
    assert (penultimo.config.estado, ultimo.config.estado) == ("q1", "q2")
    assert ultimo.config.pila == penultimo.config.pila == "X"


def test_las_lambda_iniciales_se_siguen_antes_de_leer():
    ex = pda("L5-346").explorar("abc")
    assert {(c.estado, c.pendiente) for c in ex.niveles[1]} == {("p0", "abc"), ("r0", "abc")}
    assert all(c.pila == "Z" for c in ex.niveles[1])


def test_un_ciclo_lambda_que_no_cambia_la_pila_termina():
    p = AutomataDePila(["p", "q"], "p", ["q"], [("p", "", "", "", "q"), ("q", "", "", "", "p"), ("q", "a", "Z", "Z", "q")])
    ex = p.explorar("aa")
    assert not ex.truncada and ex.acepta and ex.total == 6
    assert not p.acepta("ab")


def test_un_ciclo_lambda_que_hace_crecer_la_pila_se_corta_y_queda_sin_decidir():
    p = AutomataDePila(["p", "q"], "p", ["q"], [("p", "", "", "A", "p"), ("p", "b", "Z", "Z", "q")])
    sim = SimulacionDePila(p, "a", limite=200)
    assert sim.exploracion.truncada and not sim.acepta and sim.indeciso
    sim.ir_al_final()
    assert sim.veredicto() == "SIN DECIDIR"


def test_la_cadena_vacia_se_acepta_solo_con_transiciones_lambda():
    assert pda("L5-345").acepta("") and pda("L5-349").acepta("")
    assert not pda("L5-351").acepta("") and not pda("L5-358").acepta("")


# ----------------------------------------------------------------------
# Aceptación y rechazo
# ----------------------------------------------------------------------

def test_el_recorrido_del_anexo_1():
    """El Anexo 1 escribe la pila con el tope a la derecha; aquí va a la izquierda, por eso se invierte."""
    sim = SimulacionDePila(ejemplo_anexo1(), "aabb")
    tabla = [(c.estado, c.pendiente, c.pila[::-1]) for c in sim.configuraciones()]
    assert tabla == [("q0", "aabb", "X"), ("q0", "abb", "XY"), ("q0", "bb", "XYY"), ("q1", "b", "XY"),
                     ("q1", "", "X"), ("q2", "", "X")]
    assert sim.acepta
    for w in ("", "a", "b", "ba", "aab", "abb", "abab"):
        assert not ejemplo_anexo1().acepta(w)


@pytest.mark.parametrize("nombre", list(LENGUAJES))
def test_el_automata_acepta_exactamente_su_lenguaje(nombre):
    pertenece, alfabeto, longitud = LENGUAJES[nombre]
    p = pda(nombre)
    diferencias = [w for w in palabras(alfabeto, longitud) if p.acepta(w) != pertenece(w)]
    assert diferencias == []


@pytest.mark.parametrize("nombre", NOMBRES)
def test_las_cadenas_del_documento(nombre):
    caso, p = CASOS[nombre], pda(nombre)
    assert [w for w in caso.dentro if not p.acepta(w)] == []
    assert [w for w in caso.fuera if p.acepta(w)] == []
    assert caso.paso_si in caso.dentro and caso.paso_no in caso.fuera


def test_el_criterio_cambia_el_lenguaje():
    p = pda("L5-357")
    assert p.criterio == PILA_VACIA and p.acepta("aba")
    assert not p.con_criterio(ESTADO_FINAL).acepta("aba")  # no tiene estados finales
    q = pda("L5-360")
    assert q.acepta("aba") and not q.con_criterio(PILA_VACIA).acepta("aba")  # termina con Z en la pila


def test_aceptar_exige_consumir_toda_la_cadena():
    p = pda("L5-348")  # un solo estado, que es final
    sim = SimulacionDePila(p, "011")
    sim.ir_al_final()
    assert sim.actual.config == Configuracion("q0", "1", "Z") and not sim.acepta
    assert "se atasca" in sim.explicar() and sim.veredicto() == "RECHAZADA"
    vacia = pda("L5-358")
    assert not vacia.acepta("abba")  # la pila se vacía antes de terminar de leer


@pytest.mark.parametrize("nombre, cadena, esperado", [
    ("L5-345", "00111", False),      # ejercicio 352
    ("L5-346", "aabbcc", True),      # ejercicio 353
    ("L5-346", "aaabbc", False),     # ejercicio 354
    ("L5-355", "1011", False),       # ejercicio 355
    ("L5-356", "0010001", True),     # ejercicio 356
])
def test_las_palabras_de_los_ejercicios_352_a_356(nombre, cadena, esperado):
    assert pda(nombre).acepta(cadena) is esperado


def test_descripciones_instantaneas_del_355():
    sim = SimulacionDePila(pda("L5-355"), "1011")
    assert [str(c) for c in sim.configuraciones()] == [
        "(A, 1011, Z)", "(A, 011, 11)", "(A, 11, 01)", "(A, 1, 11)", "(A, λ, 1)"]
    assert not sim.acepta


@pytest.mark.parametrize("nombre", ["L5-355", "L5-356"])
def test_el_automata_r_acepta_por_estado_final_lo_mismo_que_p_por_pila_vacia(nombre):
    p, r = pda(nombre), pda(f"{nombre}-R")
    assert r == a_estado_final(p) and r.criterio == ESTADO_FINAL and p.criterio == PILA_VACIA
    assert r.lenguaje(8, "01") == p.lenguaje(8, "01")


# ----------------------------------------------------------------------
# Comparación con JFLAP
# ----------------------------------------------------------------------

def leer_tsv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sin_lambda(texto):
    return "" if texto == "λ" else texto


@pytest.mark.parametrize("nombre", NOMBRES)
def test_el_resultado_de_cada_cadena_coincide_con_jflap(nombre):
    p, caso = pda(nombre), CASOS[nombre]
    filas = leer_tsv(JFLAP / nombre / "resultado.tsv")
    assert [sin_lambda(f["cadena"]) for f in filas] == caso.cadenas
    for f in filas:
        assert f["JFLAP"] in ("Accept", "Reject")
        assert p.acepta(sin_lambda(f["cadena"])) == (f["JFLAP"] == "Accept"), f["cadena"]


@pytest.mark.parametrize("nombre", NOMBRES)
def test_las_configuraciones_de_cada_paso_coinciden_con_jflap(nombre):
    """JFLAP avanza todas las configuraciones a la vez: su paso k son las alcanzables con k transiciones.

    ``Exploracion.niveles[k]`` son las que aparecen por primera vez en el paso k, así que deben estar
    en el paso k de JFLAP, y todo lo que JFLAP muestra en el paso k debe haberse alcanzado ya. JFLAP
    deja a la vista un paso más, en rojo, las configuraciones que se atascaron: esas se descartan.
    """
    p, caso = pda(nombre), CASOS[nombre]
    for cadena in (caso.paso_si, caso.paso_no):
        filas = leer_tsv(JFLAP / nombre / f"paso-{cadena or 'lambda'}.tsv")
        de_jflap = {}
        for f in filas:
            if f["situacion"] != "rechazada":
                de_jflap.setdefault(int(f["paso"]), set()).add(
                    Configuracion(f["estado"], sin_lambda(f["pendiente"]), sin_lambda(f["pila"])))
        ex = p.explorar(cadena)
        assert len(ex.niveles) - 1 == max(int(f["paso"]) for f in filas)
        vistas = set()
        for k, nivel in enumerate(ex.niveles):
            vistas |= set(nivel)
            assert set(nivel) <= de_jflap.get(k, set()), (cadena, k)
            assert de_jflap.get(k, set()) <= vistas, (cadena, k)
        aceptadas_jflap = {f["estado"] for f in filas if f["situacion"] == "acepta"}
        assert bool(aceptadas_jflap) == ex.acepta == (cadena == caso.paso_si)


# ----------------------------------------------------------------------
# No determinismo
# ----------------------------------------------------------------------

def test_determinismo():
    assert pda("L5-348").es_determinista and pda("L5-351").es_determinista and pda("L5-358").es_determinista
    conflictos = pda("L5-356").conflictos
    assert (Transicion("A", "0", "0", "", "A"), Transicion("A", "0", "0", "11", "A")) in conflictos
    assert not pda("L5-346").es_determinista
    assert "no determinista" in pda("L5-346").tipo and "pila vacía" in pda("L5-358").tipo


def test_las_configuraciones_se_distinguen_por_estado_entrada_y_pila():
    ex = pda("L5-346").explorar("aabbcc")
    todas = [c for nivel in ex.niveles for c in nivel]
    assert len(todas) == len(set(todas)) == ex.total
    # Mismo estado y misma entrada pendiente con pilas distintas son configuraciones distintas.
    assert Configuracion("p1", "aabbcc", "Z") in todas and Configuracion("p1", "bbcc", "AAZ") in todas
    # Las dos ramas aceptan esta cadena: hay dos configuraciones de aceptación.
    assert {c.estado for c in ex.aceptadas} == {"p2", "r3"}


def test_basta_un_recorrido_que_acepte():
    sim = SimulacionDePila(pda("L5-346"), "aabbc")  # i = j pero j ≠ k: solo acepta la rama p
    assert sim.acepta and {c.estado for c in sim.exploracion.aceptadas} == {"p2"}
    atascado = next(k for k, c in enumerate(sim.finales) if c.estado.startswith("r"))
    sim.seguir(atascado)
    sim.ir_al_final()
    assert sim.actual.acepta is False and sim.veredicto() == "ACEPTADA"
    assert "otro recorrido" in sim.explicar()


def test_cada_cuadro_lista_las_otras_configuraciones_del_paso():
    sim = SimulacionDePila(pda("L5-346"), "aabbcc")
    assert sim.cuadros[0].otras == []
    assert len(sim.cuadros[1].otras) == 1
    for cuadro, nivel in zip(sim.cuadros, sim.exploracion.niveles):
        assert cuadro.config in nivel and set(cuadro.otras) == set(nivel) - {cuadro.config}


def test_el_356_es_no_determinista_y_acepta_0010001():
    sim = SimulacionDePila(pda("L5-356"), "0010001")
    assert sim.acepta and sim.total == 7
    assert sim.configuraciones()[-1] == Configuracion("A", "", "")
    assert len(sim.finales) > 1 and sim.describir_final(0).startswith("1. acepta")


# ----------------------------------------------------------------------
# Simulación paso a paso
# ----------------------------------------------------------------------

def test_avanzar_y_retroceder_por_transicion():
    sim = SimulacionDePila(ejemplo_anexo1(), "aabb")
    assert sim.total == 5 and sim.i == 0 and sim.veredicto() == "Simulación en curso"
    assert sim.actual.transicion is None and sim.actual.leido == ""
    c = sim.avanzar()
    assert (c.indice, c.transicion.etiqueta, c.leido, c.config.tope) == (1, "a, X / YX", "a", "Y")
    sim.avanzar()
    c = sim.retroceder()
    assert c.indice == 1 and c.config == Configuracion("q0", "abb", "YX")
    assert sim.reiniciar().indice == 0 and sim.retroceder().indice == 0
    c = sim.ir_al_final()
    assert c.ultimo and c.acepta and sim.terminada and sim.avanzar() is c
    assert sim.veredicto() == "ACEPTADA" and "se acepta" in sim.explicar()


def test_cada_cuadro_sale_del_anterior_con_su_transicion():
    for nombre, cadena in [("L5-346", "aabbcc"), ("L5-347", "100010"), ("L5-356", "0010001"), ("L5-361b", "aaabb")]:
        p = pda(nombre)
        sim = SimulacionDePila(p, cadena)
        assert sim.cuadros[0].config == p.configuracion_inicial(cadena)
        for antes, despues in zip(sim.cuadros, sim.cuadros[1:]):
            assert despues.transicion in p.aplicables(antes.config)
            assert p.aplicar(antes.config, despues.transicion) == despues.config
            assert despues.leido + despues.config.pendiente == cadena
            assert despues.usadas == [(antes.config.estado, despues.transicion.etiqueta, despues.config.estado)]
            assert despues.activos == {despues.config.estado}


def test_la_tabla_del_recorrido_tiene_estado_entrada_pila_y_operacion():
    tabla = SimulacionDePila(ejemplo_anexo1(), "ab").tabla()
    assert tabla[0][1:4] == ["Estado", "Entrada pendiente", "Pila (tope a la izquierda)"]
    assert tabla[1] == ["0", "q0", "ab", "X", "configuración inicial"]
    assert tabla[2] == ["1", "q0", "b", "YX", "a, X / YX: apila Y sobre X"]
    assert tabla[-1] == ["3", "q2", "λ", "X", "λ, X / X: no modifica la pila (el tope es X)"]


def test_simbolos_fuera_del_alfabeto():
    sim = SimulacionDePila(ejemplo_anexo1(), "acb")
    assert sim.fuera == ["c"] and not sim.acepta


# ----------------------------------------------------------------------
# Definición y archivos
# ----------------------------------------------------------------------

def test_definicion_escrita_por_el_usuario():
    p = desde_definicion("", "", "q2", "q0, a, Z -> q0, AZ\n# comentario\nq0, b, A -> q1, λ\nq1, λ, Z / Z, q2", "Z",
                         ESTADO_FINAL)
    assert p.estados == ["q0", "q1", "q2"] and p.inicial == "q0" and p.aceptacion == {"q2"}
    assert p.alfabeto == ["a", "b"] and p.alfabeto_pila == ["A", "Z"]
    assert p.acepta("ab") and not p.acepta("a")
    assert leer_transiciones(escribir_transiciones(p)) == p.transiciones
    assert "Z0 = Z" in p.resumen() and "estado final" in p.resumen()


@pytest.mark.parametrize("campos, mensaje", [
    (("q0", "q9", "", "q0, a, Z -> q0, Z", "Z"), "inicial"),
    (("q0", "q0", "q7", "q0, a, Z -> q0, Z", "Z"), "aceptación"),
    (("q0", "q0", "", "q0, a, Z -> q5, Z", "Z"), "q5"),
    (("q0", "q0", "", "q0, a, Z -> q0, Z", "ZZ"), "un solo símbolo"),
    (("q0", "q0", "", "q0, a -> q0, Z", "Z"), "Línea 1"),
])
def test_una_definicion_mal_formada_se_rechaza(campos, mensaje):
    with pytest.raises(AutomataInvalido, match=mensaje):
        desde_definicion(*campos)


@pytest.mark.parametrize("nombre", NOMBRES)
def test_el_jff_es_de_jflap_y_la_ida_y_vuelta_lo_conserva(nombre):
    texto = (CARPETA / f"{nombre}.jff").read_text(encoding="utf-8")
    assert "<type>pda</type>" in texto and "<pop>" in texto and "<push>" in texto
    p = leer_jff(texto, nombre)
    assert p == CASOS[nombre].automata() and p.simbolo_inicial == "Z"
    assert leer_jff(escribir_jff(p), nombre) == p


def test_un_jff_sin_comentario_toma_z_y_estado_final():
    texto = "\n".join(l for l in escribir_jff(pda("L5-358")).splitlines() if "pila:" not in l)
    p = leer_jff(texto)
    assert p.simbolo_inicial == "Z" and p.criterio == ESTADO_FINAL


def test_un_jff_de_automata_finito_no_se_carga_como_pila():
    finito = (RAIZ / "automatas" / "practica3" / "casos-de-prueba" / "L3-199.jff").read_text(encoding="utf-8")
    with pytest.raises(FormatoDePilaInvalido, match="fa"):
        leer_jff(finito)


# ----------------------------------------------------------------------
# Dibujo
# ----------------------------------------------------------------------

@pytest.mark.parametrize("nombre", NOMBRES)
def test_cada_transicion_es_un_renglon_de_la_etiqueta_de_su_flecha(nombre):
    p = pda(nombre)
    escena = construir_escena_rotulada(p.esqueleto())
    rotulos = sorted((a.origen, texto, a.destino) for a in escena.arcos for texto, _ in a.renglones)
    assert rotulos == sorted((t.origen, t.etiqueta, t.destino) for t in p.transiciones)
    assert {n.nombre for n in escena.nodos if n.aceptacion} == p.aceptacion
    assert [n.nombre for n in escena.nodos if n.inicial] == [p.inicial]
    posiciones = [(n.x, n.y) for n in escena.nodos]
    assert len(set(posiciones)) == len(posiciones)
    for a in escena.arcos:
        alto = len(a.renglones) * ALTO_RENGLON / 2
        # La etiqueta cabe en el lienzo y su centro no cae dentro de ningún estado.
        assert a.etiqueta_en[1] - alto >= 0 and a.etiqueta_en[0] >= 0
        assert a.etiqueta_en[0] <= escena.ancho and a.etiqueta_en[1] + alto <= escena.alto
        assert all((a.etiqueta_en[0] - n.x) ** 2 + (a.etiqueta_en[1] - n.y) ** 2 > RADIO ** 2 for n in escena.nodos)


def test_solo_se_resalta_el_renglon_de_la_transicion_usada():
    p = pda("L5-345")
    sim = SimulacionDePila(p, "0011")
    sim.avanzar()
    c = sim.avanzar()  # segunda lectura de 0: «0, A / AA», lazo sobre q0
    escena = construir_escena_rotulada(p.esqueleto(), None, c.activos, c.usadas)
    lazo = escena.arco("q0", "q0")
    assert lazo.resaltado and [texto for texto, usado in lazo.renglones if usado] == ["0, A / AA"]
    assert len(lazo.renglones) == 2
    assert [a for a in escena.arcos if a.resaltado] == [lazo]
    assert [n.nombre for n in escena.nodos if n.activo] == ["q0"]


def test_las_posiciones_se_respetan_al_arrastrar():
    esqueleto = pda("L5-349").esqueleto()
    pos = posiciones_rotuladas(esqueleto)
    pos["q2"] = (pos["q2"][0] + 40, pos["q2"][1] + 90)
    escena = construir_escena_rotulada(esqueleto, pos)
    assert (escena.nodo("q2").x - escena.nodo("q1").x, escena.nodo("q2").y - escena.nodo("q1").y) == \
        pytest.approx((pos["q2"][0] - pos["q1"][0], pos["q2"][1] - pos["q1"][1]))
