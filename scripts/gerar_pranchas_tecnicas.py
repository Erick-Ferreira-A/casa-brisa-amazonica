"""
Gerador de Pranchas Técnicas Arquitetônicas de Alta Definição (PNG 300 DPI + SVG + PDF A3)
Projeto: Residência Bioclimática Moderna "Brisa Amazônica" — Campo Novo de Rondônia (RO)
Padronização: ABNT NBR 6492 / ABNT NBR 15220-3 (ZB8)
"""
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, Arc, FancyArrowPatch, Wedge
from matplotlib.lines import Line2D

from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.colors import HexColor

from casa_modelo import (
    LOT_W, LOT_H, ROOMS, WALLS, PILLARS, OPENINGS, TREES,
    POOL_RECT, POOL_PRAINHA, DECK_RECT, PERGOLA_RECT, CISTERNA_RECT,
    Z_SOLO_CASA, Z_PISO, Z_FORRO_INTIMO, Z_FORRO_SOCIAL, Z_LANTERNIM, Z_CUMEEIRA,
    compute_area_summary
)

ROOT = Path(__file__).resolve().parent.parent
OUT_PRANCHAS = ROOT / "pranchas"
OUT_PRANCHAS.mkdir(parents=True, exist_ok=True)
OUT_TERM = ROOT / "analise_termica"

# Paleta Técnica Profissional (Clean Modern Architectural Drawing)
ZONE_COLORS = {
    "oeste": "#FEF3C7",     # Escudo térmico / serviços (âmbar bem suave)
    "social": "#F8FAFC",    # Área social clara
    "intimo": "#EFF6FF",    # Área íntima fresca (azul gelo suave)
    "varanda": "#F1F5F9",   # Varandas / garagem (cinza pedra claro)
    "lazer": "#FCE7F3",     # Anexo sauna/lazer (salmão muito suave)
}


def draw_dim_h(ax, x0, x1, y, text=None, color="#334155", fs=7.5, offset_txt=0.22):
    ax.plot([x0, x1], [y, y], color=color, lw=0.75, zorder=15)
    for x in (x0, x1):
        ax.plot([x, x], [y - 0.16, y + 0.16], color=color, lw=0.75, zorder=15)
        ax.plot([x - 0.10, x + 0.10], [y - 0.10, y + 0.10], color=color, lw=0.95, zorder=16)
    lbl = text if text is not None else f"{abs(x1 - x0):.2f} m"
    ax.text((x0 + x1) / 2.0, y + offset_txt, lbl, ha="center", va="bottom",
            fontsize=fs, fontweight="bold", color=color, zorder=17,
            bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.82))


def draw_dim_v(ax, y0, y1, x, text=None, color="#334155", fs=7.5, offset_txt=0.24):
    ax.plot([x, x], [y0, y1], color=color, lw=0.75, zorder=15)
    for y in (y0, y1):
        ax.plot([x - 0.16, x + 0.16], [y, y], color=color, lw=0.75, zorder=15)
        ax.plot([x - 0.10, x + 0.10], [y - 0.10, y + 0.10], color=color, lw=0.95, zorder=16)
    lbl = text if text is not None else f"{abs(y1 - y0):.2f} m"
    ax.text(x + offset_txt, (y0 + y1) / 2.0, lbl, ha="left", va="center", rotation=90,
            fontsize=fs, fontweight="bold", color=color, zorder=17,
            bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.82))


def draw_north_arrow(ax, x, y, r=1.1):
    ax.add_patch(Circle((x, y), r, fc="white", ec="#0F172A", lw=1.2, zorder=20))
    tri_n = Polygon([(x, y + r * 0.92), (x - r * 0.34, y - r * 0.25), (x, y), (x + r * 0.34, y - r * 0.25)],
                    closed=True, fc="#0F172A", ec="#0F172A", zorder=21)
    ax.add_patch(tri_n)
    ax.text(x, y + r + 0.35, "N", ha="center", va="bottom", fontsize=11, fontweight="bold", color="#0F172A", zorder=22)


def draw_walls_mpl(ax, lw_scale=1.0):
    for w in WALLS:
        dx, dy = w.x1 - w.x0, w.y1 - w.y0
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        nx, ny = -dy / L * (w.thickness / 2.0), dx / L * (w.thickness / 2.0)
        pts = [(w.x0 + nx, w.y0 + ny), (w.x1 + nx, w.y1 + ny),
               (w.x1 - nx, w.y1 - ny), (w.x0 - nx, w.y0 - ny)]
        if w.kind == "dupla_oeste":
            ax.add_patch(Polygon(pts, closed=True, fc="#DC2626", ec="#7F1D1D", lw=0.9 * lw_scale, zorder=8))
            # Câmara de ar ventilada branca no meio!
            ax.plot([w.x0, w.x1], [w.y0, w.y1], color="#FFFFFF", lw=1.7 * lw_scale, ls="--", zorder=9)
        elif w.kind == "externa":
            ax.add_patch(Polygon(pts, closed=True, fc="#1E293B", ec="#0F172A", lw=0.8 * lw_scale, zorder=8))
        elif w.kind == "interna":
            ax.add_patch(Polygon(pts, closed=True, fc="#475569", ec="#1E293B", lw=0.6 * lw_scale, zorder=8))
        elif w.kind == "cobogo":
            ax.add_patch(Polygon(pts, closed=True, fc="#FDBA74", ec="#C2410C", lw=0.8 * lw_scale, hatch="///", zorder=8))

    for px, py, pw, ph in PILLARS:
        ax.add_patch(Rectangle((px - pw / 2, py - ph / 2), pw, ph, fc="#0F172A", ec="#0F172A", lw=0.6, zorder=10))


def draw_openings_mpl(ax, show_tags=True):
    for op in OPENINGS:
        if op.code == "CL1":
            continue
        dx, dy = op.x1 - op.x0, op.y1 - op.y0
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        nx, ny = -dy / L, dx / L
        # Recorte branco na parede (vão limpo)
        pts = [(op.x0 + nx * 0.16, op.y0 + ny * 0.16), (op.x1 + nx * 0.16, op.y1 + ny * 0.16),
               (op.x1 - nx * 0.16, op.y1 - ny * 0.16), (op.x0 - nx * 0.16, op.y0 - ny * 0.16)]
        ax.add_patch(Polygon(pts, closed=True, fc="white", ec="none", zorder=9.5))

        if op.kind in ("janela", "janela_alta", "passa_pratos"):
            col = "#0284C7" if op.kind != "janela_alta" else "#0369A1"
            for off in (-0.055, 0.0, 0.055):
                ax.plot([op.x0 + nx * off, op.x1 + nx * off],
                        [op.y0 + ny * off, op.y1 + ny * off],
                        color=col, lw=1.0 if off == 0 else 0.7, zorder=11)
        elif op.kind == "porta_correr":
            midx, midy = (op.x0 + op.x1) / 2.0, (op.y0 + op.y1) / 2.0
            ax.plot([op.x0, op.x1], [op.y0, op.y1], color="#94A3B8", lw=0.6, ls=":", zorder=10.5)
            ax.plot([op.x0 + nx * 0.04, midx + nx * 0.04], [op.y0 + ny * 0.04, midy + ny * 0.04], color="#0284C7", lw=1.8, zorder=11)
            ax.plot([midx - nx * 0.04, op.x1 - nx * 0.04], [midy - ny * 0.04, op.y1 - ny * 0.04], color="#0284C7", lw=1.8, zorder=11)
        elif op.kind in ("porta", "porta_pivot"):
            hx, hy = op.x0, op.y0
            if abs(dy) < 1e-3:
                s = 1.0 if op.swing_dir == "N" else -1.0
                ax.plot([hx, hx], [hy, hy + s * L], color="#0369A1", lw=1.2, zorder=11)
                t1, t2 = (0, 90) if s > 0 else (270, 360)
                ax.add_patch(Arc((hx, hy), 2 * L, 2 * L, theta1=t1, theta2=t2, color="#38BDF8", lw=0.8, ls="--", zorder=10.5))
            else:
                s = 1.0 if op.swing_dir == "E" else -1.0
                ax.plot([hx, hx + s * L], [hy, hy], color="#0369A1", lw=1.2, zorder=11)
                t1, t2 = (0, 90) if s > 0 else (90, 180)
                ax.add_patch(Arc((hx, hy), 2 * L, 2 * L, theta1=t1, theta2=t2, color="#38BDF8", lw=0.8, ls="--", zorder=10.5))

        if show_tags:
            cx, cy = (op.x0 + op.x1) / 2.0, (op.y0 + op.y1) / 2.0
            ax.text(cx, cy, op.code, fontsize=5.8, fontweight="bold", color="#0369A1",
                    ha="center", va="center", zorder=14,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#7DD3FC", lw=0.5, alpha=0.92))


def draw_furniture_mpl(ax):
    fc_m = "#E2E8F0"
    ec_m = "#64748B"

    def rect(x0, y0, x1, y1, fc=fc_m, ec=ec_m, lw=0.65, z=5):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, zorder=z))

    # 2 SUVs / Caminhonetes na Garagem
    for cx in (2.95, 5.55):
        rect(cx - 0.95, 6.70, cx + 0.95, 11.50, fc="#E2E8F0", ec="#475569", lw=0.8)
        rect(cx - 0.78, 7.60, cx + 0.78, 10.30, fc="#CBD5E1", ec="#64748B", lw=0.6)

    # Sala Estar: Sofá L + Mesa Centro + Rack
    rect(7.45, 9.20, 8.40, 12.60, fc="#CBD5E1")
    rect(8.40, 9.20, 10.60, 10.15, fc="#CBD5E1")
    rect(9.05, 10.65, 10.40, 11.85, fc="#F1F5F9")
    rect(12.45, 9.60, 12.95, 12.60, fc="#DDD6FE", ec="#6D28D9")

    # Sala de Jantar: Mesa 8 lug.
    rect(8.80, 15.60, 11.60, 16.70, fc="#FED7AA", ec="#9A3412")
    for xc in (9.15, 9.85, 10.55, 11.25):
        rect(xc - 0.20, 15.14, xc + 0.20, 15.52, fc="#FFEDD5", ec="#9A3412")
        rect(xc - 0.20, 16.78, xc + 0.20, 17.16, fc="#FFEDD5", ec="#9A3412")

    # Cozinha: Ilha Central + Bancadas
    rect(5.45, 16.50, 6.45, 18.70, fc="#E2E8F0", ec="#334155", lw=0.8)
    rect(3.15, 15.80, 3.80, 19.20, fc="#F1F5F9", ec="#475569")
    rect(3.80, 18.60, 6.60, 19.20, fc="#F1F5F9", ec="#475569")

    # Varanda Gourmet: Churrasqueira + Mesa + Lounge
    rect(1.88, 19.60, 2.68, 22.40, fc="#FDE68A", ec="#B45309")
    rect(4.20, 20.40, 6.80, 21.50, fc="#FED7AA", ec="#9A3412")
    rect(8.60, 20.50, 11.80, 21.40, fc="#CBD5E1", ec="#475569")

    # Home Office: Estação Computação em L + Rack
    rect(14.20, 6.85, 17.90, 7.60, fc="#DBEAFE", ec="#1D4ED8")
    rect(17.20, 7.60, 17.90, 9.30, fc="#DBEAFE", ec="#1D4ED8")
    rect(13.30, 6.85, 13.75, 8.10, fc="#E2E8F0", ec="#475569")

    # Quarto 01 & 02: Camas + Armários
    for y_cama, y_arm in ((10.20, 12.25), (15.40, 14.75)):
        rect(15.40, y_cama, 17.40, y_cama + 1.60, fc="#DBEAFE", ec="#2563EB")
        rect(16.95, y_cama + 0.15, 17.30, y_cama + 0.72, fc="white", ec="#60A5FA")
        rect(16.95, y_cama + 0.88, 17.30, y_cama + 1.45, fc="white", ec="#60A5FA")
        rect(14.55, y_arm, 17.60, y_arm + 0.55, fc="#E2E8F0", ec="#64748B")

    # Suíte Master: Cama King + Criados + Closet
    rect(14.70, 20.10, 16.70, 22.10, fc="#DBEAFE", ec="#1D4ED8", lw=0.8)
    rect(14.90, 20.22, 15.62, 20.58, fc="white", ec="#60A5FA")
    rect(15.78, 20.22, 16.50, 20.58, fc="white", ec="#60A5FA")
    rect(14.05, 20.10, 14.55, 20.58, fc="#E2E8F0")
    rect(16.85, 20.10, 17.35, 20.58, fc="#E2E8F0")
    rect(13.25, 18.00, 13.85, 19.60, fc="#F1F5F9")
    rect(15.00, 18.00, 15.55, 19.60, fc="#F1F5F9")

    # Sauna: Bancos em L em dois níveis
    rect(1.90, 26.40, 2.55, 29.00, fc="#FDBA74", ec="#9A3412")
    rect(2.55, 28.40, 4.30, 29.00, fc="#FDBA74", ec="#9A3412")

    # Espreguiçadeiras Deck / Prainha
    for ex in (14.40, 15.35):
        rect(ex, 25.60, ex + 0.65, 27.30, fc="white", ec="#0284C7", z=7)
    for ex in (8.80, 10.00, 11.20):
        rect(ex, 29.35, ex + 0.68, 30.05, fc="white", ec="#475569", z=7)


def draw_pool_and_deck(ax):
    # Deck Atérmico Drenante Claro
    ax.add_patch(Rectangle((DECK_RECT[0], DECK_RECT[1]),
                           DECK_RECT[2] - DECK_RECT[0], DECK_RECT[3] - DECK_RECT[1],
                           fc="#F5F5F4", ec="#A8A29E", lw=0.9, hatch="..", zorder=2))
    # Piscina
    ax.add_patch(Rectangle((POOL_RECT[0], POOL_RECT[1]),
                           POOL_RECT[2] - POOL_RECT[0], POOL_RECT[3] - POOL_RECT[1],
                           fc="#38BDF8", ec="#0369A1", lw=1.6, alpha=0.82, zorder=4))
    # Prainha rasa
    ax.add_patch(Rectangle((POOL_PRAINHA[0], POOL_PRAINHA[1]),
                           POOL_PRAINHA[2] - POOL_PRAINHA[0], POOL_PRAINHA[3] - POOL_PRAINHA[1],
                           fc="#7DD3FC", ec="#0284C7", lw=1.1, ls="--", alpha=0.90, zorder=5))
    # Pergolado sobre prainha
    ax.add_patch(Rectangle((PERGOLA_RECT[0], PERGOLA_RECT[1]),
                           PERGOLA_RECT[2] - PERGOLA_RECT[0], PERGOLA_RECT[3] - PERGOLA_RECT[1],
                           fc="none", ec="#92400E", lw=1.1, ls="-.", hatch="||", alpha=0.65, zorder=12))


# =============================================================================
# PRANCHA 01 — IMPLANTAÇÃO NO LOTE (20x40m), DRENAGEM E MICROCLIMA ARBÓREO
# =============================================================================
def gerar_prancha_01():
    fig, (ax, ax_info) = plt.subplots(1, 2, figsize=(16.5, 11.7), dpi=300,
                                      gridspec_kw={"width_ratios": [1.55, 1.0]},
                                      facecolor="#FFFFFF")

    # Fundo gramado/terreno natural permeável
    ax.add_patch(Rectangle((0, 0), LOT_W, LOT_H, fc="#ECFDF5", ec="#0F172A", lw=2.2, zorder=0))

    # Calçada + Rua ao Sul
    ax.add_patch(Rectangle((-2.5, -4.5), LOT_W + 5.0, 2.8, fc="#E2E8F0", ec="#64748B", lw=1.0, zorder=0))
    ax.add_patch(Rectangle((-2.5, -1.7), LOT_W + 5.0, 1.7, fc="#F8FAFC", ec="#94A3B8", lw=0.8, zorder=0))
    ax.text(LOT_W / 2, -3.1, "RUA DE ACESSO — TESTADA SUL (20,00 m)", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#334155")
    ax.text(LOT_W / 2, -0.85, "CALÇADA PERMEÁVEL + MURO COM COBOGÓS / GRADIL VENTILADO", ha="center", va="center",
            fontsize=7.2, fontweight="bold", color="#0F766E")

    # Acessos em piso drenante frontal (garagem + passarela pedestres)
    ax.add_patch(Rectangle((1.65, 0.0), 5.45, 6.0, fc="#E7E5E4", ec="#78716C", lw=0.8, hatch="..", zorder=1))
    ax.text(4.35, 3.0, "ACESSO VEÍCULOS\nPISO DRENANTE\n(CAIMENTO 2% SUL)", ha="center", va="center", fontsize=6.5, color="#44403C", fontweight="bold", zorder=3)
    ax.add_patch(Rectangle((8.50, 0.0), 2.40, 6.0, fc="#F5F5F4", ec="#78716C", lw=0.8, zorder=1))
    ax.text(9.70, 3.0, "PASSARELA\nPEDESTRES\n+4 DEGRAUS\n(0,00 -> +0,70)", ha="center", va="center", fontsize=6.2, color="#44403C", fontweight="bold", zorder=3)

    # Dreno Francês Perimetral + Cisterna 15.000 L + Jardim de Chuva (Biovaleta)
    ax.plot([0.55, 0.55, 19.45, 19.45], [5.5, 39.2, 39.2, 5.5], color="#0284C7", lw=1.4, ls="--", zorder=3)
    ax.add_patch(Rectangle((CISTERNA_RECT[0], CISTERNA_RECT[1]),
                           CISTERNA_RECT[2] - CISTERNA_RECT[0], CISTERNA_RECT[3] - CISTERNA_RECT[1],
                           fc="#BAE6FD", ec="#0369A1", lw=1.3, ls="--", zorder=4))
    ax.text(3.05, 32.1, "CISTERNA CHUVA\n15.000 L (SUBT.)\nReuso Jardim", ha="center", va="center",
            fontsize=6.3, fontweight="bold", color="#0C4A6E", zorder=6)

    # Jardim de Chuva (Biovaleta) no canto NE
    ax.add_patch(Polygon([(16.0, 38.8), (19.3, 38.8), (19.3, 35.0), (17.2, 35.8)],
                         closed=True, fc="#A7F3D0", ec="#059669", lw=1.2, ls=":", zorder=2))
    ax.text(17.9, 37.3, "JARDIM DE\nCHUVA\n(Biovaleta)", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#065F46", zorder=4)

    # Espaço Redário / Convivência Sombreada sob o Bosque Norte
    ax.add_patch(Circle((11.2, 33.8), 2.0, fc="#FEF9C3", ec="#CA8A04", lw=0.9, ls="--", alpha=0.65, zorder=2))
    ax.text(11.2, 33.8, "REDÁRIO / ESTAR\nSOB COPAS ALTAS", ha="center", va="center", fontsize=6.0, fontweight="bold", color="#854D0E", zorder=4)

    # Ambientes e Cobertura simplificada
    for r in ROOMS:
        ax.add_patch(Rectangle((r.x0, r.y0), r.width, r.depth, fc=ZONE_COLORS[r.zone], ec="#94A3B8", lw=0.5, zorder=2))
    draw_pool_and_deck(ax)
    draw_walls_mpl(ax, lw_scale=0.8)
    draw_openings_mpl(ax, show_tags=False)

    # Projeção dos beirais amplos (tracejado magenta)
    ax.add_patch(Rectangle((0.50, 4.40), 19.10, 20.40, fc="none", ec="#9333EA", lw=1.2, ls="--", zorder=11))
    ax.add_patch(Rectangle((0.60, 23.40), 6.30, 6.40, fc="none", ec="#9333EA", lw=1.0, ls="--", zorder=11))

    # Textos sintetizados dos blocos
    blk_labels = [
        (4.30, 9.00, "GARAGEM (2 SUVs)\nEscudo Oeste"),
        (4.30, 15.80, "SERVIÇOS + COZINHA\nParede Dupla Oeste"),
        (10.10, 13.60, "SALA INTEGRADA\nPé-Direito 4,40m\n+ Lanternim Chaminé"),
        (7.30, 21.10, "VARANDA GOURMET SOMBREADA (39,4 m²)"),
        (15.70, 8.20, "HOME OFFICE"),
        (16.20, 14.00, "ALA ÍNTIMA LESTE\nQ1 + Banho + Q2"),
        (15.70, 21.50, "SUÍTE MASTER\n(Brisa N + Sol Manhã)"),
        (3.20, 27.60, "SAUNA\n+ DUCHA"),
        (11.20, 27.00, "PISCINA BIOCLIMÁTICA\n8,50 x 4,00 m"),
    ]
    for lx, ly, txt in blk_labels:
        ax.text(lx, ly, txt, ha="center", va="center", fontsize=6.6, fontweight="bold", color="#0F172A",
                zorder=14, bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#CBD5E1", lw=0.5, alpha=0.88))

    # Árvores estratégicas
    tree_styles = {
        "barreira_oeste": ("#15803D", "#14532D", 0.55),
        "copa_alta_nw": ("#16A34A", "#14532D", 0.45),
        "copa_alta_norte": ("#22C55E", "#166534", 0.42),
        "pomar": ("#84CC16", "#3F6212", 0.48),
        "jardim_sul": ("#4ADE80", "#166534", 0.42),
    }
    for tx, ty, tr, cat, esp in TREES:
        fc, ec, alp = tree_styles[cat]
        ax.add_patch(Circle((tx, ty), tr, fc=fc, ec=ec, lw=1.1, alpha=alp, zorder=13))
        ax.add_patch(Circle((tx, ty), 0.18, fc="#78350F", ec="#451A03", lw=0.6, zorder=14))
        short_name = esp.split("(")[0].strip()
        ax.text(tx, ty, short_name, ha="center", va="center", fontsize=5.2, fontweight="bold",
                color="#052E16", zorder=15, bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none", alpha=0.68))

    # Setas de Ventos Predominantes (N / NW -> entrando pelo bosque -> piscina -> sala -> jardim Sul)
    wind_paths = [
        ((5.5, 39.2), (9.5, 29.8)),
        ((11.5, 39.2), (11.2, 29.5)),
        ((10.1, 24.5), (10.1, 18.8)),
        ((10.1, 8.2), (10.1, 1.0)),
        ((15.8, 30.8), (15.8, 24.0)),
    ]
    for (x0, y0), (x1, y1) in wind_paths:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.65", color="#0284C7", lw=2.2, alpha=0.85),
                    zorder=16)
    ax.text(9.0, 39.5, "VENTOS PREDOMINANTES N / NW (Resfriados pelo Bosque + Piscina)",
            ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#0369A1")

    # Indicação Sol da Tarde (Oeste - crítico!) e Sol da Manhã (Leste)
    for y_sol in (11.0, 18.0, 26.0):
        ax.annotate("", xy=(-0.15, y_sol), xytext=(-2.0, y_sol),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.4,head_length=0.55", color="#DC2626", lw=2.0), zorder=16)
    ax.text(-2.65, 18.5, "SOL DA TARDE (OESTE) · 14h–18h | CRÍTICO\nBloqueado por Árvores + Parede Dupla 30cm",
            ha="center", va="center", rotation=90, fontsize=7.2, fontweight="bold", color="#B91C1C")

    for y_sol in (11.0, 18.0):
        ax.annotate("", xy=(19.9, y_sol), xytext=(22.0, y_sol),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.4,head_length=0.55", color="#D97706", lw=1.8), zorder=16)
    ax.text(21.1, 14.5, "SOL DA MANHÃ (LESTE)\n06h–10h | AMENO (Quartos)",
            ha="center", va="center", rotation=90, fontsize=7.3, fontweight="bold", color="#B45309")

    # Cotas Gerais do Lote
    draw_dim_h(ax, 0.0, 20.0, 41.2, "TESTADA / LARGURA LOTE: 20,00 m", fs=8.0)
    draw_dim_v(ax, 0.0, 40.0, 22.8, "PROFUNDIDADE DO LOTE: 40,00 m (800,00 m²)", fs=8.0)
    draw_dim_v(ax, 0.0, 6.0, -0.8, "Recuo 6,00 m", fs=6.8)
    draw_dim_v(ax, 22.8, 40.0, -0.8, "Quintal Norte 17,20 m", fs=6.8)

    draw_north_arrow(ax, 18.0, 1.8, r=1.0)
    ax.set_xlim(-3.9, 24.4)
    ax.set_ylim(-5.0, 42.8)
    ax.set_aspect("equal")
    ax.axis("off")

    # Painel Lateral Direito — Carimbo ABNT + Legenda + Terraplenagem/Arborização
    ax_info.set_xlim(0, 10)
    ax_info.set_ylim(0, 16)
    ax_info.axis("off")

    # Cabeçalho da Prancha
    ax_info.add_patch(Rectangle((0.2, 13.6), 9.6, 2.2, fc="#0F172A", ec="#0F172A", lw=1.2))
    ax_info.text(0.55, 15.25, "PRANCHA 01 / 04 — IMPLANTAÇÃO, DRENAGEM & MICROCLIMA",
                 fontsize=10.5, fontweight="bold", color="white")
    ax_info.text(0.55, 14.65, "RESIDÊNCIA BIOCLIMÁTICA MODERNA 'BRISA AMAZÔNICA'",
                 fontsize=9.2, fontweight="bold", color="#38BDF8")
    ax_info.text(0.55, 14.05, "Campo Novo de Rondônia - RO · 10°35'49\" S · ZB8 (NBR 15220-3) · Escala Ref. 1:100",
                 fontsize=7.8, color="#CBD5E1")

    summary = compute_area_summary()
    cards = [
        ("1. QUADRO URBANÍSTICO E DE PERMEABILIDADE", 10.6, 2.8, [
            f"• Dimensões do Terreno: 20,00 m × 40,00 m = {summary['area_terreno_m2']:.2f} m²",
            f"• Área Construída / Coberta Total: {summary['area_construida_total_m2']:.2f} m² (TO = {summary['taxa_ocupacao_pct']}%)",
            f"  - Corpo Principal Fechado: {summary['area_fechada_principal_m2']:.2f} m² | Anexo Sauna: {summary['area_fechada_anexo_sauna_m2']:.2f} m²",
            f"  - Garagem (2 SUVs) + Varandas Sombreadas: {summary['area_coberta_aberta_m2']:.2f} m²",
            f"• Piscina Bioclimática + Prainha: {summary['area_piscina_m2']:.2f} m²",
            f"• Área Permeável (Verde + Pisos Drenantes): {summary['area_permeavel_verde_drenante_m2']:.2f} m² ({summary['taxa_permeabilidade_pct']}%)",
        ]),
        ("2. ENGENHARIA DO TERRENO E DRENAGEM AMAZÔNICA", 7.3, 3.0, [
            "• Terraplenagem Alinhada: platô drenado (+0,10 m) com caimento periférico",
            "  de 1,5% a 2,0% afastando águas pluviais das fundações.",
            "• Piso da Casa Elevado (+0,70 m): vazio sanitário ventilado (60 cm) sob",
            "  toda a laje — zero umidade ascendente e resfriamento por baixo.",
            "• Drenagem Pesada (chuvas 280+ mm/mês): dreno francês perimetral +",
            "  calhas superdimensionadas -> Cisterna 15.000 L + Jardim de Chuva (NE).",
            "• Muro Frontal Permeável: faixas de cobogó/gradil para saída do vento.",
        ]),
        ("3. ESTRATÉGIA ARBÓREA DE MICROCLIMA (QUINTAL GRANDE)", 3.7, 3.3, [
            "• Barreira Densa Oeste/Noroeste (Oiti, Clúsia, Palmeira Areca):",
            "  intercepta o sol baixo das 15h–18h antes de atingir paredes e piscina.",
            "• Túnel de Brisa Norte (Oiti, Ipê-Amarelo/Roxo, Pau-Mulato):",
            "  árvores de FUSTE LIMPO e copa alta (>3,5 m) — sombreiam o solo",
            "  baixando o ar em 3–5 °C SEM bloquear o vento de 0,5 m a 3,0 m!",
            "• Pomar Regional (Leste/Norte): pitanga, acerola, limão, cupuaçu/manga.",
            "• Deck em Piso Atérmico Drenante Claro + Pergolado sobre a Prainha",
            "  (impede superaquecimento da água da piscina e reflexo térmico).",
        ]),
        ("4. LEGENDA VISUAL", 0.3, 3.1, [
            "■ Vermelho c/ tracejado branco: Parede Dupla Ventilada Oeste (0,30 m)",
            "■ Cinza escuro / médio: Alvenaria CCA 15 cm clara (SRI ≥ 85) / Interna",
            "■ Laranja hachurado: Cobogó estrutural ventilado (Garagem Oeste)",
            "--- Tracejado roxo: Projeção dos beirais amplos (1,60 m a 2,00 m)",
            "→ Setas azuis: Corredor de ventilação cruzada N/NW -> Sul",
            "--- Tracejado azul: Dreno francês perimetral e cisterna 15.000 L",
        ]),
    ]
    for title, y0, h, lines in cards:
        ax_info.add_patch(Rectangle((0.2, y0), 9.6, h, fc="#F8FAFC", ec="#CBD5E1", lw=0.9))
        ax_info.add_patch(Rectangle((0.2, y0 + h - 0.45), 9.6, 0.45, fc="#E2E8F0", ec="#CBD5E1", lw=0.8))
        ax_info.text(0.45, y0 + h - 0.23, title, fontsize=8.3, fontweight="bold", color="#0F172A", va="center")
        yy = y0 + h - 0.72
        for ln in lines:
            ax_info.text(0.45, yy, ln, fontsize=7.4, color="#1E293B", va="top")
            yy -= 0.35

    plt.tight_layout(pad=0.6)
    p_png = OUT_PRANCHAS / "PRANCHA_01_IMPLANTACAO_MICROCLIMA.png"
    p_svg = OUT_PRANCHAS / "PRANCHA_01_IMPLANTACAO_MICROCLIMA.svg"
    fig.savefig(p_png, dpi=300, bbox_inches="tight")
    fig.savefig(p_svg, bbox_inches="tight")
    plt.close(fig)
    return p_png


# =============================================================================
# PRANCHA 02 — PLANTA BAIXA ARQUITETÔNICA COTADA E MOBILIADA (ESCALA 1:50)
# =============================================================================
def gerar_prancha_02():
    fig, (ax, ax_tbl) = plt.subplots(1, 2, figsize=(16.5, 11.7), dpi=300,
                                     gridspec_kw={"width_ratios": [1.58, 1.0]},
                                     facecolor="#FFFFFF")

    # Fundo suave do trecho edificado do lote
    ax.add_patch(Rectangle((0, 4.0), LOT_W, 27.5, fc="#F0FDF4", ec="#94A3B8", lw=1.0, ls=":", zorder=0))

    # Preenchimento dos ambientes
    for r in ROOMS:
        ax.add_patch(Rectangle((r.x0, r.y0), r.width, r.depth, fc=ZONE_COLORS[r.zone], ec="#CBD5E1", lw=0.5, zorder=1))

    draw_pool_and_deck(ax)
    draw_furniture_mpl(ax)
    draw_walls_mpl(ax, lw_scale=1.15)
    draw_openings_mpl(ax, show_tags=True)

    # Degraus de acesso frontal (Sul: 0,00 -> +0,70 m, 4 degraus de 17,5 cm)
    for i in range(4):
        yy = 4.85 + i * 0.28
        ax.add_patch(Rectangle((8.60, yy), 2.70, 0.28, fc="#E2E8F0", ec="#475569", lw=0.7, zorder=4))
    ax.text(11.45, 5.42, "4 degraus\n+0,00→+0,70", ha="left", va="center", fontsize=5.4, fontweight="bold", color="#334155")

    # Rótulos limpos de cada ambiente (código, nome, área e nível)
    custom_pos = {
        "G01": (4.30, 9.10),
        "S01": (3.05, 13.80),
        "S02": (5.80, 12.90),
        "S03": (5.80, 14.70),
        "S04": (2.30, 17.50),
        "C01": (5.10, 17.40),
        "V01": (10.10, 6.90),
        "A01": (10.10, 13.60),
        "V02": (7.40, 21.85),
        "I01": (15.60, 8.65),
        "I02": (13.72, 13.80),
        "I03": (16.30, 11.40),
        "I04": (16.30, 13.80),
        "I05": (16.30, 16.20),
        "I06": (14.40, 18.80),
        "I07": (17.00, 18.80),
        "I08": (15.70, 22.65),
        "V03": (15.70, 24.10),
        "L01": (2.90, 25.25),
        "L02": (5.10, 25.20),
        "L03": (3.25, 27.35),
        "L04": (5.40, 27.70),
    }
    for r in ROOMS:
        cx, cy = custom_pos.get(r.code, r.center)
        rot = 90 if r.code in ("S04", "I02") else 0
        short = r.name.split("\n")[0]
        if r.code == "A01":
            txt = f"SALA ESTAR / JANTAR\n{r.gross_area:.1f} m² | Nív. {r.level}\nPD 4,40m + Lanternim"
        elif r.code == "V02":
            txt = f"VARANDA GOURMET & LOUNGE ({r.gross_area:.1f} m² | Nív. {r.level})"
        elif r.code == "I02":
            txt = f"CIRCULAÇÃO ({r.gross_area:.1f} m²)"
        elif r.code == "S04":
            txt = f"DEP. TÉCNICO\nSolar/ERV ({r.gross_area:.1f}m²)"
        else:
            txt = f"{short}\n{r.gross_area:.1f} m² | {r.level}"
        ax.text(cx, cy, txt, ha="center", va="center", rotation=rot,
                fontsize=5.8 if r.code not in ("A01", "V02") else 6.4,
                fontweight="bold", color="#0F172A", zorder=13,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#CBD5E1", lw=0.45, alpha=0.86))

    ax.text(11.1, 27.0, "PISCINA BIOCLIMÁTICA\n8,50 × 4,00 m (34,0 m²)", ha="center", va="center",
            fontsize=7.2, fontweight="bold", color="#0C4A6E", zorder=12,
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#0284C7", lw=0.7, alpha=0.88))
    ax.text(15.2, 28.4, "PRAINHA SOB\nPERGOLADO", ha="center", va="center",
            fontsize=5.6, fontweight="bold", color="#78350F", zorder=13,
            bbox=dict(boxstyle="round,pad=0.10", fc="#FEF3C7", ec="#D97706", lw=0.5, alpha=0.9))

    # Passagem ventilada desacoplada entre Casa e Bloco Sauna
    ax.text(4.0, 23.50, "PASSAGEM ABERTA VENTILADA (1,40 m) — ISOLAMENTO TÉRMICO DA SAUNA",
            ha="center", va="center", fontsize=5.5, fontweight="bold", color="#B91C1C", zorder=13,
            bbox=dict(boxstyle="round,pad=0.10", fc="#FEF2F2", ec="#FCA5A5", lw=0.5))

    # Setas sutis de Ventilação Cruzada Interna
    for (x0, y0), (x1, y1) in [((10.1, 23.8), (10.1, 18.8)), ((10.1, 12.2), (10.1, 7.0)),
                               ((15.7, 24.4), (15.7, 21.8)), ((18.8, 11.4), (13.6, 11.4)), ((18.8, 16.2), (13.6, 16.2))]:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.45", color="#0EA5E9", lw=1.6, alpha=0.72), zorder=12)

    # Eixos de Corte A-A' e B-B'
    ax.plot([10.10, 10.10], [3.95, 30.8], color="#D97706", lw=1.4, ls="-.", zorder=16)
    ax.text(10.10, 3.85, "CORTE A", ha="center", va="top", fontsize=7.5, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.15", fc="#FEF3C7", ec="#D97706"))
    ax.text(10.10, 30.95, "CORTE A'", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.15", fc="#FEF3C7", ec="#D97706"))

    ax.plot([0.2, 19.8], [16.50, 16.50], color="#D97706", lw=1.4, ls="-.", zorder=16)
    ax.text(0.1, 16.50, "B", ha="right", va="center", fontsize=8.0, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.16", fc="#FEF3C7", ec="#D97706"))
    ax.text(19.9, 16.50, "B'", ha="left", va="center", fontsize=8.0, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.16", fc="#FEF3C7", ec="#D97706"))

    # Cotas Externas de Precisão
    draw_dim_h(ax, 1.50, 7.10, 5.20, "5,60 m", fs=7.0)
    draw_dim_h(ax, 7.10, 13.10, 5.20, "6,00 m", fs=7.0)
    draw_dim_h(ax, 13.10, 18.30, 5.20, "5,20 m", fs=7.0)
    draw_dim_h(ax, 1.50, 18.30, 4.30, "LARGURA EDIFICADA TOTAL: 16,80 m", fs=7.4)
    draw_dim_h(ax, 7.80, 16.30, 30.55, "PISCINA 8,50 m", fs=7.0)

    draw_dim_v(ax, 6.00, 12.00, 0.55, "6,00", fs=6.6)
    draw_dim_v(ax, 12.00, 15.60, 0.55, "3,60", fs=6.6)
    draw_dim_v(ax, 15.60, 19.40, 0.55, "3,80", fs=6.6)
    draw_dim_v(ax, 19.40, 22.80, 0.55, "3,40", fs=6.6)
    draw_dim_v(ax, 24.20, 29.20, 0.55, "5,00", fs=6.6)

    draw_dim_v(ax, 6.60, 9.80, 19.05, "3,20", fs=6.6)
    draw_dim_v(ax, 9.80, 13.00, 19.05, "3,20", fs=6.6)
    draw_dim_v(ax, 13.00, 14.60, 19.05, "1,60", fs=6.6)
    draw_dim_v(ax, 14.60, 17.80, 19.05, "3,20", fs=6.6)
    draw_dim_v(ax, 17.80, 19.80, 19.05, "2,00", fs=6.6)
    draw_dim_v(ax, 19.80, 23.40, 19.05, "3,60", fs=6.6)

    draw_north_arrow(ax, 18.4, 29.8, r=0.85)
    ax.set_xlim(-0.8, 20.8)
    ax.set_ylim(3.2, 31.8)
    ax.set_aspect("equal")
    ax.axis("off")

    # Painel Direito: Carimbo + Quadro de Áreas + Quadro de Esquadrias
    ax_tbl.set_xlim(0, 10)
    ax_tbl.set_ylim(0, 16)
    ax_tbl.axis("off")

    ax_tbl.add_patch(Rectangle((0.15, 13.9), 9.7, 1.95, fc="#0F172A", ec="#0F172A"))
    ax_tbl.text(0.45, 15.35, "PRANCHA 02 / 04 — PLANTA BAIXA ARQUITETÔNICA COTADA",
                fontsize=10.2, fontweight="bold", color="white")
    ax_tbl.text(0.45, 14.80, "RESIDÊNCIA 'BRISA AMAZÔNICA' · LAYOUT MOBILIADO & ESQUADRIAS",
                fontsize=8.6, fontweight="bold", color="#38BDF8")
    ax_tbl.text(0.45, 14.22, "Escala Ref. 1:50 · Cotas em Metros · Nível Base +0,70 m (Piso Elevado Ventilado)",
                fontsize=7.5, color="#CBD5E1")

    # Quadro de Áreas
    ax_tbl.add_patch(Rectangle((0.15, 7.6), 9.7, 6.1, fc="#F8FAFC", ec="#CBD5E1", lw=0.9))
    ax_tbl.add_patch(Rectangle((0.15, 13.25), 9.7, 0.45, fc="#E2E8F0", ec="#CBD5E1"))
    ax_tbl.text(0.40, 13.47, "QUADRO DE AMBIENTES E ÁREAS", fontsize=8.2, fontweight="bold", color="#0F172A", va="center")

    yy = 13.00
    col_x = [0.35, 1.10, 5.95, 7.65, 8.85]
    headers = ["Cód.", "Ambiente", "Dim. (m)", "Área", "PD"]
    for hx, htxt in zip(col_x, headers):
        ax_tbl.text(hx, yy, htxt, fontsize=6.8, fontweight="bold", color="#334155", va="top")
    yy -= 0.27
    ax_tbl.plot([0.25, 9.75], [yy + 0.06, yy + 0.06], color="#94A3B8", lw=0.6)
    for r in ROOMS:
        nm = r.name.replace("\n", " ")
        if len(nm) > 33:
            nm = nm[:32] + "…"
        vals = [r.code, nm, f"{r.width:.2f}×{r.depth:.2f}", f"{r.gross_area:.1f}m²", f"{r.ceiling_h:.1f}m"]
        for hx, val in zip(col_x, vals):
            ax_tbl.text(hx, yy, val, fontsize=6.2, color="#0F172A", va="top")
        yy -= 0.235

    # Quadro de Esquadrias Principais
    ax_tbl.add_patch(Rectangle((0.15, 0.25), 9.7, 7.15, fc="#F8FAFC", ec="#CBD5E1", lw=0.9))
    ax_tbl.add_patch(Rectangle((0.15, 6.95), 9.7, 0.45, fc="#E2E8F0", ec="#CBD5E1"))
    ax_tbl.text(0.40, 7.17, "QUADRO RESUMO DE ESQUADRIAS BIOCLIMÁTICAS (VIDRO FS ≤ 0,35 + TELA)",
                fontsize=7.6, fontweight="bold", color="#0F172A", va="center")

    esq_rows = [
        ("P1", "1,40×2,50", "Pivotante madeira certificada + vedação hermética"),
        ("P2", "3,00×2,50", "Correr 3 fls Sul Sala + vidro controle solar + tela"),
        ("P3", "5,20×2,60", "Correr 4 fls embutidas Sala<->Varanda (80% vão livre)"),
        ("P4", "3,00×1,40", "Passa-pratos Gourmet Cozinha<->Varanda (peit. 1,00m)"),
        ("P5", "2,80×2,40", "Porta-balcão Suíte Master Norte (veneziana + tela)"),
        ("P12", "0,90×2,20", "Porta acústica Home Office (dupla vedação)"),
        ("P13", "1,20×2,40", "Painel ripado vazado correr Sala<->Circulação"),
        ("P14/16", "0,85×2,20", "Portas Quartos 01/02 c/ bandeira superior ventilada"),
        ("P22", "0,80×2,10", "Porta vidro temperado isolado Sauna -> Ducha Fria"),
        ("J1/J2", "2,80 / 1,80", "Home Office Sul/Leste (brise anti-ofuscamento + tela)"),
        ("J3/5/7", "2,00×1,50", "Quartos + Suíte Leste (veneziana + vidro FS≤0,35 + tela)"),
        ("J4/6/8", "1,00–1,20", "Maxim-ar Banhos/Lavanderia c/ tela inox anti-inseto"),
        ("J9", "1,50×1,40", "Visor vidro temperado duplo Sauna -> Piscina"),
        ("CL1", "9,60×0,85", "Clerestório/Lanternim motorizado (Efeito Chaminé)"),
    ]
    yy = 6.72
    ax_tbl.text(0.35, yy, "Tag", fontsize=6.7, fontweight="bold", color="#334155", va="top")
    ax_tbl.text(1.25, yy, "L×H (m)", fontsize=6.7, fontweight="bold", color="#334155", va="top")
    ax_tbl.text(2.65, yy, "Especificação Técnica Bioclimática", fontsize=6.7, fontweight="bold", color="#334155", va="top")
    yy -= 0.28
    for tag, dim, spec in esq_rows:
        ax_tbl.text(0.35, yy, tag, fontsize=6.3, fontweight="bold", color="#0369A1", va="top")
        ax_tbl.text(1.25, yy, dim, fontsize=6.2, color="#0F172A", va="top")
        ax_tbl.text(2.65, yy, spec, fontsize=6.1, color="#1E293B", va="top")
        yy -= 0.36

    # Nota de Parede Dupla no rodapé da tabela
    ax_tbl.add_patch(Rectangle((0.30, 0.42), 9.40, 0.85, fc="#FEF2F2", ec="#FCA5A5", lw=0.8))
    ax_tbl.text(0.50, 1.08, "DESTAQUE CONSTRUTIVO — PAREDE DUPLA VENTILADA OESTE (VERMELHO):",
                fontsize=6.8, fontweight="bold", color="#991B1B", va="top")
    ax_tbl.text(0.50, 0.78, "Placa cimentícia/brise externo + câmara de ar ventilada 7 cm c/ barreira radiante + Bloco CCA 15 cm.\nRedução comprovada de 83,7% no fluxo térmico da tarde (ABNT NBR 15220-2).",
                fontsize=6.2, color="#7F1D1D", va="top")

    plt.tight_layout(pad=0.6)
    p_png = OUT_PRANCHAS / "PRANCHA_02_PLANTA_BAIXA_COTADA.png"
    p_svg = OUT_PRANCHAS / "PRANCHA_02_PLANTA_BAIXA_COTADA.svg"
    fig.savefig(p_png, dpi=300, bbox_inches="tight")
    fig.savefig(p_svg, bbox_inches="tight")
    plt.close(fig)
    return p_png


# =============================================================================
# PRANCHA 03 — PLANTA DE COBERTURA DUPLA, USINA SOLAR (9,9 kWp) & VENTILAÇÃO
# =============================================================================
def gerar_prancha_03():
    fig, (ax, ax_info) = plt.subplots(1, 2, figsize=(16.5, 11.7), dpi=300,
                                      gridspec_kw={"width_ratios": [1.55, 1.0]},
                                      facecolor="#FFFFFF")

    ax.add_patch(Rectangle((0, 3.0), LOT_W, 29.0, fc="#F0FDF4", ec="#94A3B8", lw=1.0, ls=":", zorder=0))

    # Projeção sutil das paredes sob o telhado (tracejado cinza)
    for r in ROOMS:
        ax.add_patch(Rectangle((r.x0, r.y0), r.width, r.depth, fc="none", ec="#94A3B8", lw=0.5, ls=":", zorder=1))
    draw_pool_and_deck(ax)

    # Cobertura Bloco Oeste (caimento 10% para Oeste -> calha reforçada Oeste)
    ax.add_patch(Rectangle((0.50, 4.40), 6.75, 20.20, fc="#F8FAFC", ec="#1E293B", lw=1.6, zorder=3))
    # Cobertura Bloco Leste (caimento 10% para Leste -> calha reforçada Leste)
    ax.add_patch(Rectangle((12.95, 4.80), 6.65, 20.60, fc="#F8FAFC", ec="#1E293B", lw=1.6, zorder=3))
    # Cobertura Elevada Central (Sala Pé-Direito 4,40m) + Lanternim Efeito Chaminé!
    ax.add_patch(Rectangle((7.25, 4.40), 5.70, 20.20, fc="#EFF6FF", ec="#0369A1", lw=1.8, zorder=4))
    # Lanternim / Monitor Roof central elevado (eixo x=8.50..11.70, y=8.20..19.20)
    ax.add_patch(Rectangle((8.50, 8.20), 3.20, 11.00, fc="#DBEAFE", ec="#1D4ED8", lw=2.0, zorder=6))
    ax.plot([10.10, 10.10], [8.20, 19.20], color="#1E40AF", lw=2.2, zorder=7)
    ax.text(10.10, 13.70, "LANTERNIM / SHED VENTILADO\n(+5,80 m a +6,50 m)\nSAÍDA EFEITO CHAMINÉ\n(19,4 ACH Vento Zero!)",
            ha="center", va="center", fontsize=6.6, fontweight="bold", color="#1E3A8A", zorder=10,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#2563EB", lw=0.8, alpha=0.92))

    # Cobertura Bloco Anexo Sauna Oeste (independente)
    ax.add_patch(Rectangle((0.60, 23.40), 6.30, 6.40, fc="#F8FAFC", ec="#1E293B", lw=1.5, zorder=3))
    ax.text(3.75, 26.60, "COBERTURA ANEXO SAUNA\nTelha PIR 50mm Branca\nCaimento 10% Oeste",
            ha="center", va="center", fontsize=6.2, fontweight="bold", color="#334155", zorder=8)

    # Setas de Caimento das Águas (Telhado Duplo PIR 50mm Branca)
    for (x0, y0), (x1, y1), txt in [
        ((6.4, 7.0), (1.4, 7.0), "i = 10% (Oeste)"),
        ((13.6, 10.0), (18.8, 10.0), "i = 10% (Leste)"),
        ((13.6, 17.5), (18.8, 17.5), "i = 10% (Leste)"),
        ((6.1, 24.4), (1.3, 24.4), "i = 10%"),
    ]:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#0F766E", lw=1.6), zorder=8)
        ax.text((x0 + x1) / 2, y0 + 0.35, txt, ha="center", va="bottom", fontsize=6.2, fontweight="bold", color="#0F766E", zorder=9)

    # 18 Painéis Solares Fotovoltaicos (550 Wp × 18 = 9,9 kWp) elevados 20 cm sobre o telhado (2º guarda-sol!)
    for ry in (9.0, 12.6, 16.2):
        for ci in range(4):
            px0 = 1.40 + ci * 1.35
            ax.add_patch(Rectangle((px0, ry), 1.15, 2.30, fc="#1E3A8A", ec="#93C5FD", lw=0.8, alpha=0.88, zorder=8))
    for ry in (11.5, 15.1, 18.7):
        for ci in range(2):
            px0 = 14.30 + ci * 1.40
            ax.add_patch(Rectangle((px0, ry), 1.15, 2.30, fc="#1E3A8A", ec="#93C5FD", lw=0.8, alpha=0.88, zorder=8))
    ax.text(4.0, 21.0, "USINA FOTOVOLTAICA 9,9 kWp\n18 Módulos 550Wp elevados 20cm\n(Energia Limpa + Sombra Extra!)",
            ha="center", va="center", fontsize=6.4, fontweight="bold", color="#1E3A8A", zorder=11,
            bbox=dict(boxstyle="round,pad=0.16", fc="#EFF6FF", ec="#3B82F6", lw=0.8))

    # Calhas superdimensionadas + Descidas pluviais (azul forte)
    for gx, gy0, gy1 in [(0.50, 4.40, 24.60), (19.60, 4.80, 25.40), (0.60, 23.40, 29.80)]:
        ax.plot([gx, gx], [gy0, gy1], color="#0284C7", lw=3.2, zorder=9)
    # Descidas pluviais (círculos) + tubulação até cisterna 15.000L
    for dx, dy in [(0.50, 6.0), (0.50, 15.0), (0.50, 24.2), (0.60, 29.5), (19.60, 6.0), (19.60, 15.5), (19.60, 24.8)]:
        ax.add_patch(Circle((dx, dy), 0.25, fc="#0284C7", ec="white", lw=0.8, zorder=10))
    ax.add_patch(Rectangle((CISTERNA_RECT[0], CISTERNA_RECT[1]), 2.50, 3.00, fc="#BAE6FD", ec="#0369A1", lw=1.2, ls="--", zorder=5))
    ax.text(3.05, 32.1, "CISTERNA\n15.000 L", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#0C4A6E", zorder=8)
    ax.annotate("", xy=(1.8, 31.5), xytext=(0.50, 24.5),
                arrowprops=dict(arrowstyle="-|>", color="#0284C7", lw=1.5, ls="--"), zorder=9)

    # Cotas de Beirais
    draw_dim_h(ax, 0.50, 19.60, 3.60, "PROJEÇÃO TOTAL COBERTURA: 19,10 m (Beiral O=1,00m | Beiral L=1,40m)", fs=7.0)
    draw_dim_v(ax, 4.40, 6.00, 13.30, "Beiral Sul 1,60m", fs=6.2)
    draw_dim_v(ax, 22.80, 24.60, 10.50, "Beiral N 1,80m", fs=6.2)

    draw_north_arrow(ax, 18.0, 30.2, r=0.85)
    ax.set_xlim(-0.8, 21.0)
    ax.set_ylim(2.8, 33.8)
    ax.set_aspect("equal")
    ax.axis("off")

    # Painel Lateral Direito
    ax_info.set_xlim(0, 10)
    ax_info.set_ylim(0, 16)
    ax_info.axis("off")

    ax_info.add_patch(Rectangle((0.2, 13.7), 9.6, 2.1, fc="#0F172A", ec="#0F172A"))
    ax_info.text(0.50, 15.25, "PRANCHA 03 / 04 — COBERTURA DUPLA, SOLAR & VENTILAÇÃO",
                 fontsize=10.0, fontweight="bold", color="white")
    ax_info.text(0.50, 14.65, "SISTEMA 'TELHADO GUARDA-CHUVA' EM 4 CAMADAS ANTI-CALOR",
                 fontsize=8.6, fontweight="bold", color="#38BDF8")
    ax_info.text(0.50, 14.08, "U = 0,23 W/(m²·K) · Redução de 95,4% do calor solar vs. telhado comum RO",
                 fontsize=7.6, color="#CBD5E1")

    boxes = [
        ("CAMADA 1 — ESCUDO FOTOVOLTAICO ELEVADO (9,9 kWp)", 11.1, 2.35, [
            "• 18 módulos monocristalinos 550 Wp montados com 20 cm de afastamento",
            "  sobre a telha: geram ~1.250 kWh/mês em Campo Novo de RO (cobrindo",
            "  100% da casa + climatização híbrida + bomba da piscina + sauna!).",
            "• Efeito secundário: funcionam como 'segundo telhado', baixando em",
            "  5 a 8 °C a temperatura superficial da telha abaixo deles.",
        ]),
        ("CAMADA 2 — TELHA SANDUÍCHE PIR 50 mm BRANCA (SRI > 90)", 8.3, 2.55, [
            "• Núcleo em Poliisocianurato (PIR) 50 mm (λ = 0,022 W/m·K), superior",
            "  ao EPS e PU em resistência térmica, durabilidade e segurança contra fogo.",
            "• Pintura eletrostática branca de alta refletância (α ≤ 0,22): rebate",
            "  quase 80% da radiação equatorial antes mesmo da condução.",
            "• Calhas galvanizadas #22 superdimensionadas (280+ mm/mês de chuva).",
        ]),
        ("CAMADA 3 — ÁTICO HIPERVENTILADO + LANTERNIM CHAMINÉ", 5.4, 2.65, [
            "• Entrada contínua de ar fresco por TODOS os beirais (forro ripado",
            "  perfurado com tela inox malha fina contra insetos e morcegos).",
            "• Exaustão natural contínua pela cumeeira/lanternim central (+6,50 m):",
            "  expulsa o colchão de ar quente sob as telhas sem gasto de energia.",
            "• Janelas clerestório motorizadas no lanternim: abertas no Modo Passivo,",
            "  fechadas hermeticamente no Modo Blindado (dias de fumaça/queimadas).",
        ]),
        ("CAMADA 4 — BARREIRA RADIANTE + FORRO TERMOACÚSTICO", 2.9, 2.25, [
            "• Manta aluminizada dupla face de baixa emissividade (ε ≤ 0,05)",
            "  instalada com câmara de ar estagnada sob a cobertura.",
            "• Forro drywall/madeira certificada com manta de Lã de PET 50 mm",
            "  (reciclável, hidrofóbica, não cria mofo em umidade amazônica 90%).",
        ]),
        ("CÁLCULO DE RENOVAÇÃO DE AR NATURAL (SALA 306 m³)", 0.3, 2.35, [
            "• Com Vento ZERO (0 km/h — Efeito Chaminé puro): 1,65 m³/s = 19,4 ACH.",
            "• Com Brisa Leve típica de RO (6,5 km/h): 4,05 m³/s = 47,6 ACH.",
            "• Razão área de abertura sombreada / piso = 44,5% (NBR ZB8 exige ≥40%).",
            "• Resultado: conforto térmico natural sem sensação de abafamento!",
        ]),
    ]
    for title, y0, h, lines in boxes:
        ax_info.add_patch(Rectangle((0.2, y0), 9.6, h, fc="#F8FAFC", ec="#CBD5E1", lw=0.9))
        ax_info.add_patch(Rectangle((0.2, y0 + h - 0.42), 9.6, 0.42, fc="#E2E8F0", ec="#CBD5E1"))
        ax_info.text(0.45, y0 + h - 0.21, title, fontsize=7.9, fontweight="bold", color="#0F172A", va="center")
        yy = y0 + h - 0.65
        for ln in lines:
            ax_info.text(0.45, yy, ln, fontsize=7.25, color="#1E293B", va="top")
            yy -= 0.34

    plt.tight_layout(pad=0.6)
    p_png = OUT_PRANCHAS / "PRANCHA_03_COBERTURA_SOLAR_VENTILACAO.png"
    p_svg = OUT_PRANCHAS / "PRANCHA_03_COBERTURA_SOLAR_VENTILACAO.svg"
    fig.savefig(p_png, dpi=300, bbox_inches="tight")
    fig.savefig(p_svg, bbox_inches="tight")
    plt.close(fig)
    return p_png


# =============================================================================
# PRANCHA 04 — CORTES BIOCLIMÁTICOS A-A' (SUL->NORTE) E B-B' (OESTE->LESTE)
# =============================================================================
def gerar_prancha_04():
    fig, (axA, axB) = plt.subplots(2, 1, figsize=(16.5, 11.7), dpi=300, facecolor="#FFFFFF")

    # =========================================================================
    # CORTE A-A' (LONGITUDINAL SUL -> NORTE, eixo x = 10,10 m)
    # Eixo horizontal: Y de 2.0 m (Jardim Sul) até 38.0 m (Bosque Norte)
    # =========================================================================
    axA.add_patch(Rectangle((2.0, -1.6), 36.0, 1.7, fc="#D6D3D1", ec="none", zorder=0))  # Subsolo
    axA.plot([2.0, 38.0], [0.10, 0.10], color="#15803D", lw=2.2, zorder=2)               # Nível terreno drenado +0,10

    # VAZIO SANITÁRIO VENTILADO (0,10 -> 0,60 m) + LAJE ELEVADA (+0,60 -> +0,70 m)
    axA.add_patch(Rectangle((6.0, 0.10), 16.8, 0.50, fc="#E0F2FE", ec="#0284C7", lw=0.9, ls="--", zorder=2))
    # Pilares / Vigas Baldrames de fundação (palafita moderna)
    for px in (6.15, 7.80, 13.50, 19.40, 22.65):
        axA.add_patch(Rectangle((px - 0.15, -1.2), 0.30, 1.80, fc="#475569", ec="#1E293B", lw=0.8, zorder=3))
    # Laje Piso Elevado (+0,60 a +0,70 m)
    axA.add_patch(Rectangle((6.0, 0.55), 16.8, 0.18, fc="#334155", ec="#0F172A", lw=1.0, zorder=4))
    # Degraus frontais Sul
    for i in range(4):
        axA.add_patch(Rectangle((4.8 + i * 0.30, 0.10), 0.30, (i + 1) * 0.15, fc="#94A3B8", ec="#334155", lw=0.7, zorder=4))

    # Paredes cortadas na Sala (y=7.80 Sul e y=19.40 Norte, c/ grandes vãos até 3,30 m!)
    axA.add_patch(Rectangle((7.70, 3.30), 0.20, 1.80, fc="#1E293B", ec="#0F172A", zorder=5))   # Bandeira sobre P1/P2 Sul
    axA.add_patch(Rectangle((7.75, 0.73), 0.10, 2.57, fc="#BAE6FD", ec="#0284C7", lw=1.0, zorder=5))  # Porta correr Sul
    axA.add_patch(Rectangle((19.30, 3.30), 0.20, 1.80, fc="#1E293B", ec="#0F172A", zorder=5))  # Bandeira sobre P3 Norte
    axA.add_patch(Rectangle((19.35, 0.73), 0.10, 2.57, fc="#BAE6FD", ec="#0284C7", lw=1.0, zorder=5))  # Grande vão correr Norte (5,20m)
    # Pilares externos pórtico Sul e Varanda Norte
    axA.add_patch(Rectangle((6.05, 0.73), 0.22, 4.37, fc="#64748B", ec="#1E293B", zorder=5))
    axA.add_patch(Rectangle((22.55, 0.73), 0.22, 3.65, fc="#64748B", ec="#1E293B", zorder=5))

    # Forro termoacústico Sala (PD 4,40m -> Z=5,10) com abertura central para o Lanternim!
    axA.add_patch(Rectangle((6.0, 5.02), 2.5, 0.12, fc="#E2E8F0", ec="#334155", zorder=6))
    axA.add_patch(Rectangle((18.8, 5.02), 4.0, 0.12, fc="#E2E8F0", ec="#334155", zorder=6))
    # Forro Varanda Gourmet (Z=4,35)
    axA.add_patch(Rectangle((19.4, 4.30), 5.2, 0.12, fc="#FDE68A", ec="#B45309", zorder=6))

    # ÁTICO HIPERVENTILADO + TELHADO DUPLO PIR 50mm + LANTERNIM EFEITO CHAMINÉ!
    # Telhado principal (beiral Sul y=4.40 até beiral Norte y=24.60)
    axA.add_patch(Polygon([(4.4, 5.35), (8.4, 5.85), (8.4, 6.02), (4.4, 5.52)], fc="#F8FAFC", ec="#0F172A", lw=1.4, zorder=7))
    axA.add_patch(Polygon([(18.8, 5.85), (24.6, 5.10), (24.6, 5.27), (18.8, 6.02)], fc="#F8FAFC", ec="#0F172A", lw=1.4, zorder=7))
    # Lanternim elevado (+5,60 a +6,50: clerestório ventilado + cobertura PIR superior)
    axA.add_patch(Rectangle((8.4, 5.10), 10.4, 0.90, fc="#DBEAFE", ec="#0284C7", lw=1.0, ls="--", zorder=5))
    axA.add_patch(Polygon([(7.6, 6.45), (13.6, 6.95), (19.6, 6.45), (19.6, 6.62), (13.6, 7.12), (7.6, 6.62)],
                          fc="#FFFFFF", ec="#0F172A", lw=1.5, zorder=8))
    # Painéis Solares elevados 20cm sobre cobertura
    axA.plot([19.2, 23.6], [6.15, 5.58], color="#1D4ED8", lw=3.2, zorder=9)

    # Piscina no Corte (y=25.0..29.0, prof. 1.40m) + Deck Atérmico
    axA.add_patch(Rectangle((22.8, 0.10), 2.2, 0.25, fc="#F5F5F4", ec="#78716C", zorder=4))
    axA.add_patch(Rectangle((25.0, -1.25), 4.0, 1.55, fc="#38BDF8", ec="#0369A1", lw=1.5, alpha=0.85, zorder=4))
    axA.add_patch(Rectangle((29.0, 0.10), 1.5, 0.25, fc="#F5F5F4", ec="#78716C", zorder=4))
    axA.text(27.0, -0.50, "PISCINA\nProf. 1,40m", ha="center", va="center", fontsize=6.5, fontweight="bold", color="#0C4A6E", zorder=6)

    # Árvores de Copa Alta ao Norte (fuste limpo 3,5 m — deixa o vento passar por baixo!)
    for tx in (32.8, 36.2):
        axA.add_patch(Rectangle((tx - 0.18, 0.10), 0.36, 4.2, fc="#78350F", ec="#451A03", zorder=4))
        axA.add_patch(Circle((tx, 5.6), 2.1, fc="#22C55E", ec="#166534", lw=1.2, alpha=0.65, zorder=5))
    axA.text(34.5, 8.0, "BOSQUE NORTE (COPA ALTA > 3,5m)\nSombreia solo sem travar a brisa!",
             ha="center", va="center", fontsize=6.8, fontweight="bold", color="#166534")

    # SETAS DE FLUXO DE AR: Ventilação Cruzada + Resfriamento sob Laje + Efeito Chaminé!
    # Vento frio entrando pelo bosque -> piscina -> varanda -> sala -> saindo no Sul
    axA.annotate("", xy=(25.0, 2.1), xytext=(35.0, 2.1),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#0284C7", lw=2.2), zorder=10)
    axA.annotate("", xy=(15.5, 2.2), xytext=(24.2, 2.2),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#0284C7", lw=2.2), zorder=10)
    axA.annotate("", xy=(4.0, 2.0), xytext=(10.5, 2.0),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#0EA5E9", lw=2.0), zorder=10)
    # Fluxo sob a laje elevada!
    axA.annotate("", xy=(6.4, 0.35), xytext=(22.4, 0.35),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", color="#0369A1", lw=1.6, ls="--"), zorder=10)
    # Ar quente subindo por EFEITO CHAMINÉ e saindo pelo Lanternim!
    for sx in (11.0, 13.6, 16.2):
        axA.annotate("", xy=(sx, 6.20), xytext=(sx, 3.10),
                     arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.45", color="#EA580C", lw=1.9), zorder=10)
    axA.annotate("", xy=(7.4, 6.15), xytext=(9.2, 6.15),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.4", color="#DC2626", lw=1.8), zorder=10)
    axA.annotate("", xy=(19.8, 6.15), xytext=(18.0, 6.15),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.4", color="#DC2626", lw=1.8), zorder=10)

    # RAIOS SOLARES EXATOS CALCULADOS PARA CAMPO NOVO DE RO (-10,597°):
    # Solstício de Junho (55,96° ao Norte!) -> barrado 100% pelo beiral Norte!
    dx_jun = 4.0 / math.tan(math.radians(55.96))
    axA.annotate("", xy=(24.6, 5.20), xytext=(24.6 + dx_jun, 9.20),
                 arrowprops=dict(arrowstyle="-|>", color="#EA580C", lw=1.8, ls="--"), zorder=11)
    axA.plot([24.6, 24.6 - 4.4 / math.tan(math.radians(55.96))], [5.20, 0.80], color="#EA580C", lw=0.9, ls=":", zorder=11)
    axA.text(29.8, 8.6, "Solstício Junho (21/06)\nAlt. 55,96° NORTE\n100% Barrado pelo Beiral!",
             ha="center", va="center", fontsize=6.6, fontweight="bold", color="#C2410C",
             bbox=dict(boxstyle="round,pad=0.18", fc="#FFF7ED", ec="#FB923C"))

    # Solstício de Dezembro (77,16° ao Sul!) -> barrado pelo beiral Sul!
    dx_dez = 3.6 / math.tan(math.radians(77.16))
    axA.annotate("", xy=(4.4, 5.45), xytext=(4.4 - dx_dez, 9.05),
                 arrowprops=dict(arrowstyle="-|>", color="#2563EB", lw=1.8, ls="--"), zorder=11)
    axA.text(6.4, 8.6, "Solstício Dez. (21/12)\nAlt. 77,16° SUL\nBarrado Beiral Sul 1,80m",
             ha="center", va="center", fontsize=6.5, fontweight="bold", color="#1D4ED8",
             bbox=dict(boxstyle="round,pad=0.18", fc="#EFF6FF", ec="#60A5FA"))

    # Rótulos claros no Corte A-A'
    axA.text(13.6, 1.30, "SALA INTEGRADA (PD 4,40 m)\nAr fresco atravessa o piso (+0,70 m)",
             ha="center", va="center", fontsize=7.0, fontweight="bold", color="#0F172A",
             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#CBD5E1", alpha=0.9))
    axA.text(14.5, -0.70, "VAZIO SANITÁRIO VENTILADO (60 cm) — RESFRIA A LAJE POR BAIXO + ZERO UMIDADE ASCENDENTE",
             ha="center", va="center", fontsize=6.4, fontweight="bold", color="#0369A1", zorder=12,
             bbox=dict(boxstyle="round,pad=0.16", fc="#F0F9FF", ec="#0284C7", lw=0.7))
    axA.annotate("", xy=(14.5, 0.25), xytext=(14.5, -0.40),
                 arrowprops=dict(arrowstyle="-|>", color="#0284C7", lw=1.2), zorder=12)
    axA.text(13.6, 7.65, "LANTERNIM (+6,50m) + TELHADO DUPLO PIR 50mm BRANCO (U=0,23)",
             ha="center", va="center", fontsize=7.2, fontweight="bold", color="#0F172A",
             bbox=dict(boxstyle="round,pad=0.16", fc="#EFF6FF", ec="#1D4ED8"))
    axA.text(21.4, 1.85, "VARANDA\nGOURMET", ha="center", va="center", fontsize=6.6, fontweight="bold", color="#0F172A")
    axA.text(6.9, 1.85, "PÓRTICO\nSUL", ha="center", va="center", fontsize=6.4, fontweight="bold", color="#0F172A")

    # Régua de Cotas de Elevação (Z)
    for zv, zlbl in [(0.10, "+0,10 Terreno"), (0.70, "+0,70 Piso Elev."), (5.10, "+5,10 Forro Social"), (6.50, "+6,50 Lanternim"), (7.12, "+7,12 Cumeeira")]:
        axA.plot([2.2, 3.6], [zv, zv], color="#475569", lw=0.7, ls=":")
        axA.text(2.15, zv, zlbl, ha="right", va="center", fontsize=6.2, fontweight="bold", color="#334155")

    axA.set_title("PRANCHA 04 / 04 — CORTE LONGITUDINAL BIOCLIMÁTICO A-A' (SUL → NORTE, eixo x = 10,10 m) · Escala Ref. 1:50",
                  fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    axA.set_xlim(-0.5, 38.5)
    axA.set_ylim(-1.7, 9.6)
    axA.set_aspect("equal")
    axA.axis("off")

    # =========================================================================
    # CORTE B-B' (TRANSVERSAL OESTE -> LESTE, eixo y = 16,50 m)
    # Mostra o Escudo Térmico Oeste (Sol da Tarde) até a Ala Íntima Leste!
    # =========================================================================
    axB.add_patch(Rectangle((-2.0, -1.5), 24.5, 1.6, fc="#D6D3D1", ec="none", zorder=0))
    axB.plot([-2.0, 22.5], [0.10, 0.10], color="#15803D", lw=2.2, zorder=2)

    # Vazio sanitário ventilado + Laje elevada (+0,70m) de x=1.50 até x=18.30
    axB.add_patch(Rectangle((1.50, 0.10), 16.80, 0.45, fc="#E0F2FE", ec="#0284C7", lw=0.9, ls="--", zorder=2))
    for px in (1.65, 3.00, 7.10, 13.10, 14.35, 18.20):
        axB.add_patch(Rectangle((px - 0.14, -1.1), 0.28, 1.70, fc="#475569", ec="#1E293B", lw=0.8, zorder=3))
    axB.add_patch(Rectangle((1.50, 0.55), 16.80, 0.18, fc="#334155", ec="#0F172A", lw=1.0, zorder=4))

    # PAREDE DUPLA VENTILADA OESTE (x=1.50..1.80, com câmara de ar subindo calor!)
    axB.add_patch(Rectangle((1.50, 0.73), 0.10, 3.55, fc="#DC2626", ec="#7F1D1D", lw=0.8, zorder=6))   # Folha externa/brise
    axB.add_patch(Rectangle((1.60, 0.73), 0.08, 3.55, fc="#FEF2F2", ec="none", zorder=6))               # Câmara de ar 7 cm!
    axB.add_patch(Rectangle((1.68, 0.73), 0.14, 3.55, fc="#991B1B", ec="#7F1D1D", lw=0.8, zorder=6))   # Bloco CCA 15 cm

    # Paredes internas cortadas (Depósito/Cozinha x=3.00 | Sala/Corredor x=13.10 | Corredor/Q2 x=14.35 | Fachada Leste x=18.20)
    axB.add_patch(Rectangle((2.92, 0.73), 0.15, 3.20, fc="#475569", ec="#1E293B", zorder=5))
    axB.add_patch(Rectangle((13.02, 0.73), 0.16, 4.35, fc="#475569", ec="#1E293B", zorder=5))
    axB.add_patch(Rectangle((14.27, 0.73), 0.15, 3.20, fc="#475569", ec="#1E293B", zorder=5))
    # Fachada Leste com janela J5 (peitoril 0.85m + vão 1.50m + verga) + brise externo!
    axB.add_patch(Rectangle((18.10, 0.73), 0.20, 0.85, fc="#1E293B", ec="#0F172A", zorder=5))
    axB.add_patch(Rectangle((18.15, 1.58), 0.10, 1.50, fc="#BAE6FD", ec="#0284C7", lw=1.0, zorder=5))
    axB.add_patch(Rectangle((18.10, 3.08), 0.20, 0.85, fc="#1E293B", ec="#0F172A", zorder=5))
    # Brise/veneziana Leste
    for by in np.linspace(1.65, 3.00, 7):
        axB.plot([18.35, 18.60], [by, by - 0.10], color="#B45309", lw=1.2, zorder=7)

    # Forros diferenciados (Oeste 3,20m -> Z=3,90 | Social 4,40m -> Z=5,10 | Leste 3,20m -> Z=3,90)
    axB.add_patch(Rectangle((1.50, 3.90), 5.60, 0.12, fc="#E2E8F0", ec="#334155", zorder=6))
    axB.add_patch(Rectangle((7.10, 5.05), 1.40, 0.12, fc="#E2E8F0", ec="#334155", zorder=6))
    axB.add_patch(Rectangle((11.70, 5.05), 1.40, 0.12, fc="#E2E8F0", ec="#334155", zorder=6))
    axB.add_patch(Rectangle((13.10, 3.90), 5.20, 0.12, fc="#E2E8F0", ec="#334155", zorder=6))

    # Telhados Duplos PIR + Ático Hiperventilado + Lanternim Central!
    # Asa Oeste (caimento 10% p/ Oeste) + Painéis Solares elevados!
    axB.add_patch(Polygon([(0.50, 4.30), (7.25, 5.05), (7.25, 5.22), (0.50, 4.47)], fc="#FFFFFF", ec="#0F172A", lw=1.5, zorder=7))
    axB.plot([1.40, 6.60], [4.68, 5.26], color="#1D4ED8", lw=3.2, zorder=9)  # Painéis FV
    # Asa Leste (caimento 10% p/ Leste) + Painéis Solares
    axB.add_patch(Polygon([(12.95, 5.05), (19.60, 4.30), (19.60, 4.47), (12.95, 5.22)], fc="#FFFFFF", ec="#0F172A", lw=1.5, zorder=7))
    axB.plot([14.10, 17.50], [5.14, 4.76], color="#1D4ED8", lw=3.2, zorder=9)
    # Corpo Central + Lanternim (Clerestório com aberturas L/O + Telhado Superior!)
    axB.add_patch(Rectangle((8.50, 5.10), 3.20, 1.30, fc="#DBEAFE", ec="#0284C7", lw=1.1, ls="--", zorder=5))
    axB.add_patch(Polygon([(7.60, 6.35), (10.10, 6.95), (12.60, 6.35), (12.60, 6.52), (10.10, 7.12), (7.60, 6.52)],
                          fc="#FFFFFF", ec="#0F172A", lw=1.6, zorder=8))

    # Barreira Arbórea Densa a OESTE (x=0.65) bloqueando sol baixo da tarde!
    axB.add_patch(Rectangle((0.55, 0.10), 0.20, 2.2, fc="#78350F", ec="#451A03", zorder=4))
    axB.add_patch(Circle((0.65, 3.2), 0.95, fc="#15803D", ec="#14532D", lw=1.1, alpha=0.75, zorder=5))
    axB.add_patch(Circle((0.65, 4.4), 0.85, fc="#16A34A", ec="#14532D", lw=1.1, alpha=0.70, zorder=5))

    # Sol da Tarde (OESTE - 16h, altura ~25°!) bloqueado pela Barreira Verde + Parede Dupla!
    axB.annotate("", xy=(0.15, 2.8), xytext=(-1.9, 3.85),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#DC2626", lw=2.4), zorder=10)
    axB.annotate("", xy=(0.15, 1.7), xytext=(-1.9, 2.75),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#DC2626", lw=2.4), zorder=10)
    axB.text(-1.25, 6.35, "SOL DA TARDE (OESTE)\n15h–18h | CRÍTICO!\n3 Camadas de Defesa:\n1) Barreira Verde\n2) Parede Dupla 30cm\n3) Depósito Escudo",
             ha="center", va="center", fontsize=6.3, fontweight="bold", color="#991B1B",
             bbox=dict(boxstyle="round,pad=0.18", fc="#FEF2F2", ec="#DC2626"))

    # Fluxos térmicos: ar quente subindo na câmara da parede dupla + chaminé central + brisa Leste
    axB.annotate("", xy=(1.64, 4.25), xytext=(1.64, 1.10),
                 arrowprops=dict(arrowstyle="-|>", color="#EF4444", lw=1.4), zorder=11)
    axB.annotate("", xy=(10.10, 6.20), xytext=(10.10, 2.60),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.45", color="#EA580C", lw=2.0), zorder=10)
    axB.annotate("", xy=(7.5, 6.10), xytext=(8.8, 6.10),
                 arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.6), zorder=10)
    axB.annotate("", xy=(12.7, 6.10), xytext=(11.4, 6.10),
                 arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.6), zorder=10)
    axB.annotate("", xy=(13.6, 2.2), xytext=(19.8, 2.2),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.45", color="#0284C7", lw=2.0), zorder=10)
    axB.text(20.6, 2.8, "BRISA LESTE\n+ Sol Manhã\n(Brise Móvel +\nBeiral 1,60m)",
             ha="center", va="center", fontsize=6.4, fontweight="bold", color="#0369A1",
             bbox=dict(boxstyle="round,pad=0.16", fc="#F0F9FF", ec="#38BDF8"))

    # Rótulos dos ambientes no Corte B-B'
    for rx, ry, rtxt in [
        (2.30, 2.20, "DEP.\nTÉCN.\n(Escudo)"),
        (5.05, 2.20, "COZINHA\nCOM ILHA\n(PD 3,20m)"),
        (10.10, 1.70, "SALA INTEGRADA\n(PD 4,40 m + Lanternim)"),
        (13.72, 2.20, "CIRC."),
        (16.25, 2.20, "QUARTO 02\n(PD 3,20m)\nFresco à Noite!"),
        (4.10, 5.55, "PAINÉIS SOLARES\n(2º Guarda-Sol)"),
        (10.10, 7.65, "LANTERNIM EFEITO CHAMINÉ (+6,50 m)"),
    ]:
        axB.text(rx, ry, rtxt, ha="center", va="center", fontsize=6.5, fontweight="bold", color="#0F172A",
                 zorder=11, bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#CBD5E1", alpha=0.88))

    axB.text(10.10, -0.65, "VAZIO SANITÁRIO VENTILADO (+0,10 a +0,60 m) — CONVECÇÃO TÉRMICA SOB TODA A RESIDÊNCIA",
             ha="center", va="center", fontsize=6.4, fontweight="bold", color="#0369A1", zorder=12,
             bbox=dict(boxstyle="round,pad=0.16", fc="#F0F9FF", ec="#0284C7", lw=0.7))
    axB.annotate("", xy=(10.10, 0.25), xytext=(10.10, -0.35),
                 arrowprops=dict(arrowstyle="-|>", color="#0284C7", lw=1.2), zorder=12)

    axB.set_title("CORTE TRANSVERSAL BIOCLIMÁTICO B-B' (OESTE → LESTE, eixo y = 16,50 m) — BLINDAGEM CONTRA O SOL DA TARDE · Escala Ref. 1:50",
                  fontsize=10.5, fontweight="bold", color="#0F172A", loc="left", pad=8)
    axB.set_xlim(-3.0, 22.8)
    axB.set_ylim(-1.5, 8.6)
    axB.set_aspect("equal")
    axB.axis("off")

    plt.tight_layout(pad=0.9)
    p_png = OUT_PRANCHAS / "PRANCHA_04_CORTES_BIOCLIMATICOS.png"
    p_svg = OUT_PRANCHAS / "PRANCHA_04_CORTES_BIOCLIMATICOS.svg"
    fig.savefig(p_png, dpi=300, bbox_inches="tight")
    fig.savefig(p_svg, bbox_inches="tight")
    plt.close(fig)
    return p_png


# =============================================================================
# CADERNO TÉCNICO OFICIAL EM PDF (A3 PAISAGEM — TODAS AS PRANCHAS + ANÁLISES)
# =============================================================================
def gerar_caderno_pdf(pranchas_png):
    pdf_path = OUT_PRANCHAS / "CADERNO_TECNICO_RESIDENCIA_BRISA_AMAZONICA_A3.pdf"
    page_w, page_h = landscape(A3)  # 1190.55 x 841.89 pt
    c = rl_canvas.Canvas(str(pdf_path), pagesize=landscape(A3))
    c.setTitle("Caderno Técnico Arquitetônico e Bioclimático — Residência Brisa Amazônica (Campo Novo de Rondônia - RO)")
    c.setAuthor("Projeto Bioclimático Avançado — ABNT NBR 15220-3 / NBR 6492")

    # PÁGINA 1: CAPA TÉCNICA + ANÁLISE SOLAR & DESEMPENHO TÉRMICO
    c.setFillColor(HexColor("#0F172A"))
    c.rect(0, page_h - 115, page_w, 115, fill=1, stroke=0)
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont("Helvetica-Bold", 22)
    c.drawString(42, page_h - 48, "ANTEPROJETO ARQUITETÔNICO E BIOCLIMÁTICO — RESIDÊNCIA 'BRISA AMAZÔNICA'")
    c.setFillColor(HexColor("#38BDF8"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(42, page_h - 74, "CAMPO NOVO DE RONDÔNIA - RO  |  10°35'49\" S, 63°36'44\" W  |  ZONA BIOCLIMÁTICA 8 (ABNT NBR 15220-3)")
    c.setFillColor(HexColor("#CBD5E1"))
    c.setFont("Helvetica", 10.5)
    c.drawString(42, page_h - 97, "Terreno Referência 20 × 40 m (800 m²) · 3 Quartos (1 Suíte Master) + Home Office + Sala PD 4,40m + Varanda Gourmet + Piscina + Sauna + Usina Solar 9,9 kWp")

    # Inserir Carta Solar e Comparativo Térmico lado a lado na Capa/Estudo
    carta = OUT_TERM / "carta_solar_campo_novo_ro.png"
    comp = OUT_TERM / "comparativo_desempenho_termico.png"
    if carta.exists():
        c.drawImage(str(carta), 38, 175, width=490, height=510, preserveAspectRatio=True, anchor="c")
    if comp.exists():
        c.drawImage(str(comp), 545, 315, width=610, height=345, preserveAspectRatio=True, anchor="c")

    # Quadro Resumo de Desempenho no canto inferior direito da página 1
    c.setFillColor(HexColor("#F8FAFC"))
    c.setStrokeColor(HexColor("#CBD5E1"))
    c.rect(545, 58, 610, 238, fill=1, stroke=1)
    c.setFillColor(HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(562, 275, "RESUMO EXECUTIVO DE ENGENHARIA TÉRMICA (VALIDAÇÃO ABNT NBR 15220-2 / 15220-3)")
    c.setFont("Helvetica", 9.6)
    resumo_linhas = [
        "• Cobertura Dupla Ventilada (Telha PIR 50mm Branca SRI>90 + Ático 1,20m + Lanternim + Lã PET): U = 0,23 W/(m²·K) -> -95,4% de calor no pico.",
        "• Parede Dupla Ventilada Oeste (Escudo Térmico c/ Câmara de Ar 7cm + Barreira Radiante + CCA 15cm): U = 0,70 W/(m²·K) -> -83,7% de calor.",
        "• Paredes Externas Padrão (Bloco Concreto Celular CCA 15cm + Tinta Fria SRI≥85): U = 0,93 W/(m²·K), CT = 132 kJ/(m²·K) -> baixa inércia noturna.",
        "• Solo / Piso Elevado Ventilado (+0,70m sobre vazio sanitário de 60cm): elimina umidade amazônica e resfria a laje sem risco de mofo de dutos enterrados.",
        "• Ventilação Natural Passiva: Efeito Chaminé gera 19,4 renovações/hora mesmo com VENTO ZERO; com brisa leve (6,5 km/h) atinge 47,6 renovações/hora.",
        "• Modo Híbrido Anti-Fumaça (Estação Seca/Queimadas Ago–Out): Esquadrias herméticas (vidro FS≤0,35) + ERV com filtro HEPA/carvão + Solar 9,9 kWp.",
        "• Conteúdo do Caderno: Prancha 01 (Implantação/Microclima), Prancha 02 (Planta Baixa 1:50), Prancha 03 (Cobertura/Solar), Prancha 04 (Cortes A-A'/B-B').",
        "• Arquivo CAD Nativo Complementar: cad/residencia_brisa_amazonica_campo_novo_ro.dxf (Escala 1:1, 19 layers ABNT NBR 6492, 0 erros de auditoria).",
        "• Nota Legal: Anteprojeto Arquitetônico/Bioclimático. Requer sondagem SPT e projetos executivos com ART/RRT (CREA-RO / CAU-RO) antes da obra.",
    ]
    yy = 252
    for ln in resumo_linhas:
        c.drawString(562, yy, ln)
        yy -= 21.5

    # Rodapé Página 1
    c.setFillColor(HexColor("#475569"))
    c.setFont("Helvetica", 8.5)
    c.drawString(42, 26, "CADERNO TÉCNICO A3 — PÁGINA 1 / 5 (ESTUDO SOLAR E DESEMPENHO TÉRMICO) · RESIDÊNCIA BRISA AMAZÔNICA · CAMPO NOVO DE RONDÔNIA - RO")
    c.showPage()

    # PÁGINAS 2 a 5: PRANCHAS 01 a 04 EM ALTA DEFINIÇÃO COM MARGEM ABNT
    titles = [
        "PRANCHA 01 / 04 — IMPLANTAÇÃO NO TERRENO (20×40 m), DRENAGEM AMAZÔNICA E MICROCLIMA ARBÓREO (1:100)",
        "PRANCHA 02 / 04 — PLANTA BAIXA ARQUITETÔNICA COTADA, LAYOUT MOBILIADO E QUADROS (1:50)",
        "PRANCHA 03 / 04 — PLANTA DE COBERTURA DUPLA VENTILADA, USINA FOTOVOLTAICA 9,9 kWp E FLUXOS (1:75)",
        "PRANCHA 04 / 04 — CORTES ESQUEMÁTICOS BIOCLIMÁTICOS A-A' (SUL→NORTE) E B-B' (OESTE→LESTE) (1:50)",
    ]
    for idx, (png_path, title) in enumerate(zip(pranchas_png, titles), start=2):
        # Borda ABNT A3
        c.setStrokeColor(HexColor("#0F172A"))
        c.setLineWidth(1.2)
        c.rect(24, 24, page_w - 48, page_h - 48, fill=0, stroke=1)
        # Imagem da prancha centralizada
        c.drawImage(str(png_path), 30, 50, width=page_w - 60, height=page_h - 86,
                    preserveAspectRatio=True, anchor="c")
        # Rodapé técnico
        c.setFillColor(HexColor("#F1F5F9"))
        c.rect(24, 24, page_w - 48, 22, fill=1, stroke=1)
        c.setFillColor(HexColor("#0F172A"))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(34, 31, f"{title}   |   PÁGINA {idx} / 5")
        c.drawRightString(page_w - 34, 31, "CAMPO NOVO DE RONDÔNIA - RO · ABNT NBR 6492 / NBR 15220-3")
        c.showPage()

    c.save()
    return pdf_path


if __name__ == "__main__":
    p1 = gerar_prancha_01()
    p2 = gerar_prancha_02()
    p3 = gerar_prancha_03()
    p4 = gerar_prancha_04()
    pdf = gerar_caderno_pdf([p1, p2, p3, p4])
    print("Pranchas geradas com sucesso:")
    for p in (p1, p2, p3, p4, pdf):
        print(f" - {p} ({p.stat().st_size:,} bytes)")
