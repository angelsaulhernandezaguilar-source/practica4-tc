"""Capturas de la interfaz para docs/practica6/ (pestaña 10: autómatas de pila).

Requiere la aplicación en modo web y Playwright (no forma parte de requirements.txt):

    FLET_FORCE_WEB_SERVER=true FLET_SERVER_PORT=8551 python src/app.py
    pip install playwright && python -m playwright install chromium
    python herramientas/capturas_p6.py [http://127.0.0.1:8551/]

Hace los mismos clics que un usuario y guarda las imágenes en evidencias/practica6/app/.
"""

import pathlib
import sys
import time

from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "evidencias" / "practica6" / "app"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8551/"


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pg = navegador.new_page(viewport={"width": 1500, "height": 1250})
        pg.goto(URL)
        time.sleep(8)
        pg.locator("flt-semantics-placeholder").dispatch_event("click")
        time.sleep(2)

        def pausa(s=1.2):
            time.sleep(s)

        def boton(nombre, veces=1):
            for _ in range(veces):
                pg.get_by_role("button", name=nombre, exact=True).first.click()
                pausa(0.9)

        def escribir(etiqueta, valor, borrar=60):
            campo = pg.get_by_role("textbox", name=etiqueta)
            campo.scroll_into_view_if_needed()
            campo.click()
            pg.keyboard.press("End")
            for _ in range(borrar):  # vacía el campo (Ctrl+A no selecciona en Flutter web)
                pg.keyboard.press("Backspace")
            pg.keyboard.type(valor, delay=15)
            pausa(0.8)

        def cargar(ruta):
            campo = pg.get_by_role("textbox", name="Autómatas de pila del repositorio")
            campo.scroll_into_view_if_needed()
            campo.click()
            campo.fill(ruta)
            pausa()
            pg.get_by_text(ruta, exact=True).last.click()
            pausa()
            boton("Cargar")
            pausa(1.5)

        def rueda(dy):
            pg.mouse.move(750, 700)
            pg.mouse.wheel(0, dy)
            pausa(0.8)

        def foto(nombre):
            pg.screenshot(path=str(SALIDA / f"{nombre}.png"))
            print("captura", nombre)

        def simular(cadena, nombre, pasos=()):
            """Escribe la cadena y fotografía los pasos pedidos y el final, con la simulación a la vista."""
            escribir("Cadena w (vacía = λ)", cadena)
            boton("Transición siguiente")
            rueda(430)
            hechos = 0
            for k in pasos:
                boton("Transición siguiente", k - hechos)
                hechos = k
                foto(f"{nombre}-paso-{k}")
            boton("Hasta el final")
            foto(f"{nombre}-final")
            rueda(-2000)

        pg.get_by_role("tab", name="10. Autómata de pila").click()
        pausa(2)

        # 2.1 Definición y dibujo: el autómata del Anexo 1, que es el que aparece al abrir.
        foto("definicion-anexo1")
        # 2.2 Simulación de aabb paso a paso, con retroceso, y una cadena rechazada.
        escribir("Cadena w (vacía = λ)", "aabb")
        boton("Transición siguiente")
        rueda(430)
        foto("anexo1-aabb-paso-0")
        boton("Transición siguiente", 2)
        foto("anexo1-aabb-paso-2")
        boton("Transición siguiente")
        foto("anexo1-aabb-paso-3")
        boton("Transición anterior")
        foto("anexo1-aabb-retroceso")
        boton("Hasta el final")
        foto("anexo1-aabb-final")
        rueda(-2000)
        simular("aab", "anexo1-aab")

        # Un error de definición: transición mal escrita.
        escribir("Estado inicial", "q9", borrar=10)
        boton("Aplicar definición")
        foto("definicion-error")
        escribir("Estado inicial", "q0", borrar=10)
        boton("Aplicar definición")

        # Casos de JFLAP: no determinismo (346), pila vacía (358) y el autómata de la Figura 2 (356).
        cargar("practica6/L5-346.jff")
        foto("dibujo-346")
        simular("aabbcc", "346-aabbcc", pasos=(1, 4))
        simular("aaabbc", "346-aaabbc")
        cargar("practica6/L5-358.jff")
        simular("aabbbb", "358-aabbbb", pasos=(2,))
        simular("aabb", "358-aabb")
        cargar("practica6/L5-356.jff")
        simular("0010001", "356-0010001", pasos=(3,))
        cargar("practica6/L5-350.jff")
        foto("dibujo-350")
        simular("abab", "350-abab")
        cargar("practica6/L5-347.jff")
        simular("010", "347-010", pasos=(2,))
        navegador.close()


if __name__ == "__main__":
    main()
