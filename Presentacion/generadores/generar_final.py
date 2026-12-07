"""Uso: python generar_final.py (desde cualquier carpeta). Crea ../Presentacion_Final.pptx a partir de la de la pre-entrega: misma plantilla, diapositivas nuevas
con los resultados posteriores a la pre-entrega. Las formas nuevas copian el estilo de las existentes."""
import copy, json, os, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

DIR = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/") + "/"
N = json.load(open(DIR + "numeros_anexo_c.json", encoding="utf-8"))   # números del Anexo C
D = json.load(open(DIR + "numeros_anexo_d.json", encoding="utf-8"))   # números del Anexo D
E = json.load(open(DIR + "numeros_anexo_e.json", encoding="utf-8"))   # números del Anexo E (máquina real de IBM)
F = json.load(open(DIR + "numeros_anexo_f.json", encoding="utf-8"))   # números del Anexo F (comprobaciones)
RESPALDO = (13, 14, 15, 16)   # diapositivas de la pre-entrega que pasan al final, detrás de "¡Gracias!" (numeración de la pre-entrega)
SALIDA = os.path.dirname(DIR.rstrip("/")) + "/"                       # la carpeta Presentacion
prs = Presentation(SALIDA + "Presentacion_Preentrega.pptx")
S = prs.slides
MORADO, CORAL, AZUL, GRIS, TEXTO = "6A4C93", "E07A5F", "3D5A80", "8D99AE", "2B2240"

# ---------------------------------------------------------------- plantillas copiadas de diapositivas existentes
s14, s19 = S[13], S[18]
T_CARD, T_STAT, T_CAP = s14.shapes[1]._element, s14.shapes[4]._element, s14.shapes[5]._element
T_CIRC, T_NUM, T_ROW = s19.shapes[2]._element, s19.shapes[3]._element, s19.shapes[4]._element
T_SLDNUM = s14.shapes[-1]._element
TXBODY = "{http://schemas.openxmlformats.org/presentationml/2006/main}txBody"
T_TIT = copy.deepcopy(next(ph for ph in S[2].placeholders if ph.placeholder_format.idx == 100)._element.find(TXBODY))   # título de una diapositiva de la pre-entrega
L_CONT = next(l for l in prs.slide_layouts if l.name == "CONTENIDO")
L_SEC = next(l for l in prs.slide_layouts if l.name == "SECCION")


def nuevo_id(slide):
    return max(int(e.get("id")) for e in slide.shapes._spTree.iter() if e.tag.endswith("}cNvPr")) + 1


def clona(slide, tpl, x, y, w, h):
    el = copy.deepcopy(tpl)
    slide.shapes._spTree.append(el)
    sh = slide.shapes[-1]
    el.xpath(".//p:cNvPr")[0].set("id", str(nuevo_id(slide)))
    sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(y), Inches(w), Inches(h)
    return sh


def pon_texto(sh, partes, color=None, size=None):
    """partes: texto, o lista de (texto, negritas). Conserva el formato del primer run de la plantilla."""
    if isinstance(partes, str):
        partes = [(partes, None)]
    p = sh.text_frame.paragraphs[0]
    for extra in sh.text_frame.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    runs = p.runs
    molde = copy.deepcopy(runs[0]._r)
    for r in runs:
        r._r.getparent().remove(r._r)
    for extra in p._p.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}pPr")[1:]:
        p._p.remove(extra)                                       # la plantilla trae un pPr repetido entre runs
    fin = p._p.find("{http://schemas.openxmlformats.org/drawingml/2006/main}endParaRPr")
    for txt, negrita in partes:
        r = copy.deepcopy(molde)
        if fin is not None: fin.addprevious(r)                 # endParaRPr tiene que quedar al final del párrafo
        else: p._p.append(r)
        run = p.runs[-1]; run.text = txt
        if negrita is not None: run.font.bold = negrita
        if color: run.font.color.rgb = RGBColor.from_string(color)
        if size: run.font.size = Pt(size)
    return sh


def titulo(s, texto):
    # El título de las plantillas es un marcador con idx 100 (python-pptx solo reconoce idx 0 como título)
    ph = next(ph for ph in s.placeholders if ph.placeholder_format.idx == 100)
    if s.slide_layout.name == "CONTENIDO":
        # Se copia el cuerpo de texto de un título de la pre-entrega: así todos quedan a la misma altura y con la misma letra
        ph._element.replace(ph._element.find(TXBODY), copy.deepcopy(T_TIT))
        ph.text_frame.paragraphs[0].runs[0].text = texto
    else:
        ph.text = texto
        ph.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT    # alineado con el subtítulo de la divisoria


def diapositiva(texto, notas=None):
    s = prs.slides.add_slide(L_CONT)
    titulo(s, texto)
    clona(s, T_SLDNUM, 12.13, 7.05, 0.6, 0.3)
    if notas: s.notes_slide.notes_text_frame.text = notas
    return s


def tarjeta_dato(s, x, y, w, h, numero, texto, color):
    clona(s, T_CARD, x, y, w, h)
    pon_texto(clona(s, T_STAT, x + 0.25, y + 0.15, w - 0.5, 0.8), numero, color=color)
    pon_texto(clona(s, T_CAP, x + 0.25, y + 0.92, w - 0.5, h - 1.0), texto)


def fila(s, y, n, etiqueta, texto, h=0.85, x=0.6, w=12.13):
    clona(s, T_CARD, x, y, w, h)
    clona(s, T_CIRC, x + 0.25, y + (h - 0.6) / 2, 0.6, 0.6)
    pon_texto(clona(s, T_NUM, x + 0.25, y + (h - 0.6) / 2, 0.6, 0.6), str(n))
    pon_texto(clona(s, T_ROW, x + 1.15, y + 0.05, w - 1.35, h - 0.1), [(etiqueta + ": ", True), (texto, False)])


def grafica_barras(s, x, y, w, h, categorias, series, titulo, colores_punto=None, colores_serie=None, maximo=1.0, leyenda=False):
    clona(s, T_CARD, x, y, w, h)
    cd = CategoryChartData(); cd.categories = categorias
    for nombre, vals in series: cd.add_series(nombre, vals)
    tipo = XL_CHART_TYPE.BAR_CLUSTERED
    gf = s.shapes.add_chart(tipo, Inches(x + 0.2), Inches(y + 0.15), Inches(w - 0.4), Inches(h - 0.3), cd)
    ch = gf.chart
    ch.has_title = True; ch.chart_title.text_frame.text = titulo
    tp = ch.chart_title.text_frame.paragraphs[0].runs[0].font; tp.size = Pt(14); tp.bold = False; tp.color.rgb = RGBColor.from_string(TEXTO)
    ch.font.size = Pt(11); ch.font.name = "Calibri"; ch.font.color.rgb = RGBColor.from_string(TEXTO)
    va = ch.value_axis; va.minimum_scale, va.maximum_scale = 0, maximo; va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor.from_string("E3DFF0"); va.tick_labels.number_format = "0.0"; va.tick_labels.number_format_is_linked = False
    va.format.line.fill.background()
    ch.category_axis.format.line.color.rgb = RGBColor.from_string("B9B3C9")
    ch.category_axis.reverse_order = True
    from pptx.enum.chart import XL_TICK_LABEL_POSITION
    va.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    pl = ch.plots[0]; pl.gap_width = 45; pl.overlap = -10 if len(series) > 1 else 0
    pl.has_data_labels = True
    dl = pl.data_labels; dl.number_format = "0.000"; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(11); dl.font.color.rgb = RGBColor.from_string(TEXTO)
    for i, ser in enumerate(pl.series):
        ser.format.fill.solid(); ser.format.fill.fore_color.rgb = RGBColor.from_string((colores_serie or [MORADO])[i])
        if colores_punto and len(series) == 1:
            for j, c in enumerate(colores_punto):
                pt = ser.points[j]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = RGBColor.from_string(c)
    ch.has_legend = leyenda
    if leyenda:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(11)
    return ch


def grafica_lineas(s, x, y, w, h, categorias, series, titulo, colores, minimo=0.3, maximo=0.9):
    clona(s, T_CARD, x, y, w, h)
    cd = CategoryChartData(); cd.categories = categorias
    for nombre, vals in series: cd.add_series(nombre, vals)
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x + 0.2), Inches(y + 0.15), Inches(w - 0.4), Inches(h - 0.3), cd)
    ch = gf.chart
    ch.has_title = True; ch.chart_title.text_frame.text = titulo
    tp = ch.chart_title.text_frame.paragraphs[0].runs[0].font; tp.size = Pt(14); tp.bold = False; tp.color.rgb = RGBColor.from_string(TEXTO)
    ch.font.size = Pt(11); ch.font.name = "Calibri"; ch.font.color.rgb = RGBColor.from_string(TEXTO)
    va = ch.value_axis; va.minimum_scale, va.maximum_scale = minimo, maximo; va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor.from_string("E3DFF0"); va.tick_labels.number_format = "0.0"; va.tick_labels.number_format_is_linked = False
    va.format.line.fill.background()
    ch.category_axis.format.line.color.rgb = RGBColor.from_string("B9B3C9")
    for ser, col in zip(ch.plots[0].series, colores):
        ser.format.line.color.rgb = RGBColor.from_string(col); ser.format.line.width = Pt(2.5); ser.smooth = False
        ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(col)
        ser.marker.format.line.color.rgb = RGBColor.from_string(col)
    ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(11)
    return ch


# ---------------------------------------------------------------- textos de la plantilla
for l in prs.slide_layouts:
    for sh in l.shapes:
        if sh.has_text_frame and "Pre-entrega" in sh.text_frame.text:
            for p in sh.text_frame.paragraphs:
                for r in p.runs: r.text = r.text.replace("Pre-entrega", "Entrega final")
for p in S[0].shapes[3].text_frame.paragraphs:
    for r in p.runs: r.text = r.text.replace("Pre-entrega · 23 de noviembre de 2026", "Entrega final · 7 de diciembre de 2026")

for r in S[0].shapes[2].text_frame.paragraphs[0].runs:
    r.text = r.text.replace("con un clasificador cuántico de data re-uploading", "con un clasificador cuántico variacional")
titulo(S[10], "Pre-entrega: funciona, pero no hay ventaja cuántica")
titulo(S[15], "Estimación en simulador: mediciones y costo")

def cambia_notas(slide, viejo, nuevo):
    tf = slide.notes_slide.notes_text_frame
    assert viejo in tf.text, viejo
    tf.text = tf.text.replace(viejo, nuevo)

def cambia_texto(slide, viejo, nuevo, veces=1):
    """Sustituye un texto dentro de las formas (también tablas) de una diapositiva heredada de la pre-entrega."""
    ts = [t for t in slide._element.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t") if t.text and viejo in t.text]
    assert len(ts) == veces, (viejo, len(ts))
    for t in ts: t.text = t.text.replace(viejo, nuevo)

cambia_texto(S[2], "Ejemplos por clase", "Ejemplos de entrenamiento por clase")
cambia_texto(S[4], "supera el 90 %,", "supera el 90 %,")                   # espacio de no separación: el % no queda solo al inicio del renglón
cambia_texto(S[7], "R_Y y R_Z", "RY y RZ", veces=2)

cambia_notas(S[8], "así que todavía no separamos el efecto de la re-subida del número de parámetros.",
             "así que en la pre-entrega no separamos el efecto de la re-subida del número de parámetros. Lo hicimos después, a igual número de parámetros (Anexo C): re-subir el dato no ayuda.")
cambia_notas(S[13], "pero con estos experimentos no la separamos del número de parámetros.",
             "pero con estos experimentos no la separamos del número de parámetros (lo hicimos después, en el Anexo C).")
cambia_notas(S[15], "Los shots se simulan", "Esto es una estimación con el simulador; la ejecución en la máquina real de IBM está en el Anexo E. Los shots se simulan")

# ---------------------------------------------------------------- 1) separador
sec = prs.slides.add_slide(L_SEC)
titulo(sec, "Después de la pre-entrega")
for ph in sec.placeholders:
    if ph.placeholder_format.idx == 101:
        ph.text = "Revisamos el circuito pieza por pieza, buscamos dónde podría ganar lo cuántico y llegamos a un modelo nuevo"

# ---------------------------------------------------------------- 2) lo que exploramos
s = diapositiva("Seis preguntas sobre el circuito",
                "Después de la pre-entrega revisamos cada pieza del circuito. Cada pregunta es un experimento del Anexo C, con tres semillas, decidido solo con validación y, siempre que se pudo, a igual número de parámetros.")
preguntas = [("Rotaciones", "¿con qué ejes conviene cargar el dato? ¿ayuda la rotación general RZ·RY·RZ?"),
             ("Bloques", "¿y si el dato y el peso van en la misma compuerta, U(θ + w∘x), a la Pérez-Salinas?"),
             ("Entrelazamiento", "¿hay una compuerta mejor que CNOT: CZ, CRZ o CRY?"),
             ("Un qubit", "¿basta un solo qubit, con medición binaria, para decidir la especie?"),
             ("Re-subida", "¿cuánto ayuda re-subir el dato, a igual número de parámetros?"),
             ("Más datos", "¿ayuda entrenar también con las fotos volteadas?")]
for k, (et, tx) in enumerate(preguntas):
    col, fil = k // 3, k % 3
    fila(s, 1.45 + fil * 1.78, k + 1, et, tx, h=1.55, x=0.6 + col * 6.17, w=5.96)
# ---------------------------------------------------------------- 3) rotaciones y compuertas
s = diapositiva("Rotaciones y compuertas: lo que no movió la aguja",
                "E1 y E2 del Anexo C, F1 macro en validación, circuito plano de 6 qubits. Los ejes de la pre-entrega (RY, RZ) eran los mejores; la rotación general y la forma de Pérez-Salinas empatan a igual número de parámetros pero usan menos compuertas. Sin entrelazamiento el circuito colapsa. CRY ayuda, pero sobre todo porque agrega parámetros.")
cats = ["RY, RZ (pre-entrega) · 121", "RX, RY · 121", "RY, RY · 121", "RZ·RY·RZ · 121", "Pérez-Salinas · 121",
        "CZ · 121", "CRY · 151", "Sin entrelazar · 121"]
vals = [N[k] for k in ("e1_base", "e1_xy", "e1_yy", "e1_rot4", "e1_ps4", "e2_cz", "e2_cry", "e2_sin")]
grafica_barras(s, 0.6, 1.45, 6.6, 5.3, cats, [("F1", vals)], "F1 macro en validación (parámetros)",
               colores_punto=[GRIS] + [MORADO] * 4 + [AZUL] * 3)
tarjeta_dato(s, 7.55, 1.45, 5.18, 1.6, f"{N['e1_base']:.2f} vs {N['e1_yy']:.2f}", "dos ejes distintos (RY, RZ) le ganan a uno solo: el dato recorre toda la esfera", MORADO)
tarjeta_dato(s, 7.55, 3.3, 5.18, 1.6, f"{N['e2_sin']:.2f}", "sin entrelazar: la probabilidad de cada estado se vuelve un producto de 6 qubits", CORAL)
tarjeta_dato(s, 7.55, 5.15, 5.18, 1.6, f"{N['e2_cry']:.3f}", f"con CRY, pero con 30 parámetros más; a igual tamaño da {N['e2_cry4']:.2f}", AZUL)

# ---------------------------------------------------------------- 4) un qubit para la especie
s = diapositiva("Un solo qubit basta para decidir la especie",
                "El circuito de especie ahora es de 1 qubit con capas de Pérez-Salinas: el dato y el peso en la misma compuerta, las 8 variables de tres en tres, y se mide ese único qubit (medición binaria). Acierta lo mismo que el de 4 qubits. Para las razas, un qubit no alcanza: solo hay dos estados perfectamente distinguibles.")
clona(s, T_CARD, 0.6, 1.45, 7.3, 2.45)
s.shapes.add_picture(DIR + "assets/fig_especie_1capa.png", Inches(0.85), Inches(1.55), width=Inches(6.8))
pon_texto(clona(s, T_CAP, 0.85, 3.05, 6.8, 0.75),
          "Una capa: tres bloques U(θ + w∘x) cargan las 8 variables (3 + 3 + 2). Se repite 3 veces y al final se mide el único qubit: |0⟩ gato, |1⟩ perro.")
clona(s, T_CARD, 0.6, 4.1, 3.6, 2.65)
s.shapes.add_picture(DIR + "assets/fig_bloch_especie.png", Inches(1.15), Inches(4.18), height=Inches(2.5))
tarjeta_dato(s, 4.4, 4.1, 3.5, 2.65, f"{N['e3_esp1']:.3f}", f"F1 de especie con 1 qubit, contra {N['e3_esp4']:.3f} con 4 qubits (validación)", MORADO)
tarjeta_dato(s, 8.25, 1.45, 4.48, 2.45, "0 CNOT", "profundidad 5 en compuertas nativas: todas las rotaciones se juntan en una", AZUL)
tarjeta_dato(s, 8.25, 4.1, 4.48, 2.65, f"{N['e3_gato1']:.2f} / {N['e3_perro1']:.2f}", f"1 qubit para 12 y 25 razas (contra {N['e3_gato4']:.2f} y {N['e3_perro5']:.2f}): los estados objetivo se enciman", CORAL)

# ---------------------------------------------------------------- 5) re-subida
s = diapositiva("Re-subir el dato no ayuda; más capas sí",
                "A igual número de parámetros comparamos el circuito con re-subida de datos contra uno donde el dato entra solo en la primera capa y el resto son capas entrenables. Sin re-subida gana siempre. Las 12 variables de LDA ya separan las razas casi en línea recta, así que no hacen falta las frecuencias altas que aporta la re-subida; lo que falta es capacidad para llevar 37 clases a los estados base.")
grafica_barras(s, 0.6, 1.45, 6.6, 5.3, ["73 parámetros", "121 parámetros", "145 parámetros", "Gato · 81", "Perro · 101"],
               [("con re-subida", [N["e4_con73"], N["e1_base"], N["e1_base6"], N["e3_gato4"], N["e3_perro5"]]),
                ("sin re-subida", [N["e4_sin73"], N["e4_sin121"], N["e4_sin145"], N["e5_gato9"], N["e5_perro9"]])],
               "F1 macro en validación, mismos parámetros", colores_serie=[GRIS, MORADO], leyenda=True)
tarjeta_dato(s, 7.55, 1.45, 5.18, 1.6, f"{N['e1_base6']:.2f} → {N['e4_sin145']:.2f}", "circuito plano con 145 parámetros: sin re-subida y con más capas", MORADO)
tarjeta_dato(s, 7.55, 3.3, 5.18, 1.6, f"{N['e4_fijas']:.2f}", f"re-subida con las escalas α fijas (121 parámetros): peor que con α entrenables ({N['e1_base']:.2f}); no es un tema de α", CORAL)
tarjeta_dato(s, 7.55, 5.15, 5.18, 1.6, "la red", f"con las mismas 12 variables y 145 parámetros, el circuito sube {(N['e4_sin145'] - N['e1_base6']) * 100:.0f} puntos: el límite estaba en el circuito", AZUL)

# ---------------------------------------------------------------- 6) kernel cuántico (Anexo D)
s = diapositiva("¿Y un kernel cuántico? Empata, no gana",
                "Anexo D, experimento E1. El circuito solo carga la foto (nuestra misma codificación, repetida r veces con anillos de CNOT) y el parecido entre dos fotos es la fidelidad entre sus estados. Una SVM hace el resto. Hiperparámetros con validación, F1 en prueba. Con r = 1 el kernel es un producto de cosenos que se calcula en cualquier laptop, y da lo mismo que con entrelazamiento. La comparación más interesante es contra nuestro propio circuito: con la misma codificación la SVM llega a 0.82 y el circuito variacional a 0.67, así que el cuello de botella es entrenar y leer 37 clases.")
cats = ["Kernel cuántico r = 1 (sin entrelazar)", "Kernel cuántico r = 2", "Kernel cuántico r = 3", "Kernel cuántico proyectado",
        "SVM RBF clásico", "Regresión logística", "QNN sin re-subida (misma codificación)"]
grafica_barras(s, 0.6, 1.45, 6.6, 5.3, cats, [("F1", [D[k] for k in ("k_r1", "k_r2", "k_r3", "k_proy", "k_rbf", "k_lr", "qnn_sin_resubida")])],
               "F1 macro en prueba, plano, 12 variables", colores_punto=[MORADO] * 4 + [GRIS, GRIS, CORAL])
tarjeta_dato(s, 7.55, 1.45, 5.18, 1.6, f"{D['k_r1']:.3f} vs {D['k_r2']:.3f}", "sin entrelazamiento (un cálculo clásico) da lo mismo que con él", MORADO)
tarjeta_dato(s, 7.55, 3.3, 5.18, 1.6, f"{D['qnn_sin_resubida']:.2f} → {D['k_r1']:.2f}", "misma codificación: lo que limita al circuito es entrenar y leer 37 clases", CORAL)
tarjeta_dato(s, 7.55, 5.15, 5.18, 1.6, f"{D['circuitos_millones']:.1f} M", f"circuitos en hardware; con 1 000 shots cada uno el F1 baja a {D['shots_1000']:.3f}", AZUL)

# ---------------------------------------------------------------- 7) pocos datos (Anexo D)
s = diapositiva("¿Y con pocos datos? El circuito no generaliza mejor",
                "Anexo D, experimento E2. Entrenamos con 5, 10, 20, 40 y todas las fotos por raza, tres sorteos; cada modelo elige su reducción con validación. Se ha dicho que los circuitos con pocos parámetros necesitan pocos datos (cota de Caro et al., 2022). Aquí pasa lo contrario: el QNN es el peor en todos los tamaños y con 5 fotos por raza memoriza (0.96 en entrenamiento, 0.39 en prueba). La cota, calculada sin sus constantes, vale 1.65 con 5 fotos: es mayor que 1, así que a estos tamaños no garantiza nada.")
grafica_lineas(s, 0.6, 1.45, 6.6, 5.3, D["pocos_tamanos"],
               [("QNN plano sin re-subida", D["pocos_qnn"]), ("SVM kernel cuántico", D["pocos_kernel"]),
                ("SVM RBF clásico", D["pocos_rbf"]), ("Regresión logística", D["pocos_lr"])],
               "F1 macro en prueba según fotos de entrenamiento por raza", [MORADO, "B8A6D9", AZUL, GRIS])
tarjeta_dato(s, 7.55, 1.45, 5.18, 1.6, f"{D['pocos_qnn'][0]:.2f} vs {D['pocos_lr'][0]:.2f}", "con 5 fotos por raza: QNN contra regresión logística", CORAL)
tarjeta_dato(s, 7.55, 3.3, 5.18, 1.6, f"{D['brecha_qnn_5']:.2f}", "brecha entrenamiento − prueba del QNN con 5 fotos: la más grande de todos", MORADO)
tarjeta_dato(s, 7.55, 5.15, 5.18, 1.6, f"{D['cota_caro_5']:.2f}", "la cota de Caro et al. (sin constantes) con 5 fotos por raza: mayor que 1, no promete nada", AZUL)

# ---------------------------------------------------------------- 8) modelo final
s = diapositiva("Modelo final: la jerárquica clásica sigue arriba",
                "Prueba, tres semillas. Jerárquico nuevo: especie con 1 qubit, razas sin re-subida con L = 9 y fotos de entrenamiento volteadas. 234 parámetros, contra 231 del de la pre-entrega. "
                f"De la mejora, {(N['t_j1'] - N['t_j0']) * 100:.1f} puntos vienen de la arquitectura y {(N['t_j2'] - N['t_j1']) * 100:.1f} de las fotos volteadas (en esa cuenta, el de la pre-entrega se entrenó sin ellas). "
                "Con las mismas reglas, la regresión logística también se entrena con las fotos volteadas. El par natural del QNN jerárquico es la regresión logística jerárquica, que usa las mismas variables por etapa: esa sigue arriba. "
                f"Con el circuito nuevo la jerarquía pesa menos que en la pre-entrega: un plano sin re-subida de {N['plano19_par']} parámetros llega a {N['t_plano19']:.3f}, contra {N['t_j1']:.3f} del jerárquico sin fotos volteadas; con fotos volteadas, {F['plano19_v']:.3f} contra {F['nuevo_v']:.3f} (Anexo F). "
                f"También en el Anexo F: el circuito de la pre-entrega con fotos volteadas da {F['pre_v']:.3f}, así que de la mejora al menos 5.5 puntos son del circuito; "
                f"y si cada clásico elige su propia reducción, la logística plana sube a {F['lr_plana_mejor']:.3f} y la jerárquica a {F['lr_jer_mejor']:.3f}.")
cats = ["QNN jerárquico (pre-entrega) · 231", "QNN jerárquico nuevo · 234", "QNN nuevo + volteadas · 234",
        f"Regresión logística + volteadas · {N['lr_plana_aug_par']}", f"Reg. logística jerárquica + volteadas · {N['lr_jer_aug_par']}"]
grafica_barras(s, 0.6, 1.45, 6.6, 5.3, cats, [("F1", [N["t_j0"], N["t_j1"], N["t_j2"], N["t_lr_aug"], N["t_lrj_aug"]])],
               "F1 macro en prueba (parámetros)", colores_punto=[GRIS, MORADO, MORADO, AZUL, AZUL])
tarjeta_dato(s, 7.55, 1.45, 5.18, 1.6, f"{N['t_j0']:.3f} → {N['t_j2']:.3f}", f"+{(N['t_j1'] - N['t_j0']) * 100:.1f} puntos por la arquitectura y +{(N['t_j2'] - N['t_j1']) * 100:.1f} por las fotos volteadas, con casi los mismos parámetros", MORADO)
tarjeta_dato(s, 7.55, 3.3, 5.18, 1.6, f"{N['t_acc_j2']:.0%}", f"de las fotos, raza exacta; {N['t_top5_j2']:.0%} entre las 5 primeras sugerencias", CORAL)
tarjeta_dato(s, 7.55, 5.15, 5.18, 1.6, "sin ventaja", f"cerca de la logística plana, pero la jerárquica, su par clásico, saca {N['t_lrj_aug']:.3f}: {(N['t_lrj_aug'] - N['t_j2']) * 100:.0f} puntos arriba", AZUL)

# ---------------------------------------------------------------- 8b) máquina real de IBM (Anexo E)
s = diapositiva(f"En una computadora cuántica real: {E['acc_hw']:.0%} de aciertos",
                f"Anexo E. Mandamos el modelo final, sin ajustar nada con lo que sale de la máquina, a {E['maquina']} (IBM, procesador Heron r2 de 156 qubits): {E['fotos']} fotos de prueba, 4 por raza, elegidas con semilla fija, y {E['shots']} shots por circuito, sin mitigación de errores. "
                f"Las cinco barras son las mismas fotos. Acierta {E['aciertos_hw']} de {E['fotos']}; con ese tamaño de muestra el error estándar es de ±{E['error_estandar'] * 100:.1f} puntos y la diferencia con el simulador no es concluyente (prueba de signos, p = {E['p_signos']}). "
                f"La especie, con un qubit, casi no cambia ({E['esp_hw']:.3f} contra {E['esp_exacto']:.3f}); las razas de perro bajan de {E['perro_exacto']:.2f} a {E['perro_hw']:.2f} y las de gato quedan igual. "
                f"El trabajo usó {E['segundos_de_maquina']} segundos de máquina. Los pesos enviados son un reentrenamiento del modelo final (0.814 de F1 en toda la prueba). "
                f"Repetimos el trabajo con mitigación de errores (desacoplamiento dinámico y twirling) en los mismos qubits: {E['aciertos_mit']} de {E['fotos']}, {E['acc_mit']:.1%}. No ayudó; la diferencia con la corrida sin mitigación no es concluyente (p = {E['p_mit']}).")
grafica_barras(s, 0.6, 1.45, 6.6, 5.3, ["Simulador exacto", f"Sin ruido, {E['shots']} shots", "Ruido simulado (ibm_fez)", f"Máquina real ({E['maquina']})", "Máquina real, con mitigación"],
               [("Exactitud", [E["acc_exacto"], E["acc_shots"], E["acc_ruido"], E["acc_hw"], E["acc_mit"]])],
               f"Exactitud en las mismas {E['fotos']} fotos de prueba", colores_punto=[GRIS, GRIS, "B8A6D9", MORADO, CORAL])
tarjeta_dato(s, 7.55, 1.45, 5.18, 1.6, f"{E['aciertos_hw']} de {E['fotos']}", f"fotos con la raza correcta en {E['maquina']}; el simulador exacto acierta {E['acc_exacto']:.1%} en las mismas fotos", MORADO)
tarjeta_dato(s, 7.55, 3.3, 5.18, 1.6, f"{E['cz_gato']} y {E['cz_perro']} CZ", f"el anillo de {E['cnot_gato']} y {E['cnot_perro']} CNOT no cabe en la red de la máquina: el compilador agrega intercambios", CORAL)
tarjeta_dato(s, 7.55, 5.15, 5.18, 1.6, f"±{E['error_estandar'] * 100:.1f} pts", f"error estándar con {E['fotos']} fotos: la caída es la que predijo la simulación con ruido, pero no es concluyente", AZUL)

# ---------------------------------------------------------------- 9) reflexiones (se actualiza la 18) y lo que falta (la 19)
s18 = S[17]
titulo(s18, "Conclusiones: ¿por qué cuántico?")
lineas_si = [f"Un circuito jerárquico (1 + 4 + 5 qubits) identifica 37 razas: {N['t_j2']:.2f} de F1 (azar: 0.03). En una máquina real de IBM acierta {E['acc_hw']:.0%} de {E['fotos']} fotos, contra {E['acc_exacto']:.0%} del simulador en las mismas fotos.",
             "Lo que lo mejoró fue la arquitectura: un qubit para la especie y capas entrenables en lugar de re-subir el dato.",
             f"Las compuertas de dos qubits son indispensables para leer las razas en los estados base, pero no en general: leyendo valores esperados de Z, el circuito sin CNOT rinde más ({F['z_sin_cnot']:.3f} contra {F['z_con_cnot']:.3f})."]
lineas_no = [f"No hay ventaja cuántica, ni con un kernel cuántico ni con pocos datos: el mejor clásico comparable saca {F['lr_jer_mejor']:.3f}.",
             "6 qubits se simulan sin esfuerzo en una laptop; la máquina real no da nada que el simulador no dé.",
             "La ResNet y el LDA hacen buena parte del trabajo antes del circuito."]
for idx, lineas in ((5, lineas_si), (10, lineas_no)):
    tfr = s18.shapes[idx].text_frame
    ps = tfr.paragraphs
    for k, p in enumerate(ps):
        if k < len(lineas):
            r0 = p.runs[0]; r0.text = lineas[k]
            for r in p.runs[1:]: r._r.getparent().remove(r._r)
s19 = S[18]
titulo(s19, "Lo que planeamos en la pre-entrega, y qué pasó")
estado = [("Ruido", f"hecho en una máquina real (Anexo E): {E['acc_hw']:.0%} de aciertos contra {E['acc_exacto']:.0%} del simulador; la mitigación de errores no ayudó ({E['acc_mit']:.0%})."),
          ("Solidez", "aislamos la re-subida a igual número de parámetros (Anexo C) y revisamos cuatro conclusiones (Anexo F); falta validación cruzada."),
          ("Lectura", f"un qubit basta para la especie; con el circuito nuevo la jerarquía aporta entre 1 y 2 puntos ({F['nuevo_v']:.3f} contra {F['plano19_v']:.3f} con fotos volteadas)."),
          ("Ángulos", "pendiente: no revisamos el escalado de ángulos con LDA regularizado."),
          ("Entrega", "cuaderno ejecutado, seis anexos y estas diapositivas.")]
filas19 = [sh for sh in s19.shapes if sh.name.startswith("Text") and sh.has_text_frame and ":" in sh.text_frame.text]
assert len(filas19) == len(estado)
for sh, (et, tx) in zip(filas19, estado):
    pon_texto(sh, [(et + ": ", True), (tx, False)])
s19.notes_slide.notes_text_frame.text = ("De lo que dejamos pendiente en la pre-entrega, el ruido ya está medido en una máquina real y la re-subida ya está aislada. "
                                         "La mitigación de errores se probó una vez y no ayudó. Siguen pendientes la validación cruzada y el escalado de ángulos.")

# referencias de la última diapositiva
ult = S[19]
for p in ult.shapes[3].text_frame.paragraphs:
    for r in p.runs:
        r.text = r.text.replace("Schuld et al. (2021),", "Pérez-Salinas et al. (2021), Schuld et al. (2021), Havlíček et al. (2019), Caro et al. (2022),")

# ---------------------------------------------------------------- separador de respaldo (va al final)
resp = prs.slides.add_slide(L_SEC)
titulo(resp, "Respaldo")
for ph in resp.placeholders:
    if ph.placeholder_format.idx == 101:
        ph.text = "Diapositivas de la pre-entrega, por si hay preguntas"

# ---------------------------------------------------------------- orden: pre-entrega (sin las de respaldo), nuevas, 18, 19, 20, respaldo
lst = prs.slides._sldIdLst
ids = list(lst)
originales, nuevas, div_respaldo = ids[:20], ids[20:-1], ids[-1]
for e in ids: lst.remove(e)
principal = [originales[i] for i in range(17) if i + 1 not in RESPALDO]
for e in principal + nuevas + originales[17:] + [div_respaldo] + [originales[i - 1] for i in RESPALDO]: lst.append(e)
prs.save(SALIDA + "Presentacion_Final.pptx")
print("diapositivas:", len(prs.slides))
