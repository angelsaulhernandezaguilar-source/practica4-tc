import java.awt.Color;
import java.awt.Component;
import java.awt.Container;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.Window;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.PrintWriter;
import java.io.Serializable;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import javax.imageio.ImageIO;
import javax.swing.AbstractButton;
import javax.swing.JComboBox;
import javax.swing.JDialog;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JMenu;
import javax.swing.JMenuItem;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.SwingUtilities;

/**
 * Práctica 6, Ejercicio 1: autómatas de pila en la ventana real de JFLAP 7.1.
 *
 * Entrada: TSV con renglones
 *     archivo.jff  criterio (final | vacia)  cadenas separadas por comas  pasos  carpeta de salida
 * donde «pasos» es una lista «cadena:n» separada por comas: la cadena que se recorre con
 * Input > Step by State y cuántas veces se pulsa Step. La cadena vacía se escribe λ.
 *
 * Para cada autómata guarda en la carpeta:
 *   diagrama.png          el autómata en el editor;
 *   multiple.png          Input > Multiple Run con todas las cadenas;
 *   resultado.tsv         cadena y resultado (Accept o Reject) leídos de esa tabla;
 *   paso-cadena.png       las vistas de Step by State, una debajo de otra;
 *   paso-cadena.tsv       las configuraciones que muestra JFLAP en cada paso
 *                         (paso, estado, entrada pendiente, pila, situación).
 *
 * JFLAP pregunta el criterio de aceptación («Accept by») en un diálogo cada vez que simula;
 * un hilo lo responde con el criterio del renglón. Las ventanas se colocan fuera de la
 * pantalla para no interrumpir al usuario.
 */
public class JflapPila {
    static final int ANCHO = 1000, ALTO = 640;
    static final double ESCALA = 0.6;
    static volatile String criterio = "Final State";
    /** Configuraciones a partir de las cuales se deja de continuar (-Dtope=N); sin límite si no se indica. */
    static final int TOPE = Integer.getInteger("tope", Integer.MAX_VALUE);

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

    static boolean tieneEtiqueta(Container c, String texto) {
        for (JLabel l : todos(c, JLabel.class)) if (l.getText() != null && l.getText().trim().startsWith(texto)) return true;
        return false;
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

    static BufferedImage foto(JFrame f) throws Exception {
        BufferedImage i = new BufferedImage(f.getWidth(), f.getHeight(), BufferedImage.TYPE_INT_RGB);
        SwingUtilities.invokeAndWait(() -> { Graphics2D g = i.createGraphics(); f.printAll(g); g.dispose(); });
        return i;
    }

    static void colocar(JFrame f) throws Exception {
        SwingUtilities.invokeAndWait(() -> { f.setLocation(-4000, -4000); f.setSize(ANCHO, ALTO); f.validate(); });
        Thread.sleep(400);
    }

    static String visible(String cadena) {
        return cadena.isEmpty() ? "λ" : cadena;
    }

    /** El número de configuraciones que anuncia el diálogo «… configurations have been generated». */
    static int generadas(Container c) {
        for (JLabel l : todos(c, JLabel.class)) {
            java.util.regex.Matcher m = java.util.regex.Pattern.compile("(\\d+) configurations").matcher(
                    l.getText() == null ? "" : l.getText());
            if (m.find()) return Integer.parseInt(m.group(1));
        }
        return 0;
    }

    /** Responde los diálogos que JFLAP abre al simular un autómata de pila. */
    static void atenderDialogos() {
        Thread hilo = new Thread(() -> {
            while (true) {
                try {
                    Thread.sleep(120);
                    for (Window w : Window.getWindows()) {
                        if (!(w instanceof JDialog) || !w.isVisible()) continue;
                        Container c = (Container) w;
                        List<JComboBox> listas = todos(c, JComboBox.class);
                        if (tieneEtiqueta(c, "Accept by") && !listas.isEmpty()) {
                            w.setLocation(-4000, -4000);
                            JComboBox lista = listas.get(0);
                            AbstractButton ok = boton(c, "OK");
                            SwingUtilities.invokeAndWait(() -> {
                                for (int k = 0; k < lista.getItemCount(); k++)
                                    if (String.valueOf(lista.getItemAt(k)).equals(criterio)) lista.setSelectedIndex(k);
                                if (!String.valueOf(lista.getSelectedItem()).equals(criterio))
                                    throw new IllegalStateException("JFLAP no ofrece el criterio " + criterio);
                                ok.doClick();
                            });
                        } else if (boton(c, "Yes") != null && todos(c, JTextField.class).isEmpty()) {
                            // «… configurations have been generated. Should we continue?»
                            // Se continúa hasta TOPE configuraciones; después se responde No (Práctica 7:
                            // un autómata con un ciclo λ que hace crecer la pila no termina nunca).
                            AbstractButton si = boton(c, generadas(c) >= TOPE && boton(c, "No") != null ? "No" : "Yes");
                            SwingUtilities.invokeAndWait(si::doClick);
                        }
                    }
                } catch (InterruptedException e) {
                    return;
                } catch (Exception e) {
                    e.printStackTrace(System.out);
                }
            }
        });
        hilo.setDaemon(true);
        hilo.start();
    }

    static Component activo(JFrame f) {
        return ((gui.environment.EnvironmentFrame) f).getEnvironment().getActive();
    }

    /** Input > Multiple Run: escribe las cadenas, pulsa Run Inputs y lee la columna Result. */
    static void multiple(JFrame f, String[] cadenas, File carpeta) throws Exception {
        JMenuItem op = opcion(f, "Multiple Run");
        SwingUtilities.invokeLater(op::doClick);
        Thread.sleep(900);
        Container panel = (Container) activo(f);
        JTable tabla = todos(panel, JTable.class).get(0);
        AbstractButton lambda = boton(panel, "Enter Lambda");
        for (int k = 0; k < cadenas.length; k++) {
            final int fila = k;
            if (cadenas[k].isEmpty()) {
                // La cadena vacía se introduce como en la ventana: se selecciona el renglón y se pulsa Enter Lambda.
                SwingUtilities.invokeAndWait(() -> { tabla.changeSelection(fila, 0, false, false); lambda.doClick(); });
            } else {
                SwingUtilities.invokeAndWait(() -> tabla.getModel().setValueAt(cadenas[fila], fila, 0));
            }
        }
        SwingUtilities.invokeAndWait(tabla::clearSelection);
        AbstractButton correr = boton(panel, "Run Inputs");
        SwingUtilities.invokeLater(correr::doClick);
        int resultado = tabla.getModel().getColumnCount() - 1;
        for (int intento = 0; intento < 150; intento++) {
            Thread.sleep(200);
            Object ultimo = tabla.getModel().getValueAt(cadenas.length - 1, resultado);
            if (ultimo != null && !ultimo.toString().isEmpty()) break;
        }
        Thread.sleep(400);
        colocar(f);
        ImageIO.write(foto(f), "png", new File(carpeta, "multiple.png"));
        try (PrintWriter s = new PrintWriter(new File(carpeta, "resultado.tsv"), "UTF-8")) {
            s.print("cadena\tJFLAP\n");
            for (int k = 0; k < cadenas.length; k++)
                s.print(visible(cadenas[k]) + "\t" + tabla.getModel().getValueAt(k, resultado) + "\n");
        }
    }

    static String situacion(gui.sim.ConfigurationPane p, automata.Configuration c) {
        if (c.isAccept()) return "acepta";
        return p.getState(c) == 0 ? "activa" : "rechazada";
    }

    /** Input > Step by State con una cadena: una vista y un volcado de configuraciones por paso. */
    static void pasos(JFrame f, String cadena, int n, File carpeta) throws Exception {
        JMenuItem op = opcion(f, "Step by State");
        SwingUtilities.invokeLater(op::doClick);
        Thread.sleep(700);
        for (Window w : Window.getWindows()) {
            if (w instanceof JDialog && w.isVisible() && !todos((Container) w, JTextField.class).isEmpty()) {
                w.setLocation(-4000, -4000);
                JTextField t = todos((Container) w, JTextField.class).get(0);
                AbstractButton ok = boton((Container) w, "OK");
                SwingUtilities.invokeAndWait(() -> t.setText(cadena));
                SwingUtilities.invokeLater(ok::doClick);
            }
        }
        Thread.sleep(1200);
        colocar(f);
        Container panel = (Container) activo(f);
        gui.sim.ConfigurationPane configs = todos(panel, gui.sim.ConfigurationPane.class).get(0);
        AbstractButton paso = boton(panel, "Step");
        List<BufferedImage> fotos = new ArrayList<>();
        String nombre = "paso-" + (cadena.isEmpty() ? "lambda" : cadena);
        try (PrintWriter s = new PrintWriter(new File(carpeta, nombre + ".tsv"), "UTF-8")) {
            s.print("paso\testado\tpendiente\tpila\tsituacion\n");
            for (int k = 0; k <= n; k++) {
                if (k > 0) {
                    SwingUtilities.invokeAndWait(paso::doClick);
                    Thread.sleep(300);
                }
                fotos.add(foto(f));
                for (automata.Configuration c : configs.getConfigurations()) {
                    automata.pda.PDAConfiguration p = (automata.pda.PDAConfiguration) c;
                    s.print(k + "\t" + p.getCurrentState().getName() + "\t" + visible(p.getUnprocessedInput()) + "\t"
                            + visible(p.getStack().toString()) + "\t" + situacion(configs, c) + "\n");
                }
            }
        }
        int w = (int) (ANCHO * ESCALA), h = (int) (ALTO * ESCALA), banda = 22;
        BufferedImage m = new BufferedImage(w, (h + banda) * fotos.size(), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = m.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BICUBIC);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
        for (int k = 0; k < fotos.size(); k++) {
            int y = k * (h + banda);
            g.setColor(new Color(40, 60, 90));
            g.fillRect(0, y, w, banda);
            g.setColor(Color.WHITE);
            g.setFont(new Font("SansSerif", Font.BOLD, 13));
            g.drawString("JFLAP 7.1, Step by State (Accept by " + criterio + "). Entrada: " + visible(cadena)
                    + ". Paso " + k + " de " + (fotos.size() - 1), 8, y + 16);
            g.drawImage(fotos.get(k), 0, y + banda, w, h, null);
        }
        g.dispose();
        ImageIO.write(m, "png", new File(carpeta, nombre + ".png"));
    }

    static void uno(String jff, String[] cadenas, String[] recorridos, File carpeta) throws Exception {
        carpeta.mkdirs();
        Object aut = new file.XMLCodec().decode(new File(jff), null);
        JFrame[] marco = new JFrame[1];
        SwingUtilities.invokeAndWait(() -> marco[0] = gui.environment.FrameFactory.createFrame((Serializable) aut));
        JFrame f = marco[0];
        colocar(f);
        ImageIO.write(foto(f), "png", new File(carpeta, "diagrama.png"));
        multiple(f, cadenas, carpeta);
        for (String r : recorridos) {
            if (r.isEmpty()) continue;
            int corte = r.lastIndexOf(':');
            String cadena = r.substring(0, corte).equals("λ") ? "" : r.substring(0, corte);
            pasos(f, cadena, Integer.parseInt(r.substring(corte + 1)), carpeta);
        }
        SwingUtilities.invokeAndWait(f::dispose);
    }

    static String[] lista(String texto) {
        String[] partes = texto.split(",", -1);
        for (int k = 0; k < partes.length; k++) if (partes[k].equals("λ")) partes[k] = "";
        return partes;
    }

    public static void main(String[] a) throws Exception {
        // JOptionPane usa el idioma del sistema («Aceptar»); en inglés el botón es «OK», como en JFLAP.
        java.util.Locale.setDefault(java.util.Locale.ENGLISH);
        javax.swing.JComponent.setDefaultLocale(java.util.Locale.ENGLISH);
        SwingUtilities.invokeAndWait(gui.action.NewAction::showNew);
        for (Window w : Window.getWindows()) w.setVisible(false);
        atenderDialogos();
        int errores = 0;
        for (String linea : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
            String[] p = linea.split("\t", -1);
            if (p.length < 5) continue;
            criterio = p[1].equals("vacia") ? "Empty Stack" : "Final State";
            try {
                uno(p[0], lista(p[2]), p[3].split(","), new File(p[4]));
                System.out.println("ok\t" + p[4]);
            } catch (Throwable e) {
                errores++;
                System.out.println("error\t" + p[4] + "\t" + e);
                e.printStackTrace(System.out);
            }
            for (Window w : Window.getWindows()) if (w.isVisible()) w.dispose();
        }
        System.exit(errores == 0 ? 0 : 1);
    }
}
