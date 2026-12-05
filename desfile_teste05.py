from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Purão Interior | Votação e Apuração Oficial",
    page_icon="✨",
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


aba_votacao, aba_apuracao, aba_podio = st.tabs(
    [
        "🗳️ Registro de Votos",
        "📊 Apuração Oficial",
        "🏆 Pódio",
    ]
)

# ========================================================================= #
# ABA 1: FORMULÁRIO DE REGISTRO DE VOTOS
# ========================================================================= #
with aba_votacao:
    st.title("✨ Desfile Purão Interior")
    st.caption("Ficha Oficial de Votação — Júri Técnico")
    st.divider()

    opcoes_modelos = [
        f"{item['modelo']} — {item['localidade']}"
        for item in MODELOS_OFICIAIS
    ]

    etapa_selecionada = st.selectbox(
        "Etapa do Desfile *",
        options=list(ETAPAS_DESFILE.keys()),
        key="selectbox_etapa_votacao",
    )

    st.info(
        f"**Foco da avaliação ({etapa_selecionada}):** "
        f"{ETAPAS_DESFILE[etapa_selecionada]}"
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

        st.markdown("#### Critérios de Avaliação (Notas de 0 a 10)")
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
            "✅ Confirmar Voto do Jurado",
            use_container_width=True,
        )

        if enviado:
            if nome_jurado == "Selecione o jurado...":
                st.error(
                    "Por favor, selecione o seu nome na lista de "
                    "**Jurados Técnicos**."
                )

            elif jurado_ja_votou(
                nome_jurado,
                etapa_selecionada,
                modelo_selecionada,
            ):
                st.warning(
                    f"⚠️ **{nome_jurado}** já registrou avaliação para "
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
                    f"**{modelo_selecionada}** ({etapa_selecionada}) — "
                    f"Média: **{media}**."
                )


# ========================================================================= #
# ABA 2: APURAÇÃO OFICIAL (PROTEGIDA POR SENHA)
# ========================================================================= #
with aba_apuracao:
    if "apuracao_liberada" not in st.session_state:
        st.session_state.apuracao_liberada = False

    if not st.session_state.apuracao_liberada:
        st.subheader("🔒 Acesso Restrito — Comissão Organizadora")

        senha_digitada = st.text_input(
            "Digite a senha da apuração:",
            type="password",
            key="input_senha_apuracao",
        )

        if st.button(
            "🔓 Entrar na Apuração",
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
            st.title("🏆 Apuração Oficial — Desfile Purão Interior")
            st.caption("Painel Exclusivo da Comissão Organizadora")

        with col_atualizar:
            st.write("")
            if st.button(
                "🔄 Atualizar",
                use_container_width=True,
                key="btn_atualizar_apuracao",
            ):
                st.rerun()

        with col_sair:
            st.write("")
            if st.button(
                "🔒 Bloquear",
                use_container_width=True,
                key="btn_bloquear_apuracao",
            ):
                st.session_state.apuracao_liberada = False
                st.rerun()

        st.divider()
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

            filtro_etapa = st.radio(
                "Visualizar Ranking de:",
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

                st.divider()
                st.subheader("📋 Classificação Geral")
                st.dataframe(
                    ranking.style.format(
                        {
                            "media_criatividade": "{:.2f}",
                            "media_caimento": "{:.2f}",
                            "media_passarela": "{:.2f}",
                            "nota_final": "{:.2f}",
                        }
                    ),
                    use_container_width=True,
                )

            st.divider()
            st.subheader("🕵️ Auditoria de Votos por Jurado")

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
                        matriz_auditoria.loc[mod, jur] = (
                            f"✅ ({nota_reg:.2f})"
                        )
                    else:
                        matriz_auditoria.loc[mod, jur] = "⏳ Pendente"

            st.dataframe(
                matriz_auditoria,
                use_container_width=True,
            )

            st.divider()
            st.subheader("📄 Log Completo de Notas")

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

            with st.expander("✏️ Excluir um voto específico do log"):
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
                        "🗑️ Excluir voto selecionado",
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
            with st.expander("🔐 Operações da Comissão (clique para exibir)", expanded=False):

                st.markdown("#### 📥 Baixar planilha oficial")
                senha_download = st.text_input(
                    "Digite a senha para liberar o download da planilha:",
                    type="password",
                    key="senha_download_oficial",
                )

                if senha_download == SENHA_BAIXAR_PLANILHA:
                    st.download_button(
                        label="📥 Baixar Planilha Oficial (.CSV)",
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
                st.markdown("#### 🗑️ Limpeza de todas as notas")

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
                    "🗑️ Limpar Todas as Notas",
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
        st.warning(
            "🔒 Acesso restrito. Entre primeiro na aba "
            "**Apuração Oficial** para visualizar o pódio."
        )
    else:
        st.title("🏆 Pódio Oficial — Desfile Purão Interior")
        st.caption("Classificação das modelos por etapa do desfile")
        st.divider()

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

                st.subheader(f"🥇 Resultado — {etapa_podio}")
                medalhas_podio = [
                    "🥇 1º Lugar",
                    "🥈 2º Lugar",
                    "🥉 3º Lugar",
                ]
                colunas_podio = st.columns(min(3, len(ranking_podio)))

                for indice, coluna in enumerate(colunas_podio):
                    modelo_podio = ranking_podio.iloc[indice]
                    nome_modelo = (
                        modelo_podio["modelo"].split("—")[0].strip()
                    )

                    with coluna:
                        st.metric(
                            label=(
                                f"{medalhas_podio[indice]} "
                                f"({int(modelo_podio['avaliacoes'])} voto(s))"
                            ),
                            value=f"{modelo_podio['nota_final']:.2f} / 10",
                            delta=nome_modelo,
                        )

                st.divider()
                st.subheader("📋 Classificação do Pódio")
                ranking_podio.index = ranking_podio.index + 1
                st.dataframe(
                    ranking_podio.style.format(
                        {"nota_final": "{:.2f}"}
                    ),
                    use_container_width=True,
                )

                st.divider()
                st.subheader("📊 Comparativo de Notas")
                st.bar_chart(
                    ranking_podio.set_index("modelo")["nota_final"]
                )
