"""
Fonte Única de Verdade (Single Source of Truth) — Geometria Arquitetônica
Projeto: Residência Bioclimática Moderna "Brisa Amazônica"
Local: Campo Novo de Rondônia - RO (10°35'49" S, 63°36'44" W · ZB8)

Sistema de Coordenadas (Metros, escala 1:1):
  X = 0.00 (Divisa OESTE - Sol da Tarde)  --->  X = 20.00 (Divisa LESTE - Sol da Manhã)
  Y = 0.00 (Testada / RUA AO SUL)         --->  Y = 40.00 (Divisa de Fundos / NORTE)
  Z = 0.00 (Nível da Rua / Terreno Nivelado)
  Z = +0.70 m (Piso Elevado Ventilado - Vazio Sanitário de 0.60 m sob laje)
"""

from dataclasses import dataclass
from typing import List, Tuple, Dict

# Dimensões do Terreno
LOT_W = 20.00
LOT_H = 40.00

# Espessuras de Paredes (metros)
W_DUPLA = 0.30   # Parede dupla ventilada (Escudo Térmico Oeste: placa + câmara 7cm + CCA 15cm)
W_EXT = 0.20     # Parede externa padrão (Bloco CCA 15cm + reboco + tinta fria SRI>=85)
W_INT = 0.15     # Parede interna divisória

# Cotas de Nível (Z em metros)
Z_RUA = 0.00
Z_SOLO_CASA = 0.10     # Solo nivelado/drenado sob a casa
Z_PISO = 0.70          # Piso acabado elevado (vazio sanitário ventilado sob laje)
Z_FORRO_INTIMO = 3.90  # Pé-direito 3,20 m (0.70 + 3.20)
Z_FORRO_SOCIAL = 5.10  # Pé-direito 4,40 m na sala/jantar (0.70 + 4.40)
Z_LANTERNIM = 6.50     # Topo das aberturas de exaustão do efeito chaminé
Z_CUMEEIRA = 7.15      # Ponto máximo do telhado duplo PIR


@dataclass
class Room:
    code: str
    name: str
    x0: float
    y0: float
    x1: float
    y1: float
    zone: str          # 'oeste', 'social', 'intimo', 'varanda', 'lazer'
    ceiling_h: float   # pé-direito livre (m)
    level: str = "+0,70"
    is_closed: bool = True

    @property
    def width(self) -> float:
        return round(self.x1 - self.x0, 2)

    @property
    def depth(self) -> float:
        return round(self.y1 - self.y0, 2)

    @property
    def gross_area(self) -> float:
        return round(self.width * self.depth, 2)

    @property
    def center(self) -> Tuple[float, float]:
        return ((self.x0 + self.x1) / 2.0, (self.y0 + self.y1) / 2.0)


@dataclass
class Wall:
    x0: float
    y0: float
    x1: float
    y1: float
    thickness: float
    kind: str  # 'dupla_oeste', 'externa', 'interna', 'cobogo', 'baixa'


@dataclass
class Opening:
    code: str
    kind: str          # 'porta', 'porta_correr', 'porta_pivot', 'janela', 'janela_alta', 'passa_pratos'
    x0: float
    y0: float
    x1: float
    y1: float
    width: float
    height: float
    sill: float        # peitoril (m)
    swing_dir: str     # 'N', 'S', 'E', 'W', 'SLIDE', 'NONE'
    spec: str


# =============================================================================
# 1. DEFINIÇÃO DOS AMBIENTES (ZERO SOBREPOSIÇÃO, COORDENADAS EXATAS)
# =============================================================================
ROOMS: List[Room] = [
    # --- FAIXA OESTE: ESCUDO TÉRMICO (x: 1.50 -> 7.10) ---
    Room("G01", "GARAGEM COBERTA\n(2 SUVs / Caminhonetes)", 1.50, 6.00, 7.10, 12.00, "varanda", 3.20, "+0,15", False),
    Room("S01", "LAVANDERIA /\nÁREA DE SERVIÇO", 1.50, 12.00, 4.50, 15.60, "oeste", 3.20, "+0,68", True),
    Room("S02", "LAVABO\nSOCIAL", 4.50, 12.00, 7.10, 13.80, "oeste", 3.20, "+0,68", True),
    Room("S03", "DESPENSA\nVENTILADA", 4.50, 13.80, 7.10, 15.60, "oeste", 3.20, "+0,70", True),
    Room("S04", "DEPÓSITO TÉCNICO\n(Solar / ERV / QGBT)", 1.50, 15.60, 3.00, 19.40, "oeste", 3.20, "+0,68", True),
    Room("C01", "COZINHA MODERNA\nCOM ILHA INTEGRADA", 3.00, 15.60, 7.10, 19.40, "social", 3.40, "+0,70", True),

    # --- FAIXA CENTRAL: CORAÇÃO SOCIAL HIPERVENTILADO (x: 7.10 -> 13.10) ---
    Room("V01", "PÓRTICO / VARANDA\nDE ENTRADA (SUL)", 7.10, 6.00, 13.10, 7.80, "varanda", 4.40, "+0,70", False),
    Room("A01", "SALA DE ESTAR E JANTAR\nINTEGRADAS (PÉ-DIREITO 4,40m)", 7.10, 7.80, 13.10, 19.40, "social", 4.40, "+0,70", True),
    Room("V02", "VARANDA GOURMET & LOUNGE SOMBREADO\n(Churrasqueira + Mesa 8 Lug. + Estar Externo)", 1.50, 19.40, 13.10, 22.80, "varanda", 3.60, "+0,68", False),

    # --- FAIXA LESTE: ALA ÍNTIMA + HOME OFFICE (x: 13.10 -> 18.30) ---
    Room("I01", "HOME OFFICE\n(Computação / Isolado)", 13.10, 6.60, 18.30, 9.80, "intimo", 3.20, "+0,70", True),
    Room("I02", "CIRCULAÇÃO\nVENTILADA", 13.10, 9.80, 14.35, 17.80, "intimo", 3.20, "+0,70", True),
    Room("I03", "QUARTO 01\n(Sol Manhã)", 14.35, 9.80, 18.30, 13.00, "intimo", 3.20, "+0,70", True),
    Room("I04", "BANHO\nSOCIAL", 14.35, 13.00, 18.30, 14.60, "intimo", 3.20, "+0,68", True),
    Room("I05", "QUARTO 02\n(Sol Manhã)", 14.35, 14.60, 18.30, 17.80, "intimo", 3.20, "+0,70", True),
    Room("I06", "CLOSET\nVENTILADO", 13.10, 17.80, 15.70, 19.80, "intimo", 3.20, "+0,70", True),
    Room("I07", "BANHO\nMASTER", 15.70, 17.80, 18.30, 19.80, "intimo", 3.20, "+0,68", True),
    Room("I08", "SUÍTE MASTER\n(Brisa Norte + Sol Manhã)", 13.10, 19.80, 18.30, 23.40, "intimo", 3.20, "+0,70", True),
    Room("V03", "VARANDA PRIVATIVA\nSUÍTE MASTER", 13.10, 23.40, 18.30, 24.80, "varanda", 3.20, "+0,68", False),

    # --- BLOCO ANEXO DE LAZER OESTE (DESACOPLADO TERMICAMENTE: y: 24.20 -> 29.20) ---
    Room("L01", "BANHO / VESTIÁRIO\nEXTERNO", 1.50, 24.20, 3.90, 26.20, "lazer", 3.00, "+0,40", True),
    Room("L02", "CASA DE MÁQUINAS\n(Piscina + Sauna)", 3.90, 24.20, 6.30, 26.20, "lazer", 3.00, "+0,40", True),
    Room("L03", "SAUNA ÚMIDA / MISTA\n(Visor p/ Piscina)", 1.50, 26.20, 4.50, 29.20, "lazer", 2.60, "+0,40", True),
    Room("L04", "DUCHA FRIA &\nDESCANSO", 4.50, 26.20, 6.30, 29.20, "lazer", 3.00, "+0,40", False),
]

# Piscina e Deck Atérmico (Retângulos)
POOL_RECT = (7.80, 25.00, 16.30, 29.00)        # 8.50 x 4.00 m = 34.0 m²
POOL_PRAINHA = (14.10, 25.00, 16.30, 29.00)    # 2.20 x 4.00 m = 8.8 m² (espelho raso sob pergolado)
DECK_RECT = (6.30, 22.80, 18.30, 30.20)        # Deck atérmico drenante claro
PERGOLA_RECT = (13.60, 24.70, 17.10, 29.40)    # Pergolado de alumínio amadeirado sobre prainha
CISTERNA_RECT = (1.80, 30.60, 4.30, 33.60)     # Cisterna subterrânea 15.000 L (2.5 x 3.0 x 2.0 m)

# =============================================================================
# 2. PAREDES PRINCIPAIS (EIXO / SEGMENTOS COM ESPESSURAS REAIS)
# =============================================================================
WALLS: List[Wall] = [
    # --- Fachada OESTE: PAREDE DUPLA VENTILADA (0.30 m) ---
    Wall(1.65, 12.00, 1.65, 22.80, W_DUPLA, "dupla_oeste"),  # Lavanderia, Depósito, Fundo Gourmet
    Wall(1.65, 24.20, 1.65, 29.20, W_DUPLA, "dupla_oeste"),  # Bloco Sauna / Banho Externo
    # Cobogó ventilado lateral Oeste da Garagem (permite vento e bloqueia sol baixo da tarde)
    Wall(1.65, 6.00, 1.65, 12.00, 0.20, "cobogo"),

    # --- Parede Norte Garagem / Sul Bloco Serviço (y = 12.00) ---
    Wall(1.65, 12.00, 7.10, 12.00, W_EXT, "externa"),

    # --- Fachada SUL (Frente da Casa) ---
    Wall(7.10, 7.80, 13.10, 7.80, W_EXT, "externa"),         # Fachada Sul da Sala
    Wall(13.10, 6.60, 18.30, 6.60, W_EXT, "externa"),        # Fachada Sul do Home Office
    Wall(13.10, 6.60, 13.10, 7.80, W_EXT, "externa"),        # Recuo volumétrico Home Office/Pórtico

    # --- Fachada LESTE (Sol da Manhã - Bloco CCA 15cm + Brises Externos) ---
    Wall(18.20, 6.60, 18.20, 23.40, W_EXT, "externa"),       # Home Office, Q1, BSocial, Q2, BMaster, Suíte

    # --- Fachada NORTE (Corpo Principal) ---
    Wall(3.00, 19.40, 13.10, 19.40, W_EXT, "externa"),       # Divisa Cozinha/Sala <-> Varanda Gourmet (com grandes aberturas)
    Wall(1.65, 19.40, 3.00, 19.40, W_EXT, "externa"),        # Fundo Depósito Técnico
    Wall(13.10, 23.40, 18.20, 23.40, W_EXT, "externa"),      # Fachada Norte da Suíte Master

    # --- Eixos Divisórios Internos (Faixa Oeste <-> Social) ---
    Wall(7.10, 7.80, 7.10, 15.60, W_INT, "interna"),         # Entre Garagem/Lavabo/Despensa e Sala (ABERTO de 15.60 a 19.40 p/ Cozinha Integrada!)
    Wall(4.50, 12.00, 4.50, 15.60, W_INT, "interna"),        # Entre Lavanderia e Lavabo/Despensa
    Wall(4.50, 13.80, 7.10, 13.80, W_INT, "interna"),        # Entre Lavabo e Despensa
    Wall(1.65, 15.60, 7.10, 15.60, W_INT, "interna"),        # Entre Serviço/Despensa e Depósito/Cozinha
    Wall(3.00, 15.60, 3.00, 19.40, W_INT, "interna"),        # Entre Depósito Técnico e Cozinha

    # --- Eixos Divisórios Internos (Social <-> Ala Íntima Leste) ---
    Wall(13.10, 7.80, 13.10, 23.40, W_INT, "interna"),       # Parede Leste da Sala / Parede Oeste da Ala Íntima
    Wall(13.10, 9.80, 18.20, 9.80, W_INT, "interna"),        # Divisa Home Office / Circulação + Q1
    Wall(14.35, 9.80, 14.35, 17.80, W_INT, "interna"),       # Parede Leste do Corredor (portas Q1, BSoc, Q2)
    Wall(14.35, 13.00, 18.20, 13.00, W_INT, "interna"),      # Divisa Q1 / Banho Social
    Wall(14.35, 14.60, 18.20, 14.60, W_INT, "interna"),      # Divisa Banho Social / Q2
    Wall(13.10, 17.80, 18.20, 17.80, W_INT, "interna"),      # Divisa Q2+Corredor / Closet+Banho Master
    Wall(15.70, 17.80, 15.70, 19.80, W_INT, "interna"),      # Divisa Closet / Banho Master
    Wall(13.10, 19.80, 18.20, 19.80, W_INT, "interna"),      # Divisa Closet+Banho Master / Dormitório Master

    # --- Bloco Anexo Lazer Oeste (Sauna + Banho Externo + Máquinas) ---
    Wall(1.65, 24.20, 6.30, 24.20, W_EXT, "externa"),        # Parede Sul do Anexo
    Wall(6.20, 24.20, 6.20, 26.20, W_EXT, "externa"),        # Parede Leste Casa de Máquinas
    Wall(3.90, 24.20, 3.90, 26.20, W_INT, "interna"),        # Divisa Banho Ext / Casa de Máquinas
    Wall(1.65, 26.20, 6.30, 26.20, W_EXT, "externa"),        # Divisa Banho+Máquinas / Sauna+Ducha
    Wall(4.50, 26.20, 4.50, 29.20, W_EXT, "externa"),        # Parede Leste da Sauna (c/ grande visor de vidro!)
    Wall(1.65, 29.20, 4.50, 29.20, W_EXT, "externa"),        # Parede Norte da Sauna
]

# Pilares aparentes modernos (garagem, varanda gourmet, pórtico entrada, ducha/anexo)
PILLARS: List[Tuple[float, float, float, float]] = [
    (1.65, 6.15, 0.30, 0.30),
    (7.05, 6.15, 0.30, 0.30),
    (13.05, 6.15, 0.30, 0.30),
    (1.65, 22.65, 0.30, 0.30),
    (7.05, 22.65, 0.30, 0.30),
    (13.05, 22.65, 0.30, 0.30),
    (18.15, 24.65, 0.25, 0.25),
    (13.25, 24.65, 0.25, 0.25),
    (6.15, 29.05, 0.25, 0.25),
]

# =============================================================================
# 3. ESQUADRIAS — PORTAS E JANELAS BIOCLIMÁTICAS (TODAS COM TELA MOSQUITEIRO)
# =============================================================================
OPENINGS: List[Opening] = [
    # --- PORTAS EXTERNAS E GRANDES VÃOS INTEGRADOS ---
    Opening("P1", "porta_pivot", 8.00, 7.80, 9.40, 7.80, 1.40, 2.50, 0.00, "N",
            "Porta pivotante madeira maciça certificada c/ vedação perimetral + bandeira alta"),
    Opening("P2", "porta_correr", 9.60, 7.80, 12.60, 7.80, 3.00, 2.50, 0.00, "SLIDE",
            "Esquadria correr 3 folhas (PVC/Alum. ruptura térmica) + vidro FS<=0,35 + tela mosquiteiro"),
    Opening("P3", "porta_correr", 7.50, 19.40, 12.70, 19.40, 5.20, 2.60, 0.00, "SLIDE",
            "Grande vão correr 4 folhas embutidas (abertura 80%) Sala<->Varanda + tela retrátil"),
    Opening("P4", "passa_pratos", 3.50, 19.40, 6.50, 19.40, 3.00, 1.40, 1.00, "SLIDE",
            "Janela/balcão gourmet correr 3 folhas integrando Cozinha à Varanda Gourmet + tela"),
    Opening("P5", "porta_correr", 14.30, 23.40, 17.10, 23.40, 2.80, 2.40, 0.00, "SLIDE",
            "Porta-balcão Suíte Master (veneziana ventilada + vidro FS<=0,35 + tela mosquiteiro)"),
    Opening("P6", "porta", 3.20, 12.00, 4.10, 12.00, 0.90, 2.20, 0.00, "N",
            "Acesso protegido Garagem -> Lavanderia (porta veneziana ventilada)"),
    Opening("P7", "porta", 1.65, 16.80, 1.65, 17.70, 0.90, 2.20, 0.00, "E",
            "Acesso técnico externo Depósito Solar/ERV (porta veneziana metálica isolada)"),
    Opening("P8", "porta", 1.65, 13.30, 1.65, 14.20, 0.90, 2.20, 0.00, "E",
            "Acesso de serviço Lavanderia <-> Corredor Oeste"),

    # --- PORTAS INTERNAS (COM BANDEIRA VENTILADA P/ VENTILAÇÃO CRUZADA) ---
    Opening("P9", "porta", 7.10, 12.45, 7.10, 13.25, 0.80, 2.20, 0.00, "W",
            "Porta Lavabo Social"),
    Opening("P10", "porta", 5.40, 15.60, 6.20, 15.60, 0.80, 2.20, 0.00, "S",
            "Porta Despensa (com veneziana baixa/alta p/ troca de ar)"),
    Opening("P11", "porta", 3.60, 15.60, 4.40, 15.60, 0.80, 2.20, 0.00, "S",
            "Porta interna Cozinha <-> Lavanderia"),
    Opening("P12", "porta", 13.10, 8.30, 13.10, 9.20, 0.90, 2.20, 0.00, "E",
            "Porta acústica Home Office (vedação dupla + conforto trabalho remoto)"),
    Opening("P13", "porta", 13.10, 10.20, 13.10, 11.40, 1.20, 2.40, 0.00, "SLIDE",
            "Painel ripado vazado de correr Sala <-> Circulação Íntima (mantém fluxo de ar)"),
    Opening("P14", "porta", 14.35, 10.60, 14.35, 11.45, 0.85, 2.20, 0.00, "E",
            "Porta Quarto 01 com bandeira superior basculante ventilada"),
    Opening("P15", "porta", 14.35, 13.40, 14.35, 14.20, 0.80, 2.20, 0.00, "E",
            "Porta Banho Social"),
    Opening("P16", "porta", 14.35, 15.40, 14.35, 16.25, 0.85, 2.20, 0.00, "E",
            "Porta Quarto 02 com bandeira superior basculante ventilada"),
    Opening("P17", "porta", 13.35, 17.80, 14.25, 17.80, 0.90, 2.20, 0.00, "N",
            "Porta entrada Suíte Master (via Closet)"),
    Opening("P18", "porta", 15.70, 18.40, 15.70, 19.20, 0.80, 2.20, 0.00, "E",
            "Porta Banho Master"),
    Opening("P19", "porta_correr", 13.80, 19.80, 15.00, 19.80, 1.20, 2.20, 0.00, "SLIDE",
            "Passagem Closet <-> Dormitório Suíte Master (porta ripada ventilada)"),
    Opening("P20", "porta", 2.40, 24.20, 3.20, 24.20, 0.80, 2.15, 0.00, "N",
            "Porta Banho/Vestiário Externo"),
    Opening("P21", "porta", 4.70, 24.20, 5.50, 24.20, 0.80, 2.15, 0.00, "N",
            "Porta técnica ventilada Casa de Máquinas"),
    Opening("P22", "porta", 4.50, 26.50, 4.50, 27.30, 0.80, 2.10, 0.00, "E",
            "Porta de vidro temperado isolado da Sauna -> Ducha Fria"),

    # --- JANELAS BIOCLIMÁTICAS ---
    Opening("J1", "janela", 14.30, 6.60, 17.10, 6.60, 2.80, 1.40, 0.90, "NONE",
            "Janela Sul Home Office (vidro FS<=0,35 + brise horizontal + tela mosquiteiro)"),
    Opening("J2", "janela", 18.20, 7.30, 18.20, 9.10, 1.80, 1.40, 0.90, "NONE",
            "Janela Leste Home Office (veneziana articulada anti-ofuscamento + tela)"),
    Opening("J3", "janela", 18.20, 10.40, 18.20, 12.40, 2.00, 1.50, 0.85, "NONE",
            "Janela Quarto 01 Leste (veneziana ventilada + vidro controle solar + tela)"),
    Opening("J4", "janela_alta", 18.20, 13.30, 18.20, 14.30, 1.00, 0.70, 1.70, "NONE",
            "Maxim-ar Banho Social Leste + tela inox"),
    Opening("J5", "janela", 18.20, 15.20, 18.20, 17.20, 2.00, 1.50, 0.85, "NONE",
            "Janela Quarto 02 Leste (veneziana ventilada + vidro controle solar + tela)"),
    Opening("J6", "janela_alta", 18.20, 18.20, 18.20, 19.40, 1.20, 0.80, 1.60, "NONE",
            "Maxim-ar duplo Banho Master Leste + tela inox"),
    Opening("J7", "janela", 18.20, 20.60, 18.20, 22.60, 2.00, 1.50, 0.85, "NONE",
            "Janela Leste Suíte Master (ventilação cruzada c/ P5 Norte + veneziana + tela)"),
    Opening("J8", "janela_alta", 1.65, 14.35, 1.65, 15.35, 1.00, 0.80, 1.50, "NONE",
            "Janela alta ventilada Lavanderia (protegida por brise vertical Oeste)"),
    Opening("J9", "janela", 4.50, 27.45, 4.50, 28.95, 1.50, 1.40, 0.80, "NONE",
            "Visor panorâmico de vidro temperado duplo da Sauna voltado para Piscina"),
    Opening("J10", "janela_alta", 1.65, 24.70, 1.65, 25.70, 1.00, 0.60, 1.70, "NONE",
            "Ventilação permanente Banho Externo (com brise Oeste)"),
    # Clerestório / Lanternim (indicado no quadro de esquadrias e cortes)
    Opening("CL1", "janela_alta", 7.50, 13.60, 12.70, 13.60, 9.60, 0.85, 4.55, "NONE",
            "Janelas Clerestório / Lanternim motorizadas (ambos os lados L/O) p/ Efeito Chaminé + tela"),
]

# =============================================================================
# 4. ARBORIZAÇÃO ESTRATÉGICA E MICROCLIMA DO QUINTAL GRANDE
#    (x, y, raio_copa_m, categoria, especie)
# =============================================================================
TREES: List[Tuple[float, float, float, str, str]] = [
    # Barreira Arbórea Densa a OESTE / NOROESTE (bloqueia sol baixo 15h-18h!)
    (0.75, 10.5, 0.95, "barreira_oeste", "Palmeira Areca / Helicônia Alta"),
    (0.75, 15.0, 0.95, "barreira_oeste", "Palmeira Areca / Brise Verde"),
    (0.75, 20.5, 1.05, "barreira_oeste", "Clúsia / Podocarpo Alto"),
    (0.85, 26.5, 1.05, "barreira_oeste", "Clúsia / Barreira Oeste"),
    (2.40, 35.8, 2.30, "copa_alta_nw", "Oiti (Licania tomentosa - sombra densa NW)"),
    (6.20, 37.5, 2.40, "copa_alta_nw", "Ipê-Amarelo (copa alta, fuste limpo)"),

    # Túnel de Brisa Fresca ao NORTE (copa alta > 3,5m: sombreia solo sem bloquear vento!)
    (11.00, 36.8, 2.50, "copa_alta_norte", "Oiti / Pau-Mulato (fuste limpo, brisa N)"),
    (16.20, 36.5, 2.40, "copa_alta_norte", "Ipê-Roxo / Árvore Nativa Amazônica"),

    # Pomar Produtivo Regional (Fundo Leste/Nordeste do Quintal Grande)
    (17.60, 32.0, 1.60, "pomar", "Pitangueira / Aceroleira"),
    (14.50, 32.6, 1.55, "pomar", "Limoeiro Taiti"),
    (9.20, 33.2, 1.65, "pomar", "Mangueira Anã / Cupuaçuzeiro"),

    # Jardim Frontal Sombreado (SUL) - nos canteiros livres (sem bloquear acesso de veículos/pedestres!)
    (17.20, 3.1, 1.90, "jardim_sul", "Ipê-Branco / Resedá (sombra frontal)"),
    (13.10, 2.7, 1.40, "jardim_sul", "Palmeira Real / Jardim Sul"),
    (7.80, 2.9, 1.15, "jardim_sul", "Palmeira / Canteiro Central"),
]


def compute_area_summary() -> Dict[str, float]:
    fechada_principal = sum(r.gross_area for r in ROOMS if r.is_closed and r.zone != "lazer")
    fechada_lazer = sum(r.gross_area for r in ROOMS if r.is_closed and r.zone == "lazer")
    coberta_aberta = sum(r.gross_area for r in ROOMS if not r.is_closed)
    piscina = (POOL_RECT[2] - POOL_RECT[0]) * (POOL_RECT[3] - POOL_RECT[1])
    total_coberta = round(fechada_principal + fechada_lazer + coberta_aberta, 2)
    taxa_ocupacao = round((total_coberta / (LOT_W * LOT_H)) * 100.0, 1)
    # Área impermeável aproximada: projeção casa + anexo + piscina (deck e passeios são drenantes!)
    impermeavel = total_coberta + piscina
    permeavel = round((LOT_W * LOT_H) - impermeavel, 2)
    taxa_permeab = round((permeavel / (LOT_W * LOT_H)) * 100.0, 1)
    return {
        "area_terreno_m2": LOT_W * LOT_H,
        "area_fechada_principal_m2": round(fechada_principal, 2),
        "area_fechada_anexo_sauna_m2": round(fechada_lazer, 2),
        "area_coberta_aberta_m2": round(coberta_aberta, 2),
        "area_construida_total_m2": total_coberta,
        "area_piscina_m2": round(piscina, 2),
        "taxa_ocupacao_pct": taxa_ocupacao,
        "area_permeavel_verde_drenante_m2": permeavel,
        "taxa_permeabilidade_pct": taxa_permeab,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(compute_area_summary(), indent=2, ensure_ascii=False))
    for r in ROOMS:
        print(f"{r.code:4s} | {r.name.replace(chr(10), ' '):46s} | {r.width:5.2f} x {r.depth:5.2f} = {r.gross_area:6.2f} m²")
