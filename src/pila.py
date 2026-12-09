"""
Práctica 6: autómatas de pila (núcleo, sin Flet).

Un autómata de pila es P = (Q, Σ, Γ, δ, q0, Z0, F) con un criterio de
aceptación: por estado final o por pila vacía. Este módulo define el
autómata, lo lee y lo escribe en el formato .jff de JFLAP, explora todas las
configuraciones de una cadena y prepara los cuadros de la simulación paso a
paso. La interfaz (app.py) solo pinta lo que aquí se calcula.

Convenciones (las mismas de JFLAP, para poder comparar resultados):

* Una transición es (origen, lee, saca, mete, destino). ``lee``, ``saca`` y
  ``mete`` son cadenas; la vacía "" es λ.
* La pila se guarda como una cadena con **el tope a la izquierda**. Una
  transición se puede aplicar si la entrada pendiente empieza con ``lee`` y la
  pila empieza con ``saca``; al aplicarla se quita ``saca`` y se coloca
  ``mete``, cuyo primer símbolo queda en el tope. Así «a, Z / AZ» apila una A
  sobre Z, «b, A / λ» desapila una A y «λ, Z / Z» no modifica la pila.
* Una configuración es (estado, entrada pendiente, pila). La cadena se acepta
  si desde la configuración inicial (q0, w, Z0) se llega, por algún recorrido,
  a una configuración sin entrada pendiente que cumple el criterio: estado en
  F (estado final) o pila sin símbolos (pila vacía).
"""

from __future__ import annotations

import json
import pathlib
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from automata import Automata, AutomataInvalido

LAMBDA = ""
ESTADO_FINAL = "estado-final"
PILA_VACIA = "pila-vacia"
CRITERIOS = {ESTADO_FINAL: "estado final", PILA_VACIA: "pila vacía"}
LIMITE = 20000  # configuraciones distintas que se exploran como máximo


def _l(texto: str) -> str:
    return texto if texto else "λ"


def mostrar_pila(pila: str) -> str:
    """La pila como texto, con el tope a la izquierda; λ si no tiene símbolos."""
    return pila if pila else "λ"


@dataclass(frozen=True)
class Transicion:
    origen: str
    lee: str
    saca: str
    mete: str
    destino: str

    @property
    def etiqueta(self) -> str:
        """«lee, saca / mete», como se rotula la flecha."""
        return f"{_l(self.lee)}, {_l(self.saca)} / {_l(self.mete)}"

    @property
    def operacion(self) -> str:
        """Qué le hace a la pila, en palabras."""
        saca, mete = self.saca, self.mete
        if saca == mete:
            return "no modifica la pila" + (f" (el tope es {saca})" if saca else "")
        if not mete:
            return f"desapila {saca}"
        if not saca:
            return f"apila {mete}"
        if mete.endswith(saca):
            return f"apila {mete[: len(mete) - len(saca)]} sobre {saca}"
        return f"sustituye {saca} por {mete}"

    def __str__(self) -> str:
        return f"δ({self.origen}, {_l(self.lee)}, {_l(self.saca)}) ∋ ({self.destino}, {_l(self.mete)})"


@dataclass(frozen=True)
class Configuracion:
    estado: str
    pendiente: str
    pila: str

    @property
    def tope(self) -> str:
        return self.pila[:1]

    def __str__(self) -> str:
        return f"({self.estado}, {_l(self.pendiente)}, {mostrar_pila(self.pila)})"


class AutomataDePila:
    def __init__(self, estados, inicial, aceptacion=(), transiciones=(), simbolo_inicial="Z",
                 criterio=ESTADO_FINAL, nombre="", alfabeto=None, alfabeto_pila=None):
        self.nombre = nombre
        self.estados = list(dict.fromkeys(estados))
        self.inicial = inicial
        self.aceptacion = set(aceptacion)
        self.simbolo_inicial = simbolo_inicial
        self.criterio = criterio
        self.transiciones: list[Transicion] = []
        for t in transiciones:
            t = t if isinstance(t, Transicion) else Transicion(*t)
            if t not in self.transiciones:
                self.transiciones.append(t)
        self._alfabeto = list(dict.fromkeys(alfabeto)) if alfabeto is not None else None
        self._alfabeto_pila = list(dict.fromkeys(alfabeto_pila)) if alfabeto_pila is not None else None

    # ------------------------------------------------------------------
    # Componentes y validación
    # ------------------------------------------------------------------

    @property
    def alfabeto(self) -> list[str]:
        """Σ: el declarado o, si no se declaró, los símbolos que leen las transiciones."""
        if self._alfabeto is not None:
            return list(self._alfabeto)
        return sorted({a for t in self.transiciones for a in t.lee})

    @property
    def alfabeto_pila(self) -> list[str]:
        """Γ: el declarado o el símbolo inicial más los que sacan y meten las transiciones."""
        if self._alfabeto_pila is not None:
            return list(self._alfabeto_pila)
        return sorted(set(self.simbolo_inicial) | {x for t in self.transiciones for x in t.saca + t.mete})

    def errores(self) -> list[str]:
        e = []
        if not self.estados:
            e.append("Q está vacío.")
        if self.inicial not in self.estados:
            e.append(f"El estado inicial {self.inicial!r} no pertenece a Q.")
        for q in sorted(self.aceptacion - set(self.estados)):
            e.append(f"El estado de aceptación {q!r} no pertenece a Q.")
        if len(self.simbolo_inicial) != 1:
            e.append("El símbolo inicial de la pila debe ser un solo símbolo.")
        if self.criterio not in CRITERIOS:
            e.append(f"Criterio de aceptación desconocido: {self.criterio!r}.")
        for t in self.transiciones:
            for q in (t.origen, t.destino):
                if q not in self.estados:
                    e.append(f"La transición {t} usa el estado {q!r}, que no pertenece a Q.")
        if self._alfabeto is not None:
            for t in self.transiciones:
                for a in t.lee:
                    if a not in self._alfabeto:
                        e.append(f"La transición {t} lee {a!r}, que no pertenece a Σ.")
        if self._alfabeto_pila is not None:
            for x in dict.fromkeys(self.simbolo_inicial + "".join(t.saca + t.mete for t in self.transiciones)):
                if x not in self._alfabeto_pila:
                    e.append(f"El símbolo de pila {x!r} no pertenece a Γ.")
        return list(dict.fromkeys(e))

    def validar(self) -> "AutomataDePila":
        errores = self.errores()
        if errores:
            raise AutomataInvalido(" ".join(errores))
        return self

    def __eq__(self, otro):
        if not isinstance(otro, AutomataDePila):
            return NotImplemented
        return (self.estados == otro.estados and self.inicial == otro.inicial
                and self.aceptacion == otro.aceptacion and set(self.transiciones) == set(otro.transiciones)
                and self.simbolo_inicial == otro.simbolo_inicial and self.criterio == otro.criterio)

    __hash__ = None

    def __repr__(self):
        return (f"AutomataDePila({self.nombre!r}, {len(self.estados)} estados, "
                f"{len(self.transiciones)} transiciones, {CRITERIOS.get(self.criterio, self.criterio)})")

    @property
    def conflictos(self) -> list[tuple[Transicion, Transicion]]:
        """Pares de transiciones del mismo estado que pueden aplicarse a una misma configuración."""
        def compatibles(x, y):
            return x.startswith(y) or y.startswith(x)

        pares = []
        for i, t in enumerate(self.transiciones):
            for u in self.transiciones[i + 1:]:
                if t.origen == u.origen and compatibles(t.lee, u.lee) and compatibles(t.saca, u.saca):
                    pares.append((t, u))
        return pares

    @property
    def es_determinista(self) -> bool:
        return not self.conflictos

    @property
    def tipo(self) -> str:
        return ("Autómata de pila determinista" if self.es_determinista else "Autómata de pila no determinista") \
            + f", acepta por {CRITERIOS.get(self.criterio, self.criterio)}"

    def con_criterio(self, criterio: str) -> "AutomataDePila":
        return AutomataDePila(self.estados, self.inicial, self.aceptacion, self.transiciones, self.simbolo_inicial,
                              criterio, self.nombre, self._alfabeto, self._alfabeto_pila)

    # ------------------------------------------------------------------
    # Un movimiento
    # ------------------------------------------------------------------

    def configuracion_inicial(self, cadena: str) -> Configuracion:
        return Configuracion(self.inicial, cadena, self.simbolo_inicial)

    def aplicables(self, c: Configuracion) -> list[Transicion]:
        """Transiciones que se pueden aplicar a ``c``, en el orden en que se definieron."""
        return [t for t in self.transiciones
                if t.origen == c.estado and c.pendiente.startswith(t.lee) and c.pila.startswith(t.saca)]

    @staticmethod
    def aplicar(c: Configuracion, t: Transicion) -> Configuracion:
        """La configuración que resulta de aplicar ``t`` a ``c`` (no comprueba que sea aplicable)."""
        return Configuracion(t.destino, c.pendiente[len(t.lee):], t.mete + c.pila[len(t.saca):])

    def es_de_aceptacion(self, c: Configuracion) -> bool:
        """Sin entrada pendiente y con el criterio del autómata cumplido."""
        if c.pendiente:
            return False
        return c.pila == "" if self.criterio == PILA_VACIA else c.estado in self.aceptacion

    # ------------------------------------------------------------------
    # Todas las configuraciones de una cadena
    # ------------------------------------------------------------------

    def explorar(self, cadena: str, limite: int = LIMITE, detener_al_aceptar: bool = False) -> "Exploracion":
        """Recorre en anchura las configuraciones alcanzables con ``cadena``.

        Dos recorridos que llegan al mismo estado con la misma entrada
        pendiente y la misma pila son la misma configuración y solo se
        continúa una vez; por eso un ciclo de transiciones λ que no cambia la
        pila no hace que la exploración sea infinita. Si un ciclo λ hace
        crecer la pila sin fin, la exploración se corta en ``limite``
        configuraciones y queda marcada como ``truncada``.
        """
        inicio = self.configuracion_inicial(cadena)
        ex = Exploracion(self, cadena, [[inicio]], {inicio: None})
        if self.es_de_aceptacion(inicio):
            ex.aceptadas.append(inicio)
        while ex.niveles[-1] and not (detener_al_aceptar and ex.aceptadas):
            nivel = []
            for c in ex.niveles[-1]:
                salidas = self.aplicables(c)
                if not salidas:
                    ex.sin_salida.append(c)
                for t in salidas:
                    nueva = self.aplicar(c, t)
                    if nueva in ex.padre:
                        continue
                    if len(ex.padre) >= limite:
                        ex.truncada = True
                        break
                    ex.padre[nueva] = (c, t)
                    nivel.append(nueva)
                    if self.es_de_aceptacion(nueva):
                        ex.aceptadas.append(nueva)
                if ex.truncada:
                    break
            if ex.truncada:
                break
            ex.niveles.append(nivel)
        if not ex.niveles[-1]:
            ex.niveles.pop()
        return ex

    def acepta(self, cadena: str, limite: int = LIMITE) -> bool:
        return self.explorar(cadena, limite, detener_al_aceptar=True).acepta

    def lenguaje(self, longitud_max: int, alfabeto=None) -> set[str]:
        """Las cadenas aceptadas de longitud ≤ ``longitud_max``."""
        return {w for w in palabras(alfabeto or self.alfabeto, longitud_max) if self.acepta(w)}

    # ------------------------------------------------------------------
    # Para la interfaz
    # ------------------------------------------------------------------

    def esqueleto(self) -> Automata:
        """El mismo diagrama visto como autómata finito cuyo «símbolo» es la etiqueta de cada transición.

        Sirve para reutilizar el cálculo del dibujo de la Práctica 5: estados,
        inicial, finales y una flecha por cada par (origen, destino).
        """
        etiquetas = list(dict.fromkeys(t.etiqueta for t in self.transiciones))
        return Automata(etiquetas, self.estados, self.inicial, self.aceptacion,
                        [(t.origen, t.etiqueta, t.destino) for t in self.transiciones], self.nombre)

    def tabla(self) -> list[list[str]]:
        filas = [["Estado", "Lee", "Saca", "Mete", "Destino", "Operación"]]
        for t in self.transiciones:
            filas.append([t.origen, _l(t.lee), _l(t.saca), _l(t.mete), t.destino, t.operacion])
        return filas

    def resumen(self) -> str:
        """La séptupla, para comprobar una definición o una importación."""
        return "\n".join([
            f"Tipo: {self.tipo}",
            "Q = {" + ", ".join(self.estados) + "}",
            "Σ = {" + ", ".join(self.alfabeto) + "}",
            "Γ = {" + ", ".join(self.alfabeto_pila) + "}",
            f"q0 = {self.inicial}",
            f"Z0 = {self.simbolo_inicial}",
            "F = {" + ", ".join(q for q in self.estados if q in self.aceptacion) + "}",
            f"Criterio de aceptación: {CRITERIOS[self.criterio]}",
            "δ:",
            *("  " + str(t) for t in self.transiciones),
        ])


def palabras(alfabeto, longitud_max: int):
    """Todas las cadenas sobre ``alfabeto`` de longitud 0 a ``longitud_max``, por longitud."""
    nivel = [""]
    for _ in range(longitud_max + 1):
        yield from nivel
        nivel = [w + a for w in nivel for a in alfabeto]


@dataclass
class Exploracion:
    """Resultado de ``AutomataDePila.explorar``.

    ``niveles[k]`` son las configuraciones que aparecen por primera vez después
    de k transiciones. ``padre`` guarda de qué configuración y con qué
    transición se llegó a cada una, así que cualquier recorrido se reconstruye
    hacia atrás.
    """

    automata: AutomataDePila
    cadena: str
    niveles: list
    padre: dict
    aceptadas: list = field(default_factory=list)
    sin_salida: list = field(default_factory=list)
    truncada: bool = False

    @property
    def acepta(self) -> bool:
        return bool(self.aceptadas)

    @property
    def total(self) -> int:
        return len(self.padre)

    def recorrido(self, c: Configuracion) -> list[tuple[Transicion | None, Configuracion]]:
        """[(transición usada, configuración)] desde la inicial hasta ``c``; la primera transición es None."""
        pasos = []
        while True:
            anterior = self.padre[c]
            if anterior is None:
                pasos.append((None, c))
                break
            pasos.append((anterior[1], c))
            c = anterior[0]
        return pasos[::-1]

    def finales(self) -> list[Configuracion]:
        """Dónde termina cada recorrido: primero las configuraciones de aceptación y luego las atascadas.

        Una configuración atascada es la que no tiene transición aplicable y no
        es de aceptación. Las atascadas se ordenan por entrada pendiente (las
        que más leyeron primero).
        """
        atascadas = [c for c in self.sin_salida if c not in self.aceptadas]
        return self.aceptadas + sorted(atascadas, key=lambda c: len(c.pendiente))

    def principal(self) -> Configuracion:
        """El final del recorrido que se muestra por omisión.

        Si la cadena se acepta, la primera configuración de aceptación. Si no,
        la configuración que más entrada consumió (y, entre ellas, la que
        llegó más lejos), que es donde mejor se ve por qué se rechaza.
        """
        if self.aceptadas:
            return self.aceptadas[0]
        nivel = {c: k for k, n in enumerate(self.niveles) for c in n}
        return min(self.padre, key=lambda c: (len(c.pendiente), -nivel.get(c, 0)))


# ----------------------------------------------------------------------
# Simulación paso a paso
# ----------------------------------------------------------------------

@dataclass
class CuadroPila:
    """Lo que se ve en un paso: la configuración del recorrido y las demás del mismo nivel."""

    indice: int
    transicion: Transicion | None
    config: Configuracion
    leido: str
    otras: list = field(default_factory=list)
    ultimo: bool = False
    acepta: bool | None = None

    @property
    def usadas(self) -> list:
        t = self.transicion
        return [(t.origen, t.etiqueta, t.destino)] if t else []

    @property
    def activos(self) -> frozenset:
        return frozenset({self.config.estado})


class SimulacionDePila:
    """Cuadros de la simulación de ``cadena`` en ``pda``, con un cursor para avanzar y retroceder.

    Se explora todo el árbol de configuraciones y se muestra un recorrido, una
    transición por cuadro. ``finales`` son los recorridos que se pueden
    elegir con ``seguir``; por omisión se sigue el de ``Exploracion.principal``.
    """

    def __init__(self, pda: AutomataDePila, cadena: str = "", limite: int = LIMITE):
        self.automata = pda
        self.cadena = cadena
        self.exploracion = pda.explorar(cadena, limite)
        self.fuera = sorted({a for a in cadena if a not in pda.alfabeto})
        self.finales = self.exploracion.finales()
        principal = self.exploracion.principal()
        if principal not in self.finales:
            self.finales.insert(0, principal)
        self.cuadros: list[CuadroPila] = []
        self.i = 0
        self.seguir(self.finales.index(principal))

    def seguir(self, k: int) -> None:
        """Cambia el recorrido mostrado por el que termina en ``finales[k]`` y vuelve al inicio."""
        self.elegido = k
        ruta = self.exploracion.recorrido(self.finales[k])
        n = len(self.cadena)
        self.cuadros = []
        for i, (t, c) in enumerate(ruta):
            nivel = self.exploracion.niveles[i] if i < len(self.exploracion.niveles) else []
            ultimo = i == len(ruta) - 1
            self.cuadros.append(CuadroPila(i, t, c, self.cadena[: n - len(c.pendiente)],
                                           [x for x in nivel if x != c], ultimo,
                                           self.automata.es_de_aceptacion(c) if ultimo else None))
        self.i = 0

    def describir_final(self, k: int) -> str:
        c = self.finales[k]
        pasos = len(self.exploracion.recorrido(c)) - 1
        if self.automata.es_de_aceptacion(c):
            como = "acepta"
        elif c.pendiente:
            como = f"se atasca sin leer {c.pendiente}"
        else:
            como = "termina sin cumplir el criterio"
        return f"{k + 1}. {como}: {c} en {pasos} transiciones"

    # --- cursor ---------------------------------------------------------

    @property
    def actual(self) -> CuadroPila:
        return self.cuadros[self.i]

    @property
    def total(self) -> int:
        """Número de transiciones del recorrido (el último cuadro tiene este índice)."""
        return len(self.cuadros) - 1

    @property
    def terminada(self) -> bool:
        return self.i == self.total

    def avanzar(self) -> CuadroPila:
        self.i = min(self.total, self.i + 1)
        return self.actual

    def retroceder(self) -> CuadroPila:
        self.i = max(0, self.i - 1)
        return self.actual

    def reiniciar(self) -> CuadroPila:
        self.i = 0
        return self.actual

    def ir_al_final(self) -> CuadroPila:
        self.i = self.total
        return self.actual

    # --- resultados -----------------------------------------------------

    @property
    def acepta(self) -> bool:
        """La cadena se acepta si algún recorrido termina en una configuración de aceptación."""
        return self.exploracion.acepta

    @property
    def indeciso(self) -> bool:
        """No se encontró aceptación, pero la exploración se cortó antes de terminar."""
        return self.exploracion.truncada and not self.exploracion.acepta

    def veredicto(self) -> str:
        if not self.terminada:
            return "Simulación en curso"
        if self.indeciso:
            return "SIN DECIDIR"
        return "ACEPTADA" if self.acepta else "RECHAZADA"

    def configuraciones(self) -> list[Configuracion]:
        """Las configuraciones del recorrido mostrado, de la inicial a la última."""
        return [c.config for c in self.cuadros]

    def explicar(self) -> str:
        """Una línea que describe el cuadro actual."""
        c, pda = self.actual, self.automata
        if c.transicion is None:
            texto = f"Configuración inicial {c.config}: estado {pda.inicial} y {pda.simbolo_inicial} en la pila"
        else:
            t = c.transicion
            lectura = f"se lee {t.lee}" if t.lee else "transición λ (no se consume entrada)"
            texto = f"{t}: {lectura} y {t.operacion}. Queda {c.config}"
        if c.otras:
            texto += (". En este paso hay otra configuración posible" if len(c.otras) == 1 else
                      f". En este paso hay otras {len(c.otras)} configuraciones posibles")
        if c.ultimo:
            texto += ". " + self._cierre(c)
        return texto + "."

    def _cierre(self, c: CuadroPila) -> str:
        pda, cfg = self.automata, c.config
        if c.acepta:
            motivo = ("la pila quedó vacía" if pda.criterio == PILA_VACIA
                      else f"{cfg.estado} es estado de aceptación")
            return f"No queda entrada y {motivo}: se acepta"
        if cfg.pendiente:
            motivo = (f"No hay transición aplicable en {cfg.estado} con entrada {cfg.pendiente} y tope "
                      f"{_l(cfg.tope)}: este recorrido se atasca")
        elif pda.criterio == PILA_VACIA:
            motivo = f"No queda entrada, pero la pila no está vacía ({mostrar_pila(cfg.pila)})"
        else:
            motivo = f"No queda entrada, pero {cfg.estado} no es estado de aceptación"
        if self.acepta:
            return motivo + "; la cadena sí se acepta por otro recorrido"
        if self.indeciso:
            return motivo + "; la exploración se cortó sin encontrar un recorrido que acepte"
        return motivo + "; ningún otro recorrido acepta: se rechaza"

    def tabla(self) -> list[list[str]]:
        """El recorrido como tabla: estado, entrada pendiente, pila y operación (como el Anexo 1)."""
        filas = [["Paso", "Estado", "Entrada pendiente", "Pila (tope a la izquierda)", "Transición y operación"]]
        for c in self.cuadros:
            t = c.transicion
            filas.append([str(c.indice), c.config.estado, _l(c.config.pendiente), mostrar_pila(c.config.pila),
                          "configuración inicial" if t is None else f"{t.etiqueta}: {t.operacion}"])
        return filas


# ----------------------------------------------------------------------
# Definición escrita por el usuario
# ----------------------------------------------------------------------

_VACIOS = ("", "λ", "ε", "lambda", "!")


def _simbolos(texto: str) -> str:
    texto = texto.strip()
    return "" if texto in _VACIOS else texto


def leer_transiciones(texto: str) -> list[Transicion]:
    """Transiciones escritas una por línea: «q0, a, Z -> q0, AZ» (λ para lo vacío; # comenta).

    También se acepta «q0, a, Z / AZ, q1»: origen, lee, saca / mete, destino.
    """
    lista = []
    for n, linea in enumerate((texto or "").splitlines(), 1):
        linea = linea.split("#", 1)[0].strip()
        if not linea:
            continue
        try:
            if "->" in linea or "→" in linea:
                izq, der = re.split(r"->|→", linea, maxsplit=1)
                origen, lee, saca = [p.strip() for p in izq.split(",")]
                destino, mete = [p.strip() for p in der.split(",")]
            else:
                izq, der = linea.split("/", 1)
                origen, lee, saca = [p.strip() for p in izq.split(",")]
                mete, destino = [p.strip() for p in der.split(",")]
        except ValueError:
            raise AutomataInvalido(f"Línea {n}: se esperaba «origen, lee, saca -> destino, mete» y se "
                                   f"encontró «{linea}».") from None
        if not origen or not destino:
            raise AutomataInvalido(f"Línea {n}: falta el estado de origen o el de destino.")
        lista.append(Transicion(origen, _simbolos(lee), _simbolos(saca), _simbolos(mete), destino))
    return lista


def escribir_transiciones(pda: AutomataDePila) -> str:
    """Lo inverso de ``leer_transiciones``."""
    return "\n".join(f"{t.origen}, {_l(t.lee)}, {_l(t.saca)} -> {t.destino}, {_l(t.mete)}" for t in pda.transiciones)


def desde_definicion(estados: str, inicial: str, aceptacion: str, transiciones: str, simbolo_inicial: str = "Z",
                     criterio: str = ESTADO_FINAL, nombre: str = "") -> AutomataDePila:
    """Construye y valida el autómata con lo que el usuario escribió en la interfaz.

    Si el campo de estados se deja vacío, Q son los estados que aparecen en las transiciones.
    """
    def lista(texto):
        return [p.strip() for p in (texto or "").strip().strip("{}").split(",") if p.strip()]

    trans = leer_transiciones(transiciones)
    q = lista(estados) or list(dict.fromkeys(e for t in trans for e in (t.origen, t.destino)))
    return AutomataDePila(q, (inicial or "").strip() or (q[0] if q else ""), lista(aceptacion), trans,
                          (simbolo_inicial or "").strip(), criterio, nombre).validar()


# ----------------------------------------------------------------------
# Formato .jff de JFLAP (<type>pda</type>)
# ----------------------------------------------------------------------

class FormatoDePilaInvalido(ValueError):
    """El archivo no es un autómata de pila de JFLAP."""


def leer_jff(texto: str, nombre: str = "") -> AutomataDePila:
    """Lee un autómata de pila guardado por JFLAP.

    JFLAP no guarda el símbolo inicial de la pila (siempre es Z) ni el
    criterio de aceptación (lo pregunta al simular). Si el archivo lo escribió
    este módulo, ambos vienen en comentarios XML que JFLAP ignora; si no,
    se toma Z y aceptación por estado final.
    """
    try:
        constructor = ET.TreeBuilder(insert_comments=True)
        analizador = ET.XMLParser(target=constructor)
        analizador.feed(texto)
        raiz = analizador.close()
    except ET.ParseError as err:
        raise FormatoDePilaInvalido(f"El archivo no es XML válido: {err}") from err
    if raiz.tag != "structure":
        raise FormatoDePilaInvalido("Un .jff debe tener <structure> como elemento raíz.")
    tipo = (raiz.findtext("type") or "").strip()
    if tipo != "pda":
        raise FormatoDePilaInvalido(f"El archivo es de tipo {tipo!r}; aquí se cargan autómatas de pila (tipo 'pda').")
    nodo = raiz.find("automaton")
    nodo = raiz if nodo is None else nodo
    nombres, estados, finales, inicial = {}, [], set(), None
    for e in nodo.iter("state"):
        ident = e.get("id")
        nombre_estado = e.get("name") or f"q{ident}"
        if nombre_estado in estados:
            nombre_estado = f"{nombre_estado}#{ident}"
        nombres[ident] = nombre_estado
        estados.append(nombre_estado)
        if e.find("initial") is not None:
            inicial = nombre_estado
        if e.find("final") is not None:
            finales.add(nombre_estado)
    if inicial is None:
        raise FormatoDePilaInvalido("El .jff no marca ningún estado como inicial (<initial/>).")
    transiciones = []
    for t in nodo.iter("transition"):
        origen, destino = t.findtext("from"), t.findtext("to")
        if origen not in nombres or destino not in nombres:
            raise FormatoDePilaInvalido(f"Transición con un estado inexistente: {origen} → {destino}.")
        transiciones.append(Transicion(nombres[origen], t.findtext("read") or "", t.findtext("pop") or "",
                                       t.findtext("push") or "", nombres[destino]))
    datos = {}
    for c in raiz.iter(ET.Comment):
        m = re.match(r"\s*pila:\s*(\{.*\})\s*$", c.text or "", re.S)
        if m:
            datos = json.loads(m.group(1))
    return AutomataDePila(estados, inicial, finales, transiciones, datos.get("simbolo_inicial", "Z"),
                          datos.get("criterio", ESTADO_FINAL), nombre).validar()


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def escribir_jff(pda: AutomataDePila, posiciones: dict | None = None) -> str:
    """El autómata en el formato de JFLAP 7.1. ``posiciones`` es {estado: (x, y)} para el dibujo."""
    pda.validar()
    if posiciones is None:
        posiciones = {q: (90.0 + 170.0 * k, 160.0) for k, q in enumerate(pda.estados)}
    ids = {q: str(i) for i, q in enumerate(pda.estados)}
    datos = json.dumps({"simbolo_inicial": pda.simbolo_inicial, "criterio": pda.criterio}, ensure_ascii=False)
    lineas = [
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        "<!--Creado con practica2-tc (src/pila.py).-->",
        "<structure>",
        "\t<!--pila: " + datos + "-->",
        "\t<type>pda</type>",
        "\t<automaton>",
    ]
    for q in pda.estados:
        x, y = posiciones[q]
        lineas.append(f'\t\t<state id="{ids[q]}" name="{_esc(q)}">')
        lineas.append(f"\t\t\t<x>{float(x)}</x>")
        lineas.append(f"\t\t\t<y>{float(y)}</y>")
        if q == pda.inicial:
            lineas.append("\t\t\t<initial/>")
        if q in pda.aceptacion:
            lineas.append("\t\t\t<final/>")
        lineas.append("\t\t</state>")

    def campo(etiqueta, valor):
        return f"<{etiqueta}>{_esc(valor)}</{etiqueta}>" if valor else f"<{etiqueta}/>"

    for t in pda.transiciones:
        lineas.append(f"\t\t<transition><from>{ids[t.origen]}</from><to>{ids[t.destino]}</to>"
                      f"{campo('read', t.lee)}{campo('pop', t.saca)}{campo('push', t.mete)}</transition>")
    lineas += ["\t</automaton>", "</structure>", ""]
    return "\n".join(lineas)


def cargar(ruta) -> AutomataDePila:
    ruta = pathlib.Path(ruta)
    return leer_jff(ruta.read_text(encoding="utf-8"), ruta.stem)


def guardar(pda: AutomataDePila, ruta, posiciones: dict | None = None) -> pathlib.Path:
    ruta = pathlib.Path(ruta)
    ruta.write_text(escribir_jff(pda, posiciones), encoding="utf-8", newline="\n")
    return ruta


# ----------------------------------------------------------------------
# De pila vacía a estado final
# ----------------------------------------------------------------------

def a_estado_final(pda: AutomataDePila, fondo: str = "X", inicial: str = "i", final: str = "f") -> AutomataDePila:
    """Autómata R que acepta por estado final el lenguaje que ``pda`` acepta por pila vacía.

    Construcción usual: un estado inicial nuevo coloca un fondo nuevo debajo
    del símbolo inicial; cuando ``pda`` vacía su pila, en el tope queda ese
    fondo y desde cualquier estado se pasa, con λ, al único estado final. El
    símbolo inicial de la pila no cambia (en JFLAP siempre es Z).
    """
    if fondo in pda.alfabeto_pila or inicial in pda.estados or final in pda.estados:
        raise AutomataInvalido("El fondo y los estados nuevos no deben existir ya en el autómata.")
    trans = [Transicion(inicial, "", pda.simbolo_inicial, pda.simbolo_inicial + fondo, pda.inicial)]
    trans += pda.transiciones
    trans += [Transicion(q, "", fondo, fondo, final) for q in pda.estados]
    return AutomataDePila([inicial] + pda.estados + [final], inicial, [final], trans, pda.simbolo_inicial, ESTADO_FINAL,
                          f"{pda.nombre}-R").validar()


def _nuevo(candidatos, usados) -> str:
    """El primer candidato que no está en ``usados``."""
    for c in candidatos:
        if c not in usados:
            return c
    raise AutomataInvalido("No quedan nombres libres para los símbolos o estados nuevos.")


def a_pila_vacia(pda: AutomataDePila, fondo: str | None = None, inicial: str | None = None,
                 vaciador: str | None = None) -> AutomataDePila:
    """Autómata que acepta por pila vacía el lenguaje que ``pda`` acepta por estado final (Práctica 7).

    Construcción usual: un estado inicial nuevo coloca un fondo nuevo debajo
    del símbolo inicial, de modo que ``pda`` nunca vacía la pila por su
    cuenta (si lo hiciera sin estar en un estado final se aceptaría por
    accidente). Desde cada estado final se pasa con λ a un estado vaciador,
    que desapila todo, incluido el fondo. El símbolo inicial no cambia.
    """
    gamma = pda.alfabeto_pila
    fondo = fondo or _nuevo("XYWVUTRPNMLKJHGFEDCBA#$", gamma)
    inicial = inicial or _nuevo(["i"] + [f"i{k}" for k in range(1, 50)], pda.estados)
    vaciador = vaciador or _nuevo(["v"] + [f"v{k}" for k in range(1, 50)], pda.estados)
    if fondo in gamma or len(fondo) != 1 or inicial in pda.estados or vaciador in pda.estados or inicial == vaciador:
        raise AutomataInvalido("El fondo y los estados nuevos no deben existir ya en el autómata.")
    trans = [Transicion(inicial, "", pda.simbolo_inicial, pda.simbolo_inicial + fondo, pda.inicial)]
    trans += pda.transiciones
    trans += [Transicion(q, "", "", "", vaciador) for q in pda.estados if q in pda.aceptacion]
    trans += [Transicion(vaciador, "", x, "", vaciador) for x in gamma + [fondo]]
    return AutomataDePila([inicial] + pda.estados + [vaciador], inicial, [], trans, pda.simbolo_inicial, PILA_VACIA,
                          f"{pda.nombre}-V").validar()


def ejemplo_anexo1() -> AutomataDePila:
    """El autómata del Anexo 1 del enunciado: L = {aⁿbⁿ : n ≥ 1}, con X en el fondo e Y por cada a."""
    return AutomataDePila(["q0", "q1", "q2"], "q0", ["q2"], leer_transiciones("""
        q0, a, X -> q0, YX
        q0, a, Y -> q0, YY
        q0, b, Y -> q1, λ
        q1, b, Y -> q1, λ
        q1, λ, X -> q2, X"""), "X", ESTADO_FINAL, "anexo1").validar()
