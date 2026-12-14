"""
Gerador do Mini Site Editorial de Apresentação — Residência Brisa Amazônica
Produz duas versões idênticas em design e conteúdo a partir da mesma fonte:
  1. site/index.html (com caminhos relativos para GitHub Pages + downloads PDF A3 e CAD .dxf)
  2. site/Casa_Brisa_Amazonica_Apresentacao_Offline.html (arquivo único .html 100% autocontido com imagens base64 otimizadas)
"""
import base64
import io
import json
from pathlib import Path
from PIL import Image

from casa_modelo import ROOMS, compute_area_summary

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
SITE_DIR.mkdir(parents=True, exist_ok=True)

with open(ROOT / "analise_termica" / "resumo_calculos_nbr15220.json", "r", encoding="utf-8") as f:
    THERMAL = json.load(f)

AREAS = compute_area_summary()

# Mapeamento de todos os ativos visuais
MEDIA_FILES = {
    "ext1": ROOT / "renders" / "01_fachada_frontal_sul.jpg",
    "ext2": ROOT / "renders" / "02_vista_aerea_lote_arborizado.jpg",
    "ext3": ROOT / "renders" / "03_area_gourmet_piscina_sauna.jpg",
    "ext4": ROOT / "renders" / "04_perspectiva_noturna_iluminada.jpg",
    "int1": ROOT / "renders" / "05_interior_sala_pedireito_alto.jpg",
    "int2": ROOT / "renders" / "06_interior_cozinha_ilha_integrada.jpg",
    "int3": ROOT / "renders" / "07_interior_suite_master_ventilada.jpg",
    "int4": ROOT / "renders" / "08_interior_home_office_computacao.jpg",
    "p1": ROOT / "pranchas" / "PRANCHA_01_IMPLANTACAO_MICROCLIMA.png",
    "p2": ROOT / "pranchas" / "PRANCHA_02_PLANTA_BAIXA_COTADA.png",
    "p3": ROOT / "pranchas" / "PRANCHA_03_COBERTURA_SOLAR_VENTILACAO.png",
    "p4": ROOT / "pranchas" / "PRANCHA_04_CORTES_BIOCLIMATICOS.png",
    "solar": ROOT / "analise_termica" / "carta_solar_campo_novo_ro.png",
    "comp": ROOT / "analise_termica" / "comparativo_desempenho_termico.png",
}

WEB_REL_PATHS = {
    "ext1": "assets/renders/01_fachada_frontal_sul.jpg",
    "ext2": "assets/renders/02_vista_aerea_lote_arborizado.jpg",
    "ext3": "assets/renders/03_area_gourmet_piscina_sauna.jpg",
    "ext4": "assets/renders/04_perspectiva_noturna_iluminada.jpg",
    "int1": "assets/renders/05_interior_sala_pedireito_alto.jpg",
    "int2": "assets/renders/06_interior_cozinha_ilha_integrada.jpg",
    "int3": "assets/renders/07_interior_suite_master_ventilada.jpg",
    "int4": "assets/renders/08_interior_home_office_computacao.jpg",
    "p1": "assets/pranchas/PRANCHA_01_IMPLANTACAO_MICROCLIMA.png",
    "p2": "assets/pranchas/PRANCHA_02_PLANTA_BAIXA_COTADA.png",
    "p3": "assets/pranchas/PRANCHA_03_COBERTURA_SOLAR_VENTILACAO.png",
    "p4": "assets/pranchas/PRANCHA_04_CORTES_BIOCLIMATICOS.png",
    "solar": "assets/analise_termica/carta_solar_campo_novo_ro.png",
    "comp": "assets/analise_termica/comparativo_desempenho_termico.png",
}


def img_to_data_uri(path: Path, max_w: int = 1600, quality: int = 84) -> str:
    """Converte imagem para data URI JPEG otimizado mantendo altíssima nitidez em arquivo único leve."""
    with Image.open(path) as im:
        if im.mode in ("RGBA", "P"):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            if im.mode == "RGBA":
                bg.paste(im, mask=im.split()[3])
            else:
                bg.paste(im)
            im = bg
        else:
            im = im.convert("RGB")
        if im.width > max_w:
            ratio = max_w / float(im.width)
            im = im.resize((max_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def build_rooms_json() -> str:
    zone_labels = {
        "oeste": "Escudo Oeste",
        "social": "Área Social",
        "intimo": "Ala Íntima & Office",
        "varanda": "Varandas & Garagem",
        "lazer": "Anexo Sauna & Lazer",
    }
    rows = []
    for r in ROOMS:
        rows.append({
            "code": r.code,
            "name": r.name.replace("\n", " "),
            "dim": f"{r.width:.2f} × {r.depth:.2f} m",
            "area": round(r.gross_area, 2),
            "pd": f"{r.ceiling_h:.2f} m",
            "level": r.level,
            "zone": r.zone,
            "zoneLabel": zone_labels.get(r.zone, r.zone),
            "closed": r.is_closed,
        })
    return json.dumps(rows, ensure_ascii=False)


def render_html(src_map: dict, is_offline: bool = False) -> str:
    pdf_href = "assets/pranchas/CADERNO_TECNICO_RESIDENCIA_BRISA_AMAZONICA_A3.pdf" if not is_offline else "https://erick-ferreira-a.github.io/casa-brisa-amazonica/assets/pranchas/CADERNO_TECNICO_RESIDENCIA_BRISA_AMAZONICA_A3.pdf"
    dxf_href = "assets/cad/residencia_brisa_amazonica_campo_novo_ro.dxf" if not is_offline else "https://erick-ferreira-a.github.io/casa-brisa-amazonica/assets/cad/residencia_brisa_amazonica_campo_novo_ro.dxf"
    mem_href = "assets/memorial/MEMORIAL_EXECUTIVO_BIOCLIMATICO.md" if not is_offline else "https://github.com/Erick-Ferreira-A/casa-brisa-amazonica/blob/main/assets/memorial/MEMORIAL_EXECUTIVO_BIOCLIMATICO.md"
    svg_prefix = "assets/pranchas/" if not is_offline else "https://erick-ferreira-a.github.io/casa-brisa-amazonica/assets/pranchas/"

    rooms_json = build_rooms_json()
    mode_badge = "Versão Offline Autocontida" if is_offline else "Mini Site Interativo · GitHub Pages"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Casa Brisa Amazônica — Arquitetura Bioclimática em Campo Novo de Rondônia</title>
  <meta name="description" content="Anteprojeto arquitetônico e engenharia térmica avançada para residência moderna anti-calor em Campo Novo de Rondônia (RO) — ABNT NBR 15220-3 (ZB8)." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #F7F5F0;
      --surface: #FFFFFF;
      --surface-soft: #EFECE5;
      --forest: #0F2D25;
      --forest-2: #184237;
      --forest-soft: #E6F2EE;
      --cumaru: #B86B35;
      --cumaru-light: #F3E5D8;
      --breeze: #0284C7;
      --breeze-soft: #E0F2FE;
      --danger: #DC2626;
      --danger-soft: #FEF2F2;
      --ink: #16201D;
      --muted: #54635E;
      --border: #DFDBD2;
      --radius: 18px;
      --shadow: 0 18px 45px rgba(15, 45, 37, 0.08);
      --shadow-sm: 0 6px 18px rgba(15, 45, 37, 0.06);
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }}

    h1, h2, h3, .serif {{
      font-family: 'Fraunces', Georgia, 'Times New Roman', serif;
      letter-spacing: -0.02em;
    }}

    /* Progress bar */
    #scroll-progress {{
      position: fixed; top: 0; left: 0; height: 3px; width: 0%;
      background: linear-gradient(90deg, var(--cumaru), var(--breeze));
      z-index: 200; transition: width 0.08s linear;
    }}

    /* Top Nav */
    .navbar {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 120;
      background: rgba(15, 45, 37, 0.86);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(255, 255, 255, 0.10);
      transition: background 0.25s ease;
    }}
    .nav-inner {{
      max-width: 1280px; margin: 0 auto; padding: 14px 24px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
    }}
    .brand {{
      display: flex; align-items: center; gap: 11px; color: #fff; text-decoration: none;
    }}
    .brand-mark {{
      width: 34px; height: 34px; border-radius: 10px;
      background: linear-gradient(135deg, var(--cumaru), #E19B62);
      display: grid; place-items: center; font-weight: 800; color: #fff; font-size: 15px;
      box-shadow: 0 4px 12px rgba(184, 107, 53, 0.4);
    }}
    .brand-text strong {{ display: block; font-size: 15px; line-height: 1.1; font-weight: 700; }}
    .brand-text span {{ display: block; font-size: 11px; color: #A7C4BA; letter-spacing: 0.06em; text-transform: uppercase; }}
    .nav-links {{
      display: flex; align-items: center; gap: 20px; list-style: none;
    }}
    .nav-links a {{
      color: #DCEAE4; text-decoration: none; font-size: 13.5px; font-weight: 600;
      transition: color 0.2s;
    }}
    .nav-links a:hover {{ color: #F5C08D; }}
    .nav-cta {{
      display: inline-flex; align-items: center; gap: 7px;
      background: #fff; color: var(--forest); font-weight: 700; font-size: 13px;
      padding: 8px 15px; border-radius: 999px; text-decoration: none;
      transition: transform 0.2s, background 0.2s;
    }}
    .nav-cta:hover {{ transform: translateY(-1px); background: var(--cumaru-light); }}

    @media (max-width: 980px) {{
      .nav-links {{ display: none; }}
    }}

    /* Hero */
    .hero {{
      position: relative; min-height: 92vh; display: flex; align-items: flex-end;
      padding: 130px 24px 68px; overflow: hidden; color: #fff;
      background: var(--forest);
    }}
    .hero-bg {{
      position: absolute; inset: 0;
      background-image: url('{src_map["ext1"]}');
      background-size: cover; background-position: center 42%;
      transform: scale(1.02);
      filter: brightness(0.68) contrast(1.04);
    }}
    .hero-overlay {{
      position: absolute; inset: 0;
      background: linear-gradient(180deg, rgba(11, 31, 26, 0.58) 0%, rgba(11, 31, 26, 0.36) 42%, rgba(11, 31, 26, 0.92) 100%);
    }}
    .hero-content {{
      position: relative; z-index: 2; max-width: 1280px; width: 100%; margin: 0 auto;
    }}
    .eyebrow-row {{
      display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px;
    }}
    .pill {{
      display: inline-flex; align-items: center; gap: 6px;
      padding: 6px 13px; border-radius: 999px; font-size: 12px; font-weight: 700;
      letter-spacing: 0.04em; text-transform: uppercase;
      background: rgba(255, 255, 255, 0.14); border: 1px solid rgba(255, 255, 255, 0.24);
      backdrop-filter: blur(8px); color: #F5FBF9;
    }}
    .pill.accent {{ background: rgba(184, 107, 53, 0.88); border-color: rgba(255, 224, 194, 0.35); }}
    .hero h1 {{
      font-size: clamp(2.4rem, 5.2vw, 4.4rem); line-height: 1.05; max-width: 920px;
      margin-bottom: 18px; font-weight: 600;
    }}
    .hero-sub {{
      font-size: clamp(1.02rem, 1.5vw, 1.22rem); color: #DFECE7; max-width: 760px;
      margin-bottom: 30px; font-weight: 400;
    }}
    .hero-actions {{
      display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 42px;
    }}
    .btn {{
      display: inline-flex; align-items: center; gap: 9px;
      padding: 13px 22px; border-radius: 12px; font-weight: 700; font-size: 14px;
      text-decoration: none; border: 1px solid transparent; cursor: pointer;
      transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
    }}
    .btn:hover {{ transform: translateY(-2px); }}
    .btn-primary {{
      background: var(--cumaru); color: #fff;
      box-shadow: 0 12px 28px rgba(184, 107, 53, 0.36);
    }}
    .btn-primary:hover {{ background: #A35B29; }}
    .btn-light {{ background: #fff; color: var(--forest); }}
    .btn-light:hover {{ background: var(--surface-soft); }}
    .btn-ghost {{
      background: rgba(255, 255, 255, 0.11); color: #fff;
      border-color: rgba(255, 255, 255, 0.28); backdrop-filter: blur(8px);
    }}
    .btn-ghost:hover {{ background: rgba(255, 255, 255, 0.2); }}
    .btn-dark {{ background: var(--forest); color: #fff; }}
    .btn-dark:hover {{ background: var(--forest-2); }}
    .btn-outline {{ background: transparent; color: var(--forest); border-color: var(--border); }}
    .btn-outline:hover {{ background: var(--surface-soft); }}

    .hero-kpis {{
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px;
    }}
    .kpi-card {{
      background: rgba(255, 255, 255, 0.10);
      border: 1px solid rgba(255, 255, 255, 0.18);
      backdrop-filter: blur(12px);
      border-radius: 16px; padding: 18px 20px;
    }}
    .kpi-card .num {{
      font-family: 'Fraunces', serif; font-size: clamp(1.6rem, 2.5vw, 2.25rem);
      font-weight: 700; line-height: 1.1; color: #fff;
    }}
    .kpi-card .num span {{ color: #F5C08D; }}
    .kpi-card .lbl {{ font-size: 12.5px; color: #C9DED7; margin-top: 5px; font-weight: 500; }}
    @media (max-width: 820px) {{
      .hero-kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}

    /* Sections */
    .section {{ padding: 86px 24px; }}
    .section.alt {{ background: var(--surface); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); }}
    .section.dark {{ background: var(--forest); color: #ECF6F2; }}
    .container {{ max-width: 1240px; margin: 0 auto; }}
    .sec-head {{ max-width: 780px; margin-bottom: 44px; }}
    .sec-tag {{
      display: inline-block; font-size: 11.5px; font-weight: 800; letter-spacing: 0.12em;
      text-transform: uppercase; color: var(--cumaru); margin-bottom: 10px;
    }}
    .section.dark .sec-tag {{ color: #F5C08D; }}
    .sec-head h2 {{ font-size: clamp(1.85rem, 3.2vw, 2.75rem); line-height: 1.15; margin-bottom: 14px; }}
    .sec-head p {{ color: var(--muted); font-size: 1.04rem; }}
    .section.dark .sec-head p {{ color: #BDD5CC; }}

    /* Story / Concept split */
    .story-grid {{
      display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 36px; align-items: start;
    }}
    @media (max-width: 920px) {{ .story-grid {{ grid-template-columns: 1fr; }} }}
    .story-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 32px; box-shadow: var(--shadow-sm);
    }}
    .story-quote {{
      border-left: 4px solid var(--cumaru); padding: 14px 20px; margin: 22px 0;
      background: var(--bg); border-radius: 0 12px 12px 0;
      font-family: 'Fraunces', serif; font-size: 1.12rem; color: var(--forest);
    }}
    .myth-box {{
      background: linear-gradient(145deg, #0F2D25, #173F34); color: #ECF6F2;
      border-radius: var(--radius); padding: 30px; box-shadow: var(--shadow);
    }}
    .myth-box h3 {{ font-size: 1.45rem; margin-bottom: 12px; color: #F5C08D; }}
    .myth-box p {{ font-size: 0.96rem; color: #D4E6DF; margin-bottom: 14px; }}
    .climate-mini {{
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-top: 18px;
    }}
    .climate-chip {{
      background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(255, 255, 255, 0.14);
      border-radius: 12px; padding: 12px 14px;
    }}
    .climate-chip strong {{ display: block; font-size: 15px; color: #fff; }}
    .climate-chip span {{ font-size: 12px; color: #B4CFC5; }}

    /* 8 Pillars Grid */
    .pillars-grid {{
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px;
    }}
    @media (max-width: 1080px) {{ .pillars-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    @media (max-width: 620px) {{ .pillars-grid {{ grid-template-columns: 1fr; }} }}
    .pillar {{
      background: var(--bg); border: 1px solid var(--border); border-radius: 16px;
      padding: 24px 22px; transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
      display: flex; flex-direction: column;
    }}
    .pillar:hover {{
      transform: translateY(-4px); box-shadow: var(--shadow); border-color: var(--cumaru);
    }}
    .pillar-num {{
      width: 36px; height: 36px; border-radius: 10px; background: var(--forest); color: #F5C08D;
      font-weight: 800; font-size: 13px; display: grid; place-items: center; margin-bottom: 14px;
    }}
    .pillar h3 {{ font-size: 1.12rem; line-height: 1.25; margin-bottom: 9px; color: var(--forest); }}
    .pillar p {{ font-size: 0.90rem; color: var(--muted); flex: 1; }}
    .pillar-tag {{
      margin-top: 14px; font-size: 11.5px; font-weight: 700; color: var(--breeze);
      background: var(--breeze-soft); padding: 5px 10px; border-radius: 8px; display: inline-block; width: fit-content;
    }}

    /* Download Banner for Caderno A3 + DXF */
    .cad-banner {{
      background: linear-gradient(125deg, #0F2D25 0%, #19473B 62%, #245B4C 100%);
      color: #fff; border-radius: 22px; padding: 34px 36px;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 24px;
      margin-bottom: 34px; box-shadow: var(--shadow);
    }}
    .cad-banner h3 {{ font-size: 1.65rem; margin-bottom: 8px; }}
    .cad-banner p {{ color: #CBE2DA; max-width: 650px; font-size: 0.96rem; }}
    .cad-actions {{ display: flex; flex-wrap: wrap; gap: 10px; }}

    /* Boards Tabs + Viewer */
    .tabs {{
      display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 22px;
    }}
    .tab-btn {{
      padding: 11px 18px; border-radius: 12px; border: 1px solid var(--border);
      background: var(--surface); color: var(--ink); font-weight: 700; font-size: 13.5px;
      cursor: pointer; transition: all 0.18s ease;
    }}
    .tab-btn:hover {{ border-color: var(--forest); }}
    .tab-btn.active {{
      background: var(--forest); color: #fff; border-color: var(--forest);
      box-shadow: 0 8px 20px rgba(15, 45, 37, 0.22);
    }}
    .board-stage {{
      background: #fff; border: 1px solid var(--border); border-radius: 20px;
      padding: 20px; box-shadow: var(--shadow);
    }}
    .board-meta {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
      padding: 4px 6px 16px; border-bottom: 1px solid var(--border); margin-bottom: 18px;
    }}
    .board-meta h3 {{ font-size: 1.3rem; color: var(--forest); }}
    .board-meta p {{ font-size: 0.92rem; color: var(--muted); margin-top: 3px; }}
    .board-frame {{
      position: relative; border-radius: 14px; overflow: hidden; background: #FAFBFD;
      border: 1px solid #E2E8F0; cursor: zoom-in;
    }}
    .board-frame img {{ width: 100%; height: auto; display: block; }}
    .zoom-hint {{
      position: absolute; right: 14px; bottom: 14px;
      background: rgba(15, 45, 37, 0.88); color: #fff; font-size: 12px; font-weight: 700;
      padding: 7px 13px; border-radius: 999px; backdrop-filter: blur(6px);
    }}

    /* Gallery */
    .gallery-grid {{
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px;
    }}
    @media (max-width: 820px) {{ .gallery-grid {{ grid-template-columns: 1fr; }} }}
    .render-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 18px;
      overflow: hidden; box-shadow: var(--shadow-sm); cursor: pointer;
      transition: transform 0.22s ease, box-shadow 0.22s ease;
      display: flex; flex-direction: column;
    }}
    .render-card:hover {{ transform: translateY(-4px); box-shadow: var(--shadow); }}
    .render-card.hidden {{ display: none; }}
    .render-thumb {{
      position: relative; aspect-ratio: 16 / 9; overflow: hidden; background: #111;
    }}
    .render-thumb img {{
      width: 100%; height: 100%; object-fit: cover; display: block;
      transition: transform 0.45s ease;
    }}
    .render-card:hover .render-thumb img {{ transform: scale(1.04); }}
    .render-badge {{
      position: absolute; top: 12px; left: 12px;
      background: rgba(15, 45, 37, 0.84); color: #F5C08D; font-size: 11px; font-weight: 800;
      letter-spacing: 0.06em; text-transform: uppercase; padding: 5px 11px; border-radius: 999px;
      backdrop-filter: blur(6px);
    }}
    .render-body {{ padding: 20px 22px; }}
    .render-body h3 {{ font-size: 1.18rem; color: var(--forest); margin-bottom: 6px; }}
    .render-body p {{ font-size: 0.90rem; color: var(--muted); }}

    /* Thermal Analysis */
    .thermal-grid {{
      display: grid; grid-template-columns: 0.92fr 1.08fr; gap: 24px; margin-bottom: 28px;
    }}
    @media (max-width: 960px) {{ .thermal-grid {{ grid-template-columns: 1fr; }} }}
    .chart-card {{
      background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.14);
      border-radius: 18px; padding: 18px; cursor: zoom-in;
    }}
    .chart-card img {{
      width: 100%; height: auto; border-radius: 12px; display: block; background: #fff;
    }}
    .chart-cap {{ margin-top: 12px; }}
    .chart-cap h3 {{ font-size: 1.12rem; color: #F5C08D; margin-bottom: 4px; }}
    .chart-cap p {{ font-size: 0.88rem; color: #C5DDD4; }}

    /* Tables */
    .table-wrap {{
      overflow-x: auto; border-radius: 16px; border: 1px solid var(--border);
      background: var(--surface); box-shadow: var(--shadow-sm);
    }}
    .section.dark .table-wrap {{
      background: rgba(255, 255, 255, 0.05); border-color: rgba(255, 255, 255, 0.14);
    }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
    th, td {{ padding: 13px 16px; text-align: left; border-bottom: 1px solid var(--border); }}
    .section.dark th, .section.dark td {{ border-bottom-color: rgba(255, 255, 255, 0.10); }}
    th {{
      font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.07em; font-weight: 800;
      background: var(--surface-soft); color: var(--forest);
    }}
    .section.dark th {{ background: rgba(255, 255, 255, 0.08); color: #F5C08D; }}
    tr:last-child td {{ border-bottom: none; }}
    .gain-pill {{
      display: inline-block; padding: 3px 10px; border-radius: 999px; font-weight: 800; font-size: 12px;
      background: rgba(16, 185, 129, 0.18); color: #6EE7B7;
    }}
    .zone-pill {{
      display: inline-block; padding: 3px 9px; border-radius: 8px; font-size: 11.5px; font-weight: 700;
    }}
    .z-social {{ background: #E0F2FE; color: #0369A1; }}
    .z-intimo {{ background: #EDE9FE; color: #5B21B6; }}
    .z-oeste {{ background: #FEF3C7; color: #B45309; }}
    .z-varanda {{ background: #E2E8F0; color: #334155; }}
    .z-lazer {{ background: #FCE7F3; color: #9D174D; }}

    /* Filter toolbar for rooms */
    .toolbar {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 12px; margin-bottom: 18px;
    }}
    .search-input {{
      padding: 10px 14px; border-radius: 10px; border: 1px solid var(--border);
      background: #fff; font-family: inherit; font-size: 13.5px; min-width: 240px;
    }}

    /* Memorial Accordion */
    .accordion-list {{ display: grid; gap: 12px; }}
    details.mem-item {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
      overflow: hidden; transition: border-color 0.2s, box-shadow 0.2s;
    }}
    details.mem-item[open] {{ border-color: var(--forest); box-shadow: var(--shadow-sm); }}
    details.mem-item summary {{
      list-style: none; cursor: pointer; padding: 20px 24px;
      display: flex; align-items: center; justify-content: space-between; gap: 14px;
      font-weight: 700; font-size: 1.04rem; color: var(--forest);
    }}
    details.mem-item summary::-webkit-details-marker {{ display: none; }}
    details.mem-item summary .chev {{
      width: 28px; height: 28px; border-radius: 50%; background: var(--surface-soft);
      display: grid; place-items: center; font-size: 14px; transition: transform 0.2s;
      flex-shrink: 0;
    }}
    details.mem-item[open] summary .chev {{ transform: rotate(180deg); background: var(--forest); color: #fff; }}
    .mem-body {{
      padding: 0 24px 22px; color: var(--muted); font-size: 0.94rem; border-top: 1px solid #EFECE5;
      padding-top: 16px;
    }}
    .mem-body ul {{ padding-left: 20px; display: grid; gap: 8px; }}
    .mem-body li strong {{ color: var(--ink); }}

    /* Roadmap Timeline */
    .steps-grid {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; margin-top: 34px;
    }}
    @media (max-width: 860px) {{ .steps-grid {{ grid-template-columns: 1fr; }} }}
    .step-card {{
      background: var(--bg); border: 1px solid var(--border); border-radius: 16px; padding: 24px;
    }}
    .step-card .phase {{
      font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em;
      color: var(--cumaru); margin-bottom: 6px;
    }}
    .step-card h3 {{ font-size: 1.18rem; color: var(--forest); margin-bottom: 10px; }}
    .step-card ul {{ padding-left: 18px; font-size: 0.90rem; color: var(--muted); display: grid; gap: 6px; }}

    .legal-note {{
      margin-top: 28px; padding: 20px 24px; border-radius: 14px;
      background: #FFFBEB; border: 1px solid #FDE68A; color: #78350F; font-size: 0.90rem;
    }}

    /* Footer */
    footer {{
      background: #0B211B; color: #B4CEC5; padding: 54px 24px 40px;
    }}
    .footer-inner {{
      max-width: 1240px; margin: 0 auto;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 24px;
    }}
    footer h4 {{ color: #fff; font-size: 1.25rem; margin-bottom: 6px; }}
    footer p {{ font-size: 0.9rem; max-width: 560px; }}
    .footer-links {{ display: flex; flex-wrap: wrap; gap: 12px; }}

    /* Lightbox Modal with Zoom */
    .lightbox {{
      position: fixed; inset: 0; z-index: 300;
      background: rgba(8, 20, 17, 0.94); backdrop-filter: blur(10px);
      display: none; flex-direction: column;
    }}
    .lightbox.open {{ display: flex; }}
    .lb-top {{
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 14px 22px; color: #fff; border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    }}
    .lb-title {{ font-weight: 700; font-size: 14.5px; }}
    .lb-controls {{ display: flex; align-items: center; gap: 8px; }}
    .lb-btn {{
      background: rgba(255, 255, 255, 0.14); color: #fff; border: 1px solid rgba(255, 255, 255, 0.22);
      border-radius: 9px; padding: 7px 13px; font-size: 13px; font-weight: 700; cursor: pointer;
    }}
    .lb-btn:hover {{ background: rgba(255, 255, 255, 0.25); }}
    .lb-stage {{
      flex: 1; overflow: auto; display: grid; place-items: center; padding: 20px; position: relative;
    }}
    .lb-stage img {{
      max-width: 94vw; max-height: 80vh; object-fit: contain; border-radius: 10px;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.55); transition: width 0.2s ease;
      background: #fff;
    }}
    .lb-stage img.zoomed {{
      max-width: none; max-height: none; width: 175%; cursor: zoom-out;
    }}
    .lb-cap {{
      text-align: center; padding: 10px 22px 16px; color: #CBE2DA; font-size: 13.5px;
      border-top: 1px solid rgba(255, 255, 255, 0.10);
    }}

    @media print {{
      .navbar, #scroll-progress, .lightbox, .nav-cta, .zoom-hint {{ display: none !important; }}
      .hero {{ min-height: auto; padding: 40px 20px; }}
      .section {{ padding: 36px 20px; }}
    }}
  </style>
</head>
<body>
  <div id="scroll-progress"></div>

  <!-- NAVEGAÇÃO -->
  <nav class="navbar">
    <div class="nav-inner">
      <a class="brand" href="#topo">
        <div class="brand-mark">BA</div>
        <div class="brand-text">
          <strong>Casa Brisa Amazônica</strong>
          <span>Campo Novo de Rondônia · RO</span>
        </div>
      </a>
      <ul class="nav-links">
        <li><a href="#ideia">A Ideia</a></li>
        <li><a href="#pilares">8 Pilares</a></li>
        <li><a href="#pranchas">Pranchas &amp; CAD</a></li>
        <li><a href="#galeria">Imagens</a></li>
        <li><a href="#termica">Análise Térmica</a></li>
        <li><a href="#ambientes">Ambientes</a></li>
        <li><a href="#memorial">Memorial</a></li>
      </ul>
      <a class="nav-cta" href="{pdf_href}" target="_blank" rel="noopener">
        📄 Caderno PDF A3
      </a>
    </div>
  </nav>

  <!-- HERO -->
  <header class="hero" id="topo">
    <div class="hero-bg"></div>
    <div class="hero-overlay"></div>
    <div class="hero-content">
      <div class="eyebrow-row">
        <span class="pill accent">Arquitetura Bioclimática Avançada</span>
        <span class="pill">Campo Novo de Rondônia · 10°35'49" S</span>
        <span class="pill">ABNT NBR 15220-3 · Zona Bioclimática 8</span>
        <span class="pill">{mode_badge}</span>
      </div>
      <h1>Residência Brisa Amazônica:<br />Engenharia Moderna Contra o Calor do Norte</h1>
      <p class="hero-sub">
        Uma residência contemporânea projetada do zero para neutralizar o calor equatorial, a umidade de até 95%, as chuvas intensas e a temporada de fumaça em Rondônia — unindo piso elevado ventilado, telhado duplo com efeito chaminé, escudo térmico Oeste, piscina, sauna e um amplo quintal arborizado.
      </p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#pranchas">📐 Explorar Plantas e Pranchas</a>
        <a class="btn btn-light" href="#galeria">🖼️ Ver Renders Externos e Internos</a>
        <a class="btn btn-ghost" href="{pdf_href}" target="_blank" rel="noopener">📄 Abrir Caderno Técnico A3 (PDF)</a>
        <a class="btn btn-ghost" href="{dxf_href}" download>⚙️ Baixar CAD (.dxf)</a>
      </div>
      <div class="hero-kpis">
        <div class="kpi-card">
          <div class="num">-95,4<span>%</span></div>
          <div class="lbl">Redução do calor solar vindo pelo telhado duplo PIR + ático</div>
        </div>
        <div class="kpi-card">
          <div class="num">-83,7<span>%</span></div>
          <div class="lbl">Menos calor na fachada Oeste (parede dupla 30 cm + escudo)</div>
        </div>
        <div class="kpi-card">
          <div class="num">19,4 <span>ACH</span></div>
          <div class="lbl">Renovações completas de ar/hora mesmo com vento ZERO</div>
        </div>
        <div class="kpi-card">
          <div class="num">313,5 <span>m²</span></div>
          <div class="lbl">Construídos em lote 20×40 m · 56,6% área verde/drenante</div>
        </div>
      </div>
    </div>
  </header>

  <!-- CAPÍTULO 1: A IDEIA E O DESAFIO CLIMÁTICO -->
  <section class="section" id="ideia">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">01 · A Origem da Ideia &amp; Diagnóstico Climático</span>
        <h2>Por que uma casa comum em Rondônia vira um forno — e como este projeto burla a física do calor</h2>
        <p>O ponto de partida foi simples e ambicioso: usar o que há de mais avançado em arquitetura bioclimática e engenharia civil térmica para criar uma casa moderna, alta, ventilada e completa (3 quartos com suíte master, home office, sala integrada, cozinha, área gourmet, piscina, sauna e quintal arbóreo) onde morar seja fresco o ano inteiro.</p>
      </div>

      <div class="story-grid">
        <div class="story-card">
          <h3 style="font-size:1.45rem; color:var(--forest); margin-bottom:14px;">Do conceito inicial à engenharia real</h3>
          <p style="color:var(--muted); margin-bottom:14px;">
            Na maior parte do Norte do Brasil, construções convencionais copiam soluções do Sul/Sudeste: paredes finas de tijolo escuro expostas ao sol da tarde, telhados simples que transformam o forro em uma estufa de 60 °C, janelas pequenas sem proteção e quintais concretados que irradiam calor até a madrugada.
          </p>
          <div class="story-quote">
            “Em Campo Novo de Rondônia (10°35' S), o sol passa exatamente a pino (90°) duas vezes por ano — em fevereiro e outubro — e caminha ao Norte por 65% do ano, justamente durante a estação seca mais quente.”
          </div>
          <p style="color:var(--muted); margin-bottom:14px;">
            Por isso, cada centímetro desta planta foi calculado matematicamente sobre a <strong>latitude exata do município</strong>, a <strong>ABNT NBR 15220-3 (Zona Bioclimática 8)</strong> e os regimes reais de ventos (predominantes de N/NW/WNW), chuvas amazônicas (&gt;280 mm/mês) e o fator local decisivo: a <strong>temporada de fumaça de queimadas entre agosto e outubro</strong>.
          </p>
          <p style="color:var(--muted);">
            O resultado é uma casa de <strong>operação híbrida</strong>: aberta, sombreada e hiperventilada de forma 100% passiva durante 9–10 meses do ano, e capaz de se blindar hermeticamente com <strong>ar filtrado HEPA H13 + carvão ativado</strong> e energia solar própria nos dias críticos de fumaça ou calor extremo.
          </p>
        </div>

        <div class="myth-box">
          <h3>A Verdade Técnica sobre "Aterramento Térmico" na Amazônia</h3>
          <p>
            Em climas secos ou temperados, dutos enterrados no solo (<em>poço canadense</em>) funcionam bem. Porém, em <strong>Campo Novo de Rondônia</strong>, o solo a 2–3 m de profundidade fica a ~25–26 °C e o ar externo atinge <strong>80% a 95% de umidade relativa</strong>.
          </p>
          <p>
            Puxar ar amazônico por dutos subterrâneos provoca condensação contínua, água parada e risco sério de <strong>mofo e fungos</strong> no ar respirado. A solução superior de engenharia adotada aqui é o <strong>Piso Elevado Ventilado (+0,70 m)</strong> — uma <em>palafita contemporânea flutuante</em> onde o ar sombreado circula sob toda a laje, eliminando umidade do solo e resfriando a casa por baixo com segurança total.
          </p>
          <div class="climate-mini">
            <div class="climate-chip">
              <strong>21 °C – 35+ °C</strong>
              <span>Médias e picos na estação seca</span>
            </div>
            <div class="climate-chip">
              <strong>80% – 95% UR</strong>
              <span>Umidade na estação chuvosa</span>
            </div>
            <div class="climate-chip">
              <strong>240–280 mm/mês</strong>
              <span>Chuvas convectivas (Dez–Fev)</span>
            </div>
            <div class="climate-chip">
              <strong>N / NW / WNW</strong>
              <span>Ventos predominantes (5–15 km/h)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- CAPÍTULO 2: OS 8 PILARES BIOCLIMÁTICOS -->
  <section class="section alt" id="pilares">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">02 · O Que Foi Planejado — Os 8 Pilares Anti-Calor</span>
        <h2>Oito camadas de defesa física integradas em arquitetura moderna</h2>
        <p>Em vez de depender de ar-condicionado em potência máxima o dia todo, a arquitetura bloqueia o calor antes que ele toque as áreas de permanência e transforma qualquer brisa (ou até calmaria total) em conforto térmico contínuo.</p>
      </div>

      <div class="pillars-grid">
        <article class="pillar">
          <div class="pillar-num">01</div>
          <h3>Implantação Eixo L–O &amp; Escudo Oeste</h3>
          <p>Garagem, lavanderia, despensa, depósito técnico, lavabo e bloco da sauna formam uma <strong>zona tampão</strong> a Oeste (sol da tarde 14h–18h). Os 3 quartos e home office ficam na ala Leste/Norte, frescos para dormir.</p>
          <span class="pillar-tag">Zero sol da tarde nos quartos</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">02</div>
          <h3>Piso Elevado Ventilado (+0,70 m)</h3>
          <p>Laje suspensa com <strong>vazio sanitário ventilado de 60 cm</strong> sob toda a casa (telado contra insetos/animais): resfria o piso por convecção, zera umidade ascendente e protege de enxurradas.</p>
          <span class="pillar-tag">Estética flutuante + zero mofo</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">03</div>
          <h3>Telhado Guarda-Chuva em 4 Camadas</h3>
          <p>Usina solar elevada 20 cm (2º guarda-sol) + telha sanduíche <strong>PIR 50 mm branca (SRI &gt; 90)</strong> + ático hiperventilado com <strong>lanternim</strong> + barreira radiante e lã de PET hidrofóbica.</p>
          <span class="pillar-tag">U = 0,23 · -95,4% calor</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">04</div>
          <h3>Paredes Leves CCA + Dupla Oeste 30 cm</h3>
          <p>Blocos de Concreto Celular (CCA 15 cm) + tinta fria (SRI ≥ 85) evitam o "efeito radiador noturno". Na face Oeste, <strong>parede dupla com câmara de ar ventilada de 7 cm</strong> + filme aluminizado.</p>
          <span class="pillar-tag">-83,7% carga térmica Oeste</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">05</div>
          <h3>Pé-Direito 4,40 m + Efeito Chaminé</h3>
          <p>Sala integrada de 69,6 m² com pé-direito de 4,40 m coroada por <strong>lanternim/clerestório a +6,50 m</strong>. O ar quente sobe e escapa pelo topo, gerando 19,4 renovações/hora mesmo sem vento externo.</p>
          <span class="pillar-tag">44,5% aberturas sombreadas</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">06</div>
          <h3>Sistema Híbrido Anti-Fumaça (Ago–Out)</h3>
          <p>Esquadrias herméticas (vidro controle solar FS ≤ 0,35 + telas mosquiteiro embutidas) + <strong>Renovador ERV com filtro HEPA H13 e carvão ativado</strong> + Solar 9,9 kWp + automação por sensor PM2.5.</p>
          <span class="pillar-tag">Ar puro na época de queimadas</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">07</div>
          <h3>Piscina Bioclimática &amp; Sauna Desacoplada</h3>
          <p>Piscina 8,5×4,0 m no eixo do vento Norte com prainha sob pergolado (água sempre agradável) e deck atérmico drenante. <strong>Sauna a Oeste</strong> separada por 1,40 m ventilados + ducha fria imediata.</p>
          <span class="pillar-tag">Calor da sauna 100% isolado</span>
        </article>

        <article class="pillar">
          <div class="pillar-num">08</div>
          <h3>Quintal Arbóreo &amp; Drenagem Amazônica</h3>
          <p>Terreno alinhado com caimento 2%, dreno francês perimetral, <strong>cisterna subterrânea de 15.000 L</strong> e jardim de chuva. Barreira densa a Oeste + árvores de copa alta e fuste limpo ao Norte.</p>
          <span class="pillar-tag">Microclima -3 a -5 °C</span>
        </article>
      </div>
    </div>
  </section>

  <!-- CAPÍTULO 3: ESTRUTURA, PRANCHAS E CADERNO TÉCNICO -->
  <section class="section" id="pranchas">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">03 · Estrutura Arquitetônica, Pranchas &amp; Caderno Técnico</span>
        <h2>Documentação técnica profissional pronta para Engenharia e Obra</h2>
        <p>Todas as pranchas e o arquivo CAD foram gerados a partir do mesmo modelo paramétrico em escala real 1:1 (ABNT NBR 6492), garantindo coerência absoluta entre cotas, áreas, esquadrias e cortes.</p>
      </div>

      <div class="cad-banner">
        <div>
          <h3>Caderno Técnico A3 &amp; Arquivo CAD Nativo (.dxf)</h3>
          <p>
            Baixe o <strong>Caderno Oficial em PDF A3 (5 páginas prontas para plotagem)</strong> ou o arquivo <strong>AutoCAD / LibreCAD .dxf</strong> (19 layers padronizadas, 407 entidades vetoriais, 0 erros de auditoria) para entregar diretamente ao Engenheiro Civil (CREA-RO) ou Arquiteto (CAU-RO).
          </p>
        </div>
        <div class="cad-actions">
          <a class="btn btn-primary" href="{pdf_href}" target="_blank" rel="noopener">📄 Abrir Caderno Técnico A3 (PDF)</a>
          <a class="btn btn-light" href="{dxf_href}" download>⚙️ Baixar CAD (.dxf)</a>
          <a class="btn btn-ghost" href="{mem_href}" target="_blank" rel="noopener">📋 Memorial (.md)</a>
        </div>
      </div>

      <div class="tabs" id="board-tabs">
        <button class="tab-btn active" data-board="0">Prancha 01 · Implantação &amp; Microclima</button>
        <button class="tab-btn" data-board="1">Prancha 02 · Planta Baixa Cotada (1:50)</button>
        <button class="tab-btn" data-board="2">Prancha 03 · Cobertura Dupla &amp; Solar 9,9 kWp</button>
        <button class="tab-btn" data-board="3">Prancha 04 · Cortes Bioclimáticos A-A' e B-B'</button>
      </div>

      <div class="board-stage">
        <div class="board-meta">
          <div>
            <h3 id="board-title">Prancha 01 / 04 — Implantação no Lote (20×40 m), Drenagem &amp; Microclima Arbóreo</h3>
            <p id="board-desc">Zoneamento do lote de 800 m², recuos, caimentos de drenagem, cisterna de 15.000 L, jardim de chuva, ventos predominantes N/NW e posicionamento das 14 árvores estratégicas.</p>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn btn-dark" id="board-zoom-btn" type="button">🔍 Ampliar em Tela Cheia</button>
            <a class="btn btn-outline" id="board-svg-link" href="{svg_prefix}PRANCHA_01_IMPLANTACAO_MICROCLIMA.svg" target="_blank" rel="noopener">↗ Vetor SVG</a>
          </div>
        </div>
        <div class="board-frame" id="board-frame">
          <img id="board-img" src="{src_map['p1']}" alt="Prancha Arquitetônica" />
          <span class="zoom-hint">Clique para ampliar com zoom</span>
        </div>
      </div>
    </div>
  </section>

  <!-- CAPÍTULO 4: IMAGENS / RENDERS EXTERNOS E INTERNOS -->
  <section class="section alt" id="galeria">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">04 · Visualização Arquitetônica Fotorrealista</span>
        <h2>Renders Externos e Internos — Modernismo Tropical Amazônico</h2>
        <p>Oito perspectivas fiéis à planta CAD: estuque branco fosco de alta refletância (SRI &gt; 85), forros ripados em madeira cumaru/freijó, telhado branco PIR com lanternim central, esquadrias minimalistas com telas embutidas e integração total com o verde.</p>
      </div>

      <div class="tabs" id="gallery-tabs">
        <button class="tab-btn active" data-filter="all">Todas as Vistas (8)</button>
        <button class="tab-btn" data-filter="ext">Áreas Externas &amp; Quintal (4)</button>
        <button class="tab-btn" data-filter="int">Ambientes Internos (4)</button>
      </div>

      <div class="gallery-grid" id="gallery-grid">
        <article class="render-card" data-cat="ext" data-lb="0">
          <div class="render-thumb">
            <img src="{src_map['ext1']}" alt="Fachada Frontal Sul" loading="lazy" />
            <span class="render-badge">Externa 01 · Fachada Sul</span>
          </div>
          <div class="render-body">
            <h3>Fachada Principal Moderna &amp; Piso Flutuante</h3>
            <p>Garagem para 2 SUVs com cobogó ventilado a Oeste, pórtico central de 4,40 m coroado pelo lanternim, 4 degraus flutuantes vencendo o piso elevado (+0,70 m) e ala do Home Office com brises de madeira.</p>
          </div>
        </article>

        <article class="render-card" data-cat="ext" data-lb="1">
          <div class="render-thumb">
            <img src="{src_map['ext2']}" alt="Vista Aérea Lote 20x40m" loading="lazy" />
            <span class="render-badge">Externa 02 · Vista Aérea</span>
          </div>
          <div class="render-body">
            <h3>Implantação Completa no Lote 20 × 40 m</h3>
            <p>Cobertura branca PIR de baixa inclinação com 18 módulos solares (9,9 kWp), lanternim central, piscina com prainha e pergolado, bloco da sauna desacoplado à esquerda e amplo quintal arborizado com ipês.</p>
          </div>
        </article>

        <article class="render-card" data-cat="ext" data-lb="2">
          <div class="render-thumb">
            <img src="{src_map['ext3']}" alt="Área Gourmet, Piscina e Sauna" loading="lazy" />
            <span class="render-badge">Externa 03 · Lazer &amp; Sauna</span>
          </div>
          <div class="render-body">
            <h3>Varanda Gourmet, Piscina &amp; Sauna Panorâmica</h3>
            <p>Varanda de 11,6 m sombreada em madeira cumaru totalmente aberta para a sala de estar/jantar; piscina cristalina com deck atérmico claro e sauna isolada à esquerda com visor panorâmico e ducha fria.</p>
          </div>
        </article>

        <article class="render-card" data-cat="ext" data-lb="3">
          <div class="render-thumb">
            <img src="{src_map['ext4']}" alt="Perspectiva Noturna" loading="lazy" />
            <span class="render-badge">Externa 04 · Hora Azul</span>
          </div>
          <div class="render-body">
            <h3>Atmosfera Noturna &amp; Conforto Iluminado</h3>
            <p>Iluminação indireta quente (2700K) valorizando os beirais amadeirados, a linha flutuante sob a laje elevada (+0,70 m), o brilho do lanternim ventilado, a névoa acolhedora na sauna e a piscina iluminada.</p>
          </div>
        </article>

        <article class="render-card" data-cat="int" data-lb="4">
          <div class="render-thumb">
            <img src="{src_map['int1']}" alt="Sala Pé-Direito Alto 4,40m" loading="lazy" />
            <span class="render-badge">Interna 01 · Sala 69,6 m²</span>
          </div>
          <div class="render-body">
            <h3>Sala Integrada com Pé-Direito de 4,40 m &amp; Clerestório</h3>
            <p>Janelas clerestório no alto iluminando com luz difusa indireta e expulsando o ar quente por efeito chaminé; vão de 5,20 m escancarado para a varanda gourmet, piscina e bosque ao fundo.</p>
          </div>
        </article>

        <article class="render-card" data-cat="int" data-lb="5">
          <div class="render-thumb">
            <img src="{src_map['int2']}" alt="Cozinha Moderna com Ilha" loading="lazy" />
            <span class="render-badge">Interna 02 · Cozinha 15,6 m²</span>
          </div>
          <div class="render-body">
            <h3>Cozinha com Ilha Central &amp; Passa-Pratos Gourmet</h3>
            <p>Protegida do sol da tarde pelo Depósito Técnico a Oeste, integrada lateralmente à sala de jantar e aberta à frente por um vão de 3,00 m diretamente para a varanda gourmet e a piscina.</p>
          </div>
        </article>

        <article class="render-card" data-cat="int" data-lb="6">
          <div class="render-thumb">
            <img src="{src_map['int3']}" alt="Suíte Master Ventilada" loading="lazy" />
            <span class="render-badge">Interna 03 · Suíte Master 18,7 m²</span>
          </div>
          <div class="render-body">
            <h3>Suíte Master com Ventilação Cruzada Real</h3>
            <p>Pé-direito de 3,20 m, duas faces abertas (porta-balcão Norte para varanda privativa + janela Leste com venezianas articuladas e tela mosquiteiro), ventilador silencioso e difusor linear de AC embutido na sanca.</p>
          </div>
        </article>

        <article class="render-card" data-cat="int" data-lb="7">
          <div class="render-thumb">
            <img src="{src_map['int4']}" alt="Home Office de Computação" loading="lazy" />
            <span class="render-badge">Interna 04 · Home Office 16,6 m²</span>
          </div>
          <div class="render-body">
            <h3>Home Office Silencioso para Computação</h3>
            <p>Isolado da área de lazer, com bancada em L, painel ripado acústico, duas janelas protegidas por brises horizontais externos (luz natural abundante com zero ofuscamento nos monitores) e vista verde.</p>
          </div>
        </article>
      </div>
    </div>
  </section>

  <!-- CAPÍTULO 5: ANÁLISE TÉRMICA E CARTA SOLAR -->
  <section class="section dark" id="termica">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">05 · Simulação Solar &amp; Validação Térmica (ABNT NBR 15220)</span>
        <h2>Engenharia provada em números para a latitude de Campo Novo de Rondônia</h2>
        <p>Modelagem computacional executada em Python para <code>10°35'49" S, 63°36'44" W</code>, validando a eficácia dos beirais nos solstícios/equinócios, a transmitância térmica (<em>U</em>) de cada envoltório e as taxas reais de renovação de ar.</p>
      </div>

      <div class="thermal-grid">
        <div class="chart-card" onclick="openLightboxBySrc('{src_map['solar']}', 'Carta Solar Estereográfica — Campo Novo de Rondônia (-10,597°)', 'Mostra as curvas solares nos solstícios de junho (55,96° N), dezembro (77,16° S), equinócios (79,40° N), dias de sol a pino (22-23/fev e 17-19/out), o quadrante de ventos predominantes N/NW e a máscara de proteção Oeste.')">
          <img src="{src_map['solar']}" alt="Carta Solar Campo Novo de Rondônia" loading="lazy" />
          <div class="chart-cap">
            <h3>Carta Solar Estereográfica Real (-10,597°)</h3>
            <p>Sol ao Norte por 237 dias/ano (65%) e ao Sul por 128 dias/ano (35%). Beirais de 1,80–2,20 m garantem sombra total ao meio-dia em todas as estações. Clique para ampliar.</p>
          </div>
        </div>
        <div class="chart-card" onclick="openLightboxBySrc('{src_map['comp']}', 'Desempenho Térmico Comparativo — ABNT NBR 15220-2 / 15220-3', 'Comparativo direto entre construção convencional em Rondônia e a Residência Brisa Amazônica: transmitância U, carga térmica de pico a 35 °C e perfil diurno de temperatura operativa.')">
          <img src="{src_map['comp']}" alt="Comparativo de Desempenho Térmico NBR 15220" loading="lazy" />
          <div class="chart-cap">
            <h3>Desempenho Térmico Comparativo (Casa Comum vs. Projeto)</h3>
            <p>Queda de 69,9 W/m² para 3,2 W/m² no telhado (-95,4%) e de 55,0 W/m² para 9,0 W/m² na parede Oeste (-83,7%), mantendo conforto no modo passivo e 24,5 °C estáveis no modo híbrido solar.</p>
          </div>
        </div>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Elemento Construtivo / Sistema</th>
              <th>Transmitância U (W/m²·K)</th>
              <th>Fator Solar FSo (%)</th>
              <th>Fluxo de Calor no Pico (35 °C)</th>
              <th>Ganho vs. Casa Comum RO</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Telhado Convencional RO (fibrocimento/cerâmica sem ático ventilado)</td>
              <td>2,07</td>
              <td>5,39%</td>
              <td>69,9 W/m²</td>
              <td>Referência</td>
            </tr>
            <tr>
              <td><strong>Telhado Duplo PIR 50 mm Branco + Ático 1,20 m + Lanternim + Lã PET</strong></td>
              <td><strong>0,23</strong></td>
              <td><strong>0,12%</strong></td>
              <td><strong>3,2 W/m²</strong></td>
              <td><span class="gain-pill">-95,4% de calor</span></td>
            </tr>
            <tr>
              <td>Parede Convencional RO (tijolo cerâmico 9 cm + pintura média)</td>
              <td>2,25</td>
              <td>4,96%</td>
              <td>55,0 W/m²</td>
              <td>Referência</td>
            </tr>
            <tr>
              <td><strong>Parede Padrão Projeto (Bloco CCA 15 cm + Tinta Fria SRI ≥ 85)</strong></td>
              <td><strong>0,93</strong></td>
              <td><strong>0,93%</strong></td>
              <td><strong>14,8 W/m²</strong></td>
              <td><span class="gain-pill">-73,0% de calor</span></td>
            </tr>
            <tr>
              <td><strong>Parede Dupla Ventilada Oeste (Escudo c/ Câmara 7 cm + CCA 15 cm)</strong></td>
              <td><strong>0,70</strong></td>
              <td><strong>0,38%</strong></td>
              <td><strong>9,0 W/m²</strong></td>
              <td><span class="gain-pill">-83,7% de calor</span></td>
            </tr>
            <tr>
              <td><strong>Ventilação Natural Passiva (Sala 306 m³ — Chaminé + Cruzada)</strong></td>
              <td>Vento 0 km/h: <strong>1,65 m³/s</strong></td>
              <td>Brisa 6,5 km/h: <strong>4,05 m³/s</strong></td>
              <td>Aberturas: <strong>44,5% do piso</strong></td>
              <td><span class="gain-pill">19,4 a 47,6 ACH</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- CAPÍTULO 6: QUADRO INTERATIVO DE AMBIENTES -->
  <section class="section" id="ambientes">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">06 · Programa Arquitetônico Completo</span>
        <h2>Todos os 22 ambientes cotados e distribuídos por zona térmica</h2>
        <p>Filtre por zona térmica ou pesquise qualquer cômodo para conferir dimensões reais, área em m², pé-direito livre e cota de nível.</p>
      </div>

      <div class="toolbar">
        <div class="tabs" id="room-tabs" style="margin-bottom:0;">
          <button class="tab-btn active" data-zone="all">Todos (22)</button>
          <button class="tab-btn" data-zone="social">Área Social</button>
          <button class="tab-btn" data-zone="intimo">Ala Íntima &amp; Office</button>
          <button class="tab-btn" data-zone="oeste">Escudo Oeste</button>
          <button class="tab-btn" data-zone="varanda">Varandas &amp; Garagem</button>
          <button class="tab-btn" data-zone="lazer">Anexo Sauna &amp; Lazer</button>
        </div>
        <input class="search-input" id="room-search" type="search" placeholder="Filtrar ambiente (ex: suíte, sauna, cozinha)..." />
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Cód.</th>
              <th>Ambiente</th>
              <th>Zona Térmica</th>
              <th>Dimensões</th>
              <th>Área (m²)</th>
              <th>Pé-Direito</th>
              <th>Nível</th>
            </tr>
          </thead>
          <tbody id="rooms-tbody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- CAPÍTULO 7: MEMORIAL DESCRITIVO EXECUTIVO E ROTEIRO DE OBRA -->
  <section class="section alt" id="memorial">
    <div class="container">
      <div class="sec-head">
        <span class="sec-tag">07 · Memorial Descritivo Executivo &amp; Roteiro de Obra</span>
        <h2>Especificações completas de materiais, sistemas e próximos passos</h2>
        <p>Guia detalhado para orientar orçamentos, compra de materiais e passagem técnica para os projetos executivos com profissionais registrados no CREA-RO e CAU-RO.</p>
      </div>

      <div class="accordion-list">
        <details class="mem-item" open>
          <summary><span>1. Terraplenagem, Drenagem Amazônica, Piso Elevado (+0,70 m) e Aterramento Elétrico</span><span class="chev">▾</span></summary>
          <div class="mem-body">
            <ul>
              <li><strong>Alinhamento do Terreno:</strong> Platô principal em <code>+0,10 m</code> com caimento periférico obrigatório de 1,5% a 2,0% afastando águas pluviais das fundações.</li>
              <li><strong>Drenagem Profunda e Reuso:</strong> Dreno francês perimetral (tubo perfurado Ø 100 mm + brita graduada + manta geotêxtil Bidim) + <strong>cisterna subterrânea de 15.000 L</strong> com filtro <em>first-flush</em> e extravasor ligado ao Jardim de Chuva no canto NE.</li>
              <li><strong>Piso Elevado Ventilado ("Palafita Moderna"):</strong> Laje suspensa em <code>+0,70 m</code> criando vazio sanitário ventilado contínuo de 60 cm (com brita limpa sobre manta e telas metálicas perimetrais contra insetos/animais), substituindo com segurança o poço canadense de ar direto.</li>
              <li><strong>Aterramento Elétrico e Proteção contra Raios (NBR 5410 / 5419):</strong> Essencial em Rondônia (alta densidade de descargas atmosféricas) — malha dedicada TN-S (&lt; 10 Ω), DPS Classe I+II no QGBT, proteção dedicada para a usina solar e para o circuito do Home Office.</li>
            </ul>
          </div>
        </details>

        <details class="mem-item">
          <summary><span>2. Cobertura Dupla Ventilada ("Telhado Guarda-Chuva") + Usina Solar 9,9 kWp</span><span class="chev">▾</span></summary>
          <div class="mem-body">
            <ul>
              <li><strong>Camada 1 — Escudo Fotovoltaico:</strong> 18 módulos monocristalinos de 550 Wp (9,9 kWp, ~1.250 kWh/mês em Campo Novo de RO) afastados 20 cm da telha, gerando energia limpa e fazendo sombra ventilada extra sobre a cobertura.</li>
              <li><strong>Camada 2 — Telha Sanduíche PIR 50 mm Branca:</strong> Núcleo em Poliisocianurato (λ = 0,022 W/m·K, retardante a chamas) com pintura eletrostática branca SRI &gt; 90 (α ≤ 0,22), inclinação 10% e calhas galvanizadas #22 superdimensionadas para chuvas de 280+ mm/mês.</li>
              <li><strong>Camada 3 — Ático Hiperventilado + Lanternim (+6,50 m):</strong> Entrada contínua pelos beirais perfurados (com tela inox 1,2 mm) e saída central no lanternim/clerestório motorizado, expulsando o calor sob o telhado por empuxo natural.</li>
              <li><strong>Camada 4 — Barreira Radiante + Forro:</strong> Manta aluminizada dupla face (ε ≤ 0,05) + forro drywall/madeira com manta de <strong>Lã de PET 50 mm</strong> (hidrofóbica e anti-mofo).</li>
            </ul>
          </div>
        </details>

        <details class="mem-item">
          <summary><span>3. Alvenaria de Baixa Inércia, Parede Dupla Oeste (30 cm) e Tinta Fria</span><span class="chev">▾</span></summary>
          <div class="mem-body">
            <ul>
              <li><strong>Paredes Padrão (Norte, Sul, Leste):</strong> Blocos de Concreto Celular Autoclavado (CCA 15 cm, CT = 132 kJ/m²·K) ou bloco cerâmico termoacústico 14×19×39 cm, evitando acúmulo de calor diurno que esquentaria a casa à noite.</li>
              <li><strong>Acabamento Externo Refletivo:</strong> Tinta acrílica refletiva ("tinta fria") clara com Índice de Refletância Solar <strong>SRI ≥ 85</strong> (absortância α ≤ 0,25).</li>
              <li><strong>Parede Dupla Ventilada Oeste (0,30 m):</strong> Placa cimentícia / brise claro afastado 7 cm do bloco CCA 15 cm, formando câmara de ar ventilada ascendente com barreira radiante aluminizada — reduzindo 83,7% da carga térmica da tarde.</li>
              <li><strong>Garagem Oeste:</strong> Lateral em <strong>cobogós estruturais</strong> para barrar sol baixo da tarde sem reter o calor dos veículos.</li>
            </ul>
          </div>
        </details>

        <details class="mem-item">
          <summary><span>4. Esquadrias Herméticas, Vidros de Controle Solar e Telas Mosquiteiro Integradas</span><span class="chev">▾</span></summary>
          <div class="mem-body">
            <ul>
              <li><strong>Perfis:</strong> PVC ou Alumínio com ruptura térmica e borracha de dupla vedação perimetral (estanqueidade contra chuvas de vento e fumaça).</li>
              <li><strong>Vidros:</strong> Laminados de controle solar neutro com <strong>Fator Solar FS ≤ 0,35</strong> e bloqueio UV ≥ 99%.</li>
              <li><strong>Telas Mosquiteiro de Fábrica:</strong> 100% das janelas e portas-balcão (incluindo o vão de 5,20 m da sala) com telas retráteis/correr embutidas no trilho, permitindo ventilação cruzada noturna sem insetos.</li>
              <li><strong>Portas Internas:</strong> Bandeiras superiores basculantes/venezianas acústicas nos quartos para manter o fluxo rumo ao lanternim da sala mesmo com portas fechadas.</li>
            </ul>
          </div>
        </details>

        <details class="mem-item">
          <summary><span>5. Operação Híbrida Inteligente (Modo Passivo vs. Modo Blindado Anti-Fumaça)</span><span class="chev">▾</span></summary>
          <div class="mem-body">
            <ul>
              <li><strong>Modo Passivo (~9–10 meses/ano):</strong> Aberturas amplas, venezianas e clerestório abertos + ventiladores de teto silenciosos motor DC de pás largas (15–25 W).</li>
              <li><strong>Modo Blindado (Queimadas Ago–Out / Noites Extremas):</strong> Automação local (integrável via <strong>Home Assistant</strong> com sensor externo de partículas <strong>PM2.5</strong>, temperatura e chuva) fecha o clerestório motorizado; esquadrias vedam o exterior; o <strong>Renovador de Ar ERV</strong> no Depósito Técnico insufla ar puro filtrado em <strong>HEPA H13 + Carvão Ativado</strong> em leve pressão positiva; ar-condicionado Inverter/VRF silencioso mantém 23–24 °C alimentado pela usina solar.</li>
            </ul>
          </div>
        </details>

        <details class="mem-item">
          <summary><span>6. Piscina Bioclimática, Sauna Desacoplada, Home Office e Mapa Arbóreo</span><span class="chev">▾</span></summary>
          <div class="mem-body">
            <ul>
              <li><strong>Piscina (8,50 × 4,00 m) &amp; Deck:</strong> Revestimento em tom claro/pedra natural, prainha de 8,8 m² sob pergolado vazado (evita água quente demais) e deck em piso atérmico drenante claro.</li>
              <li><strong>Bloco Anexo da Sauna (Oeste):</strong> Separado por 1,40 m abertos ventilados da residência; cabine 3×3 m com isolamento interno em lã de rocha, preparada para sauna úmida a vapor (com opção mista), visor panorâmico em vidro temperado duplo para a piscina e ducha fria imediata.</li>
              <li><strong>Home Office de Computação (16,6 m²):</strong> Brises externos horizontais anti-reflexo em duas faces, porta acústica, painel ripado absorvedor, eletroduto dedicado Fibra + Cat6A até o rack no Depósito Técnico e circuito elétrico protegido com DPS + nobreak.</li>
              <li><strong>Paisagismo Microclimático (Quintal 800 m²):</strong> Barreira densa Oeste (Oiti, Clúsia, Palmeira Areca, Helicônias), Túnel de Brisa Norte com <strong>árvores de copa alta e fuste limpo</strong> (Ipê-Amarelo, Ipê-Roxo, Oiti, Pau-Mulato — sombra no chão sem travar o vento!), Pomar Regional (pitanga, acerola, limão, cupuaçu/manga-anã) e Jardim Frontal leve (Ipê-Branco, Palmeira Real).</li>
            </ul>
          </div>
        </details>
      </div>

      <div class="steps-grid">
        <div class="step-card">
          <div class="phase">Fase 1 · Terreno Real</div>
          <h3>Estudos de Campo</h3>
          <ul>
            <li>Levantamento planialtimétrico cadastral do lote escolhido em Campo Novo de RO.</li>
            <li>Sondagem de solo SPT (mínimo 3 furos) para dimensionar as fundações do piso elevado +0,70 m.</li>
            <li>Se a rua tiver outra orientação (N/L/O), ajustar o arquivo paramétrico mantendo o Escudo Oeste.</li>
          </ul>
        </div>
        <div class="step-card">
          <div class="phase">Fase 2 · Projetos Executivos</div>
          <h3>Handoff CREA-RO / CAU-RO</h3>
          <ul>
            <li>Entregar o arquivo <code>.dxf</code>, Caderno PDF A3 e Memorial para Arquiteto (CAU-RO) e Engenheiro Civil (CREA-RO).</li>
            <li>Aprovação na Prefeitura + projetos estrutural, hidrossanitário (fossa biodigestora), elétrico, SPDA e solar (Energisa RO).</li>
            <li>Emissão de RRT / ART executivas antes do início da obra.</li>
          </ul>
        </div>
        <div class="step-card">
          <div class="phase">Fase 3 · Obra Inteligente</div>
          <h3>Sequência Crítica</h3>
          <ul>
            <li>Terraplenagem, dreno francês e cisterna 15.000 L primeiro.</li>
            <li>Executar fundações, laje elevada +0,70 m, alvenaria CCA/dupla e cobrir cedo com PIR (protege das chuvas).</li>
            <li><strong>Dica de ouro:</strong> plantar as árvores do quintal logo no início das chuvas (out/nov) para já formarem sombra!</li>
          </ul>
        </div>
      </div>

      <div class="legal-note">
        <strong>Nota de Responsabilidade Técnica:</strong> Este material constitui um <strong>Anteprojeto Arquitetônico e Estudo Bioclimático Avançado</strong> elaborado para orientar decisões técnicas de altíssimo desempenho térmico. Antes da execução física em Campo Novo de Rondônia, os arquivos devem ser validados e convertidos em projetos executivos assinados (ART/RRT) por profissionais habilitados no CREA-RO e CAU-RO após sondagem SPT do terreno definitivo.
      </div>
    </div>
  </section>

  <footer>
    <div class="footer-inner">
      <div>
        <h4 class="serif">Casa Brisa Amazônica — Campo Novo de Rondônia (RO)</h4>
        <p>Projeto bioclimático completo em conformidade com a ABNT NBR 15220-3 (ZB8) e NBR 6492. Código paramétrico, arquivo CAD <code>.dxf</code>, Caderno A3 e memorial abertos para consulta e evolução.</p>
      </div>
      <div class="footer-links">
        <a class="btn btn-primary" href="{pdf_href}" target="_blank" rel="noopener">📄 Caderno PDF A3</a>
        <a class="btn btn-ghost" href="{dxf_href}" download>⚙️ Arquivo CAD .dxf</a>
        <a class="btn btn-ghost" href="https://github.com/Erick-Ferreira-A/casa-brisa-amazonica" target="_blank" rel="noopener">💻 Repositório GitHub</a>
        <button class="btn btn-ghost" onclick="window.print()" type="button">🖨️ Imprimir</button>
      </div>
    </div>
  </footer>

  <!-- LIGHTBOX COM ZOOM -->
  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true">
    <div class="lb-top">
      <div class="lb-title" id="lb-title">Visualização</div>
      <div class="lb-controls">
        <button class="lb-btn" id="lb-prev" type="button">← Anterior</button>
        <button class="lb-btn" id="lb-next" type="button">Próxima →</button>
        <button class="lb-btn" id="lb-zoom" type="button">🔍 Zoom 175%</button>
        <button class="lb-btn" id="lb-close" type="button">✕ Fechar (Esc)</button>
      </div>
    </div>
    <div class="lb-stage" id="lb-stage">
      <img id="lb-img" src="" alt="" />
    </div>
    <div class="lb-cap" id="lb-cap"></div>
  </div>

  <script>
    // Progresso de leitura
    window.addEventListener('scroll', () => {{
      const h = document.documentElement;
      const pct = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) * 100;
      document.getElementById('scroll-progress').style.width = pct + '%';
    }});

    // Dados das 4 Pranchas
    const BOARDS = [
      {{
        title: "Prancha 01 / 04 — Implantação no Lote (20×40 m), Drenagem & Microclima Arbóreo",
        desc: "Zoneamento completo dos 800 m², recuos cotados, caimentos de drenagem periférica (1,5–2%), cisterna subterrânea 15.000 L, jardim de chuva, ventos predominantes N/NW e posicionamento das 14 árvores estratégicas.",
        img: "{src_map['p1']}",
        svg: "{svg_prefix}PRANCHA_01_IMPLANTACAO_MICROCLIMA.svg"
      }},
      {{
        title: "Prancha 02 / 04 — Planta Baixa Arquitetônica Cotada e Mobiliada (Escala 1:50)",
        desc: "Layout completo dos 22 ambientes com cotas reais, parede dupla ventilada Oeste (30 cm), mobiliário em escala, arcos de abertura, tags de esquadrias (P1–P22 / J1–J10), piscina, sauna desacoplada e quadros técnicos.",
        img: "{src_map['p2']}",
        svg: "{svg_prefix}PRANCHA_02_PLANTA_BAIXA_COTADA.svg"
      }},
      {{
        title: "Prancha 03 / 04 — Cobertura Dupla PIR 50 mm, Usina Solar 9,9 kWp & Ventilação",
        desc: "Sistema Telhado Guarda-Chuva em 4 camadas (U = 0,23 W/m²·K), lanternim central de efeito chaminé (+6,50 m), 18 módulos fotovoltaicos elevados 20 cm, calhas reforçadas e descidas ligadas à cisterna.",
        img: "{src_map['p3']}",
        svg: "{svg_prefix}PRANCHA_03_COBERTURA_SOLAR_VENTILACAO.svg"
      }},
      {{
        title: "Prancha 04 / 04 — Cortes Esquemáticos Bioclimáticos A-A' (Sul→Norte) e B-B' (Oeste→Leste)",
        desc: "Demonstração geométrica do piso elevado ventilado (+0,70 m / vazio 60 cm), pé-direito de 4,40 m + lanternim, ângulos solares exatos de junho (55,96° N) e dezembro (77,16° S) e a defesa em 3 camadas contra o sol da tarde a Oeste.",
        img: "{src_map['p4']}",
        svg: "{svg_prefix}PRANCHA_04_CORTES_BIOCLIMATICOS.svg"
      }}
    ];

    let currentBoard = 0;
    const boardImg = document.getElementById('board-img');
    const boardTitle = document.getElementById('board-title');
    const boardDesc = document.getElementById('board-desc');
    const boardSvg = document.getElementById('board-svg-link');

    document.querySelectorAll('#board-tabs .tab-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#board-tabs .tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentBoard = Number(btn.dataset.board);
        const b = BOARDS[currentBoard];
        boardImg.src = b.img;
        boardTitle.textContent = b.title;
        boardDesc.textContent = b.desc;
        boardSvg.href = b.svg;
      }});
    }});

    // Lightbox items (8 Renders + 4 Pranchas)
    const RENDERS = [
      {{ src: "{src_map['ext1']}", title: "Externa 01 — Fachada Frontal Sul", cap: "Piso elevado flutuante (+0,70 m), cobogó ventilado na garagem Oeste, pórtico de 4,40 m com lanternim e Home Office com brises de madeira." }},
      {{ src: "{src_map['ext2']}", title: "Externa 02 — Vista Aérea do Lote 20×40 m", cap: "Telhado branco PIR com 18 painéis solares (9,9 kWp), lanternim central, piscina com prainha, sauna desacoplada à esquerda e bosque arborizado." }},
      {{ src: "{src_map['ext3']}", title: "Externa 03 — Área Gourmet, Piscina & Sauna", cap: "Varanda gourmet sombreada de 11,6 m integrada à sala, piscina com deck atérmico claro e sauna panorâmica com ducha fria." }},
      {{ src: "{src_map['ext4']}", title: "Externa 04 — Perspectiva Noturna (Hora Azul)", cap: "LED quente indireto nos beirais e sob a laje flutuante, lanternim iluminado, piscina turquesa e sauna acolhedora." }},
      {{ src: "{src_map['int1']}", title: "Interna 01 — Sala Integrada Pé-Direito 4,40 m", cap: "Clerestório no topo para efeito chaminé e vão de 5,20 m aberto para a varanda gourmet, piscina e árvores nativas." }},
      {{ src: "{src_map['int2']}", title: "Interna 02 — Cozinha Moderna com Ilha Central", cap: "Ilha em quartzo branco, marcenaria freijó e passa-pratos de 3,00 m integrado à área gourmet e piscina." }},
      {{ src: "{src_map['int3']}", title: "Interna 03 — Suíte Master Ventilada (18,7 m²)", cap: "Ventilação cruzada Norte + Leste, venezianas reguláveis com tela mosquiteiro, varanda privativa e AC linear discreto." }},
      {{ src: "{src_map['int4']}", title: "Interna 04 — Home Office de Computação (16,6 m²)", cap: "Estação de trabalho em L, tratamento acústico ripado e brises externos eliminando qualquer reflexo nas telas." }}
    ];

    let lbList = [];
    let lbIndex = 0;
    const lb = document.getElementById('lightbox');
    const lbImg = document.getElementById('lb-img');
    const lbTitle = document.getElementById('lb-title');
    const lbCap = document.getElementById('lb-cap');
    const lbZoomBtn = document.getElementById('lb-zoom');

    function renderLb() {{
      const item = lbList[lbIndex];
      if (!item) return;
      lbImg.classList.remove('zoomed');
      lbZoomBtn.textContent = '🔍 Zoom 175%';
      lbImg.src = item.src;
      lbTitle.textContent = `${{item.title}} (${{lbIndex + 1}}/${{lbList.length}})`;
      lbCap.textContent = item.cap;
      document.getElementById('lb-prev').style.display = lbList.length > 1 ? '' : 'none';
      document.getElementById('lb-next').style.display = lbList.length > 1 ? '' : 'none';
    }}
    function openLightbox(list, idx) {{
      lbList = list; lbIndex = idx; renderLb();
      lb.classList.add('open'); document.body.style.overflow = 'hidden';
    }}
    window.openLightboxBySrc = (src, title, cap) => openLightbox([{{ src, title, cap }}], 0);

    function closeLb() {{
      lb.classList.remove('open'); document.body.style.overflow = '';
    }}
    document.getElementById('lb-close').onclick = closeLb;
    document.getElementById('lb-prev').onclick = () => {{ lbIndex = (lbIndex - 1 + lbList.length) % lbList.length; renderLb(); }};
    document.getElementById('lb-next').onclick = () => {{ lbIndex = (lbIndex + 1) % lbList.length; renderLb(); }};
    lbZoomBtn.onclick = () => {{
      const z = lbImg.classList.toggle('zoomed');
      lbZoomBtn.textContent = z ? '🔎 Ajustar à Tela' : '🔍 Zoom 175%';
    }};
    lbImg.onclick = () => lbZoomBtn.click();
    document.getElementById('lb-stage').addEventListener('click', e => {{ if (e.target.id === 'lb-stage') closeLb(); }});
    document.addEventListener('keydown', e => {{
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') closeLb();
      if (e.key === 'ArrowRight' && lbList.length > 1) document.getElementById('lb-next').click();
      if (e.key === 'ArrowLeft' && lbList.length > 1) document.getElementById('lb-prev').click();
    }});

    // Abrir lightbox nas pranchas
    const openCurrentBoardLb = () => openLightbox(BOARDS.map(b => ({{ src: b.img, title: b.title, cap: b.desc }})), currentBoard);
    document.getElementById('board-frame').onclick = openCurrentBoardLb;
    document.getElementById('board-zoom-btn').onclick = openCurrentBoardLb;

    // Abrir lightbox e filtros na galeria
    document.querySelectorAll('.render-card').forEach(card => {{
      card.addEventListener('click', () => openLightbox(RENDERS, Number(card.dataset.lb)));
    }});
    document.querySelectorAll('#gallery-tabs .tab-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#gallery-tabs .tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const f = btn.dataset.filter;
        document.querySelectorAll('.render-card').forEach(c => {{
          c.classList.toggle('hidden', f !== 'all' && c.dataset.cat !== f);
        }});
      }});
    }});

    // Tabela interativa de 22 ambientes
    const ROOMS = {rooms_json};
    let activeZone = 'all';
    const tbody = document.getElementById('rooms-tbody');
    const searchInput = document.getElementById('room-search');

    function renderRooms() {{
      const q = (searchInput.value || '').toLowerCase().trim();
      const filtered = ROOMS.filter(r => {{
        const okZ = activeZone === 'all' || r.zone === activeZone;
        const okQ = !q || r.name.toLowerCase().includes(q) || r.code.toLowerCase().includes(q) || r.zoneLabel.toLowerCase().includes(q);
        return okZ && okQ;
      }});
      tbody.innerHTML = filtered.map(r => `
        <tr>
          <td><strong>${{r.code}}</strong></td>
          <td><strong>${{r.name}}</strong></td>
          <td><span class="zone-pill z-${{r.zone}}">${{r.zoneLabel}}</span></td>
          <td>${{r.dim}}</td>
          <td><strong>${{r.area.toFixed(2).replace('.', ',')}} m²</strong></td>
          <td>${{r.pd}}</td>
          <td>${{r.level}}</td>
        </tr>
      `).join('') || '<tr><td colspan="7" style="text-align:center;color:#64748B;">Nenhum ambiente encontrado com esse filtro.</td></tr>';
    }}
    document.querySelectorAll('#room-tabs .tab-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#room-tabs .tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeZone = btn.dataset.zone;
        renderRooms();
      }});
    }});
    searchInput.addEventListener('input', renderRooms);
    renderRooms();
  </script>
</body>
</html>
"""


def main():
    # 1. Versão Web / GitHub Pages (index.html)
    web_html = render_html(WEB_REL_PATHS, is_offline=False)
    web_path = SITE_DIR / "index.html"
    web_path.write_text(web_html, encoding="utf-8")
    print(f"Web index.html gerado: {web_path} ({web_path.stat().st_size:,} bytes)")

    # 2. Versão Single-File Offline Autocontida (imagens base64 otimizadas)
    offline_map = {}
    for k, p in MEDIA_FILES.items():
        # Pranchas com maior resolução para preservar cotas legíveis no zoom!
        mw = 2000 if k in ("p1", "p2", "p3", "p4", "comp", "solar") else 1440
        q = 86 if k in ("p1", "p2", "p3", "p4") else 82
        offline_map[k] = img_to_data_uri(p, max_w=mw, quality=q)

    offline_html = render_html(offline_map, is_offline=True)
    offline_path = SITE_DIR / "Casa_Brisa_Amazonica_Apresentacao_Offline.html"
    offline_path.write_text(offline_html, encoding="utf-8")
    print(f"Offline Single-File HTML gerado: {offline_path} ({offline_path.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
