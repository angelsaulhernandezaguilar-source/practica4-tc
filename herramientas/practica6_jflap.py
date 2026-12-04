r"""Práctica 6, Ejercicio 1: ejecuta herramientas/JflapPila.java sobre pila/practica6/.

Para cada autómata de practica6_catalogo.py abre la ventana real de JFLAP 7.1, fotografía
el diagrama, prueba todas las cadenas con Input > Multiple Run y recorre con Input > Step
by State una cadena aceptada y una rechazada, con el criterio de aceptación del ejercicio
(Accept by Final State o Empty Stack). Las capturas, resultado.tsv y las configuraciones
de cada paso quedan en evidencias/practica6/jflap/<nombre>/.

Requiere Java y JFLAP 7.1:

    set JFLAP_JAR=C:\ruta\JFLAP7.1.jar
    python herramientas/practica6_jflap.py [nombre ...]
"""

import os
import pathlib
import subprocess
import sys
import tempfile

from practica6_catalogo import AUTOMATAS, CARPETA, CASOS, RAIZ, main as escribir_jff
from pila import PILA_VACIA

EVIDENCIAS = RAIZ / "evidencias" / "practica6" / "jflap"


def visible(cadena):
    return cadena or "λ"


def main():
    jar = os.environ.get("JFLAP_JAR")
    if not jar or not pathlib.Path(jar).is_file():
        sys.exit("Defina JFLAP_JAR con la ruta de JFLAP7.1.jar")
    escribir_jff()
    elegidos = [CASOS[n] for n in sys.argv[1:]] or AUTOMATAS
    with tempfile.TemporaryDirectory() as tmp:
        clases = pathlib.Path(tmp) / "clases"
        clases.mkdir()
        subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", str(clases),
                        str(RAIZ / "herramientas" / "JflapPila.java")], check=True)
        renglones = []
        for caso in elegidos:
            pda = caso.automata()
            # Step avanza todas las configuraciones a la vez: se pulsa una vez por nivel de la exploración.
            pasos = [f"{visible(w)}:{len(pda.explorar(w).niveles) - 1}" for w in (caso.paso_si, caso.paso_no)]
            renglones.append("\t".join([str(CARPETA / f"{caso.nombre}.jff"),
                                        "vacia" if caso.criterio == PILA_VACIA else "final",
                                        ",".join(visible(w) for w in caso.cadenas), ",".join(pasos),
                                        str(EVIDENCIAS / caso.nombre)]))
        lista = pathlib.Path(tmp) / "lista.tsv"
        lista.write_text("\n".join(renglones) + "\n", encoding="utf-8")
        subprocess.run(["java", "-Duser.language=en", "-Dfile.encoding=UTF-8", "-cp",
                        os.pathsep.join([str(clases), jar]), "JflapPila", str(lista)], check=True,
                       stdout=subprocess.DEVNULL)
    for caso in elegidos:
        print(f"--- {caso.nombre}")
        print((EVIDENCIAS / caso.nombre / "resultado.tsv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
