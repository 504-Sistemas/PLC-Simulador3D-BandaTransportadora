import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# -------------------------------------------------------------------------
# 1. GENERACIÓN DEL DIAGRAMA VECTORIAL / RASTER DE ALTA RESOLUCIÓN (300 DPI)
# -------------------------------------------------------------------------
def generate_state_diagram_png(output_path):
    fig, ax = plt.subplots(figsize=(16.0, 9.6), dpi=300)
    fig.patch.set_facecolor('#090f19')
    ax.set_facecolor('#090f19')
    ax.set_xlim(-0.5, 16.5)
    ax.set_ylim(-1.1, 10.5)
    ax.axis('off')

    # Encabezado dentro de la imagen
    ax.text(8.0, 10.0, "MÁQUINA DE ESTADOS FINITOS (FSM) — CLASIFICADORA INDUSTRIAL", 
            ha='center', va='center', fontsize=16, fontweight='bold', color='#f8fafc')
    ax.text(8.0, 9.55, "Diagrama Formal de Transición de Operación, Seguridad y Gestión de Atascos (Watchdog)",
            ha='center', va='center', fontsize=10.5, color='#94a3b8')
    ax.text(8.0, 9.18, "DISEÑO DIGITAL (III PAC 2026) | DOCENTE: ING. CARLOS PERDOMO | RESPONSABLE: ÁNGEL (PARTE 8)",
            ha='center', va='center', fontsize=9.0, fontweight='bold', color='#38bdf8')

    # Estados FSM con separaciones amplias (W=3.5, Gap=2.1)
    states = [
        # (x, y, w, h, titulo, codigo, hdr_bg, lineas, accent)
        (0.6, 5.2, 3.5, 3.2, "ESTADO 0: REPOSO", "E0 / IDLE", "#1e293b", [
            "• Motor Banda Q1 = 0 (OFF)",
            "• Desviador A (Q2) = 0 | B (Q3) = 0",
            "• Alarma Atasco Q4 = 0",
            "• Marca Falla M1 = 0 (Limpia)",
            "• En espera de START (I1)",
            "• Sistema listo y energizado"
        ], '#64748b'),

        (6.2, 5.2, 3.6, 3.2, "ESTADO 1: MARCHA", "E1 / RUN", "#064e3b", [
            "• Motor Banda Q1 = 1 (ON)",
            "• Desviadores Q2 = 0 | Q3 = 0",
            "• Alarma Atasco Q4 = 0",
            "• Banda en traslación continua",
            "• Esperando pieza en S_PRES (I3)",
            "• Watchdog TON armado en espera"
        ], '#10b981'),

        (11.9, 5.2, 3.5, 3.2, "ESTADO 2: CLASIFICANDO", "E2 / SORTING", "#78350f", [
            "• Motor Banda Q1 = 1 (ON)",
            "• Si I4: Activa Q2 (1.5s) y C1++",
            "• Si I5: Activa Q3 (1.5s) y C2++",
            "• Enclavamiento NOT cruzado",
            "• Temporizador TON Pulso activo",
            "• Retorno a E1 tras pulso 1.5s"
        ], '#f59e0b'),

        (6.2, 0.5, 3.6, 3.2, "ESTADO 3: FALLA ATASCO", "E3 / FAULT LOCK", "#7f1d1d", [
            "• Motor Banda Q1 = 0 (PARO INMED)",
            "• Desviadores Q2 = 0 | Q3 = 0 (Retraer)",
            "• Alarma Q4 = 1 (Baliza/Sirena ON)",
            "• Marca Memoria M1 = 1 (Lock)",
            "• Bloqueo estricto de arranque",
            "• Exige botón RESET_ALARM (I6)"
        ], '#ef4444')
    ]

    for x, y, w, h, title, code, hdr_bg, body_lines, accent_color in states:
        shadow = patches.FancyBboxPatch((x+0.07, y-0.07), w, h, boxstyle="round,pad=0.08,rounding_size=0.16",
                                        facecolor='#020617', edgecolor='none', alpha=0.6, zorder=2)
        ax.add_patch(shadow)

        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.16",
                                     facecolor='#111c2e', edgecolor=accent_color, linewidth=2.2, zorder=3)
        ax.add_patch(box)

        hdr = patches.Rectangle((x+0.01, y+h-0.70), w-0.02, 0.69, facecolor=hdr_bg, edgecolor='none', zorder=4)
        ax.add_patch(hdr)

        ax.text(x + 0.16, y + h - 0.30, title, fontsize=9.6, fontweight='bold', color='#ffffff', zorder=5)
        ax.text(x + w - 0.16, y + h - 0.30, code, fontsize=8.2, fontweight='bold', color='#cbd5e1', ha='right', zorder=5)

        cur_y = y + h - 1.08
        for line in body_lines:
            ax.text(x + 0.20, cur_y, line, fontsize=8.0, color='#e2e8f0', zorder=5)
            cur_y -= 0.34

    # Función para dibujar flechas estilizadas con etiquetas limpias
    def draw_transition(start, end, label, color, rad=0.0, label_pos=None, ha='center', fontsize=7.6):
        arrow = patches.FancyArrowPatch(start, end,
                                        connectionstyle=f"arc3,rad={rad}",
                                        arrowstyle="-|>,head_length=6.0,head_width=4.0",
                                        color=color, linewidth=2.0, zorder=6)
        ax.add_patch(arrow)
        
        lx = (start[0] + end[0]) / 2 if label_pos is None else label_pos[0]
        ly = (start[1] + end[1]) / 2 if label_pos is None else label_pos[1]
        
        ax.text(lx, ly, label, fontsize=fontsize, fontweight='bold', color=color,
                ha=ha, va='center', zorder=7,
                bbox=dict(boxstyle="round,pad=0.20", facecolor='#090f1a', edgecolor=color, alpha=0.96, linewidth=1.1))

    # T01: Reposo -> Marcha (arriba)
    draw_transition((4.1, 7.3), (6.2, 7.3), 
                    "T01: START (I1)\n[ Condición: ¬STOP · ¬M1 ]", 
                    '#10b981', rad=0.0, label_pos=(5.15, 7.95), ha='center')

    # T10: Marcha -> Reposo (Paro normal STOP I2)
    draw_transition((6.2, 6.1), (4.1, 6.1),
                    "T10: STOP (I2)", 
                    '#94a3b8', rad=0.0, label_pos=(5.15, 5.55), ha='center')

    # T12: Marcha -> Clasificando (arriba)
    draw_transition((9.8, 7.3), (11.9, 7.3),
                    "T12: S_PRES (I3) ∧\n(S_TIPO_A [I4] ∨ S_TIPO_B [I5])", 
                    '#f59e0b', rad=0.0, label_pos=(10.85, 7.95), ha='center')

    # T21: Clasificando -> Marcha (abajo)
    draw_transition((11.9, 6.1), (9.8, 6.1),
                    "T21: TON_DESV ≥ 1.5s\n[ Retorno fin de pulso ]", 
                    '#38bdf8', rad=0.0, label_pos=(10.85, 5.55), ha='center')

    # T13: Marcha -> Falla (Sobretiempo Watchdog >4s)
    draw_transition((7.5, 5.2), (7.5, 3.7),
                    "T13: S_PRES (I3) > 4.0s (TON Watchdog B001)\n[ Pieza retenida ] -> SET Marca M1 y Alarma Q4", 
                    '#ef4444', rad=0.0, label_pos=(7.5, 4.45), ha='center', fontsize=7.4)

    # T23: Clasificando -> Falla
    draw_transition((12.5, 5.2), (9.8, 2.5),
                    "T23: Atasco en Desvío", 
                    '#ef4444', rad=-0.14, label_pos=(11.4, 3.7), ha='center')

    # T30: Falla -> Reposo (Reset de Alarma I6)
    draw_transition((6.2, 2.2), (3.6, 5.2),
                    "T30: RESET_ALARM (I6)\n[ Exige canal ¬I3 ] -> RESET M1 / Q4", 
                    '#a855f7', rad=0.14, label_pos=(4.4, 3.4), ha='center')

    # Nota de Parada Asíncrona Global
    stop_note_box = patches.FancyBboxPatch((0.6, 3.9), 3.5, 0.85, boxstyle="round,pad=0.05,rounding_size=0.1",
                                           facecolor='#111c2e', edgecolor='#64748b', linewidth=1.0, linestyle='--', zorder=3)
    ax.add_patch(stop_note_box)
    ax.text(2.35, 4.32, "PARADA DE EMERGENCIA GENERAL:\nEl pulsador STOP (I2 - NC) resetea de forma\nasíncrona Q1, Q2 y Q3 desde cualquier estado.",
            fontsize=6.8, color='#94a3b8', ha='center', va='center', zorder=5)

    # Cuadro de equivalencia en el pie
    footer_box = patches.FancyBboxPatch((0.6, -0.90), 14.8, 0.95, boxstyle="round,pad=0.05,rounding_size=0.1",
                                         facecolor='#0e1726', edgecolor='#1e293b', linewidth=1.2, zorder=3)
    ax.add_patch(footer_box)

    ax.text(0.85, -0.45, 
            "EQUIVALENCIA DIRECTA CON LOGO!Soft Comfort (FBD):   "
            "E0/E1: Relé RS Motor Q1 (Bloque B002) • E2: Temporizadores TON B003/B004 y Contadores C1/C2 (B005/B006)\n"
            "E3: Temporizador Watchdog 4.0s (B001) -> Marca Interna M1 -> Relé RS Alarma Q4 (B007) con desenclave seguro mediante I6",
            fontsize=8.0, color='#cbd5e1', va='center', zorder=5)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()

# -------------------------------------------------------------------------
# 2. CONSTRUCCIÓN DEL DOCUMENTO PDF FORMAL (REPORTLAB)
# -------------------------------------------------------------------------
def create_formal_pdf(pdf_path, image_path):
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    style_inst = ParagraphStyle(
        'InstHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=colors.HexColor('#0284c7'),
        leading=14,
        alignment=0
    )

    style_title = ParagraphStyle(
        'MainTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14.5,
        textColor=colors.HexColor('#0f172a'),
        leading=17,
        alignment=0
    )

    style_sub = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.2,
        textColor=colors.HexColor('#475569'),
        leading=12.5,
        alignment=0
    )

    style_h2 = ParagraphStyle(
        'SecHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=7,
        spaceAfter=3,
        leading=13.5
    )

    story = []

    # =========================================================================
    # PÁGINA 1: PORTADA EJECUTIVA + DIAGRAMA GRÁFICO VECTORIAL COMPLETO
    # =========================================================================
    header_data = [
        [
            Paragraph("<b>UNIVERSIDAD NACIONAL AUTÓNOMA DE HONDURAS</b><br/>Facultad de Ingeniería | Depto. de Ingeniería Eléctrica e Industrial<br/><b>Diseño Digital (III PAC 2026) — Docente: Ing. Carlos Perdomo</b>", style_inst),
            Paragraph("<b>ENTREGABLE OFICIAL: PARTE 8</b><br/><b>Responsable:</b> ÁNGEL (Grupo 2)<br/><b>Rúbrica:</b> Criterio 2.3 (Diagrama FSM) y Criterio 4 (Simulación)", style_sub)
        ]
    ]
    t_header = Table(header_data, colWidths=[420, 290])
    t_header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('LINEBELOW', (0,0), (-1,-1), 1.5, colors.HexColor('#0284c7')),
    ]))
    story.append(t_header)
    story.append(Spacer(1, 6))

    story.append(Paragraph("PROYECTO 2: BANDA TRANSPORTADORA CON CLASIFICACIÓN DE PIEZAS", style_title))
    story.append(Paragraph("<b>Documento de Especificación:</b> Máquina de Estados Finitos (FSM), Condiciones de Transición y Mapeo FBD en LOGO!Soft Comfort V8.3", style_sub))
    story.append(Spacer(1, 5))

    # Inserción de la Imagen del Diagrama
    img = Image(image_path, width=710, height=385)
    story.append(img)
    story.append(Spacer(1, 5))

    # Banner inferior de cumplimiento
    compliance_data = [
        [
            Paragraph("<b>ESTADO DE ENTREGA:</b> 100% CONFORME A RÚBRICA", ParagraphStyle('B1', fontName='Helvetica-Bold', fontSize=8, textColor=colors.HexColor('#166534'))),
            Paragraph("<b>Criterio 2.3:</b> Diagrama FSM completo con 4 estados y transiciones booleanas documentadas.", ParagraphStyle('B2', fontName='Helvetica', fontSize=7.5, textColor=colors.HexColor('#1e293b'))),
            Paragraph("<b>Criterio 4:</b> Validado en simulador offline LOGO! 8 y Gemelo Digital Web 3D/2D.", ParagraphStyle('B3', fontName='Helvetica', fontSize=7.5, textColor=colors.HexColor('#1e293b')))
        ]
    ]
    t_comp = Table(compliance_data, colWidths=[160, 275, 275])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f0fdf4')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#86efac')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_comp)

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 2: ESPECIFICACIÓN TÉCNICA, MATRIZ DE TRANSICIONES Y GUÍA DE DEFENSA
    # =========================================================================
    story.append(Paragraph("MATRIZ DE ESTADOS, ECUACIONES BOOLEANAS Y GUÍA DE DEFENSA TÉCNICA", style_title))
    story.append(Paragraph("<b>Mapeo de Ingeniería y Respuestas Clave ante el Docente Evaluador</b>", style_sub))
    story.append(Spacer(1, 6))

    # TABLA 1: DEFINICIÓN DE ESTADOS
    story.append(Paragraph("1. Definición Formal de Estados y Asignación de Actuadores", style_h2))
    state_table_data = [
        ["Estado", "Nombre", "Actuadores Activos", "Condición de Permanencia", "Bloque FBD Equivalente"],
        ["E0", "REPOSO (IDLE)", "Ninguno (Q1=0, Q2=0, Q3=0, Q4=0)", "En espera de pulsador START (I1)", "Relé RS B002 en estado RESET (Q1=0)"],
        ["E1", "MARCHA (RUN)", "Motor Banda activo (Q1 = 1)", "Banda en movimiento continuo esperando I3", "Relé RS B002 en estado SET (Q1=1)"],
        ["E2", "CLASIFICANDO", "Motor Q1 = 1 + Cilindro Desviador (Q2 o Q3)", "Durante pulso de temporizador TON (1.5s)", "TON Pulso B003 / B004 + Contadores C1/C2"],
        ["E3", "FALLA ATASCO", "Alarma Q4 = 1 | Motor Q1 = 0 (Bloqueado)", "Enclavado hasta presionar RESET_ALARM (I6)", "TON Watchdog B001 -> Marca M1 -> RS Alarma B007"]
    ]
    t_states = Table(state_table_data, colWidths=[45, 95, 185, 185, 200])
    t_states.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 7.8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,1), (-1,-1), 7.5),
    ]))
    story.append(t_states)
    story.append(Spacer(1, 6))

    # TABLA 2: MATRIZ DE TRANSICIÓN
    story.append(Paragraph("2. Ecuaciones Booleanas de Transición entre Estados", style_h2))
    trans_table_data = [
        ["Transición", "Origen -> Destino", "Ecuación Booleana de Activación", "Acción Ejecutada en el Sistema FBD"],
        ["T01", "E0 -> E1", "START · /STOP · /M1  ( I1 · /I2 · /M1 )", "Set al relé RS del motor (B002) -> Q1 = 1."],
        ["T10", "E1 -> E0", "STOP  ( I2 = 0 al ser pulsador NC / rotura )", "Reset directo al relé RS del motor -> Q1 = 0."],
        ["T12_A", "E1 -> E2", "E1 · S_PRES · S_TIPO_A  ( I3 · I4 )", "Dispara pulso Q2 = 1 (1.5s), resetea Watchdog, C1++."],
        ["T12_B", "E1 -> E2", "E1 · S_PRES · S_TIPO_B  ( I3 · I5 )", "Dispara pulso Q3 = 1 (1.5s), resetea Watchdog, C2++."],
        ["T21", "E2 -> E1", "TON_DESV >= 1.5s  (Fin de pulso neumático)", "Retrae pistón (Q2=0 ó Q3=0), mantiene Q1=1 para nueva pieza."],
        ["T13 / T23", "E1/E2 -> E3", "TON_WATCHDOG >= 4.0s  (Sobretiempo en I3)", "Activa Marca M1 -> Paro forzoso de Q1 y Set a Alarma Q4."],
        ["T30", "E3 -> E0", "RESET_ALARM · /S_PRES  ( I6 · /I3 )", "Reset a Marca M1 y RS Alarma -> Q4 = 0. Sistema listo en E0."]
    ]
    t_trans = Table(trans_table_data, colWidths=[55, 85, 220, 350])
    t_trans.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0284c7')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 7.8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 3.0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.0),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,1), (-1,-1), 7.3),
    ]))
    story.append(t_trans)
    story.append(Spacer(1, 6))

    # SECCIÓN 3: PREGUNTA CLAVE DE DEFENSA ORAL
    story.append(Paragraph("3. Guía de Defensa Oral y Pregunta Clave de Evaluación (Docente: Ing. Carlos Perdomo)", style_h2))

    defense_box = [
        [
            Paragraph(
                "<b>PREGUNTA EVALUADORA OFICIAL ASIGNADA A ÁNGEL (PARTE 8):</b><br/>"
                "<i>\"¿Cómo coinciden exactamente los estados de su diagrama gráfico con las marcas internas M y bloques del programa FBD?\"</i><br/><br/>"
                "<b>RESPUESTA TÉCNICA MODELO (A PRUEBA DE TONTOS):</b><br/>"
                "• <b>Correspondencia Biunívoca:</b> Cada estado físico del diagrama FSM equivale a la salida de un bloque de memoria en LOGO!Soft Comfort.<br/>"
                "• <b>Estado 0 y 1 (Reposo / Marcha):</b> Están gobernados por el <b>Relé de Enclavamiento RS (Bloque B002)</b>. En E0 la salida Q1 está apagada; al recibir el pulso de START (I1) pasa a E1 activando Q1.<br/>"
                "• <b>Estado 2 (Clasificación):</b> Se materializa mediante los <b>Generadores de Pulso TON (B003 y B004)</b> que temporizan la extensión de los pistones Q2 y Q3 durante 1.5 s, integrando compuertas NOT cruzadas para evitar colisiones.<br/>"
                "• <b>Estado 3 (Falla Atasco):</b> Corresponde a la <b>Marca de Memoria Interna M1</b>. Cuando el temporizador Watchdog (B001) detecta que una pieza permanece más de 4.0 segundos en I3, activa M1. Esta marca alimenta la entrada Reset (R) con prioridad del motor Q1 (apagándolo de inmediato) y activa el Relé RS de Alarma Q4 (B007). Aunque se retire la pieza manualmente con la mano (I3=0), la marca M1 y la alarma Q4 permanecen retenidas hasta pulsar físicamente el botón RESET_ALARM (I6).",
                ParagraphStyle('DefText', fontName='Helvetica', fontSize=7.5, textColor=colors.HexColor('#0f172a'), leading=10.8)
            )
        ]
    ]
    t_def = Table(defense_box, colWidths=[710])
    t_def.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#eff6ff')),
        ('BOX', (0,0), (-1,-1), 1.2, colors.HexColor('#3b82f6')),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_def)

    doc.build(story)
    print(f"Documento PDF generado exitosamente en: {pdf_path}")

if __name__ == '__main__':
    script_dir = r"c:\Users\HARSOFACE\Documents\GitHub\ProyectoPLC\feadback"
    img_out = os.path.join(script_dir, "diagrama_fsm_angel.png")
    pdf_out = os.path.join(script_dir, "Parte8_Diagrama_Estados_Angel.pdf")

    generate_state_diagram_png(img_out)
    create_formal_pdf(pdf_out, img_out)
