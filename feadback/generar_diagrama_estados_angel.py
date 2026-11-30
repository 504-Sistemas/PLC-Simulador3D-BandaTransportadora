import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Configuración general de estilo
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']

def create_state_diagram_image(output_path):
    fig, ax = plt.subplots(figsize=(14, 9.5), dpi=300)
    fig.patch.set_facecolor('#0d1520')
    ax.set_facecolor('#0d1520')
    ax.set_xlim(-1, 15)
    ax.set_ylim(-1, 10.5)
    ax.axis('off')

    # Paleta de colores industriales (Siemens / ISA-101)
    c_title = '#38bdf8'
    c_border = '#1e293b'
    
    # -------------------------------------------------------------
    # ENCABEZADO
    # -------------------------------------------------------------
    ax.text(7.0, 9.9, "DIAGRAMA DE ESTADOS FINITOS (FSM) — PROCESO DE CLASIFICACIÓN", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#f8fafc',
            fontfamily='sans-serif')
    ax.text(7.0, 9.45, "Proyecto 2: Banda Transportadora Industrial | Diseño Digital — Docente: Ing. Carlos Perdomo",
            ha='center', va='center', fontsize=10.5, color='#94a3b8')
    ax.text(7.0, 9.1, "PARTE 8: ESPECIFICACIÓN DE ESTADOS Y CONTROL DE TRANSICIONES | RESPONSABLE: ÁNGEL",
            ha='center', va='center', fontsize=9.5, fontweight='bold', color='#38bdf8')

    # -------------------------------------------------------------
    # DEFINICIÓN DE ESTADOS (CAJAS ESTILO GRAFCET / ISA-101)
    # -------------------------------------------------------------
    # (x, y, w, h, titulo, codigo, color_hdr, lineas_texto)
    states = [
        # ESTADO 0: REPOSO
        (0.5, 5.0, 3.6, 2.9, "ESTADO 0: REPOSO", "E0 / IDLE", "#334155", [
            "• Motor Banda Q1 = 0 (OFF)",
            "• Desviador Carril A Q2 = 0",
            "• Desviador Carril B Q3 = 0",
            "• Alarma Atasco Q4 = 0",
            "• Esperando comando START (I1)",
            "• Sistema energizado en espera"
        ], '#64748b'),

        # ESTADO 1: MARCHA
        (5.7, 5.0, 3.6, 2.9, "ESTADO 1: MARCHA", "E1 / RUN", "#065f46", [
            "• Motor Banda Q1 = 1 (ON)",
            "• Desviadores Q2=0, Q3=0",
            "• Alarma Atasco Q4 = 0",
            "• Esperando pieza en S_PRES (I3)",
            "• Watchdog armado en espera",
            "• Banda en traslación continua"
        ], '#10b981'),

        # ESTADO 2: CLASIFICANDO
        (10.9, 5.0, 3.6, 2.9, "ESTADO 2: CLASIFICANDO", "E2 / SORTING", "#854d0e", [
            "• Motor Banda Q1 = 1 (ON)",
            "• Si I4: Activa Q2 (1.5s) + C1++",
            "• Si I5: Activa Q3 (1.5s) + C2++",
            "• Enclavamiento NOT cruzado",
            "• Reset Watchdog al desviar",
            "• Retorno a E1 tras pulso 1.5s"
        ], '#f59e0b'),

        # ESTADO 3: FALLA / ATASCO
        (5.7, 0.4, 3.6, 2.9, "ESTADO 3: FALLA ATASCO", "E3 / FAULT LOCK", "#991b1b", [
            "• Motor Banda Q1 = 0 (PARO INMED)",
            "• Desviadores Q2=0, Q3=0",
            "• Alarma Q4 = 1 (SIRENA/LUZ ON)",
            "• Marca Memoria M1 = 1 (Lock)",
            "• Bloqueo estricto de arranque",
            "• Desenclave solo con RESET (I6)"
        ], '#ef4444')
    ]

    for x, y, w, h, title, code, hdr_bg, body_lines, accent_color in states:
        # Sombra suave
        shadow = patches.FancyBboxPatch((x+0.06, y-0.06), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                        facecolor='#020617', edgecolor='none', alpha=0.5, zorder=2)
        ax.add_patch(shadow)

        # Caja principal
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                     facecolor='#131f30', edgecolor=accent_color, linewidth=2.0, zorder=3)
        ax.add_patch(box)

        # Barra de encabezado
        hdr = patches.Rectangle((x+0.01, y+h-0.65), w-0.02, 0.64, facecolor=hdr_bg, edgecolor='none', zorder=4)
        ax.add_patch(hdr)

        ax.text(x + 0.15, y + h - 0.28, title, fontsize=9.2, fontweight='bold', color='#ffffff', zorder=5)
        ax.text(x + w - 0.15, y + h - 0.28, code, fontsize=8.0, fontweight='bold', color='#cbd5e1', ha='right', zorder=5)

        # Líneas de cuerpo
        cur_y = y + h - 0.95
        for line in body_lines:
            ax.text(x + 0.2, cur_y, line, fontsize=7.8, color='#e2e8f0', zorder=5)
            cur_y -= 0.32

    # -------------------------------------------------------------
    # FLECHAS Y TRANSICIONES LÓGICAS
    # -------------------------------------------------------------
    # Función auxiliar para flechas con etiquetas
    def draw_transition(start, end, label, color, rad=0.0, label_offset=(0, 0), ha='center'):
        arrow = patches.FancyArrowPatch(start, end,
                                        connectionstyle=f"arc3,rad={rad}",
                                        arrowstyle="-|>,head_length=6,head_width=4",
                                        color=color, linewidth=2.0, zorder=6)
        ax.add_patch(arrow)
        mid_x = (start[0] + end[0]) / 2 + label_offset[0]
        mid_y = (start[1] + end[1]) / 2 + label_offset[1]
        
        # Caja de texto para la etiqueta de transición
        ax.text(mid_x, mid_y, label, fontsize=7.6, fontweight='bold', color=color,
                ha=ha, va='center', zorder=7,
                bbox=dict(boxstyle="round,pad=0.2", facecolor='#0b1320', edgecolor=color, alpha=0.92, linewidth=1.0))

    # T01: Reposo -> Marcha
    draw_transition((4.25, 6.7), (5.55, 6.7), 
                    "T01: Pulsador START (I1)\n[ Condición: ¬STOP (I2) ∧ ¬M1 (Falla) ]", 
                    '#10b981', rad=0.0, label_offset=(0, 0.35))

    # T10: Marcha -> Reposo (Paro normal STOP I2)
    draw_transition((5.55, 5.8), (4.25, 5.8),
                    "T10: Pulsador STOP (I2)", 
                    '#94a3b8', rad=0.0, label_offset=(0, -0.32))

    # T12: Marcha -> Clasificando
    draw_transition((9.45, 6.7), (10.75, 6.7),
                    "T12: S_PRES (I3) = 1 ∧\n(S_TIPO_A [I4] ∨ S_TIPO_B [I5])", 
                    '#f59e0b', rad=0.0, label_offset=(0, 0.35))

    # T21: Clasificando -> Marcha
    draw_transition((10.75, 5.8), (9.45, 5.8),
                    "T21: Fin Pulso Desviador\n[ TON_DESV ≥ 1.5s ]", 
                    '#38bdf8', rad=0.0, label_offset=(0, -0.32))

    # T20: Paro durante clasificación
    draw_transition((12.7, 5.0), (2.3, 5.0),
                    "T20: Parada de Emergencia STOP (I2) -> Retorno Inmediato a Reposo (Q1=0, Q2=0, Q3=0)",
                    '#94a3b8', rad=-0.28, label_offset=(0, -1.05))

    # T13: Marcha -> Falla (Sobretiempo Watchdog >4s)
    draw_transition((7.0, 5.0), (7.0, 3.45),
                    "T13: S_PRES (I3) > 4.0s (TON Watchdog B001)\n[ Pieza retenida / atascada ] -> SET Marca Falla M1", 
                    '#ef4444', rad=0.0, label_offset=(-1.65, 0.0), ha='right')

    # T23: Clasificando -> Falla
    draw_transition((11.5, 5.0), (9.45, 2.3),
                    "T23: Atasco en Desvío / Sensor", 
                    '#ef4444', rad=-0.15, label_offset=(0.6, 0.2))

    # T30: Falla -> Reposo (Reset de Alarma I6)
    draw_transition((5.7, 1.85), (2.3, 5.0),
                    "T30: Pulsador RESET_ALARM (I6)\n[ Exige canal despejado ¬I3 ]\n-> RESET M1 y Alarma Q4", 
                    '#a855f7', rad=0.15, label_offset=(-0.7, -0.2), ha='center')

    # -------------------------------------------------------------
    # PIE DE DIAGRAMA: LEYENDA Y TABLA RESUMEN FBD
    # -------------------------------------------------------------
    footer_box = patches.FancyBboxPatch((0.5, -0.85), 14.0, 0.95, boxstyle="round,pad=0.05,rounding_size=0.1",
                                         facecolor='#111c2a', edgecolor='#1e293b', linewidth=1.2, zorder=3)
    ax.add_patch(footer_box)

    ax.text(0.7, -0.4, 
            "EQUIVALENCIA CON BLOQUES LOGO! FBD:  "
            "E0/E1: Relé RS Motor (B002) • E2: Temporizadores de pulso TON (B003/B004) y Contadores C1/C2 (B005/B006)\n"
            "E3: Temporizador TON Watchdog 4.0s (B001) -> Marca interna de Falla M1 -> Relé RS Alarma Q4 (B007) con desenclave por I6",
            fontsize=7.8, color='#cbd5e1', va='center', zorder=5)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"Diagrama de estados generado en: {output_path}")

if __name__ == '__main__':
    out = os.path.join(r"c:\Users\HARSOFACE\Documents\GitHub\ProyectoPLC\feadback", "diagrama_fsm_angel.png")
    create_state_diagram_image(out)
