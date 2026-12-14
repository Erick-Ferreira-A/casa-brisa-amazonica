"""
Gerador de Arquivo CAD Profissional (.dxf — AutoCAD R2018 / LibreCAD / Revit)
Padronização de Layers: ABNT NBR 6492 (Representação de Projetos de Arquitetura)
Unidade: Metros (Escala Real 1:1 no Modelspace)
"""
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

from casa_modelo import (
    LOT_W, LOT_H, ROOMS, WALLS, PILLARS, OPENINGS, TREES,
    POOL_RECT, POOL_PRAINHA, DECK_RECT, PERGOLA_RECT, CISTERNA_RECT,
    compute_area_summary
)

OUT_DXF = Path(__file__).resolve().parent.parent / "cad" / "residencia_brisa_amazonica_campo_novo_ro.dxf"
OUT_DXF.parent.mkdir(parents=True, exist_ok=True)


def setup_layers(doc):
    layers = [
        ("ARQ_TERRENO", 7, "CONTINUOUS", 35),
        ("ARQ_PAREDE_DUPLA_OESTE", 1, "CONTINUOUS", 50),   # Vermelho técnico (escudo térmico)
        ("ARQ_PAREDE_EXTERNA", 7, "CONTINUOUS", 40),       # Branco/Preto espesso
        ("ARQ_PAREDE_INTERNA", 8, "CONTINUOUS", 25),       # Cinza médio
        ("ARQ_COBOGO", 30, "DASHED", 20),                  # Laranja (elemento vazado)
        ("ARQ_PILARES", 4, "CONTINUOUS", 40),              # Ciano estrutural
        ("ARQ_ESQUADRIAS", 5, "CONTINUOUS", 18),           # Azul esquadrias
        ("ARQ_MOBILIARIO", 9, "CONTINUOUS", 13),           # Cinza claro fino
        ("ARQ_PISCINA_DECK", 140, "CONTINUOUS", 20),       # Azul piscina
        ("ARQ_COBERTURA_BEIRAL", 6, "DASHED", 18),         # Magenta projeção telhado
        ("ARQ_SOLAR_FV", 40, "CONTINUOUS", 15),            # Dourado painéis solares
        ("ARQ_PAISAGISMO", 3, "CONTINUOUS", 18),           # Verde arborização
        ("ARQ_VENTO_SOL", 150, "DASHDOT", 20),             # Azul vento / bioclima
        ("ARQ_DRENAGEM", 130, "DASHED", 18),               # Ciano drenagem/cisterna
        ("ARQ_EIXOS_CORTE", 2, "DASHDOT", 30),             # Amarelo cortes A-A' / B-B'
        ("ARQ_COTAS", 2, "CONTINUOUS", 15),                # Cotas
        ("ARQ_TEXTOS", 7, "CONTINUOUS", 18),               # Textos e quadro de áreas
    ]
    for name, color, ltype, lw in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color, linetype=ltype, lineweight=lw)


def add_rect(msp, x0, y0, x1, y1, layer, close=True):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})


def draw_wall(msp, w):
    dx = w.x1 - w.x0
    dy = w.y1 - w.y0
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return
    nx = -dy / length * (w.thickness / 2.0)
    ny = dx / length * (w.thickness / 2.0)
    p1 = (w.x0 + nx, w.y0 + ny)
    p2 = (w.x1 + nx, w.y1 + ny)
    p3 = (w.x1 - nx, w.y1 - ny)
    p4 = (w.x0 - nx, w.y0 - ny)

    layer_map = {
        "dupla_oeste": "ARQ_PAREDE_DUPLA_OESTE",
        "externa": "ARQ_PAREDE_EXTERNA",
        "interna": "ARQ_PAREDE_INTERNA",
        "cobogo": "ARQ_COBOGO",
    }
    layer = layer_map.get(w.kind, "ARQ_PAREDE_INTERNA")
    msp.add_lwpolyline([p1, p2, p3, p4], close=True, dxfattribs={"layer": layer})

    # Parede Dupla Ventilada Oeste: desenhar linhas internas da câmara de ar ventilada de 7 cm!
    if w.kind == "dupla_oeste":
        for offset in (-0.035, 0.035):
            ox = -dy / length * offset
            oy = dx / length * offset
            msp.add_line((w.x0 + ox, w.y0 + oy), (w.x1 + ox, w.y1 + oy),
                         dxfattribs={"layer": "ARQ_PAREDE_DUPLA_OESTE", "linetype": "DASHED"})
    elif w.kind == "cobogo":
        # Módulos vazados a cada 0.40 m
        n_mod = int(length / 0.40)
        for i in range(1, n_mod):
            t = i / n_mod
            mx = w.x0 + dx * t
            my = w.y0 + dy * t
            msp.add_line((mx + nx, my + ny), (mx - nx, my - ny), dxfattribs={"layer": "ARQ_COBOGO"})


def draw_opening(msp, op):
    if op.code == "CL1":
        # Clerestório é desenhado na cobertura/cortes
        return
    dx = op.x1 - op.x0
    dy = op.y1 - op.y0
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return
    nx = -dy / length
    ny = dx / length

    # Batente / Vão
    p1 = (op.x0 + nx * 0.11, op.y0 + ny * 0.11)
    p2 = (op.x1 + nx * 0.11, op.y1 + ny * 0.11)
    p3 = (op.x1 - nx * 0.11, op.y1 - ny * 0.11)
    p4 = (op.x0 - nx * 0.11, op.y0 - ny * 0.11)
    msp.add_lwpolyline([p1, p2, p3, p4], close=True, dxfattribs={"layer": "ARQ_ESQUADRIAS"})

    if op.kind in ("janela", "janela_alta", "passa_pratos"):
        # Linha dupla de vidro + tela mosquiteiro
        for off in (-0.03, 0.03):
            msp.add_line((op.x0 + nx * off, op.y0 + ny * off),
                         (op.x1 + nx * off, op.y1 + ny * off),
                         dxfattribs={"layer": "ARQ_ESQUADRIAS"})
    elif op.kind == "porta_correr":
        # Folhas desencontradas em trilho duplo
        midx, midy = (op.x0 + op.x1) / 2.0, (op.y0 + op.y1) / 2.0
        msp.add_line((op.x0 + nx * 0.04, op.y0 + ny * 0.04),
                     (midx + nx * 0.04, midy + ny * 0.04), dxfattribs={"layer": "ARQ_ESQUADRIAS"})
        msp.add_line((midx - nx * 0.04, midy - ny * 0.04),
                     (op.x1 - nx * 0.04, op.y1 - ny * 0.04), dxfattribs={"layer": "ARQ_ESQUADRIAS"})
    elif op.kind in ("porta", "porta_pivot"):
        # Folha aberta a 90° + arco
        hx, hy = op.x0, op.y0
        r = length
        if abs(dy) < 1e-3:  # parede horizontal
            s = 1.0 if op.swing_dir == "N" else -1.0
            msp.add_line((hx, hy), (hx, hy + s * r), dxfattribs={"layer": "ARQ_ESQUADRIAS"})
            start_a, end_a = (0, 90) if s > 0 else (270, 360)
            msp.add_arc((hx, hy), r, start_a, end_a, dxfattribs={"layer": "ARQ_ESQUADRIAS"})
        else:  # parede vertical
            s = 1.0 if op.swing_dir == "E" else -1.0
            msp.add_line((hx, hy), (hx + s * r, hy), dxfattribs={"layer": "ARQ_ESQUADRIAS"})
            start_a, end_a = (0, 90) if s > 0 else (90, 180)
            msp.add_arc((hx, hy), r, start_a, end_a, dxfattribs={"layer": "ARQ_ESQUADRIAS"})

    # Tag da esquadria
    cx, cy = (op.x0 + op.x1) / 2.0, (op.y0 + op.y1) / 2.0
    msp.add_text(op.code, dxfattribs={"layer": "ARQ_TEXTOS", "height": 0.16}).set_placement(
        (cx, cy), align=TextEntityAlignment.MIDDLE_CENTER
    )


def draw_furniture(msp):
    L = "ARQ_MOBILIARIO"
    # 2 SUVs / Caminhonetes na Garagem (5.00 x 1.95 m)
    for cx in (2.95, 5.55):
        add_rect(msp, cx - 0.95, 6.70, cx + 0.95, 11.50, L)
        add_rect(msp, cx - 0.80, 7.60, cx + 0.80, 10.30, L)

    # Sala de Estar: Sofá em L + Mesa de centro + Rack TV
    add_rect(msp, 7.50, 9.20, 8.45, 12.60, L)     # Sofá encosto Oeste
    add_rect(msp, 8.45, 9.20, 10.60, 10.15, L)    # Chaise Sul
    add_rect(msp, 9.10, 10.70, 10.40, 11.90, L)   # Mesa de centro
    add_rect(msp, 12.45, 9.60, 12.95, 12.60, L)   # Painel/Rack Leste

    # Sala de Jantar: Mesa 8-10 lugares (2.80 x 1.10 m) + cadeiras
    add_rect(msp, 8.80, 15.60, 11.60, 16.70, L)
    for x_c in (9.15, 9.85, 10.55, 11.25):
        add_rect(msp, x_c - 0.22, 15.10, x_c + 0.22, 15.52, L)
        add_rect(msp, x_c - 0.22, 16.78, x_c + 0.22, 17.20, L)

    # Cozinha: Ilha Central + Bancada em L
    add_rect(msp, 5.50, 16.50, 6.50, 18.70, L)    # Ilha central (1.00 x 2.20 m)
    add_rect(msp, 3.15, 15.80, 3.80, 19.20, L)    # Bancada Oeste (fogão/forno/geladeira)
    add_rect(msp, 3.80, 18.60, 6.60, 19.20, L)    # Bancada Norte c/ pia sob passa-pratos

    # Varanda Gourmet: Bancada Churrasqueira + Mesa Externa + Lounge
    add_rect(msp, 1.85, 19.60, 2.65, 22.40, L)    # Churrasqueira + Pia Gourmet (encosto Oeste)
    add_rect(msp, 4.20, 20.40, 6.80, 21.50, L)    # Mesa Gourmet 8 lugares
    add_rect(msp, 8.60, 20.50, 11.80, 21.40, L)   # Sofá Lounge externo voltado p/ piscina

    # Home Office: Bancada ampla em L p/ estação de computação (2-3 monitores) + estante
    add_rect(msp, 14.20, 6.85, 17.90, 7.60, L)    # Mesa principal Sul (sem ofuscamento)
    add_rect(msp, 17.20, 7.60, 17.90, 9.30, L)    # Extensão Leste
    add_rect(msp, 13.30, 6.85, 13.75, 8.10, L)    # Estante/Rack servidor/livros

    # Quarto 01: Cama Casal/Queen + Armário
    add_rect(msp, 15.40, 10.20, 17.40, 11.80, L)  # Cama
    add_rect(msp, 14.55, 12.25, 17.60, 12.85, L)  # Armário embutido

    # Quarto 02: Cama Casal/Queen + Armário
    add_rect(msp, 15.40, 15.40, 17.40, 17.00, L)  # Cama
    add_rect(msp, 14.55, 14.75, 17.60, 15.25, L)  # Armário embutido

    # Suíte Master: Cama King (2.03 x 1.93 m) + criados-mudos + poltrona
    add_rect(msp, 14.70, 20.10, 16.70, 22.10, L)  # Cama King encostada na parede Sul da Suíte (vista p/ jardim Norte!)
    add_rect(msp, 14.05, 20.10, 14.55, 20.60, L)  # Criado-mudo O
    add_rect(msp, 16.85, 20.10, 17.35, 20.60, L)  # Criado-mudo L

    # Closet Master: Armários frente a frente
    add_rect(msp, 13.25, 18.00, 13.85, 19.60, L)
    add_rect(msp, 15.00, 18.00, 15.55, 19.60, L)

    # Sauna: Bancos em L em dois níveis (madeira/alvenaria revestida)
    add_rect(msp, 1.90, 26.40, 2.55, 29.00, L)
    add_rect(msp, 2.55, 28.40, 4.30, 29.00, L)

    # Espreguiçadeiras no Deck / Prainha
    for ex in (14.40, 15.35):
        add_rect(msp, ex, 25.60, ex + 0.68, 27.40, L)
    for ex in (8.80, 10.00, 11.20):
        add_rect(msp, ex, 29.35, ex + 0.70, 30.05, L)


def gerar_dxf():
    doc = ezdxf.new("R2018", setup=True)
    doc.units = ezdxf.units.M
    setup_layers(doc)
    msp = doc.modelspace()

    # 1. Perímetro do Terreno (20 x 40 m) + Rua ao Sul
    add_rect(msp, 0.0, 0.0, LOT_W, LOT_H, "ARQ_TERRENO")
    msp.add_line((-2.0, -3.5), (LOT_W + 2.0, -3.5), dxfattribs={"layer": "ARQ_TERRENO"})
    msp.add_text("RUA DE ACESSO (TESTADA SUL - 20,00 m)", dxfattribs={"layer": "ARQ_TEXTOS", "height": 0.45}).set_placement(
        (LOT_W / 2.0, -2.0), align=TextEntityAlignment.MIDDLE_CENTER
    )

    # 2. Paredes e Pilares
    for w in WALLS:
        draw_wall(msp, w)
    for px, py, pw, ph in PILLARS:
        add_rect(msp, px - pw / 2.0, py - ph / 2.0, px + pw / 2.0, py + ph / 2.0, "ARQ_PILARES")

    # 3. Esquadrias
    for op in OPENINGS:
        draw_opening(msp, op)

    # 4. Mobiliário
    draw_furniture(msp)

    # 5. Piscina, Prainha, Deck Atérmico, Pergolado e Cisterna 15.000 L
    add_rect(msp, *DECK_RECT, "ARQ_PISCINA_DECK")
    add_rect(msp, *POOL_RECT, "ARQ_PISCINA_DECK")
    add_rect(msp, *POOL_PRAINHA, "ARQ_PISCINA_DECK")
    add_rect(msp, *PERGOLA_RECT, "ARQ_COBERTURA_BEIRAL")
    add_rect(msp, *CISTERNA_RECT, "ARQ_DRENAGEM")
    msp.add_text("PISCINA BIOCLIMÁTICA\n8,50 x 4,00 m (34,0 m²)", dxfattribs={"layer": "ARQ_TEXTOS", "height": 0.26}).set_placement(
        (11.0, 27.0), align=TextEntityAlignment.MIDDLE_CENTER
    )
    msp.add_text("PRAINHA\nSOB PERGOLADO", dxfattribs={"layer": "ARQ_TEXTOS", "height": 0.20}).set_placement(
        (15.2, 27.0), align=TextEntityAlignment.MIDDLE_CENTER
    )
    msp.add_text("CISTERNA CHUVA\n15.000 L (SUBT.)", dxfattribs={"layer": "ARQ_DRENAGEM", "height": 0.22}).set_placement(
        (3.05, 32.1), align=TextEntityAlignment.MIDDLE_CENTER
    )

    # 6. Projeção dos Beirais (1,80 m Sul / 2,00 m Norte / 1,60 m Leste / 1,00 m Oeste) + Lanternim + Painéis Solares
    add_rect(msp, 0.50, 4.40, 19.60, 24.80, "ARQ_COBERTURA_BEIRAL")  # Projeção cobertura principal
    add_rect(msp, 0.60, 23.40, 6.90, 29.80, "ARQ_COBERTURA_BEIRAL")  # Projeção cobertura bloco sauna
    add_rect(msp, 8.60, 8.40, 11.60, 19.20, "ARQ_COBERTURA_BEIRAL")  # Projeção do Lanternim (Efeito Chaminé)

    # 18 Painéis Fotovoltaicos (1.13 x 2.28 m ~ 550 Wp cada = 9,9 kWp) sobre a cobertura elevada
    for row_y in (9.0, 13.0, 17.0):
        for col_i in range(6):
            px0 = 2.40 + col_i * 1.25
            add_rect(msp, px0, row_y, px0 + 1.13, row_y + 2.28, "ARQ_SOLAR_FV")

    # 7. Arborização Estratégica
    for tx, ty, tr, cat, esp in TREES:
        msp.add_circle((tx, ty), tr, dxfattribs={"layer": "ARQ_PAISAGISMO"})
        msp.add_circle((tx, ty), 0.15, dxfattribs={"layer": "ARQ_PAISAGISMO"})
        msp.add_text(esp.split("(")[0].strip(), dxfattribs={"layer": "ARQ_PAISAGISMO", "height": 0.18}).set_placement(
            (tx, ty - tr - 0.25), align=TextEntityAlignment.MIDDLE_CENTER
        )

    # 8. Textos de Ambientes e Áreas
    for r in ROOMS:
        cx, cy = r.center
        label = f"{r.name}\n{r.gross_area:.1f} m² | Nív. {r.level} | PD {r.ceiling_h:.2f}m"
        lines = label.split("\n")
        for idx, ln in enumerate(lines):
            h_txt = 0.21 if idx == 0 else 0.16
            msp.add_text(ln, dxfattribs={"layer": "ARQ_TEXTOS", "height": h_txt}).set_placement(
                (cx, cy + (len(lines) / 2.0 - idx - 0.5) * 0.28),
                align=TextEntityAlignment.MIDDLE_CENTER
            )

    # 9. Linhas de Corte A-A' (Longitudinal x=10.10) e B-B' (Transversal y=16.50)
    msp.add_line((10.10, 3.50), (10.10, 31.50), dxfattribs={"layer": "ARQ_EIXOS_CORTE"})
    msp.add_text("CORTE A", dxfattribs={"layer": "ARQ_EIXOS_CORTE", "height": 0.35}).set_placement((10.10, 3.00), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text("CORTE A'", dxfattribs={"layer": "ARQ_EIXOS_CORTE", "height": 0.35}).set_placement((10.10, 32.00), align=TextEntityAlignment.MIDDLE_CENTER)

    msp.add_line((-1.00, 16.50), (21.00, 16.50), dxfattribs={"layer": "ARQ_EIXOS_CORTE"})
    msp.add_text("CORTE B", dxfattribs={"layer": "ARQ_EIXOS_CORTE", "height": 0.35}).set_placement((-1.80, 16.50), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text("CORTE B'", dxfattribs={"layer": "ARQ_EIXOS_CORTE", "height": 0.35}).set_placement((21.80, 16.50), align=TextEntityAlignment.MIDDLE_CENTER)

    # 10. Cotas CAD Nativas (Lineares externas)
    dim_style = {"dimtxt": 0.28, "dimasz": 0.18, "dimexo": 0.15, "dimexe": 0.20, "dimdec": 2}
    # Cotas Horizontais (Frente Sul)
    msp.add_linear_dim(base=(0, -1.0), p1=(0.0, 0.0), p2=(20.0, 0.0), override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()
    msp.add_linear_dim(base=(0, 5.0), p1=(1.50, 6.0), p2=(7.10, 6.0), override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()
    msp.add_linear_dim(base=(0, 5.0), p1=(7.10, 6.0), p2=(13.10, 6.0), override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()
    msp.add_linear_dim(base=(0, 5.0), p1=(13.10, 6.6), p2=(18.30, 6.6), override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()
    # Cotas Verticais (Lateral Leste)
    msp.add_linear_dim(base=(21.5, 0), p1=(20.0, 0.0), p2=(20.0, 40.0), angle=90, override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()
    msp.add_linear_dim(base=(19.2, 0), p1=(18.3, 0.0), p2=(18.3, 6.60), angle=90, override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()
    msp.add_linear_dim(base=(19.2, 0), p1=(18.3, 6.60), p2=(18.3, 23.40), angle=90, override=dim_style, dxfattribs={"layer": "ARQ_COTAS"}).render()

    # 11. Quadro Técnico + Símbolo Norte à Direita do Lote (x = 24.0..38.0)
    summary = compute_area_summary()
    add_rect(msp, 24.0, 12.0, 38.5, 38.0, "ARQ_TEXTOS")
    info_lines = [
        "RESIDÊNCIA BIOCLIMÁTICA 'BRISA AMAZÔNICA'",
        "CAMPO NOVO DE RONDÔNIA - RO (10°35'49\" S | ZB8)",
        "-----------------------------------------------",
        f"TERRENO (20,00 x 40,00 m): {summary['area_terreno_m2']:.2f} m²",
        f"ÁREA FECHADA PRINCIPAL:    {summary['area_fechada_principal_m2']:.2f} m²",
        f"ANEXO SAUNA / LAZER OESTE: {summary['area_fechada_anexo_sauna_m2']:.2f} m²",
        f"GARAGEM + VARANDAS:        {summary['area_coberta_aberta_m2']:.2f} m²",
        f"TOTAL COBERTO/CONSTRUÍDO:  {summary['area_construida_total_m2']:.2f} m²",
        f"PISCINA BIOCLIMÁTICA:      {summary['area_piscina_m2']:.2f} m²",
        f"TAXA DE OCUPAÇÃO:          {summary['taxa_ocupacao_pct']:.1f}%",
        f"TAXA DE PERMEABILIDADE:    {summary['taxa_permeabilidade_pct']:.1f}%",
        "-----------------------------------------------",
        "ESTRATÉGIAS ANTI-CALOR (NBR 15220-3 ZB8):",
        "- Piso Elevado Ventilado (+0,70 m / vazio 60cm)",
        "- Telhado Duplo PIR 50mm + Ático + Lanternim",
        "- Parede Dupla Ventilada Oeste (0,30 m)",
        "- Blocos CCA 15cm + Tinta Fria SRI >= 85",
        "- Pé-Direito 4,40m Social / 3,20m Quartos",
        "- Modo Híbrido: Passivo + ERV HEPA (Queimadas)",
        "- Usina Fotovoltaica 9,9 kWp (18 módulos)",
        "- Cisterna Subterrânea Chuva 15.000 L",
    ]
    y_cursor = 37.0
    for idx, txt in enumerate(info_lines):
        h = 0.36 if idx == 0 else 0.25
        msp.add_text(txt, dxfattribs={"layer": "ARQ_TEXTOS", "height": h}).set_placement((24.6, y_cursor))
        y_cursor -= 1.05

    # Rosa do Norte (x=31.0, y=6.0)
    msp.add_circle((31.0, 6.0), 2.2, dxfattribs={"layer": "ARQ_VENTO_SOL"})
    msp.add_line((31.0, 3.8), (31.0, 8.8), dxfattribs={"layer": "ARQ_VENTO_SOL"})
    msp.add_line((28.8, 6.0), (33.2, 6.0), dxfattribs={"layer": "ARQ_VENTO_SOL"})
    msp.add_text("N", dxfattribs={"layer": "ARQ_VENTO_SOL", "height": 0.70}).set_placement((31.0, 9.4), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text("VENTO PREDOM. N / NW", dxfattribs={"layer": "ARQ_VENTO_SOL", "height": 0.30}).set_placement((31.0, 2.8), align=TextEntityAlignment.MIDDLE_CENTER)

    doc.saveas(OUT_DXF)
    print(f"DXF gerado com sucesso: {OUT_DXF} ({OUT_DXF.stat().st_size:,} bytes)")
    print("Resumo de Áreas:", summary)


if __name__ == "__main__":
    gerar_dxf()
