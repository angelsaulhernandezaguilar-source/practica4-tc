import grammar.Grammar;
import grammar.Production;
import java.awt.Component;
import java.awt.Container;
import java.awt.Graphics2D;
import java.awt.Window;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.PrintWriter;
import java.io.Serializable;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import javax.imageio.ImageIO;
import javax.swing.AbstractButton;
import javax.swing.JDialog;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JMenu;
import javax.swing.JMenuItem;
import javax.swing.JTable;
import javax.swing.SwingUtilities;

/**
 * Práctica 7, Ejercicio 1: las dos conversiones en la ventana real de JFLAP 7.1.
 *
 * Entrada: TSV con renglones
 *     ll         gramatica.jff  carpeta-de-salida  automata-exportado.jff
 *     tripletas  automata.jff   carpeta-de-salida  gramatica-exportada.jff
 *     analizar   gramatica.jff  carpeta-de-salida  cadenas separadas por comas (λ = vacía)  [segundos]
 *
 * Con «ll» abre la gramática, elige Convert > Convert CFG to PDA (LL), pulsa Show All y
 * Export, y guarda el autómata de pila que JFLAP abre en una ventana nueva.
 * Con «tripletas» abre el autómata de pila, elige Convert > Convert to Grammar, pulsa
 * Show All y Export, y guarda la gramática que JFLAP abre en una ventana nueva.
 *
 * En la carpeta quedan las capturas (antes.png, conversion.png, exportado.png) y
 * conversion.tsv con lo que JFLAP mostró: las producciones o transiciones generadas, los
 * avisos y el resultado exportado. Con «analizar» se pregunta cada cadena al analizador por
 * fuerza bruta de JFLAP y se escribe analisis.tsv (cadena, Accept / Reject / Sin respuesta, nodos).
 */
public class JflapEquivalencia {
    static final int ANCHO = 1150, ALTO = 760;
    static PrintWriter salida;
    static File carpeta;

    static <T> void buscar(Container c, Class<T> tipo, List<T> encontrados) {
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h)) encontrados.add(tipo.cast(h));
            if (h instanceof Container) buscar((Container) h, tipo, encontrados);
        }
    }

    static <T> List<T> todos(Container c, Class<T> tipo) {
        List<T> r = new ArrayList<>();
        buscar(c, tipo, r);
        return r;
    }

    static AbstractButton boton(Container c, String texto) {
        for (AbstractButton b : todos(c, AbstractButton.class)) if (texto.equals(b.getText())) return b;
        return null;
    }

    static List<String> etiquetas(Container c) {
        List<String> r = new ArrayList<>();
        for (JLabel l : todos(c, JLabel.class))
            if (l.getText() != null && !l.getText().isBlank()) r.add(l.getText().trim());
        return r;
    }

    static JMenuItem opcion(JFrame f, String inicio) {
        for (int m = 0; m < f.getJMenuBar().getMenuCount(); m++) {
            JMenu menu = f.getJMenuBar().getMenu(m);
            for (int k = 0; menu != null && k < menu.getItemCount(); k++) {
                JMenuItem it = menu.getItem(k);
                if (it != null && it.getText() != null && it.getText().startsWith(inicio)) return it;
            }
        }
        throw new IllegalStateException("No está la opción " + inicio);
    }

    static void foto(Window w, String nombre) throws Exception {
        BufferedImage i = new BufferedImage(w.getWidth(), w.getHeight(), BufferedImage.TYPE_INT_RGB);
        SwingUtilities.invokeAndWait(() -> { Graphics2D g = i.createGraphics(); w.printAll(g); g.dispose(); });
        ImageIO.write(i, "png", new File(carpeta, nombre));
    }

    static void colocar(JFrame f) throws Exception {
        SwingUtilities.invokeAndWait(() -> { f.setLocation(-4000, -4000); f.setSize(ANCHO, ALTO); f.validate(); });
        Thread.sleep(500);
    }

    static void pulsar(AbstractButton b) throws Exception {
        SwingUtilities.invokeLater(b::doClick);
        Thread.sleep(900);
    }

    /** Cierra los diálogos abiertos (fotografiándolos si se da un nombre) y devuelve su texto. */
    static String avisos(String nombreFoto) throws Exception {
        List<String> textos = new ArrayList<>();
        for (Window w : Window.getWindows()) {
            if (w instanceof JDialog && w.isVisible()) {
                textos.add(((JDialog) w).getTitle() + ": " + String.join(" ", etiquetas((Container) w)));
                if (nombreFoto != null) foto(w, nombreFoto);
                AbstractButton ok = boton((Container) w, "OK");
                if (ok != null) SwingUtilities.invokeLater(ok::doClick);
                else SwingUtilities.invokeLater(w::dispose);
                Thread.sleep(400);
            }
        }
        return String.join(" | ", textos);
    }

    static JFrame nuevaVentana(List<Window> antes) throws Exception {
        for (int intento = 0; intento < 40; intento++) {
            for (Window w : Window.getWindows())
                if (w instanceof gui.environment.EnvironmentFrame && w.isVisible() && !antes.contains(w)) return (JFrame) w;
            Thread.sleep(200);
        }
        return null;
    }

    static Component activo(JFrame f) {
        return ((gui.environment.EnvironmentFrame) f).getEnvironment().getActive();
    }

    static JFrame abrir(Object objeto) throws Exception {
        JFrame[] marco = new JFrame[1];
        SwingUtilities.invokeAndWait(() -> marco[0] = gui.environment.FrameFactory.createFrame((Serializable) objeto));
        colocar(marco[0]);
        return marco[0];
    }

    static String producciones(Production[] ps) {
        List<String> r = new ArrayList<>();
        for (Production p : ps) r.add(p.getLHS() + "→" + (p.getRHS().isEmpty() ? "λ" : p.getRHS()));
        return String.join(" ", r);
    }

    static String producciones(JTable t) {
        List<String> r = new ArrayList<>();
        for (int i = 0; i < t.getRowCount(); i++) {
            Object izq = t.getValueAt(i, 0), der = t.getValueAt(i, 2);
            if (izq == null || izq.toString().isEmpty()) continue;
            String d = der == null ? "" : der.toString();
            r.add(izq + "→" + (d.isEmpty() ? "λ" : d));
        }
        return String.join(" ", r);
    }

    static String vacio(String s) {
        return s == null || s.isEmpty() ? "λ" : s;
    }

    static void uno(String modo, String jff, String destino) throws Exception {
        Object objeto = new file.XMLCodec().decode(new File(jff), null);
        JFrame f = abrir(objeto);
        foto(f, "antes.png");
        pulsar(opcion(f, modo.equals("ll") ? "Convert CFG to PDA (LL)" : "Convert to Grammar"));
        String aviso = avisos("aviso.png");
        if (!aviso.isEmpty()) salida.println("aviso\t" + aviso);
        colocar(f);
        Container panel = (Container) activo(f);
        AbstractButton todo = boton(panel, "Show All");
        if (todo == null) {
            salida.println("error\tJFLAP no abrió la conversión");
            return;
        }
        pulsar(todo);
        avisos(null);
        colocar(f);
        foto(f, "conversion.png");
        if (modo.equals("tripletas")) {
            List<gui.grammar.GrammarTable> tablas = todos(panel, gui.grammar.GrammarTable.class);
            salida.println("producciones\t" + producciones(tablas.get(tablas.size() - 1)));
        }
        List<Window> ventanas = new ArrayList<>(Arrays.asList(Window.getWindows()));
        pulsar(boton(panel, "Export"));
        Thread.sleep(600);
        aviso = avisos("aviso-exportar.png");
        if (!aviso.isEmpty()) salida.println("aviso-exportar\t" + aviso);
        JFrame nueva = nuevaVentana(ventanas);
        if (nueva == null) {
            salida.println("error\tJFLAP no exportó el resultado");
            return;
        }
        colocar(nueva);
        Serializable resultado = ((gui.environment.EnvironmentFrame) nueva).getEnvironment().getObject();
        new File(destino).getParentFile().mkdirs();
        new file.XMLCodec().encode(resultado, new File(destino), null);
        foto(nueva, "exportado.png");
        if (resultado instanceof Grammar) {
            salida.println("gramatica\t" + producciones(((Grammar) resultado).getProductions()));
        } else {
            automata.Automaton a = (automata.Automaton) resultado;
            for (automata.Transition t : a.getTransitions()) {
                automata.pda.PDATransition p = (automata.pda.PDATransition) t;
                salida.println("transicion\t" + t.getFromState().getName() + "\t" + vacio(p.getInputToRead()) + "\t"
                        + vacio(p.getStringToPop()) + "\t" + vacio(p.getStringToPush()) + "\t" + t.getToState().getName());
            }
            for (automata.State q : a.getFinalStates()) salida.println("final\t" + q.getName());
            salida.println("inicial\t" + a.getInitialState().getName());
        }
    }

    /**
     * El analizador por fuerza bruta de JFLAP (el de Input > Brute Force Parse), cadena por cadena y con
     * un tiempo límite: con algunas gramáticas y cadenas que no pertenecen al lenguaje no termina nunca.
     */
    static void analizar(String jff, String[] cadenas, int segundos) throws Exception {
        Grammar g = (Grammar) new file.XMLCodec().decode(new File(jff), null);
        salida.println("gramatica\t" + producciones(g.getProductions()));
        for (String w : cadenas) {
            String cadena = w.equals("λ") ? "" : w;
            grammar.parse.BruteParser p = grammar.parse.BruteParser.get(g, cadena);
            p.start();
            long fin = System.currentTimeMillis() + 1000L * segundos;
            while (!p.isFinished() && System.currentTimeMillis() < fin) Thread.sleep(20);
            String r = !p.isFinished() ? "Sin respuesta" : p.getAnswer() != null ? "Accept" : "Reject";
            if (!p.isFinished()) p.pause();
            salida.println("cadena\t" + vacio(cadena) + "\t" + r + "\t" + p.getTotalNodeCount());
        }
    }

    public static void main(String[] a) throws Exception {
        java.util.Locale.setDefault(java.util.Locale.ENGLISH);
        javax.swing.JComponent.setDefaultLocale(java.util.Locale.ENGLISH);
        SwingUtilities.invokeAndWait(gui.action.NewAction::showNew);
        for (Window w : Window.getWindows()) w.setVisible(false);
        int errores = 0;
        for (String linea : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
            String[] p = linea.split("\t", -1);
            if (p.length < 4) continue;
            carpeta = new File(p[2]);
            carpeta.mkdirs();
            String archivo = p[0].equals("analizar") ? "analisis.tsv" : "conversion.tsv";
            try (PrintWriter w = new PrintWriter(new java.io.OutputStreamWriter(
                    new java.io.FileOutputStream(new File(carpeta, archivo)), StandardCharsets.UTF_8), true)) {
                salida = w;
                if (p[0].equals("analizar")) analizar(p[1], p[3].split(",", -1), p.length > 4 ? Integer.parseInt(p[4]) : 5);
                else uno(p[0], p[1], p[3]);
                System.out.println("ok\t" + p[1]);
            } catch (Throwable e) {
                errores++;
                e.printStackTrace(System.out);
                System.out.println("error\t" + p[1] + "\t" + e);
            }
            for (Window w : Window.getWindows()) if (w.isVisible()) w.dispose();
        }
        System.exit(errores == 0 ? 0 : 1);
    }
}
