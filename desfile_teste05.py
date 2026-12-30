import base64
from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image


# Pasta da imagem: "imagem", ao lado deste arquivo .py
PASTA_IMAGEM = Path(__file__).resolve().parent / "imagem"


def localizar_logo():
    """Procura a logo na pasta imagem (aceita PNG ou JPG)."""
    for nome in ("logo_purao.png", "logo_purao.jpg", "logo_purao.jpeg"):
        caminho = PASTA_IMAGEM / nome
        if caminho.exists():
            return caminho
    return None


ARQUIVO_LOGO = localizar_logo()
ICONE_PAGINA = Image.open(ARQUIVO_LOGO) if ARQUIVO_LOGO else "✨"

st.set_page_config(
    page_title="Purão Interior | Votação e Apuração Oficial",
    page_icon=ICONE_PAGINA,
    layout="wide",
)

# ========================================================================= #
# CONFIGURAÇÕES DO EVENTO (EDITE A SENHA E OS JURADOS AQUI)
# ========================================================================= #
SENHA_APURACAO = "purao2026"       # Acesso à aba Apuração Oficial
SENHA_EXCLUIR_VOTO = "excluir2026"  # Exclusão de voto específico
SENHA_BAIXAR_PLANILHA = "baixar2026"  # Download da planilha oficial
SENHA_LIMPAR_NOTAS = "limpar2026"  # Limpeza de todas as notas

JURADOS_OFICIAIS = [
    "Jurado(a) 01 — Nome Completo",
    "Jurado(a) 02 — Nome Completo",
    "Jurado(a) 03 — Nome Completo",

]

MODELOS_OFICIAIS = [
    {"modelo": "Simara", "localidade": "Lagoa do Feijão"},
    {"modelo": "Stefane Hellen", "localidade": "Purão Trairi"},
    {"modelo": "Meciane", "localidade": "Passa Lição"},
    {"modelo": "Patricia Garcêz", "localidade": "Várzea do Mundaú"},
    {"modelo": "Maiza", "localidade": "Zeaires"},
    {"modelo": "Laryssa", "localidade": "Cajazeiras Trairi"},
    {"modelo": "Gabriele", "localidade": "Marregas"},
    {"modelo": "Larissa Santo", "localidade": "Santana Córrego Fundo"},
]

ETAPAS_DESFILE = {
    "Apresentação": (
        "Avalia condicionamento físico, confiança, fluidez na caminhada "
        "e postura corporal na passarela."
    ),
    "Traje típico ou temático": (
        "Destaca referências culturais, regionais ou criativas ligadas "
        "à origem ou ao tema do concurso."
    ),
    "Traje de gala": (
        "Observa elegância, caimento do vestido, ritmo dos passos "
        "e expressão facial."
    ),
}

COLUNAS_VOTOS = [
    "data_hora",
    "nome_jurado",
    "categoria_votacao",
    "etapa",
    "modelo",
    "criatividade_identidade",
    "caimento_acabamento",
    "passarela_harmonia",
    "nota_media",
    "comentario",
]

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dados_evento"
DATA_DIR.mkdir(parents=True, exist_ok=True)
ARQUIVO_VOTOS = DATA_DIR / "votos_purao_interior.csv"


# ========================================================================= #
# IDENTIDADE VISUAL
# Cores extraídas da logo: azul royal da igreja, amarelo da moldura, verde do
# cajueiro e vermelho da faixa (reservado para alertas e ações destrutivas).
# ========================================================================= #
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Albert+Sans:wght@400;500;600;700&family=Bodoni+Moda:opsz,wght@6..96,500;6..96,700&display=swap');

:root {
  --anil: #011989;
  --anil-escuro: #000F5C;
  --ouro: #FEDA05;
  --ouro-claro: #FFF0A0;
  --renda: #F6F7F9;
  --papel: #FFFFFF;
  --tinta: #101635;
  --tinta-suave: #4F5675;
  --linha: #DDE0E8;
  --alerta: #D10A0A;
  --lago: #1274F6;
  --cajueiro: #428807;
  --serifa: 'Bodoni Moda', Georgia, 'Times New Roman', serif;
  --sans: 'Albert Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}

.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea,
.stApp button, .stApp div[data-baseweb="select"] *,
.stApp [data-testid="stMetric"] * { font-family: var(--sans); }
.stApp { background: var(--renda); color: var(--tinta); color-scheme: light; }
.block-container { max-width: 1080px; padding-top: 1.75rem; padding-bottom: 4rem; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
hr { border-color: var(--linha) !important; margin: 1.5rem 0 !important; }

.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  font-family: var(--serifa); color: var(--anil); font-weight: 700;
  letter-spacing: -0.01em; font-optical-sizing: auto;
}
.stApp h3 { font-size: 1.55rem; }

/* Cabeçalho do evento: treliça dourada evocando a renda */
.hero {
  position: relative; display: flex; flex-wrap: wrap; align-items: flex-end;
  justify-content: space-between; gap: 1.5rem 2rem;
  padding: 2.75rem 2.5rem; margin-bottom: 1.75rem; border-radius: 4px;
  background-color: var(--anil);
  background-image:
    repeating-linear-gradient(45deg, rgba(254,218,5,.14) 0 1px, transparent 1px 16px),
    repeating-linear-gradient(-45deg, rgba(254,218,5,.14) 0 1px, transparent 1px 16px);
}
.hero::after {
  content: ""; position: absolute; inset: 10px; pointer-events: none;
  border: 1px solid rgba(254,218,5,.65); border-radius: 2px;
}
.hero-marca, .hero-dados { position: relative; z-index: 1; }
.hero-marca { display: flex; flex-wrap: wrap; align-items: center; gap: 1.5rem 1.75rem; }
.logo-evento { height: 220px; width: auto; max-width: 100%; display: block; }
.logo-aba { display: flex; justify-content: center; margin: .25rem 0 1.5rem; }
.hero-titulo {
  font-family: var(--serifa); font-weight: 700; color: #fff;
  font-size: clamp(2rem, 5vw, 3.4rem); line-height: 1.05; letter-spacing: -0.015em;
}
.hero-sub { margin-top: .6rem; font-size: 1.05rem; color: var(--ouro-claro); }
.hero-dados { display: flex; gap: 1.75rem; }
.hero-dado { padding-left: .9rem; border-left: 1px solid rgba(254,218,5,.8); }
.hero-dado b {
  display: block; font-family: var(--serifa); font-size: 1.9rem;
  line-height: 1; color: #fff; font-weight: 700;
}
.hero-dado span { font-size: .85rem; color: var(--ouro-claro); }

/* Títulos de seção e destaques */
.secao { margin: .5rem 0 1.25rem; }
.secao-titulo {
  font-family: var(--serifa); font-weight: 700; font-size: 1.9rem;
  line-height: 1.15; color: var(--anil);
}
.secao-sub { margin-top: .3rem; color: var(--tinta-suave); }
.bloco-titulo { font-weight: 700; color: var(--anil); margin: 1.25rem 0 .1rem; font-size: 1.05rem; }
.bloco-sub { color: var(--tinta-suave); font-size: .9rem; margin-bottom: .75rem; }
.destaque {
  background: var(--papel); border: 1px solid var(--linha);
  border-left: 4px solid var(--ouro); border-radius: 4px;
  padding: 1rem 1.25rem; margin: .5rem 0 1.25rem;
}
.destaque-titulo { font-weight: 700; color: var(--anil); margin-bottom: .2rem; }
.destaque-texto { line-height: 1.55; }

/* Acesso restrito */
.acesso { text-align: center; padding: .5rem 0 .25rem; }
.acesso-icone {
  width: 56px; height: 56px; border-radius: 50%; background: var(--anil);
  display: inline-flex; align-items: center; justify-content: center; margin-bottom: .9rem;
}
.acesso-titulo { font-family: var(--serifa); font-weight: 700; font-size: 1.6rem; color: var(--anil); }
.acesso-texto { color: var(--tinta-suave); margin: .35rem 0 .5rem; }

/* Pódio */
.podio { display: flex; align-items: flex-end; justify-content: center; gap: 1rem; margin: 1rem 0 2rem; }
.podio-col { flex: 1 1 0; min-width: 0; max-width: 290px; text-align: center; }
.podio-info {
  background: var(--papel); border: 1px solid var(--linha); border-bottom: none;
  border-radius: 4px 4px 0 0; padding: 1.1rem .75rem 1rem;
}
.pos-1 .podio-info { border-top: 3px solid var(--ouro); }
.podio-nome {
  font-family: var(--serifa); font-weight: 700; font-size: 1.35rem;
  line-height: 1.15; color: var(--anil); overflow-wrap: anywhere;
}
.podio-local { margin-top: .2rem; font-size: .9rem; color: var(--tinta-suave); }
.podio-nota { margin-top: .75rem; font-family: var(--serifa); font-weight: 700; font-size: 2rem; line-height: 1; }
.podio-nota small { font-family: var(--sans); font-weight: 500; font-size: .9rem; color: var(--tinta-suave); }
.podio-votos { margin-top: .3rem; font-size: .85rem; color: var(--tinta-suave); }
.podio-base {
  display: flex; align-items: center; justify-content: center;
  font-family: var(--serifa); font-weight: 700; font-size: 2.4rem; color: var(--anil-escuro);
}
.pos-1 .podio-base { height: 120px; background: var(--ouro); }
.pos-2 .podio-base { height: 88px; background: #B9BECB; }
.pos-3 .podio-base { height: 64px; background: #C98F63; }

/* Abas */
.stTabs [data-baseweb="tab-list"] { gap: .25rem; }
.stTabs [data-baseweb="tab-border"] { background-color: var(--linha); }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--ouro); height: 3px; }
.stTabs [data-baseweb="tab"] { height: 3rem; padding: 0 1.1rem; color: var(--tinta-suave); font-weight: 600; }
.stTabs [data-baseweb="tab"][aria-selected="true"] { color: var(--anil); }

/* Campos e formulário */
[data-testid="stWidgetLabel"] p { font-weight: 600; font-size: .92rem; color: var(--tinta); }
.stApp [data-baseweb="select"] > div, .stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="textarea"] { border-radius: 4px; border-color: var(--linha); background: var(--papel); }
[data-testid="stForm"] {
  background: var(--papel); border: 1px solid var(--linha);
  border-top: 3px solid var(--ouro); border-radius: 4px; padding: 1.75rem 1.75rem 1.5rem;
}
[data-testid="stExpander"] details {
  background: var(--papel); border: 1px solid var(--linha); border-radius: 4px;
}
[data-testid="stAlert"] { border-radius: 4px; }
[data-testid="stMetric"] {
  background: var(--papel); border: 1px solid var(--linha);
  border-left: 3px solid var(--ouro); border-radius: 4px; padding: 1rem 1.25rem;
}
[data-testid="stMetricValue"] { font-family: var(--serifa); color: var(--anil); }
[data-testid="stMetricLabel"] p { color: var(--tinta-suave); }

/* Botões */
.stApp button[kind^="secondary"], .stApp [data-testid^="stBaseButton-secondary"] {
  border-radius: 4px; border: 1px solid var(--anil); background: var(--papel);
  color: var(--anil); font-weight: 600;
}
.stApp button[kind^="secondary"] p, .stApp [data-testid^="stBaseButton-secondary"] p { color: var(--anil); }
.stApp button[kind^="secondary"]:hover, .stApp [data-testid^="stBaseButton-secondary"]:hover {
  background: var(--anil); border-color: var(--anil);
}
.stApp button[kind^="secondary"]:hover p, .stApp [data-testid^="stBaseButton-secondary"]:hover p { color: #fff; }
.stApp button[kind^="primary"], .stApp [data-testid^="stBaseButton-primary"] {
  border-radius: 4px; border: 1px solid var(--anil); background: var(--anil);
  min-height: 2.9rem; font-weight: 600;
}
.stApp button[kind^="primary"] p, .stApp [data-testid^="stBaseButton-primary"] p { color: #fff; }
.stApp button[kind^="primary"]:hover, .stApp [data-testid^="stBaseButton-primary"]:hover {
  background: var(--anil-escuro); border-color: var(--ouro);
}
.stApp button:focus-visible { outline: 2px solid var(--ouro); outline-offset: 2px; }
.st-key-btn_limpar_tudo button { background: var(--alerta) !important; border-color: var(--alerta) !important; }
.st-key-btn_limpar_tudo button:disabled { opacity: .4; }
[class*="st-key-btn_excluir_"] button { border-color: var(--alerta) !important; }
[class*="st-key-btn_excluir_"] button p { color: var(--alerta) !important; }
[class*="st-key-btn_excluir_"] button:hover { background: var(--alerta) !important; }
[class*="st-key-btn_excluir_"] button:hover p { color: #fff !important; }

@media (max-width: 640px) {
  .hero { padding: 2rem 1.4rem; }
  .logo-evento { height: 160px; }
  .hero-dados { gap: 1rem; }
  .podio { gap: .4rem; }
  .podio-info { padding: .8rem .4rem; }
  .podio-nome { font-size: 1rem; }
  .podio-nota { font-size: 1.5rem; }
  [data-testid="stForm"] { padding: 1.25rem 1rem; }
}
"""

st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


@st.cache_data
def logo_html() -> str:
    """Logo do evento embutida em base64 (vazio se o arquivo não existir)."""
    if ARQUIVO_LOGO is None:
        return ""
    tipo = "png" if ARQUIVO_LOGO.suffix.lower() == ".png" else "jpeg"
    dados = base64.b64encode(ARQUIVO_LOGO.read_bytes()).decode()
    return (
        f'<img class="logo-evento" src="data:image/{tipo};base64,{dados}" '
        'alt="Logo Purão, Meu Interior, Minha História">'
    )


def cabecalho_evento() -> None:
    """Faixa de abertura com o nome do evento e os números da edição."""
    dados = [
        (len(MODELOS_OFICIAIS), "modelos"),
        (len(ETAPAS_DESFILE), "etapas"),
        (len(JURADOS_OFICIAIS), "jurados"),
    ]
    dados_html = "".join(
        f'<div class="hero-dado"><b>{n}</b><span>{rotulo}</span></div>'
        for n, rotulo in dados
    )
    st.markdown(
        '<div class="hero"><div class="hero-marca">'
        '<div class="hero-texto">'
        '<div class="hero-titulo" role="heading" aria-level="1">'
        "Desfile Purão Interior</div>"
        '<div class="hero-sub">Votação e apuração oficial</div>'
        "</div></div>"
        f'<div class="hero-dados">{dados_html}</div></div>',
        unsafe_allow_html=True,
    )


def cabecalho_secao(titulo: str, subtitulo: str = "") -> None:
    sub = f'<div class="secao-sub">{escape(subtitulo)}</div>' if subtitulo else ""
    st.markdown(
        f'<div class="secao"><div class="secao-titulo">{escape(titulo)}</div>'
        f"{sub}</div>",
        unsafe_allow_html=True,
    )


def destaque(titulo: str, texto: str) -> None:
    st.markdown(
        f'<div class="destaque"><div class="destaque-titulo">{escape(titulo)}</div>'
        f'<div class="destaque-texto">{escape(texto)}</div></div>',
        unsafe_allow_html=True,
    )


def bloco_acesso(titulo: str, texto: str) -> None:
    st.markdown(
        '<div class="acesso"><div class="acesso-icone">'
        '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" '
        'stroke="#FFF0A0" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        '<rect x="5" y="11" width="14" height="9" rx="2"/>'
        '<path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg></div>'
        f'<div class="acesso-titulo">{escape(titulo)}</div>'
        f'<div class="acesso-texto">{escape(texto)}</div></div>',
        unsafe_allow_html=True,
    )


def html_podio(ranking: pd.DataFrame) -> str:
    """Monta o pódio na ordem visual 2º, 1º, 3º."""
    blocos = []
    for pos in (1, 0, 2):
        if pos >= len(ranking):
            continue
        linha = ranking.iloc[pos]
        partes = str(linha["modelo"]).split("—")
        nome = escape(partes[0].strip())
        local = escape(partes[1].strip()) if len(partes) > 1 else ""
        blocos.append(
            f'<div class="podio-col pos-{pos + 1}"><div class="podio-info">'
            f'<div class="podio-nome">{nome}</div>'
            f'<div class="podio-local">{local}</div>'
            f'<div class="podio-nota">{linha["nota_final"]:.2f}'
            "<small> / 10</small></div>"
            f'<div class="podio-votos">{int(linha["avaliacoes"])} avaliação(ões)</div>'
            f'</div><div class="podio-base">{pos + 1}º</div></div>'
        )
    return f'<div class="podio">{"".join(blocos)}</div>'


def estilo_auditoria(df: pd.DataFrame) -> pd.DataFrame:
    """Colore a matriz de auditoria: votos lançados em verde, pendentes em ouro."""
    css = df.copy()
    for col in df.columns:
        css[col] = df[col].map(
            lambda v: (
                "color:#6B5400;background-color:#FFF6C2"
                if v == "Pendente"
                else "color:#2F6305;background-color:#E8F3DC;font-weight:600"
            )
        )
    return css


def carregar_votos() -> pd.DataFrame:
    """Carrega os votos registrados no arquivo CSV."""
    if ARQUIVO_VOTOS.exists():
        df = pd.read_csv(ARQUIVO_VOTOS, encoding="utf-8-sig")
        if set(COLUNAS_VOTOS).issubset(df.columns):
            return df[COLUNAS_VOTOS].reset_index(drop=True)

    return pd.DataFrame(columns=COLUNAS_VOTOS)


def jurado_ja_votou(nome_jurado: str, etapa: str, modelo: str) -> bool:
    """Verifica se o jurado já votou naquele modelo e naquela etapa."""
    df_atual = carregar_votos()

    if df_atual.empty:
        return False

    duplicado = (
        (df_atual["nome_jurado"] == nome_jurado)
        & (df_atual["etapa"] == etapa)
        & (df_atual["modelo"] == modelo)
    )

    return bool(duplicado.any())


def salvar_voto(novo_voto: dict) -> None:
    """Adiciona um novo voto ao arquivo CSV."""
    df_atual = carregar_votos()
    df_novo = pd.DataFrame([novo_voto])
    df_atualizado = pd.concat([df_atual, df_novo], ignore_index=True)
    df_atualizado.to_csv(ARQUIVO_VOTOS, index=False, encoding="utf-8-sig")


cabecalho_evento()

aba_votacao, aba_apuracao, aba_podio = st.tabs(
    [
        "Registro de votos",
        "Apuração oficial",
        "Pódio",
    ]
)

# ========================================================================= #
# ABA 1: FORMULÁRIO DE REGISTRO DE VOTOS
# ========================================================================= #
with aba_votacao:
    st.markdown(
        f'<div class="logo-aba">{logo_html()}</div>',
        unsafe_allow_html=True,
    )
    cabecalho_secao(
        "Ficha de votação",
        "Júri técnico. Cada jurado vota uma vez por modelo e por etapa.",
    )

    opcoes_modelos = [
        f"{item['modelo']} — {item['localidade']}"
        for item in MODELOS_OFICIAIS
    ]

    etapa_selecionada = st.selectbox(
        "Etapa do Desfile *",
        options=list(ETAPAS_DESFILE.keys()),
        key="selectbox_etapa_votacao",
    )

    destaque(
        f"Foco da avaliação: {etapa_selecionada}",
        ETAPAS_DESFILE[etapa_selecionada],
    )

    with st.form("form_votacao_desfile", clear_on_submit=True):
        col_info1, col_info2 = st.columns(2)

        with col_info1:
            nome_jurado = st.selectbox(
                "Selecione seu Nome (Jurado Técnico) *",
                options=["Selecione o jurado..."] + JURADOS_OFICIAIS,
            )
            st.text_input(
                "Categoria de Votação",
                value="Jurado Técnico",
                disabled=True,
            )

        with col_info2:
            modelo_selecionada = st.selectbox(
                "Selecione a Modelo na Passarela *",
                options=opcoes_modelos,
            )

        st.markdown(
            '<div class="bloco-titulo">Critérios de avaliação</div>'
            '<div class="bloco-sub">Notas de 0 a 10, em intervalos de 0,5.</div>',
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)

        with c1:
            nota_criatividade = st.slider(
                "Criatividade & Identidade Purão Interior",
                0.0,
                10.0,
                8.0,
                0.5,
            )

        with c2:
            nota_caimento = st.slider(
                "Caimento, Modelagem & Acabamento",
                0.0,
                10.0,
                8.0,
                0.5,
            )

        with c3:
            nota_passarela = st.slider(
                "Harmonia Visual & Presença de Passarela",
                0.0,
                10.0,
                8.0,
                0.5,
            )

        comentario = st.text_area(
            "Observações Técnicas (opcional)",
            placeholder=(
                "Destaque pontos fortes do look, desenvoltura ou conceito..."
            ),
            height=80,
        )

        enviado = st.form_submit_button(
            "Confirmar voto do jurado",
            type="primary",
            use_container_width=True,
        )

        if enviado:
            if nome_jurado == "Selecione o jurado...":
                st.error(
                    "Selecione o seu nome na lista de "
                    "**Jurados Técnicos** para registrar o voto."
                )

            elif jurado_ja_votou(
                nome_jurado,
                etapa_selecionada,
                modelo_selecionada,
            ):
                st.warning(
                    f"**{nome_jurado}** já registrou avaliação para "
                    f"**{modelo_selecionada}** na etapa "
                    f"**{etapa_selecionada}**. "
                    "Cada jurado pode votar uma vez por etapa."
                )

            else:
                media = round(
                    (
                        nota_criatividade
                        + nota_caimento
                        + nota_passarela
                    ) / 3,
                    2,
                )

                registro = {
                    "data_hora": datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    "nome_jurado": nome_jurado,
                    "categoria_votacao": "Jurado Técnico",
                    "etapa": etapa_selecionada,
                    "modelo": modelo_selecionada,
                    "criatividade_identidade": nota_criatividade,
                    "caimento_acabamento": nota_caimento,
                    "passarela_harmonia": nota_passarela,
                    "nota_media": media,
                    "comentario": comentario.strip(),
                }

                salvar_voto(registro)

                st.success(
                    f"Voto de **{nome_jurado}** registrado para "
                    f"**{modelo_selecionada}** ({etapa_selecionada}). "
                    f"Média: **{media}**."
                )


# ========================================================================= #
# ABA 2: APURAÇÃO OFICIAL (PROTEGIDA POR SENHA)
# ========================================================================= #
with aba_apuracao:
    if "apuracao_liberada" not in st.session_state:
        st.session_state.apuracao_liberada = False

    if not st.session_state.apuracao_liberada:
        _, centro, _ = st.columns([1, 1.6, 1])

        with centro:
            with st.container(border=True):
                bloco_acesso(
                    "Acesso restrito",
                    "Área exclusiva da comissão organizadora.",
                )

                senha_digitada = st.text_input(
                    "Senha da apuração",
                    type="password",
                    key="input_senha_apuracao",
                )

                if st.button(
                    "Entrar na apuração",
                    type="primary",
                    use_container_width=True,
                    key="btn_entrar_apuracao",
                ):
                    if senha_digitada == SENHA_APURACAO:
                        st.session_state.apuracao_liberada = True
                        st.rerun()
                    else:
                        st.error("Senha incorreta.")

    else:
        col_titulo, col_atualizar, col_sair = st.columns([3.5, 1, 0.8])

        with col_titulo:
            cabecalho_secao(
                "Apuração oficial",
                "Painel exclusivo da comissão organizadora.",
            )

        with col_atualizar:
            st.write("")
            if st.button(
                "Atualizar",
                use_container_width=True,
                key="btn_atualizar_apuracao",
            ):
                st.rerun()

        with col_sair:
            st.write("")
            if st.button(
                "Bloquear",
                use_container_width=True,
                key="btn_bloquear_apuracao",
            ):
                st.session_state.apuracao_liberada = False
                st.rerun()

        df_votos = carregar_votos()

        if df_votos.empty:
            st.info(
                "Nenhum voto registrado até o momento no arquivo "
                "`votos_purao_interior.csv`."
            )

        else:
            lista_etapas_apuracao = list(ETAPAS_DESFILE.keys())
            lista_modelos_apuracao = [
                f"{item['modelo']} — {item['localidade']}"
                for item in MODELOS_OFICIAIS
            ]

            votos_esperados = (
                len(MODELOS_OFICIAIS)
                * len(JURADOS_OFICIAIS)
                * len(ETAPAS_DESFILE)
            )
            progresso = min(100, len(df_votos) / votos_esperados * 100)

            m1, m2, m3 = st.columns(3)
            m1.metric("Votos registrados", len(df_votos))
            m2.metric("Votos esperados", votos_esperados)
            m3.metric("Progresso da votação", f"{progresso:.0f}%")

            st.divider()

            filtro_etapa = st.radio(
                "Visualizar ranking de:",
                options=["Todas as Etapas (Geral)"] + lista_etapas_apuracao,
                horizontal=True,
                key="radio_filtro_etapa",
            )

            if filtro_etapa == "Todas as Etapas (Geral)":
                df_filtrado = df_votos
            else:
                df_filtrado = df_votos[
                    df_votos["etapa"] == filtro_etapa
                ]

            if df_filtrado.empty:
                st.warning(
                    f"Ainda não há votos registrados na etapa "
                    f"**{filtro_etapa}**."
                )

            else:
                ranking = (
                    df_filtrado.groupby("modelo", as_index=False)
                    .agg(
                        avaliacoes=("nota_media", "count"),
                        media_criatividade=(
                            "criatividade_identidade",
                            "mean",
                        ),
                        media_caimento=(
                            "caimento_acabamento",
                            "mean",
                        ),
                        media_passarela=(
                            "passarela_harmonia",
                            "mean",
                        ),
                        nota_final=("nota_media", "mean"),
                    )
                    .sort_values(
                        by=["nota_final", "avaliacoes"],
                        ascending=[False, False],
                    )
                    .reset_index(drop=True)
                )

                ranking.index = ranking.index + 1

                st.subheader("Classificação geral")

                ranking_tabela = ranking.copy()
                ranking_tabela.insert(0, "posicao", ranking_tabela.index)

                st.dataframe(
                    ranking_tabela,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "posicao": st.column_config.NumberColumn(
                            "Posição", format="%d"
                        ),
                        "modelo": st.column_config.TextColumn("Modelo"),
                        "avaliacoes": st.column_config.NumberColumn(
                            "Avaliações", format="%d"
                        ),
                        "media_criatividade": st.column_config.NumberColumn(
                            "Criatividade", format="%.2f"
                        ),
                        "media_caimento": st.column_config.NumberColumn(
                            "Caimento", format="%.2f"
                        ),
                        "media_passarela": st.column_config.NumberColumn(
                            "Passarela", format="%.2f"
                        ),
                        "nota_final": st.column_config.ProgressColumn(
                            "Nota final",
                            min_value=0,
                            max_value=10,
                            format="%.2f",
                        ),
                    },
                )

            st.divider()
            st.subheader("Auditoria de votos por jurado")

            etapa_auditoria = st.selectbox(
                "Selecione a etapa para conferir pendências:",
                options=lista_etapas_apuracao,
                key="selectbox_etapa_auditoria",
            )

            matriz_auditoria = pd.DataFrame(
                index=lista_modelos_apuracao,
                columns=JURADOS_OFICIAIS,
            )

            for mod in lista_modelos_apuracao:
                for jur in JURADOS_OFICIAIS:
                    voto_encontrado = df_votos[
                        (df_votos["modelo"] == mod)
                        & (df_votos["nome_jurado"] == jur)
                        & (df_votos["etapa"] == etapa_auditoria)
                    ]

                    if not voto_encontrado.empty:
                        nota_reg = float(
                            voto_encontrado["nota_media"].iloc[0]
                        )
                        matriz_auditoria.loc[mod, jur] = f"{nota_reg:.2f}"
                    else:
                        matriz_auditoria.loc[mod, jur] = "Pendente"

            st.dataframe(
                matriz_auditoria.style.apply(estilo_auditoria, axis=None),
                use_container_width=True,
            )

            st.divider()
            st.subheader("Log completo de notas")

            df_log = df_votos.rename(
                columns={
                    "data_hora": "Data / Hora",
                    "nome_jurado": "Jurado Técnico",
                    "categoria_votacao": "Categoria",
                    "etapa": "Etapa",
                    "modelo": "Modelo",
                    "criatividade_identidade": "Criatividade",
                    "caimento_acabamento": "Caimento",
                    "passarela_harmonia": "Passarela",
                    "nota_media": "Média Final",
                    "comentario": "Observações",
                }
            )

            st.dataframe(
                df_log,
                use_container_width=True,
                hide_index=True,
            )

            with st.expander("Excluir um voto específico do log"):
                opcoes_exclusao = {
                    i: (
                        f"#{i + 1} | {row['data_hora']} — "
                        f"{row['nome_jurado']} ➔ {row['modelo']} "
                        f"[{row['etapa']}] "
                        f"(Média: {float(row['nota_media']):.2f})"
                    )
                    for i, row in df_votos.iterrows()
                }

                idx_escolhido = st.selectbox(
                    "Selecione o voto que deseja remover:",
                    options=list(opcoes_exclusao.keys()),
                    format_func=lambda i: opcoes_exclusao.get(i, ""),
                    key=f"select_excluir_{len(df_votos)}",
                )

                if (
                    idx_escolhido is not None
                    and idx_escolhido in df_votos.index
                ):
                    senha_exclusao = st.text_input(
                        "Senha da comissão para excluir este voto:",
                        type="password",
                        key=f"senha_exclusao_{len(df_votos)}",
                    )

                    if st.button(
                        "Excluir voto selecionado",
                        key=f"btn_excluir_{len(df_votos)}",
                    ):
                        if senha_exclusao != SENHA_EXCLUIR_VOTO:
                            st.error("Senha incorreta. O voto não foi excluído.")
                        else:
                            df_sem_voto = (
                                df_votos.drop(index=idx_escolhido)
                                .reset_index(drop=True)
                            )
                            df_sem_voto.to_csv(
                                ARQUIVO_VOTOS,
                                index=False,
                                encoding="utf-8-sig",
                            )
                            st.success("Voto removido com autorização.")
                            st.rerun()

            st.divider()
            with st.expander("Operações da comissão", expanded=False):

                st.markdown("#### Baixar planilha oficial")
                senha_download = st.text_input(
                    "Digite a senha para liberar o download da planilha:",
                    type="password",
                    key="senha_download_oficial",
                )

                if senha_download == SENHA_BAIXAR_PLANILHA:
                    st.download_button(
                        label="Baixar planilha oficial (.CSV)",
                        data=df_votos.to_csv(
                            index=False,
                            encoding="utf-8-sig",
                        ).encode("utf-8-sig"),
                        file_name="apuracao_purao_interior.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="btn_download_csv",
                    )
                else:
                    st.info("Informe a senha correta para liberar o download.")

                st.divider()
                st.markdown("#### Limpeza de todas as notas")

                confirmar_limpeza = st.checkbox(
                    "Confirmo que desejo apagar permanentemente todas as notas.",
                    key="chk_limpar_notas",
                )
                senha_limpeza = st.text_input(
                    "Digite a senha da comissão para confirmar a limpeza:",
                    type="password",
                    key="senha_limpeza_notas",
                )

                if st.button(
                    "Limpar todas as notas",
                    type="primary",
                    disabled=not confirmar_limpeza,
                    use_container_width=True,
                    key="btn_limpar_tudo",
                ):
                    if senha_limpeza != SENHA_LIMPAR_NOTAS:
                        st.error("Senha incorreta. Todas as notas foram mantidas.")
                    elif not confirmar_limpeza:
                        st.warning("Marque a confirmação antes de limpar as notas.")
                    else:
                        if ARQUIVO_VOTOS.exists():
                            ARQUIVO_VOTOS.unlink()
                        st.success("Todas as notas foram removidas.")
                        st.rerun()

# ========================================================================= #
# ABA 3: PÓDIO OFICIAL (ACESSO PROTEGIDO)
# ========================================================================= #
with aba_podio:
    if not st.session_state.get("apuracao_liberada", False):
        _, centro_podio, _ = st.columns([1, 1.6, 1])

        with centro_podio:
            with st.container(border=True):
                bloco_acesso(
                    "Pódio reservado",
                    "Entre primeiro na aba Apuração oficial para ver o pódio.",
                )
    else:
        cabecalho_secao(
            "Pódio oficial",
            "Classificação das modelos por etapa do desfile.",
        )

        df_votos_podio = carregar_votos()

        if df_votos_podio.empty:
            st.info("Ainda não existem votos registrados para formar o pódio.")
        else:
            etapas_podio = list(ETAPAS_DESFILE.keys())

            etapa_podio = st.radio(
                "Selecione a etapa do desfile:",
                options=["Todas as Etapas (Geral)"] + etapas_podio,
                horizontal=True,
                key="radio_etapa_podio",
            )

            if etapa_podio == "Todas as Etapas (Geral)":
                df_podio = df_votos_podio.copy()
            else:
                df_podio = df_votos_podio[
                    df_votos_podio["etapa"] == etapa_podio
                ]

            if df_podio.empty:
                st.warning(
                    f"Não existem votos registrados para a etapa "
                    f"**{etapa_podio}**."
                )
            else:
                ranking_podio = (
                    df_podio.groupby("modelo", as_index=False)
                    .agg(
                        avaliacoes=("nota_media", "count"),
                        nota_final=("nota_media", "mean"),
                    )
                    .sort_values(
                        by=["nota_final", "avaliacoes"],
                        ascending=[False, False],
                    )
                    .reset_index(drop=True)
                )

                st.subheader(f"Resultado: {etapa_podio}")
                st.markdown(html_podio(ranking_podio), unsafe_allow_html=True)

                st.divider()
                st.subheader("Classificação do pódio")

                ranking_podio.index = ranking_podio.index + 1
                tabela_podio = ranking_podio.copy()
                tabela_podio.insert(0, "posicao", tabela_podio.index)

                st.dataframe(
                    tabela_podio,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "posicao": st.column_config.NumberColumn(
                            "Posição", format="%d"
                        ),
                        "modelo": st.column_config.TextColumn("Modelo"),
                        "avaliacoes": st.column_config.NumberColumn(
                            "Avaliações", format="%d"
                        ),
                        "nota_final": st.column_config.ProgressColumn(
                            "Nota final",
                            min_value=0,
                            max_value=10,
                            format="%.2f",
                        ),
                    },
                )

                st.divider()
                st.subheader("Comparativo de notas")
                st.bar_chart(
                    ranking_podio.set_index("modelo")["nota_final"],
                    color="#011989",
                )
