# Casa Brisa Amazônica — Campo Novo de Rondônia (RO)

> **Mini Site Interativo de Apresentação (GitHub Pages):**  
> 🌐 **[https://erick-ferreira-a.github.io/casa-brisa-amazonica/](https://erick-ferreira-a.github.io/casa-brisa-amazonica/)**

![Fachada Frontal Sul — Residência Brisa Amazônica](assets/renders/01_fachada_frontal_sul.jpg)

Anteprojeto arquitetônico e caderno de engenharia bioclimática avançada para uma residência moderna anti-calor em **Campo Novo de Rondônia (RO)** (`10°35'49" S`, `63°36'44" W`), dimensionada segundo a **ABNT NBR 15220-2 / NBR 15220-3 (Zona Bioclimática 8)** e **ABNT NBR 6492**.

---

## Destaques de Desempenho Térmico (Calculados para Campo Novo de RO)

| Sistema Bioclimático | Resultado Obtido |
| :--- | :--- |
| **Cobertura Dupla PIR 50 mm + Ático + Lanternim + Lã PET** | `U = 0,23 W/(m²·K)` · **-95,4% de calor solar** vs. telhado comum RO |
| **Parede Dupla Ventilada Oeste (30 cm) + Escudo Funcional** | `U = 0,70 W/(m²·K)` · **-83,7% de calor da tarde (14h–18h)** |
| **Paredes Padrão Bloco CCA 15 cm + Tinta Fria (SRI ≥ 85)** | `U = 0,93 W/(m²·K)` · **-73,0% de calor** e baixa inércia noturna |
| **Piso Elevado Ventilado (`+0,70 m` / vazio sanitário 60 cm)** | Resfriamento por baixo da laje + zero umidade ascendente amazônica |
| **Efeito Chaminé (Sala 69,6 m² · PD 4,40 m + Lanternim +6,50 m)** | **19,4 renovações/hora mesmo com vento ZERO** (até 47,6 ACH com brisa) |
| **Sistema Híbrido Anti-Fumaça (Ago–Out)** | Esquadrias herméticas (FS ≤ 0,35) + ERV com filtro HEPA H13 + Solar 9,9 kWp |
| **Terreno 20 × 40 m (800 m²) · 313,5 m² construídos** | Taxa de Ocupação **39,2%** · Área Verde/Drenante **56,6% (452,5 m²)** |

---

## Como Compartilhar e Usar Este Projeto

* **Link Web (celular / WhatsApp / computador):** acesse o mini site interativo em **[erick-ferreira-a.github.io/casa-brisa-amazonica](https://erick-ferreira-a.github.io/casa-brisa-amazonica/)**.
* **Arquivo HTML Único Offline:** baixe [`Casa_Brisa_Amazonica_Apresentacao_Offline.html`](Casa_Brisa_Amazonica_Apresentacao_Offline.html) (contém o site inteiro + todas as 14 imagens embutidas para abrir sem internet).
* **Para Engenheiro Civil (CREA-RO) e Arquiteto (CAU-RO):**
  * **Caderno Técnico PDF A3 (5 páginas):** [`assets/pranchas/CADERNO_TECNICO_RESIDENCIA_BRISA_AMAZONICA_A3.pdf`](assets/pranchas/CADERNO_TECNICO_RESIDENCIA_BRISA_AMAZONICA_A3.pdf)
  * **Arquivo CAD Nativo `.dxf` (Escala 1:1, 19 Layers ABNT NBR 6492):** [`assets/cad/residencia_brisa_amazonica_campo_novo_ro.dxf`](assets/cad/residencia_brisa_amazonica_campo_novo_ro.dxf)
  * **Memorial Descritivo Executivo:** [`assets/memorial/MEMORIAL_EXECUTIVO_BIOCLIMATICO.md`](assets/memorial/MEMORIAL_EXECUTIVO_BIOCLIMATICO.md)

---

## Estrutura do Repositório

```text
casa-brisa-amazonica/
├── index.html                                     # Mini site interativo (GitHub Pages)
├── Casa_Brisa_Amazonica_Apresentacao_Offline.html # Versão autocontida (1 único arquivo)
├── assets/
│   ├── cad/               # Planta CAD nativa (.dxf) em escala 1:1 (ABNT NBR 6492)
│   ├── pranchas/          # Caderno PDF A3 + 4 Pranchas em PNG (300 DPI) e SVG vetorial
│   ├── renders/           # 8 Renders fotorrealistas (4 externos + 4 internos)
│   ├── analise_termica/   # Carta Solar, Comparativo NBR 15220 e JSON de cálculos
│   └── memorial/          # Memorial Descritivo Executivo e Roteiro de Obra
└── scripts/               # Códigos Python paramétricos (Single Source of Truth)
```

> **Nota Legal:** Este repositório apresenta um **Anteprojeto Arquitetônico e Estudo Bioclimático Avançado**. Antes da construção física em Campo Novo de Rondônia, os arquivos devem ser validados com sondagem de solo (SPT) e convertidos em projetos executivos com ART/RRT por profissionais habilitados no CREA-RO e CAU-RO.
