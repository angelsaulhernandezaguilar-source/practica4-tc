r"""Práctica 7, Ejercicio 1: comprueba las dos conversiones en JFLAP 7.1.

Para cada caso de practica7_catalogo.py:

* abre el modelo de partida en la ventana real de JFLAP y aplica su conversión
  (Convert > Convert to Grammar o Convert > Convert CFG to PDA (LL)), con capturas, y guarda
  el resultado que JFLAP exporta en gramaticas/practica7/jflap/ o pila/practica7/jflap/;
* prueba las mismas cadenas en el modelo de partida, en el resultado de la conversión hecha
  a mano (la del software) y en el resultado que exportó JFLAP: los autómatas con
  Input > Multiple Run y Step by State (JflapPila.java) y las gramáticas con el analizador
  por fuerza bruta de JFLAP (JflapEquivalencia.java, modo «analizar»).

Todo queda en evidencias/practica7/jflap/<caso>/. Requiere Java y JFLAP 7.1:

    set JFLAP_JAR=C:\ruta\JFLAP7.1.jar
    python herramientas/practica7_jflap.py [caso ...]
"""

import os
import pathlib
import subprocess
import sys
import tempfile

from practica7_catalogo import CASOS, DE_AUTOMATA, DE_GRAMATICA, GRAMATICAS, PILAS, RAIZ, DeAutomata, main as escribir
from pila import PILA_VACIA, cargar

EVIDENCIAS = RAIZ / "evidencias" / "practica7" / "jflap"
TOPE = 3000   # configuraciones a partir de las cuales se responde «No» a «Should we continue?»


def visible(cadena):
    return cadena or "λ"


def renglon_pila(jff, criterio, caso, carpeta):
    """Un renglón para JflapPila: Multiple Run con todas las cadenas y Step by State con la aceptada."""
    pda = cargar(jff).con_criterio(criterio)
    niveles = len(pda.explorar(caso.paso, detener_al_aceptar=True).niveles) - 1
    return "\t".join([str(jff), "vacia" if criterio == PILA_VACIA else "final",
                      ",".join(visible(w) for w in caso.cadenas), f"{visible(caso.paso)}:{niveles}", str(carpeta)])


def renglon_gramatica(jff, caso, carpeta):
    return "\t".join(["analizar", str(jff), str(carpeta), ",".join(visible(w) for w in caso.cadenas), "5"])


def main():
    jar = os.environ.get("JFLAP_JAR")
    if not jar or not pathlib.Path(jar).is_file():
        sys.exit("Defina JFLAP_JAR con la ruta de JFLAP7.1.jar")
    escribir()
    elegidos = [CASOS[n] for n in sys.argv[1:]] or DE_AUTOMATA + DE_GRAMATICA
    (GRAMATICAS / "jflap").mkdir(exist_ok=True)
    (PILAS / "jflap").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        clases = pathlib.Path(tmp) / "clases"
        clases.mkdir()
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", str(clases),
                        str(RAIZ / "herramientas" / "JflapEquivalencia.java"),
                        str(RAIZ / "herramientas" / "JflapPila.java")], check=True)

        def java(clase, renglones):
            lista = pathlib.Path(tmp) / f"{clase}.tsv"
            lista.write_text("\n".join(renglones) + "\n", encoding="utf-8")
            subprocess.run(["java", f"-Dtope={TOPE}", "-Duser.language=en", "-Dfile.encoding=UTF-8", "-cp",
                            os.pathsep.join([str(clases), jar]), clase, str(lista)], check=True,
                           stdout=subprocess.DEVNULL)

        # 1. Las conversiones de JFLAP.
        conversiones = []
        for caso in elegidos:
            carpeta = EVIDENCIAS / caso.nombre / "conversion"
            if isinstance(caso, DeAutomata):
                conversiones.append("\t".join(["tripletas", str(PILAS / f"{caso.para_jflap}.jff"), str(carpeta),
                                               str(GRAMATICAS / "jflap" / f"{caso.nombre}.jff")]))
            else:
                jff = GRAMATICAS / ("clase-GIC.jff" if caso.nombre == "clase-GIC" else f"{caso.nombre}.jff")
                conversiones.append("\t".join(["ll", str(jff), str(carpeta), str(PILAS / "jflap" / f"{caso.nombre}.jff")]))
        java("JflapEquivalencia", conversiones)

        # 2. Las mismas cadenas en el modelo de partida, en el resultado y en lo que exportó JFLAP.
        pilas, gramaticas = [], []
        for caso in elegidos:
            base = EVIDENCIAS / caso.nombre
            if isinstance(caso, DeAutomata):
                pilas.append(renglon_pila(PILAS / f"{caso.nombre}.jff", caso.criterio, caso, base / "partida"))
                if not caso.vacia_tambien:
                    pilas.append(renglon_pila(PILAS / f"{caso.para_jflap}.jff", "estado-final", caso,
                                              base / "normalizado"))
                gramaticas.append(renglon_gramatica(GRAMATICAS / f"{caso.nombre}-GIC.jff", caso, base / "resultado"))
                gramaticas.append(renglon_gramatica(GRAMATICAS / "jflap" / f"{caso.nombre}.jff", caso, base / "jflap"))
            else:
                jff = GRAMATICAS / ("clase-GIC.jff" if caso.nombre == "clase-GIC" else f"{caso.nombre}.jff")
                gramaticas.append(renglon_gramatica(jff, caso, base / "partida"))
                pilas.append(renglon_pila(PILAS / f"{caso.nombre}-ADP.jff", "estado-final", caso, base / "resultado"))
                pilas.append(renglon_pila(PILAS / "jflap" / f"{caso.nombre}.jff", "estado-final", caso, base / "jflap"))
        java("JflapEquivalencia", gramaticas)
        java("JflapPila", pilas)
    for caso in elegidos:
        print(f"--- {caso.nombre}")
        for parte in ("partida", "normalizado", "resultado", "jflap"):
            for archivo in ("resultado.tsv", "analisis.tsv"):
                ruta = EVIDENCIAS / caso.nombre / parte / archivo
                if ruta.is_file():
                    lineas = [r.split("\t")[-2 if archivo == "analisis.tsv" else -1]
                              for r in ruta.read_text(encoding="utf-8").splitlines()[1:]]
                    print(f"{parte:12}", " ".join(lineas))


if __name__ == "__main__":
    main()
