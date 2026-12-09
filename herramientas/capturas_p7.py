"""Capturas de la interfaz para docs/practica7/ (pestaña 11: gramática ↔ autómata de pila).

Requiere la aplicación en modo web y Playwright (no forma parte de requirements.txt):

    FLET_FORCE_WEB_SERVER=true FLET_SERVER_PORT=8551 python src/app.py
    pip install playwright && python -m playwright install chromium
    python herramientas/capturas_p7.py [http://127.0.0.1:8551/]

Hace los mismos clics que un usuario y guarda las imágenes en evidencias/practica7/app/.
"""

import pathlib
import sys
import time

from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "evidencias" / "practica7" / "app"
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8551/"
GRAMATICA = "Gramática: una variable por renglón"
CADENAS = "Cadenas del reporte"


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
                b = pg.get_by_role("button", name=nombre, exact=True).first
                b.scroll_into_view_if_needed()
                b.click()
                pausa(0.9)

        def escribir(etiqueta, valor, borrar=80):
            campo = pg.get_by_role("textbox", name=etiqueta).first
            campo.scroll_into_view_if_needed()
            campo.click()
            pg.keyboard.press("Control+End")
            for _ in range(borrar):  # vacía el campo (Ctrl+A no selecciona en Flutter web)
                pg.keyboard.press("Backspace")
            for k, linea in enumerate(valor.split("\n")):
                if k:
                    pg.keyboard.press("Enter")
                pg.keyboard.type(linea, delay=12)
            pausa(0.8)

        def rueda(dy):
            pg.mouse.move(750, 700)
            pg.mouse.wheel(0, dy)
            pausa(0.8)

        def elegir(etiqueta, ruta):
            campo = pg.get_by_role("textbox", name=etiqueta)
            campo.scroll_into_view_if_needed()
            campo.click()
            campo.fill(ruta)
            pausa()
            pg.get_by_text(ruta, exact=True).last.click()
            pausa()

        def cargar_gramatica(ruta):
            rueda(-6000)
            elegir("Gramáticas del repositorio", ruta)
            boton("Cargar")
            pausa(1.5)

        def foto(nombre):
            pg.screenshot(path=str(SALIDA / f"{nombre}.png"))
            print("captura", nombre)

        def a_la_vista(texto):
            pg.get_by_text(texto, exact=True).first.scroll_into_view_if_needed()
            pausa(0.6)

        def pestana(nombre):
            pg.get_by_role("tab", name=nombre).click()
            pausa(2)

        def procesar(cadena, nombre):
            escribir("Cadena w (vacía = λ)", cadena, borrar=30)
            boton("Procesar la cadena")
            a_la_vista("La misma cadena en los dos modelos")
            foto(nombre)

        def reporte(cadenas, nombre, limite=None):
            escribir(CADENAS, cadenas)
            if limite:
                escribir("Límite de configuraciones", limite, borrar=10)
            boton("Generar reporte")
            pausa(2.5)
            a_la_vista("Reporte de equivalencia")
            foto(nombre)

        pestana("11. GIC ↔ autómata de pila")

        # 2.1 Definición y conversión: la gramática inicial, un error y el reactivo 377.
        foto("conversion-inicial")
        escribir(GRAMATICA, "aS -> b")
        boton("Convertir a autómata de pila")
        foto("gramatica-error")
        cargar_gramatica("practica7/L6-377.jff")
        foto("377-conversion")
        rueda(520)
        foto("377-diagrama")

        # 2.2 La misma cadena en los dos modelos y el reporte.
        procesar("aabbcc", "377-aabbcc")
        procesar("abcc", "377-abcc")
        reporte("b, d, bb, abc, adc, aabbcc, λ, a, c, ab, abcc, abd", "377-reporte")

        # El ejemplo de clase: reporte y simulación paso a paso en el lienzo de la pestaña 10.
        cargar_gramatica("practica7/clase-GIC.jff")
        foto("clase-conversion")
        procesar("aabb", "clase-aabb")
        reporte("λ, ab, aabb, abab, aabbab", "clase-reporte")
        rueda(-6000)
        a_la_vista("La misma cadena en los dos modelos")
        boton("Simular paso a paso en la pestaña 10")
        pausa(2)
        boton("Transición siguiente")
        rueda(430)
        foto("clase-pila-paso-0")
        boton("Transición siguiente", 2)
        foto("clase-pila-paso-2")
        boton("Transición siguiente", 3)
        foto("clase-pila-paso-5")
        boton("Transición anterior")
        foto("clase-pila-retroceso")
        boton("Hasta el final")
        foto("clase-pila-final")
        rueda(-6000)

        # Recursión por la izquierda: el autómata queda inconcluso con las cadenas que no pertenecen.
        pestana("11. GIC ↔ autómata de pila")
        cargar_gramatica("practica7/L6-380.jff")
        reporte("11, 110, 0101, 1110, λ, 0, 10, 0011", "380-reporte", limite="3000")
        escribir("Límite de configuraciones", "20000", borrar=10)

        # Puntaje adicional: conversión inversa del autómata 368 (cargado en la pestaña 10).
        pestana("10. Autómata de pila")
        elegir("Autómatas de pila del repositorio", "practica7/L6-368.jff")
        boton("Cargar")
        pausa(1.5)
        pestana("11. GIC ↔ autómata de pila")
        rueda(6000)
        boton("Convertir el autómata de la pestaña 10 en gramática")
        pausa(2)
        a_la_vista("Conversión inversa: autómata de pila → gramática")
        foto("368-inversa")
        rueda(520)
        foto("368-inversa-gramatica")
        rueda(-6000)
        reporte("10, 0100, 01011001, 01110010, λ, 0, 01, 0101, 1010", "368-reporte")

        # Una discrepancia: la gramática de aⁿbⁿ (n ≥ 0) contra el autómata del Anexo 1 (n ≥ 1).
        pestana("10. Autómata de pila")
        boton("Ejemplo del Anexo 1")
        pestana("11. GIC ↔ autómata de pila")
        rueda(-6000)
        escribir(GRAMATICA, "S -> aSb | λ")
        reporte("λ, ab, aabb, abab", "discrepancia-reporte")
        navegador.close()


if __name__ == "__main__":
    main()
