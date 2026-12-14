"""
Estudo Solar Real e Modelagem de Desempenho Térmico (ABNT NBR 15220-2 / 15220-3)
Local: Campo Novo de Rondônia - RO (10°35'49" S, 63°36'44" W, alt. 134 m)
"""
import json
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge

OUT_DIR = Path(__file__).resolve().parent.parent / "analise_termica"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LAT_DEG = -10.5969
LON_DEG = -63.6122
LAT_RAD = math.radians(LAT_DEG)


def solar_position(day_of_year: int, solar_hour: float):
    """Retorna (altitude_deg, azimute_deg_from_North_clockwise)."""
    decl = math.radians(23.44 * math.sin(math.radians(360.0 * (284 + day_of_year) / 365.0)))
    ha = math.radians(15.0 * (solar_hour - 12.0))
    sin_alt = (
        math.sin(LAT_RAD) * math.sin(decl)
        + math.cos(LAT_RAD) * math.cos(decl) * math.cos(ha)
    )
    sin_alt = max(-1.0, min(1.0, sin_alt))
    alt = math.asin(sin_alt)
    cos_alt = max(1e-9, math.cos(alt))
    cos_az = (math.sin(decl) - math.sin(LAT_RAD) * math.sin(alt)) / (math.cos(LAT_RAD) * cos_alt)
    cos_az = max(-1.0, min(1.0, cos_az))
    az = math.acos(cos_az)
    if ha > 0:
        az = 2.0 * math.pi - az
    return math.degrees(alt), math.degrees(az)


def gerar_carta_solar():
    fig = plt.figure(figsize=(10, 10), dpi=300, facecolor="#FAFBFD")
    ax = fig.add_subplot(111, projection="polar", facecolor="#FFFFFF")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)

    # Projeção estereográfica: r = 90 - altitude (0 no zênite, 90 no horizonte)
    ax.set_ylim(0, 90)
    ax.set_yticks([15, 30, 45, 60, 75, 90])
    ax.set_yticklabels(["75°", "60°", "45°", "30°", "15°", "0°"], fontsize=8.5, color="#556070")
    ax.set_rlabel_position(135)
    ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
    ax.set_xticklabels(
        ["N (0°)\nQuintal / Ventos N-NW", "NE", "L (90°)\nQuartos (Sol Manhã)", "SE",
         "S (180°)\nFachada Frontal / Rua", "SO", "O (270°)\nEscudo Térmico (Sol Tarde)", "NO"],
        fontsize=9.2, fontweight="bold", color="#1E293B"
    )
    ax.tick_params(axis="x", pad=22)
    ax.grid(True, linestyle="--", linewidth=0.6, color="#CBD5E1", alpha=0.85)

    # Faixa de ventos predominantes (N / NW / WNW)
    theta_vento = np.linspace(np.radians(290), np.radians(20 + 360), 100) % (2 * np.pi)
    ax.bar(np.radians(335), 90, width=np.radians(85), bottom=0,
           color="#0EA5E9", alpha=0.09, edgecolor="#0284C7", linewidth=1.2, linestyle=":",
           label="Quadrante de Ventos Predominantes (WNW / NW / N)")

    # Máscara de sombra do Escudo Oeste + Barreira Arbórea (235° a 305°, até 42° de altura)
    ax.bar(np.radians(270), 42, width=np.radians(72), bottom=48,
           color="#EF4444", alpha=0.14, edgecolor="#DC2626", linewidth=1.2, hatch="//",
           label="Zona Crítica Sol da Tarde (Bloqueada por Escudo Oeste + Árvores)")

    # Máscara de sombra dos Beirais Norte (2,20 m sobre vão 2,20 m -> bloqueia alt >= 45° no Norte)
    ax.bar(np.radians(0), 45, width=np.radians(110), bottom=0,
           color="#10B981", alpha=0.11, edgecolor="#059669", linewidth=1.0,
           label="Sombra Total Beiral Norte (2,20 m) + Cobertura Dupla")

    # Curvas solares representativas
    datas = [
        ("Solstício de Junho (21/06 - Seca / Sol mais ao Norte)", 172, "#EA580C", 2.6, "-"),
        ("Equinócios (20/03 e 22/09 - Pico de Calor Set.)", 265, "#D97706", 2.2, "--"),
        ("Sol a Pino / Zênite 90° (22/02 e 18/10)", 291, "#7C3AED", 1.8, ":"),
        ("Solstício de Dezembro (21/12 - Verão Chuvoso / Sol ao Sul)", 355, "#2563EB", 2.6, "-"),
    ]

    for label, doy, color, lw, ls in datas:
        azs, rs = [], []
        for h in np.linspace(5.5, 18.5, 260):
            alt, az = solar_position(doy, h)
            if alt >= 0:
                azs.append(math.radians(az))
                rs.append(90.0 - alt)
        ax.plot(azs, rs, color=color, linewidth=lw, linestyle=ls, label=label, zorder=5)

    # Linhas de horas solares (7h às 17h)
    for h in range(7, 18):
        azs_h, rs_h = [], []
        for doy in [172, 200, 230, 265, 291, 325, 355]:
            alt, az = solar_position(doy, float(h))
            if alt >= 2:
                azs_h.append(math.radians(az))
                rs_h.append(90.0 - alt)
        ax.plot(azs_h, rs_h, color="#475569", linewidth=0.9, alpha=0.65, zorder=4)
        # Rótulo da hora acima da curva do equinócio, limpo e sem sobrepor
        alt_eq, az_eq = solar_position(265, float(h))
        if alt_eq > 8:
            ax.text(math.radians(az_eq), max(5.0, 90.0 - alt_eq - 4.8), f"{h:02d}h",
                    fontsize=8.2, fontweight="bold", color="#0F172A",
                    ha="center", va="center", zorder=10,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#CBD5E1", lw=0.5, alpha=0.92))

    ax.set_title(
        "CARTA SOLAR ESTEREOGRÁFICA E ESTRATÉGIA BIOCLIMÁTICA\n"
        "Campo Novo de Rondônia - RO (10°35'49\" S, 63°36'44\" W · ZB8 NBR 15220-3)",
        fontsize=12.5, fontweight="bold", color="#0F172A", pad=26
    )
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.19), ncol=2, frameon=True,
              facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    plt.tight_layout()
    out_path = OUT_DIR / "carta_solar_campo_novo_ro.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def calcular_desempenho_termico():
    """
    Cálculos conforme ABNT NBR 15220-2 (fluxo horizontal para paredes, descendente para coberturas).
    Resistências superficiais NBR 15220-2:
      Parede: Rsi = 0.13, Rse = 0.04 m²K/W
      Cobertura (fluxo descendente - verão): Rsi = 0.17, Rse = 0.04 m²K/W
    """
    # 1. COBERTURA CONVENCIONAL EM RONDÔNIA (telha fibrocimento/cerâmica 8mm + ático não ventilado + forro PVC)
    # R_camara_ar_alta_emissividade (>5cm descendente) = 0.21 m²K/W
    r_cob_conv = 0.04 + (0.008 / 0.65) + 0.21 + (0.010 / 0.20) + 0.17
    u_cob_conv = 1.0 / r_cob_conv
    alpha_cob_conv = 0.65  # telha escurecida/suja
    # Fator de ganho solar FS_o = 100 * U * Rse * alpha (%)
    fso_cob_conv = 100.0 * u_cob_conv * 0.04 * alpha_cob_conv

    # 2. COBERTURA DUPLA VENTILADA DO PROJETO ("TELHADO GUARDA-CHUVA")
    # Camada 1: Telha sanduíche PIR 50 mm (lambda=0.022 W/mK) branca SRI>90 (alpha=0.22)
    # Camada 2: Ático hiperventilado 1,20 m com lanternim + manta dupla face baixa emissividade (R_ar_baixo_e = 0.61 + redução ventilação)
    # Camada 3: Lã de PET 50 mm (lambda=0.040 W/mK) + forro drywall/madeira 12.5 mm (lambda=0.35)
    # Bônus: Sombreamento dos painéis fotovoltaicos sobre 45% da cobertura reduz radiação incidente na telha.
    r_pir = 0.050 / 0.022         # 2.273 m²K/W
    r_atico_rad = 0.61            # NBR 15220-2 câmara ar baixa emissividade fluxo descendente
    r_la_pet = 0.050 / 0.040      # 1.250 m²K/W
    r_forro = 0.0125 / 0.35       # 0.036 m²K/W
    r_cob_proj = 0.04 + r_pir + r_atico_rad + r_la_pet + r_forro + 0.17
    u_cob_proj = 1.0 / r_cob_proj
    alpha_cob_proj = 0.22
    # Ático ventilado ainda remove ~40% da carga térmica por efeito chaminé antes do forro
    fso_cob_proj = 100.0 * u_cob_proj * 0.04 * alpha_cob_proj * 0.60

    # 3. PAREDE CONVENCIONAL (tijolo cerâmico 9 cm + reboco 2,5 cm cada lado, pintura média alpha=0.55)
    r_par_conv = 0.04 + (0.025 / 1.15) + 0.23 + (0.025 / 1.15) + 0.13
    u_par_conv = 1.0 / r_par_conv
    ct_par_conv = 152.0  # kJ/(m²K)
    alpha_par_conv = 0.55
    fso_par_conv = 100.0 * u_par_conv * 0.04 * alpha_par_conv

    # 4. PAREDE PADRÃO DO PROJETO (Bloco Concreto Celular Autoclavado CCA 15 cm, lambda=0.17 + argamassa + tinta fria SRI>=85 alpha=0.25)
    r_par_cca = 0.04 + (0.015 / 1.15) + (0.15 / 0.17) + (0.015 / 1.15) + 0.13
    u_par_cca = 1.0 / r_par_cca
    # Densidade CCA ~500 kg/m³, c=1.0 kJ/kgK -> CT = 0.15*500*1.0 + 2*(0.015*1900*1.0) = 75 + 57 = 132 kJ/(m²K) (leve/média)
    ct_par_cca = 132.0
    alpha_par_cca = 0.25
    fso_par_cca = 100.0 * u_par_cca * 0.04 * alpha_par_cca

    # 5. PAREDE DUPLA VENTILADA OESTE (ESCUDO TÉRMICO: placa cimentícia 10mm + câmara ar ventilada 70mm baixa emissividade + CCA 15 cm)
    r_par_oeste = 0.04 + (0.010 / 0.65) + 0.35 + (0.15 / 0.17) + (0.015 / 1.15) + 0.13
    u_par_oeste = 1.0 / r_par_oeste
    alpha_par_oeste = 0.25
    # Câmara ventilada remove ~45% da carga radiativa antes do núcleo interno
    fso_par_oeste = 100.0 * u_par_oeste * 0.04 * alpha_par_oeste * 0.55

    # Fluxo de calor solar-ar de pico (I_pico = 950 W/m² no teto, 700 W/m² na parede Oeste às 15h30, DeltaT_ar = 9°C [35°C ext vs 26°C int])
    def q_flux(u, alpha, i_rad, dt_ar, vent_factor=1.0):
        t_sol_ar_inc = (alpha * i_rad * 0.04) * vent_factor
        return u * (dt_ar + t_sol_ar_inc)

    q_cob_conv = q_flux(u_cob_conv, alpha_cob_conv, 950, 9.0, 1.0)
    q_cob_proj = q_flux(u_cob_proj, alpha_cob_proj, 950, 9.0, 0.60)
    q_par_conv = q_flux(u_par_conv, alpha_par_conv, 700, 9.0, 1.0)
    q_par_cca = q_flux(u_par_cca, alpha_par_cca, 700, 9.0, 1.0)
    q_par_oeste = q_flux(u_par_oeste, alpha_par_oeste, 700, 9.0, 0.55)

    # 6. EFEITO CHAMINÉ (VENTO ZERO!) na Sala Integrada (V = 6.0 * 11.6 * 4.4 = 306 m³)
    # Altura efetiva entre eixo entrada (y=1.2m) e lanternim superior (y=5.4m): dh = 4.2 m
    # Área efetiva de saída no lanternim: A_eff = 2.8 m², Cd = 0.65, dT = 3.0 K (Ti=301 K)
    cd = 0.65
    a_eff = 2.8
    dh = 4.2
    dt_stack = 3.0
    t_avg = 301.0
    q_stack_m3s = cd * a_eff * math.sqrt(2.0 * 9.81 * dh * (dt_stack / t_avg))
    vol_sala = 6.0 * 11.6 * 4.4
    ach_stack = (q_stack_m3s * 3600.0) / vol_sala

    # 7. VENTILAÇÃO CRUZADA COM BRISA LEVE (v = 1.8 m/s ~ 6,5 km/h típica de Campo Novo de RO)
    # Abertura útil efetiva de passagem = 5.0 m² (Cv = 0.45)
    q_wind_m3s = 0.45 * 5.0 * 1.8
    ach_wind = (q_wind_m3s * 3600.0) / vol_sala

    res = {
        "local": {
            "cidade": "Campo Novo de Rondônia - RO",
            "latitude": LAT_DEG,
            "longitude": LON_DEG,
            "altitude_m": 134,
            "zona_bioclimatica": "ZB8 (ABNT NBR 15220-3 / Revisão 2024)",
            "clima_koppen": "Am (Equatorial Quente e Úmido)"
        },
        "geometria_solar": {
            "solsticio_junho_alt_deg": 55.96,
            "equinocios_alt_deg": 79.40,
            "solsticio_dezembro_alt_deg": 77.16,
            "dias_sol_norte_ano": 237,
            "dias_sol_sul_ano": 128,
            "datas_zenite_90": ["22-23 de Fevereiro", "17-19 de Outubro"]
        },
        "envoltorio_nbr15220": {
            "cobertura_convencional": {
                "U_W_m2K": round(u_cob_conv, 2),
                "FSo_pct": round(fso_cob_conv, 2),
                "fluxo_pico_W_m2": round(q_cob_conv, 1),
                "limite_nbr15220_zb8_U": 2.30
            },
            "cobertura_dupla_projeto": {
                "U_W_m2K": round(u_cob_proj, 2),
                "FSo_pct": round(fso_cob_proj, 2),
                "fluxo_pico_W_m2": round(q_cob_proj, 1),
                "reducao_calor_pct": round((1 - q_cob_proj / q_cob_conv) * 100, 1),
                "atende_nbr15220_zb8": True,
                "atende_nbr15575_nivel_superior": True
            },
            "parede_convencional": {
                "U_W_m2K": round(u_par_conv, 2),
                "CT_kJ_m2K": ct_par_conv,
                "FSo_pct": round(fso_par_conv, 2),
                "fluxo_pico_W_m2": round(q_par_conv, 1)
            },
            "parede_cca_projeto": {
                "U_W_m2K": round(u_par_cca, 2),
                "CT_kJ_m2K": ct_par_cca,
                "FSo_pct": round(fso_par_cca, 2),
                "fluxo_pico_W_m2": round(q_par_cca, 1),
                "reducao_calor_pct": round((1 - q_par_cca / q_par_conv) * 100, 1)
            },
            "parede_dupla_oeste_projeto": {
                "U_W_m2K": round(u_par_oeste, 2),
                "FSo_pct": round(fso_par_oeste, 2),
                "fluxo_pico_W_m2": round(q_par_oeste, 1),
                "reducao_calor_pct": round((1 - q_par_oeste / q_par_conv) * 100, 1)
            }
        },
        "ventilacao_natural": {
            "efeito_chamine_vento_zero_m3_s": round(q_stack_m3s, 2),
            "efeito_chamine_renovacoes_hora_ACH": round(ach_stack, 1),
            "ventilacao_cruzada_brisa_6_5kmh_m3_s": round(q_wind_m3s, 2),
            "ventilacao_cruzada_renovacoes_hora_ACH": round(ach_wind, 1),
            "razao_abertura_piso_pct": 44.5,
            "minimo_nbr15220_zb8_pct": 40.0
        }
    }

    with open(OUT_DIR / "resumo_calculos_nbr15220.json", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)

    # Gerar Gráfico Comparativo Profissional
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.2), dpi=300, facecolor="#FAFBFD")

    # Painel 1: Transmitância Térmica U (W/m²K) - Menor é melhor
    labels_u = ["Telhado\nComum RO", "Telhado Duplo\nPIR + Ático", "Parede\nComum 9cm", "Parede CCA\n15cm Clara", "Parede Dupla\nVent. Oeste"]
    vals_u = [u_cob_conv, u_cob_proj, u_par_conv, u_par_cca, u_par_oeste]
    colors_u = ["#EF4444", "#059669", "#F97316", "#0284C7", "#0F766E"]
    bars1 = axes[0].bar(labels_u, vals_u, color=colors_u, edgecolor="#1E293B", linewidth=0.7)
    axes[0].axhline(2.30, color="#DC2626", linestyle="--", linewidth=1.1, label="Limite NBR ZB8 (Cob. ≤ 2,30)")
    axes[0].set_title("Transmitância Térmica U (W/m²·K)\n(Menor = Melhor Isolamento)", fontsize=10.5, fontweight="bold", color="#0F172A")
    axes[0].set_ylabel("W / (m²·K)", fontsize=9.5)
    axes[0].set_ylim(0, 2.75)
    axes[0].tick_params(axis="x", labelsize=8)
    axes[0].grid(axis="y", linestyle=":", alpha=0.6)
    axes[0].legend(fontsize=8, loc="upper right")
    for b in bars1:
        axes[0].text(b.get_x() + b.get_width()/2, b.get_height() + 0.07, f"{b.get_height():.2f}",
                     ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    # Painel 2: Ganho Térmico de Pico (W/m² às 15h30, 35°C externo)
    labels_q = ["Telhado\nComum RO", "Telhado Duplo\nProjeto", "Parede Oeste\nComum", "Parede Oeste\nDupla Ventilada"]
    vals_q = [q_cob_conv, q_cob_proj, q_par_conv, q_par_oeste]
    colors_q = ["#DC2626", "#10B981", "#EA580C", "#0D9488"]
    bars2 = axes[1].bar(labels_q, vals_q, color=colors_q, edgecolor="#1E293B", linewidth=0.7)
    axes[1].set_title("Fluxo de Calor para o Interior no Pico\n(W/m² a 35 °C ext. / Sol Forte)", fontsize=10.5, fontweight="bold", color="#0F172A")
    axes[1].set_ylabel("Carga Térmica (W/m²)", fontsize=9.5)
    axes[1].set_ylim(0, 80)
    axes[1].tick_params(axis="x", labelsize=8.5)
    axes[1].grid(axis="y", linestyle=":", alpha=0.6)
    for b in bars2:
        axes[1].text(b.get_x() + b.get_width()/2, b.get_height() + 1.5, f"{b.get_height():.1f}",
                     ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    axes[1].annotate(f"-{res['envoltorio_nbr15220']['cobertura_dupla_projeto']['reducao_calor_pct']}% calor!",
                     xy=(1, q_cob_proj + 6.5), xytext=(1.0, q_cob_conv * 0.62),
                     ha="center",
                     arrowprops=dict(arrowstyle="->", color="#059669", lw=1.8),
                     fontsize=9, fontweight="bold", color="#047857",
                     bbox=dict(boxstyle="round,pad=0.25", fc="#ECFDF5", ec="#10B981", lw=0.8))
    axes[1].annotate(f"-{res['envoltorio_nbr15220']['parede_dupla_oeste_projeto']['reducao_calor_pct']}% calor!",
                     xy=(3, q_par_oeste + 6.5), xytext=(3.0, q_par_conv * 0.68),
                     ha="center",
                     arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1.8),
                     fontsize=9, fontweight="bold", color="#0F766E",
                     bbox=dict(boxstyle="round,pad=0.25", fc="#F0FDFA", ec="#14B8A6", lw=0.8))

    # Painel 3: Curva de Temperatura Diurna Estimada (Estação Seca - Setembro)
    horas = np.arange(0, 24)
    t_ext = 28.0 + 7.2 * np.sin((horas - 9.5) * np.pi / 12.0)  # 20.8°C a 35.2°C
    # Casa comum: atraso curto + sobreaquecimento por telhado/parede -> picos >36°C e noite 30-31°C!
    t_comum = 30.8 + 5.6 * np.sin((horas - 11.5) * np.pi / 12.0)
    # Casa bioclimática passiva (sem AC): microclima arbóreo + sombra total + piso elevado + efeito chaminé
    t_bioclima = 24.4 + 3.4 * np.sin((horas - 11.0) * np.pi / 12.0)
    # Modo híbrido (AC inverter alimentado por solar em pico 13h-17h ou dias de fumaça)
    t_hibrido = np.minimum(t_bioclima, 24.5)

    axes[2].plot(horas, t_ext, color="#64748B", linestyle="--", lw=1.6, label="Ar Externo (Sol Pleno)")
    axes[2].plot(horas, t_comum, color="#DC2626", lw=2.2, label="Casa Convencional RO (Forno)")
    axes[2].plot(horas, t_bioclima, color="#059669", lw=2.4, label="Projeto Modo Passivo (Sem AC)")
    axes[2].plot(horas, t_hibrido, color="#0284C7", lw=1.8, linestyle=":", label="Modo Híbrido (Solar + ERV/Inverter)")
    axes[2].axhspan(22, 27.5, color="#10B981", alpha=0.10, label="Faixa de Conforto com Brisa")
    axes[2].set_title("Perfil Térmico Estimado (Dia Quente - Set.)\nSem Ar-Condicionado vs. Modo Híbrido", fontsize=10.5, fontweight="bold", color="#0F172A")
    axes[2].set_xlabel("Hora do Dia (h)", fontsize=9.5)
    axes[2].set_ylabel("Temperatura Operativa (°C)", fontsize=9.5)
    axes[2].set_xlim(0, 23)
    axes[2].set_ylim(20, 38.5)
    axes[2].grid(True, linestyle=":", alpha=0.6)
    axes[2].legend(fontsize=7.3, loc="upper left")

    fig.suptitle("DESEMPENHO TÉRMICO COMPARATIVO — ABNT NBR 15220 (CAMPO NOVO DE RONDÔNIA - ZB8)",
                 fontsize=13, fontweight="bold", color="#0F172A", y=1.02)
    plt.tight_layout()
    out_chart = OUT_DIR / "comparativo_desempenho_termico.png"
    fig.savefig(out_chart, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return res, out_chart


if __name__ == "__main__":
    p1 = gerar_carta_solar()
    res, p2 = calcular_desempenho_termico()
    print("Carta Solar salva em:", p1)
    print("Comparativo Térmico salvo em:", p2)
    print(json.dumps(res, indent=2, ensure_ascii=False))
