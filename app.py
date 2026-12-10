"""
=============================================================================
INTERFACE STREAMLIT - ESTUDOS RECEITA FEDERAL
=============================================================================
Abas: Dashboard | Registrar | Revisões | Histórico | Metas | Sobre
Camadas: config -> database / analytics / validacao -> ui -> app.
Sem SQL aqui; sem st.form (dropdown dependente Disciplina -> Assunto).

Tratamento de erros:
- Validação do formulário: pop-up (st.dialog) listando TUDO que está errado e o que é permitido
- Falha de banco: pop-up com a causa em português; se o banco não responde ao abrir
  o app, tela de erro com botão "Tentar novamente"
- Falha ao montar um painel: aviso naquele painel; o resto da página continua
- Sucesso: aviso verde junto ao botão + toast
=============================================================================
"""

import logging
from datetime import date, datetime, timedelta
from io import BytesIO

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

import analytics as an
import database as db
import ui
import validacao
from config import (
    DISCIPLINAS, LISTA_DISCIPLINAS, MODULOS, CORES_DISCIPLINAS, NOMES_CURTOS, TEMA,
    TIPOS_ATIVIDADE, TIPOS_ERRO, BANCAS, REVISAO_INTERVALOS, META_HORAS_SEMANAL_PADRAO,
    META_HORAS_POR_ATIVIDADE, META_QUESTOES_SEMANAL_PADRAO, MIN_QUESTOES_TOPICO,
    APROVEITAMENTO_REFERENCIA, PESOS_PROVA, CONCURSO_INFO, VERSAO, DATA_VERSAO,
)

logger = logging.getLogger(__name__)

st.set_page_config(page_title="Estudos Receita Federal", page_icon="🏛️",
                   layout="wide", initial_sidebar_state="collapsed")
ui.aplicar_estilo()
ui.topo()

COLUNAS_NUM = ["horas", "questoes", "acertos", "erros"] + an.COLUNAS_ERRO


# =============================================================================
# DADOS (com cache) E TRATAMENTO DE FALHA DE CONEXÃO
# =============================================================================
@st.cache_resource(show_spinner=False)
def iniciar_banco() -> bool:
    """Cria as tabelas uma única vez por processo. Falhas NÃO ficam em cache."""
    if not db.init_database():
        raise RuntimeError(db.ultimo_erro() or "Não foi possível inicializar o banco de dados.")
    return True


@st.cache_data(ttl=120, show_spinner=False)
def carregar_sessoes() -> pd.DataFrame:
    """Todas as sessões (cache de 2 min; limpo a cada gravação)."""
    dados = db.listar_sessoes({"limite": 20000})
    erro = db.ultimo_erro()
    if erro:
        raise RuntimeError(erro)
    df = pd.DataFrame(dados)
    if df.empty:
        df = pd.DataFrame(columns=["id", "data", "disciplina", "topico", "atividade",
                                   "banca", "observacoes"] + COLUNAS_NUM)
    df["data"] = pd.to_datetime(df["data"])
    for c in COLUNAS_NUM:
        df[c] = pd.to_numeric(df[c]).fillna(0)
    return df


@st.cache_data(ttl=120, show_spinner=False)
def carregar_revisoes() -> pd.DataFrame:
    """Todas as revisões, pendentes e concluídas."""
    dados = db.listar_revisoes(apenas_pendentes=False, limite=5000)
    erro = db.ultimo_erro()
    if erro:
        raise RuntimeError(erro)
    df = pd.DataFrame(dados)
    if df.empty:
        df = pd.DataFrame(columns=["id", "disciplina", "topico", "data_prevista",
                                   "intervalo_dias", "feita", "feita_em"])
    df["data_prevista"] = pd.to_datetime(df["data_prevista"])
    df["feita"] = df["feita"].astype(bool)
    return df


def limpar_cache() -> None:
    carregar_sessoes.clear()
    carregar_revisoes.clear()


def tela_de_erro(mensagem: str) -> None:
    """Tela exibida quando o banco não responde: causa, botão de nova tentativa e orientações."""
    st.error(mensagem, icon=":material/error:")
    if st.button("Tentar novamente", type="primary", icon=":material/refresh:"):
        st.cache_resource.clear()
        limpar_cache()
        st.rerun()
    with st.expander("Como resolver"):
        st.markdown(
            "- **Supabase pausado:** no plano gratuito o projeto pausa após alguns dias sem uso. "
            "Abra o painel do Supabase e clique em *Restore project*.\n"
            "- **Senha ou endereço incorretos:** confira o `DATABASE_URL` em *Secrets* "
            "(use a string do *Session pooler*).\n"
            "- **Uso local:** o arquivo `.streamlit/secrets.toml` precisa existir.\n"
            "- **Internet:** verifique sua conexão e tente de novo.")


def carregar_dados() -> tuple[pd.DataFrame, pd.DataFrame]:
    try:
        iniciar_banco()
        return carregar_sessoes(), carregar_revisoes()
    except Exception as e:  # noqa: BLE001 - fronteira de interface
        logger.exception("Falha ao carregar dados")
        tela_de_erro(str(e) if isinstance(e, RuntimeError)
                     else "Erro inesperado ao carregar os dados. Tente novamente.")
        st.stop()


# =============================================================================
# NOTIFICAÇÕES E POP-UPS
# =============================================================================
def notificar_ok(mensagem: str, detalhe: str = "", aba: str = "registrar") -> None:
    """Guarda um aviso de sucesso para ser exibido após o st.rerun() (toast + faixa verde)."""
    st.session_state["notificacao"] = {"msg": mensagem, "detalhe": detalhe, "aba": aba}


@st.dialog("Não foi possível concluir")
def _dialogo_erros(titulo: str, problemas: list[str], dica: str) -> None:
    st.markdown(f"**{titulo}**")
    st.markdown("\n".join(f"- {p}" for p in problemas))
    if dica:
        st.caption(dica)
    if st.button("Entendi", type="primary"):
        st.rerun()


_DIALOGO = {"aberto": False}   # recriado a cada execução do script: no máximo UM pop-up por execução


def abrir_erros(titulo: str, problemas: list[str], dica: str = "") -> None:
    """Pop-up com a lista do que está errado (e o que é permitido)."""
    if _DIALOGO["aberto"]:
        return
    _DIALOGO["aberto"] = True
    st.session_state["ultimo_dialogo_erros"] = list(problemas)   # diagnóstico e testes
    _dialogo_erros(titulo, problemas, dica)


@st.dialog("Excluir sessão?")
def _dialogo_exclusao(id_sessao: int, descricao: str) -> None:
    st.markdown(f"Você vai excluir **{descricao}**. As revisões ligadas a ela também serão removidas. "
                "Esta ação não pode ser desfeita.")
    c1, c2 = st.columns(2)
    if c1.button("Cancelar", width="stretch"):
        st.rerun()
    if c2.button("Excluir", type="primary", icon=":material/delete:", width="stretch"):
        if db.deletar_sessao(id_sessao):
            limpar_cache()
            notificar_ok("Sessão excluída", "As revisões ligadas a ela também foram removidas.", "historico")
        else:
            st.session_state["erro_pendente"] = (
                "Não foi possível excluir a sessão.", [db.ultimo_erro() or "Erro desconhecido ao excluir."])
        st.rerun()


def campos_erros(erros: int, chave: str, valores: dict | None = None) -> dict:
    """Inputs para classificar os erros por causa (dois por linha, inclusive no celular)."""
    if erros <= 0:
        return {}
    valores = valores or {}
    st.caption(f"Classifique os {erros} erro(s) por causa. O que ficar sem causa entra como 'não classificado'.")
    itens = list(TIPOS_ERRO.items())
    out: dict = {}
    for i in range(0, len(itens), 2):
        with ui.linha_compacta(f"{chave}-{i}"):
            for col, (k, rotulo) in zip(st.columns(2), itens[i:i + 2]):
                out[k] = col.number_input(rotulo, 0, erros, min(int(valores.get(k, 0)), erros), 1,
                                          key=f"{chave}_{k}_{erros}")
    return out


# =============================================================================
# DADOS E PARÂMETROS COMPARTILHADOS ENTRE AS ABAS
# =============================================================================
df_all, rev_all = carregar_dados()
HOJE = pd.Timestamp(date.today())
META_H = float(st.session_state.get("meta_horas", META_HORAS_SEMANAL_PADRAO))
META_Q = int(st.session_state.get("meta_questoes", META_QUESTOES_SEMANAL_PADRAO))
REF = int(st.session_state.get("ref_aprov", APROVEITAMENTO_REFERENCIA))

NOTIF = st.session_state.pop("notificacao", None)
if NOTIF:
    st.toast(NOTIF["msg"], icon="✅")
ERRO_PENDENTE = st.session_state.pop("erro_pendente", None)
if ERRO_PENDENTE:
    abrir_erros(ERRO_PENDENTE[0], ERRO_PENDENTE[1], "Tente novamente em instantes.")

cob = an.tabela_cobertura(df_all)
pend = rev_all[~rev_all["feita"]]
atrasadas = int((pend["data_prevista"] < HOJE).sum())
para_hoje = int((pend["data_prevista"] == HOJE).sum())
seq_atual, seq_maior = an.calcular_sequencias(df_all["data"])

(tab_dash, tab_reg, tab_rev, tab_hist, tab_metas, tab_sobre) = st.tabs([
    ":material/dashboard: Dashboard", ":material/edit_note: Registrar",
    ":material/event_repeat: Revisões", ":material/folder_open: Histórico",
    ":material/flag: Metas", ":material/info: Sobre"])


def grafico(fig) -> None:
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "responsive": True})


def vazio(msg: str = "Sem dados para os filtros selecionados.") -> None:
    st.caption(msg)


def dias_txt(n: int) -> str:
    return f"{n} dia" if n == 1 else f"{n} dias"


# =============================================================================
# DASHBOARD
# =============================================================================
with tab_dash:
    opcao = st.radio("Período", ["7 dias", "30 dias", "90 dias", "Tudo", "Personalizado"],
                     index=1, horizontal=True, key="f_periodo")
    custom = None
    if opcao == "Personalizado":
        custom = st.date_input("Intervalo", value=(HOJE.date() - timedelta(days=29), HOJE.date()),
                               max_value=HOJE.date(), key="f_custom")
        if len(custom) < 2:
            st.info("Selecione também a data final do intervalo.")
    with st.expander("Filtrar por disciplina e atividade"):
        fa, fb = st.columns(2)
        sel_disc = fa.multiselect("Disciplinas", LISTA_DISCIPLINAS, placeholder="Todas", key="f_discs")
        sel_ativ = fb.multiselect("Atividades", TIPOS_ATIVIDADE, placeholder="Todas", key="f_ativs")

    discs = sel_disc or LISTA_DISCIPLINAS
    ativs = sel_ativ or TIPOS_ATIVIDADE
    ini, fim, ini_ant, fim_ant = an.definir_periodo(opcao, df_all, custom)
    df_p = an.filtrar(df_all, ini, fim, discs, ativs)
    atual = an.resumo(df_p)
    anterior = an.resumo(an.filtrar(df_all, ini_ant, fim_ant, discs, ativs)) if ini_ant is not None else None
    n_dias = (fim - ini).days + 1

    sub_geral, sub_disc, sub_const, sub_qual = st.tabs(
        ["Visão geral", "Disciplinas", "Constância", "Qualidade"])

    # ------------------------------ VISÃO GERAL ------------------------------
    with sub_geral, ui.protegido("Visão geral"):
        iniciados = int((cob["status"] != "Não iniciado").sum())
        ant = anterior or {}
        ui.faixa_kpis([
            ("Horas líquidas", f"{an.br(atual['horas'])} h",
             ui.delta(atual["horas"], ant.get("horas"), lambda v: f"{an.br(v)} h")),
            ("Questões resolvidas", f"{atual['questoes']:,}".replace(",", "."),
             ui.delta(atual["questoes"], ant.get("questoes"), lambda v: f"{int(v)}")),
            ("Aproveitamento", f"{an.br(atual['aprov'])}%" if atual["aprov"] is not None else "–",
             ui.delta(atual["aprov"], ant.get("aprov"), lambda v: f"{an.br(v)} p.p.")),
            ("Dias estudados", f"{atual['dias']} de {n_dias}",
             ui.rodape(f"sequência atual: {dias_txt(seq_atual)}")),
            ("Cobertura do edital", f"{an.br(iniciados / len(cob) * 100, 0)}%",
             ui.rodape(f"{iniciados} de {len(cob)} assuntos iniciados")),
            ("Revisões atrasadas", str(atrasadas),
             ui.rodape(f"{para_hoje} para hoje", "neg" if atrasadas else "")),
        ])
        st.markdown('<div class="nota">Cobertura e revisões consideram todo o histórico; os demais '
                    'indicadores respeitam os filtros.</div>', unsafe_allow_html=True)

        c1, c2 = st.columns([3, 2], gap="medium")
        with c1, ui.caixa("evolucao"):
            ui.painel("Evolução semanal", "Horas por atividade (barras) e aproveitamento nas questões (linha).")
            sem = an.com_semana(df_p)
            if sem.empty:
                vazio()
            else:
                ordem = sorted(sem["semana"].unique())
                rotulos = [pd.Timestamp(s).strftime("%d/%m") for s in ordem]
                horas_sem = sem.groupby(["semana", "atividade"], as_index=False)["horas"].sum()
                qs = sem.groupby("semana", as_index=False).agg(q=("questoes", "sum"), a=("acertos", "sum"))
                qs = qs[qs["q"] > 0]
                fig = make_subplots(specs=[[{"secondary_y": True}]])
                for ativ in TIPOS_ATIVIDADE:
                    d = horas_sem[horas_sem["atividade"] == ativ]
                    if not d.empty:
                        fig.add_trace(go.Bar(x=d["semana"].dt.strftime("%d/%m"), y=d["horas"], name=ativ,
                                             marker_color=ui.CORES_ATIVIDADE[ativ]), secondary_y=False)
                fig.add_trace(go.Scatter(x=rotulos, y=[META_H] * len(rotulos), name="Meta de horas", mode="lines",
                                         line=dict(color=TEMA["cinza"], dash="dot", width=1.5)), secondary_y=False)
                if not qs.empty:
                    fig.add_trace(go.Scatter(x=qs["semana"].dt.strftime("%d/%m"), y=qs["a"] / qs["q"] * 100,
                                             name="Aproveitamento", mode="lines+markers",
                                             line=dict(color=TEMA["texto"], width=2), marker=dict(size=7)),
                                  secondary_y=True)
                ui.estilizar(fig, 360)
                fig.update_layout(barmode="stack", bargap=0.35)
                fig.update_xaxes(type="category", categoryorder="array", categoryarray=rotulos)
                fig.update_yaxes(ticksuffix=" h", secondary_y=False)
                fig.update_yaxes(range=[0, 100], ticksuffix="%", showgrid=False, secondary_y=True)
                grafico(fig)

        with c2, ui.caixa("mix"):
            ui.painel("Mix de estudo", "Participação de cada atividade no tempo, contra a meta. Simulado conta como Questões.")
            tipos = ["Teoria", "Questões", "Revisão"]
            horas_t = (df_p.assign(tipo=df_p["atividade"].replace({"Simulado": "Questões"}))
                       .groupby("tipo")["horas"].sum().reindex(tipos, fill_value=0))
            if horas_t.sum() == 0:
                vazio()
            else:
                real = horas_t / horas_t.sum() * 100
                meta = pd.Series(META_HORAS_POR_ATIVIDADE).reindex(tipos)
                meta = meta / meta.sum() * 100
                fig = go.Figure()
                fig.add_trace(go.Bar(y=tipos, x=real, name="Realizado", orientation="h", marker_color=TEMA["primaria"],
                                     text=[f"{v:.0f}%" for v in real], textposition="outside"))
                fig.add_trace(go.Bar(y=tipos, x=meta, name="Meta", orientation="h", marker_color=TEMA["borda"],
                                     text=[f"{v:.0f}%" for v in meta], textposition="outside"))
                ui.estilizar(fig, 360)
                fig.update_layout(barmode="group", bargap=0.35)
                fig.update_yaxes(autorange="reversed")
                fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=True, gridcolor=TEMA["grade"])
                grafico(fig)

        with ui.caixa("cobertura"):
            ui.painel("Cobertura do edital",
                      f"Praticado = {MIN_QUESTOES_TOPICO}+ questões no assunto; em andamento = qualquer sessão. Histórico completo.")
            contagem = (cob.groupby("disciplina")["status"].value_counts().unstack(fill_value=0)
                        .reindex(columns=an.STATUS, fill_value=0).reindex(an.DISCIPLINAS_EDITAL))
            pct = contagem.div(contagem.sum(axis=1), axis=0) * 100
            nomes = [NOMES_CURTOS[d] for d in contagem.index]
            fig = go.Figure()
            for status in an.STATUS:
                fig.add_trace(go.Bar(
                    y=nomes, x=pct[status], name=status, orientation="h", marker_color=ui.CORES_STATUS[status],
                    text=[str(int(v)) if v > 0 else "" for v in contagem[status]],
                    textfont=dict(color="white" if status == "Praticado" else TEMA["texto"]),
                    customdata=contagem[status],
                    hovertemplate="%{y}: %{customdata} assuntos (%{x:.0f}%)<extra>" + status + "</extra>"))
            ui.estilizar(fig, 430)
            fig.update_layout(barmode="stack", bargap=0.3)
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(range=[0, 100], ticksuffix="%")
            grafico(fig)

    # ------------------------------ DISCIPLINAS ------------------------------
    with sub_disc, ui.protegido("Disciplinas"):
        g = an.agrupar(df_p, "disciplina") if not df_p.empty else pd.DataFrame(
            columns=["disciplina", "horas", "questoes", "acertos", "erros", "sessoes", "aprov"])
        cob_d = cob.groupby("disciplina").agg(total=("topico", "count"),
                                              ini=("status", lambda s: int((s != "Não iniciado").sum())))
        ultimo = df_all.groupby("disciplina")["data"].max() if not df_all.empty else pd.Series(dtype="datetime64[ns]")
        total_h = float(g["horas"].sum())
        linhas = []
        for d in LISTA_DISCIPLINAS:
            r = g[g["disciplina"] == d]
            h = float(r["horas"].iloc[0]) if len(r) else 0.0
            q = int(r["questoes"].iloc[0]) if len(r) else 0
            ap = float(r["aprov"].iloc[0]) if len(r) and pd.notna(r["aprov"].iloc[0]) else None
            cobertura = (cob_d.loc[d, "ini"] / cob_d.loc[d, "total"] * 100) if d in cob_d.index else None
            linhas.append({"Disciplina": d, "Horas": h, "% do tempo": (h / total_h * 100) if total_h else 0.0,
                           "Questões": q, "Aproveitamento": ap, "Cobertura": cobertura,
                           "Dias sem estudar": an.dias_desde(ultimo.get(d))})
        tab = pd.DataFrame(linhas)

        with ui.caixa("disc-resumo"):
            ui.painel("Resumo por disciplina",
                      "Horas e aproveitamento no período filtrado. Cobertura e dias sem estudar usam todo o histórico.")
            st.dataframe(
                tab, hide_index=True, width="stretch", height=int(35 * (len(tab) + 1) + 3),
                column_config={
                    "Horas": st.column_config.NumberColumn(format="%.1f h"),
                    "% do tempo": st.column_config.NumberColumn(format="%.0f%%"),
                    "Aproveitamento": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                    "Cobertura": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                    "Dias sem estudar": st.column_config.NumberColumn(format="%d"),
                })

        gq = g[g["questoes"] > 0].copy()
        c1, c2 = st.columns(2, gap="medium")
        with c1, ui.caixa("disc-dispersao"):
            ui.painel("Esforço × resultado",
                      "Cada ponto é uma disciplina; o tamanho indica o volume de questões. Abaixo da linha pede atenção.")
            if gq.empty:
                vazio("Registre questões para ver este gráfico.")
            else:
                gq["curto"] = gq["disciplina"].map(NOMES_CURTOS)
                fig = px.scatter(gq, x="horas", y="aprov", size="questoes", color="disciplina", text="curto",
                                 color_discrete_map=CORES_DISCIPLINAS, size_max=34,
                                 hover_data={"disciplina": False, "curto": False, "horas": ":.1f",
                                             "aprov": ":.0f", "questoes": True})
                fig.update_traces(textposition="top center", textfont_size=11)
                fig.add_hline(y=REF, line_dash="dot", line_color=TEMA["cinza"],
                              annotation_text=f"Referência pessoal {REF}%", annotation_position="bottom right")
                ui.estilizar(fig, 380, legenda=False)
                fig.update_yaxes(range=[0, 105], ticksuffix="%")
                fig.update_xaxes(ticksuffix=" h", showgrid=True, gridcolor=TEMA["grade"])
                grafico(fig)
        with c2, ui.caixa("disc-barras"):
            ui.painel("Aproveitamento por disciplina", f"Em âmbar, abaixo da sua referência de {REF}%.")
            if gq.empty:
                vazio("Registre questões para ver este gráfico.")
            else:
                d = gq.sort_values("aprov")
                cores = [TEMA["ambar"] if v < REF else TEMA["primaria"] for v in d["aprov"]]
                fig = go.Figure(go.Bar(y=d["disciplina"].map(NOMES_CURTOS), x=d["aprov"], orientation="h",
                                       marker_color=cores, text=[f"{v:.0f}%" for v in d["aprov"]],
                                       textposition="outside", customdata=d["questoes"],
                                       hovertemplate="%{y}: %{x:.1f}% em %{customdata} questões<extra></extra>"))
                fig.add_vline(x=REF, line_dash="dot", line_color=TEMA["cinza"])
                ui.estilizar(fig, 380, legenda=False)
                fig.update_xaxes(range=[0, 108], ticksuffix="%", showgrid=True, gridcolor=TEMA["grade"])
                fig.update_layout(bargap=0.35)
                grafico(fig)

        with ui.caixa("disc-mapa"):
            ui.painel("Horas por disciplina e semana", "Onde o tempo foi investido ao longo do período.")
            sem = an.com_semana(df_p)
            if sem.empty:
                vazio()
            else:
                piv = sem.pivot_table(index="disciplina", columns="semana", values="horas",
                                      aggfunc="sum", fill_value=0)
                piv.index = piv.index.map(NOMES_CURTOS)
                piv.columns = [c.strftime("%d/%m") for c in piv.columns]
                fig = px.imshow(piv, aspect="auto", labels=dict(color="Horas"),
                                color_continuous_scale=[[0, TEMA["faixa"]], [1, TEMA["primaria"]]])
                ui.estilizar(fig, max(220, 34 * len(piv) + 60), legenda=False)
                fig.update_layout(coloraxis_colorbar=dict(thickness=10, len=0.8))
                fig.update_xaxes(side="top")
                grafico(fig)

        disc_det = st.selectbox("Detalhar assuntos de", an.DISCIPLINAS_EDITAL, key="det_disc")
        with ui.caixa("disc-detalhe"):
            ui.painel(disc_det, "Situação de cada assunto no programa (histórico completo).")
            det = cob[cob["disciplina"] == disc_det][["topico", "status", "horas", "questoes", "aprov", "ultimo"]].copy()
            det["ultimo"] = pd.to_datetime(det["ultimo"]).dt.strftime("%d/%m/%Y")
            det.columns = ["Assunto", "Situação", "Horas", "Questões", "Aproveitamento", "Último estudo"]
            st.dataframe(det, hide_index=True, width="stretch", height=int(35 * (len(det) + 1) + 3),
                         column_config={
                             "Horas": st.column_config.NumberColumn(format="%.1f h"),
                             "Aproveitamento": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                         })

    # ------------------------------ CONSTÂNCIA -------------------------------
    with sub_const, ui.protegido("Constância"):
        dias_est = max(atual["dias"], 1)
        semanas_p = max(n_dias / 7, 1 / 7)
        por_dow = df_p.groupby(df_p["data"].dt.weekday)["horas"].sum().reindex(range(7), fill_value=0)
        nomes_dow = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        melhor_dia = nomes_dow[int(por_dow.idxmax())] if por_dow.sum() > 0 else "–"
        ui.faixa_kpis([
            ("Sequência atual", dias_txt(seq_atual), ui.rodape("dias seguidos com estudo")),
            ("Maior sequência", dias_txt(seq_maior), ui.rodape("em todo o histórico")),
            ("Média por dia estudado", f"{an.br(atual['horas'] / dias_est)} h" if atual["dias"] else "–", ui.rodape("no período")),
            ("Média semanal", f"{an.br(atual['horas'] / semanas_p)} h",
             ui.rodape(f"meta: {an.br(META_H, 0)} h", "pos" if atual["horas"] / semanas_p >= META_H else "aviso")),
            ("Dia mais produtivo", melhor_dia, ui.rodape("maior total de horas")),
        ])
        with ui.caixa("const-calendario"):
            ui.painel("Calendário de estudo", "Horas por dia nas últimas 26 semanas. Quanto mais escuro, mais horas.")
            base_cal = df_all[df_all["disciplina"].isin(discs) & df_all["atividade"].isin(ativs)]
            z, textos, rot = an.matriz_calendario(base_cal, 26)
            zmax = max([v for linha in z for v in linha if v is not None] + [3.0])
            fig = go.Figure(go.Heatmap(
                z=z, x=rot, y=["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"], text=textos, hoverinfo="text",
                xgap=3, ygap=3, showscale=False, zmin=0, zmax=zmax, hoverongaps=False,
                colorscale=[[0, "#EAF0FA"], [0.001, "#C7DBFF"], [0.5, "#4D8DFF"], [1, TEMA["primaria"]]]))
            ui.estilizar(fig, 230, legenda=False)
            fig.update_yaxes(autorange="reversed", showgrid=False)
            fig.update_xaxes(type="category", side="top", nticks=13, showline=False)
            grafico(fig)

        c1, c2 = st.columns([3, 2], gap="medium")
        with c1, ui.caixa("const-acum"):
            ui.painel("Horas acumuladas × meta", f"Linha cinza: meta de {an.br(META_H, 0)} h por semana, distribuída por dia.")
            if df_p.empty:
                vazio()
            else:
                dias = pd.date_range(ini.normalize(), fim.normalize())
                diario = df_p.groupby(df_p["data"].dt.normalize())["horas"].sum().reindex(dias, fill_value=0)
                meta_acum = pd.Series([(i + 1) * META_H / 7 for i in range(len(dias))], index=dias)
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=dias, y=meta_acum, name="Meta", mode="lines",
                                         line=dict(color=TEMA["cinza"], dash="dot", width=1.5)))
                fig.add_trace(go.Scatter(x=dias, y=diario.cumsum(), name="Realizado", mode="lines",
                                         line=dict(color=TEMA["primaria"], width=2.5),
                                         fill="tonexty", fillcolor="rgba(10,63,208,0.08)"))
                ui.estilizar(fig, 320)
                fig.update_yaxes(ticksuffix=" h")
                grafico(fig)
        with c2, ui.caixa("const-dow"):
            ui.painel("Horas por dia da semana", "Total de horas no período, por dia.")
            fig = go.Figure(go.Bar(x=[n[:3] for n in nomes_dow], y=por_dow.values, marker_color=TEMA["azul"]))
            ui.estilizar(fig, 320, legenda=False)
            fig.update_yaxes(ticksuffix=" h")
            fig.update_layout(bargap=0.4)
            grafico(fig)

    # ------------------------------ QUALIDADE --------------------------------
    with sub_qual, ui.protegido("Qualidade"):
        rotulos_erro = {f"err_{k}": r for k, r in TIPOS_ERRO.items()} | {"nao_classificado": "Não classificado"}
        c1, c2 = st.columns([2, 3], gap="medium")
        with c1, ui.caixa("qual-causas"):
            ui.painel("Causas dos erros", "Por que as questões estão sendo perdidas.")
            if df_p["erros"].sum() == 0:
                vazio("Nenhum erro registrado no período.")
            else:
                causas = an.causas_de_erro(df_p).iloc[0]
                serie = pd.Series({rotulos_erro[c]: causas[c] for c in rotulos_erro}).loc[lambda s: s > 0]
                fig = go.Figure(go.Pie(labels=serie.index, values=serie.values, hole=0.55, sort=False,
                                       marker=dict(colors=[ui.CORES_ERRO[n] for n in serie.index]),
                                       textinfo="percent", textfont_size=12))
                ui.estilizar(fig, 340)
                fig.update_layout(legend=dict(orientation="h", x=0, y=-0.05, yanchor="top"))
                grafico(fig)
        with c2, ui.caixa("qual-disc"):
            ui.painel("Erros por disciplina e causa", "Onde estão concentrados os erros.")
            if df_p["erros"].sum() == 0:
                vazio("Nenhum erro registrado no período.")
            else:
                cd = an.causas_de_erro(df_p, "disciplina")
                cd = cd[cd["erros"] > 0].sort_values("erros")
                fig = go.Figure()
                for col, rot in rotulos_erro.items():
                    fig.add_trace(go.Bar(y=cd["disciplina"].map(NOMES_CURTOS), x=cd[col], name=rot,
                                         orientation="h", marker_color=ui.CORES_ERRO[rot]))
                ui.estilizar(fig, 340)
                fig.update_layout(barmode="stack", bargap=0.3)
                grafico(fig)

        c3, c4 = st.columns(2, gap="medium")
        with c3, ui.caixa("qual-fracos"):
            ui.painel("Assuntos mais fracos", f"Menores aproveitamentos entre assuntos com {MIN_QUESTOES_TOPICO}+ questões no período.")
            if df_p.empty:
                vazio()
            else:
                top = an.agrupar(df_p, ["disciplina", "topico"])
                top = top[top["questoes"] >= MIN_QUESTOES_TOPICO].sort_values("aprov").head(12)
                if top.empty:
                    vazio(f"Nenhum assunto com {MIN_QUESTOES_TOPICO}+ questões no período.")
                else:
                    top = top[["topico", "disciplina", "questoes", "erros", "aprov"]]
                    top.columns = ["Assunto", "Disciplina", "Questões", "Erros", "Aproveitamento"]
                    st.dataframe(top, hide_index=True, width="stretch",
                                 column_config={"Aproveitamento": st.column_config.ProgressColumn(
                                     format="%.0f%%", min_value=0, max_value=100)})
        with c4, ui.caixa("qual-banca"):
            ui.painel("Aproveitamento por banca", "Compara o seu desempenho entre origens de questões.")
            bq = df_p[df_p["questoes"] > 0]
            if bq.empty:
                vazio()
            else:
                gb = an.agrupar(bq, "banca").sort_values("aprov")
                fig = go.Figure(go.Bar(y=gb["banca"], x=gb["aprov"], orientation="h", marker_color=TEMA["azul"],
                                       text=[f"{v:.0f}% ({int(q)} q.)" for v, q in zip(gb["aprov"], gb["questoes"])],
                                       textposition="outside"))
                ui.estilizar(fig, 300, legenda=False)
                fig.update_xaxes(range=[0, 125], ticksuffix="%", showgrid=True, gridcolor=TEMA["grade"])
                fig.update_layout(bargap=0.4)
                grafico(fig)

        c5, c6 = st.columns(2, gap="medium")
        with c5, ui.caixa("qual-simulados"):
            ui.painel("Simulados", "Aproveitamento de cada simulado. Use a atividade Simulado no registro.")
            sim = df_p[(df_p["atividade"] == "Simulado") & (df_p["questoes"] > 0)].sort_values("data")
            if sim.empty:
                vazio("Nenhum simulado no período.")
            else:
                fig = go.Figure(go.Scatter(
                    x=sim["data"], y=sim["acertos"] / sim["questoes"] * 100, mode="lines+markers",
                    line=dict(color=TEMA["coral"], width=2.5), marker=dict(size=9),
                    customdata=sim["topico"], hovertemplate="%{customdata}<br>%{x|%d/%m/%Y}: %{y:.1f}%<extra></extra>"))
                fig.add_hline(y=REF, line_dash="dot", line_color=TEMA["cinza"])
                ui.estilizar(fig, 300, legenda=False)
                fig.update_yaxes(range=[0, 100], ticksuffix="%")
                grafico(fig)
        with c6, ui.caixa("qual-semanas"):
            ui.painel("Causas dos erros por semana", "Mostra se o tipo de erro predominante está mudando.")
            if df_p["erros"].sum() == 0:
                vazio("Nenhum erro registrado no período.")
            else:
                s = an.com_semana(df_p)
                cs = an.causas_de_erro(s, "semana").sort_values("semana")
                rot_sem = cs["semana"].dt.strftime("%d/%m")
                fig = go.Figure()
                for col, rot in rotulos_erro.items():
                    fig.add_trace(go.Bar(x=rot_sem, y=cs[col], name=rot, marker_color=ui.CORES_ERRO[rot]))
                ui.estilizar(fig, 300)
                fig.update_layout(barmode="stack", bargap=0.35)
                fig.update_xaxes(type="category")
                grafico(fig)

# =============================================================================
# REGISTRAR
# =============================================================================
with tab_reg, ui.protegido("Registrar"):
    st.session_state.setdefault("form_reset", 0)
    r = st.session_state.form_reset

    hj = an.resumo(df_all[df_all["data"] == HOJE])
    ui.faixa_kpis([
        ("Horas hoje", f"{an.br(hj['horas'])} h", ui.rodape(f"referência diária: {an.br(META_H / 7)} h")),
        ("Questões hoje", str(hj["questoes"]), ui.rodape(f"referência diária: {META_Q // 7}")),
        ("Aproveitamento hoje", f"{an.br(hj['aprov'])}%" if hj["aprov"] is not None else "–", ui.rodape("nas questões do dia")),
        ("Revisões para hoje", str(para_hoje), ui.rodape(f"{atrasadas} atrasada(s)", "neg" if atrasadas else "")),
    ])

    ui.secao("Nova sessão de estudo")
    with ui.caixa("registrar"):
        with ui.linha_compacta("data-ativ"):
            a, b = st.columns(2)
            data_in = a.date_input("Data", value=date.today(), max_value=date.today(), key=f"data_{r}")
            atividade_in = b.selectbox("Atividade", TIPOS_ATIVIDADE, key=f"ativ_{r}")
        d1, d2 = st.columns(2)
        disc_in = d1.selectbox("Disciplina", LISTA_DISCIPLINAS, key=f"disc_{r}")
        top_in = d2.selectbox("Assunto", DISCIPLINAS[disc_in], key=f"top_{r}_{disc_in}")
        with ui.linha_compacta("numeros"):
            n1, n2, n3 = st.columns(3)
            horas_in = n1.number_input("Horas", 0.0, 24.0, 1.0, 0.25, format="%.2f",
                                       help="Horas líquidas de estudo. 0,5 = 30 min; 1,5 = 1h30.", key=f"horas_{r}")
            quest_in = n2.number_input("Questões", 0, 1000, 0, 1, key=f"q_{r}")
            acert_in = n3.number_input("Acertos", 0, 1000, 0, 1, key=f"a_{r}")
        erros_calc = max(quest_in - acert_in, 0)
        if quest_in > 0:
            banca_in = st.selectbox("Banca das questões", BANCAS, key=f"banca_{r}")
            st.caption(f"Erros: {erros_calc}. Aproveitamento: {an.br(acert_in / quest_in * 100)}%.")
        else:
            banca_in = "Não se aplica"
        erros_tipo = campos_erros(erros_calc, f"et_{r}")
        obs_in = st.text_area("Observações (opcional)", height=80, key=f"obs_{r}",
                              placeholder="Ex.: confundi apuração com lançamento; revisar NBC TG 27.")
        if atividade_in == "Teoria":
            st.caption("Esta sessão gera revisões automáticas em " + ", ".join(f"D+{x}" for x in REVISAO_INTERVALOS) + ".")

        if st.button("Salvar", type="primary", icon=":material/save:", key=f"salvar_{r}"):
            problemas = validacao.validar_sessao(atividade_in, horas_in, quest_in, acert_in, erros_tipo, data_in)
            if problemas:
                abrir_erros("Corrija os pontos abaixo e salve novamente:", problemas)
            else:
                novo_id = db.inserir_sessao(
                    data=data_in.strftime("%Y-%m-%d"), disciplina=disc_in, topico=top_in,
                    atividade=atividade_in, horas=horas_in, questoes=quest_in, acertos=acert_in,
                    banca=banca_in, erros_tipo=erros_tipo, observacoes=obs_in)
                if novo_id:
                    limpar_cache()
                    st.session_state.form_reset += 1
                    resumo_txt = f"{atividade_in} de {NOMES_CURTOS[disc_in]}, {an.br(horas_in)} h"
                    if quest_in:
                        resumo_txt += f", {quest_in} questões ({an.br(acert_in / quest_in * 100)}% de acerto)"
                    notificar_ok("Sessão registrada com sucesso", resumo_txt, "registrar")
                    st.rerun()
                else:
                    abrir_erros("Não foi possível gravar a sessão.",
                                [db.ultimo_erro() or "Erro desconhecido ao gravar."],
                                "Seus dados continuam no formulário. Tente novamente em instantes.")
        if NOTIF and NOTIF["aba"] == "registrar":
            ui.aviso_ok(NOTIF["msg"], NOTIF["detalhe"])

    ui.secao("Últimas sessões")
    ult = df_all.sort_values(["data", "id"], ascending=False).head(8)
    if ult.empty:
        st.caption("Nenhuma sessão registrada ainda. Preencha o formulário acima para começar.")
    else:
        v = ult[["data", "atividade", "disciplina", "topico", "horas", "questoes", "acertos"]].copy()
        v["data"] = v["data"].dt.strftime("%d/%m/%Y")
        v.columns = ["Data", "Atividade", "Disciplina", "Assunto", "Horas", "Questões", "Acertos"]
        st.dataframe(v, hide_index=True, width="stretch",
                     column_config={"Horas": st.column_config.NumberColumn(format="%.2f h")})

# =============================================================================
# REVISÕES
# =============================================================================
with tab_rev, ui.protegido("Revisões"):
    concl_30 = int(((rev_all["feita"]) & (pd.to_datetime(rev_all["feita_em"]) >= HOJE - pd.Timedelta(days=30))).sum())
    prox_7 = int(((pend["data_prevista"] > HOJE) & (pend["data_prevista"] <= HOJE + pd.Timedelta(days=7))).sum())
    ui.faixa_kpis([
        ("Atrasadas", str(atrasadas), ui.rodape("exigem atenção primeiro", "neg" if atrasadas else "")),
        ("Para hoje", str(para_hoje), ui.rodape("vencem hoje")),
        ("Próximos 7 dias", str(prox_7), ui.rodape("já agendadas")),
        ("Concluídas em 30 dias", str(concl_30), ui.rodape("ritmo de revisão")),
    ])
    if NOTIF and NOTIF["aba"] == "revisoes":
        ui.aviso_ok(NOTIF["msg"], NOTIF["detalhe"])
    if pend.empty:
        st.success("Nenhuma revisão pendente. Revisões novas aparecem ao registrar sessões de Teoria.")
    else:
        ui.secao("Fila de revisões", "Atrasadas primeiro. Conclua depois de revisar o assunto.")
        for _, x in pend.sort_values(["data_prevista", "id"]).head(40).iterrows():
            dias = (x["data_prevista"] - HOJE).days
            if dias < 0:
                situ = f'<span style="color:{TEMA["vermelho"]};font-weight:700">{-dias} d de atraso</span>'
            elif dias == 0:
                situ = '<b>vence hoje</b>'
            else:
                situ = f"em {dias} d"
            with ui.caixa(f"rev-{int(x['id'])}"):
                c1, c2 = st.columns([4, 1.4], vertical_alignment="center")
                c1.markdown(f'<div class="linha-rev"><b>{x["topico"]}</b><br><small>{x["disciplina"]}, '
                            f'ciclo D+{int(x["intervalo_dias"])}, {situ}</small></div>', unsafe_allow_html=True)
                if c2.button("Concluir", key=f"rev_{int(x['id'])}", icon=":material/check:"):
                    if db.concluir_revisao(int(x["id"])):
                        limpar_cache()
                        notificar_ok("Revisão concluída", x["topico"], "revisoes")
                        st.rerun()
                    else:
                        abrir_erros("Não foi possível concluir a revisão.",
                                    [db.ultimo_erro() or "Erro desconhecido."], "Tente novamente em instantes.")
        if len(pend) > 40:
            st.caption(f"Mostrando 40 de {len(pend)} revisões pendentes.")

# =============================================================================
# HISTÓRICO
# =============================================================================
with tab_hist, ui.protegido("Histórico"):
    sub_cons, sub_edit = st.tabs(["Consultar", "Editar ou excluir"])

    with sub_cons:
        f1, f2 = st.columns(2)
        h_ini = f1.date_input("De", value=date.today() - timedelta(days=90), key="f_ini")
        h_fim = f2.date_input("Até", value=date.today(), key="f_fim")
        f3, f4, f5 = st.columns(3)
        h_disc = f3.selectbox("Disciplina", ["Todas"] + LISTA_DISCIPLINAS, key="f_disc")
        h_ativ = f4.selectbox("Atividade", ["Todas"] + TIPOS_ATIVIDADE, key="f_ativ")
        h_lim = f5.number_input("Máx. registros", 10, 5000, 500, 50, key="f_lim")
        if h_ini > h_fim:
            st.warning("A data inicial é posterior à data final. Ajuste o intervalo para ver os registros.")
        else:
            res = an.filtrar(df_all, pd.Timestamp(h_ini), pd.Timestamp(h_fim),
                             LISTA_DISCIPLINAS if h_disc == "Todas" else [h_disc],
                             TIPOS_ATIVIDADE if h_ativ == "Todas" else [h_ativ])
            res = res.sort_values(["data", "id"], ascending=False).head(int(h_lim))
            if res.empty:
                st.caption("Nenhum registro com esses filtros.")
            else:
                vis = res[["id", "data", "atividade", "disciplina", "topico", "horas", "questoes", "acertos",
                           "erros", "banca", "observacoes"]].copy()
                vis["data"] = vis["data"].dt.strftime("%Y-%m-%d")
                vis.insert(9, "% acerto", (vis["acertos"] / vis["questoes"].where(vis["questoes"] > 0) * 100).round(1))
                st.caption(f"{len(vis)} registros")
                st.dataframe(vis, hide_index=True, width="stretch", height=430)
                d1, d2 = st.columns(2)
                d1.download_button("Baixar CSV", vis.to_csv(index=False).encode("utf-8"),
                                   f"estudos_rfb_{date.today().isoformat()}.csv", "text/csv", icon=":material/download:")
                buf = BytesIO()
                with pd.ExcelWriter(buf, engine="openpyxl") as w:
                    vis.to_excel(w, index=False, sheet_name="Estudos")
                d2.download_button("Baixar Excel", buf.getvalue(), f"estudos_rfb_{date.today().isoformat()}.xlsx",
                                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                   icon=":material/download:")

    with sub_edit:
        if NOTIF and NOTIF["aba"] == "historico":
            ui.aviso_ok(NOTIF["msg"], NOTIF["detalhe"])
        todas = df_all.sort_values(["data", "id"], ascending=False).head(500)
        if todas.empty:
            st.caption("Nenhuma sessão para editar.")
        else:
            ops = {f"#{int(x.id)}  {x.data:%d/%m/%Y}  {x.atividade}  {NOMES_CURTOS.get(x.disciplina, x.disciplina)}  {x.topico[:34]}": int(x.id)
                   for x in todas.itertuples()}
            rotulo_sel = st.selectbox("Sessão", list(ops.keys()))
            id_sel = ops[rotulo_sel]
            s = db.obter_sessao(id_sel)
            if s is None:
                st.error(f"Não foi possível abrir a sessão. {db.ultimo_erro() or 'Ela pode ter sido excluída; recarregue a página.'}")
            else:
                kx = f"e{id_sel}"  # a key inclui o id: trocar de sessão recarrega os valores
                with ui.caixa("editar"):
                    with ui.linha_compacta(f"{kx}-data-ativ"):
                        a, b = st.columns(2)
                        n_data = a.date_input("Data", value=datetime.strptime(str(s["data"]), "%Y-%m-%d").date(), key=f"{kx}_data")
                        n_ativ = b.selectbox("Atividade", TIPOS_ATIVIDADE,
                                             index=TIPOS_ATIVIDADE.index(s["atividade"]) if s["atividade"] in TIPOS_ATIVIDADE else 0,
                                             key=f"{kx}_ativ")
                    d1, d2 = st.columns(2)
                    n_disc = d1.selectbox("Disciplina", LISTA_DISCIPLINAS,
                                          index=LISTA_DISCIPLINAS.index(s["disciplina"]) if s["disciplina"] in LISTA_DISCIPLINAS else 0,
                                          key=f"{kx}_disc")
                    topicos = DISCIPLINAS[n_disc]
                    n_top = d2.selectbox("Assunto", topicos, index=topicos.index(s["topico"]) if s["topico"] in topicos else 0,
                                         key=f"{kx}_top_{n_disc}")
                    with ui.linha_compacta(f"{kx}-numeros"):
                        e1, e2, e3 = st.columns(3)
                        n_horas = e1.number_input("Horas", 0.0, 24.0, float(s["horas"]), 0.25, key=f"{kx}_h")
                        n_q = e2.number_input("Questões", 0, 1000, int(s["questoes"]), 1, key=f"{kx}_q")
                        n_a = e3.number_input("Acertos", 0, 1000, int(s["acertos"]), 1, key=f"{kx}_a")
                    n_banca = st.selectbox("Banca", BANCAS, index=BANCAS.index(s["banca"]) if s["banca"] in BANCAS else 0,
                                           key=f"{kx}_banca")
                    n_erros = max(n_q - n_a, 0)
                    n_et = campos_erros(n_erros, f"{kx}_et", {k: s.get(f"err_{k}", 0) for k in TIPOS_ERRO})
                    n_obs = st.text_area("Observações", s.get("observacoes") or "", height=80, key=f"{kx}_obs")

                    with ui.linha_compacta(f"{kx}-botoes"):
                        ca, cb = st.columns(2)
                        salvar = ca.button("Salvar alterações", type="primary", icon=":material/save:")
                        excluir = cb.button("Excluir", icon=":material/delete:")
                    if salvar:
                        problemas = validacao.validar_sessao(n_ativ, n_horas, n_q, n_a, n_et, n_data)
                        if problemas:
                            abrir_erros("Corrija os pontos abaixo e salve novamente:", problemas)
                        else:
                            dados = {"data": n_data.strftime("%Y-%m-%d"), "atividade": n_ativ, "disciplina": n_disc,
                                     "topico": n_top, "horas": n_horas, "questoes": n_q, "acertos": n_a,
                                     "erros": n_erros, "banca": n_banca, "observacoes": n_obs}
                            dados.update({f"err_{k}": n_et.get(k, 0) for k in TIPOS_ERRO})
                            if db.atualizar_sessao(id_sel, dados):
                                limpar_cache()
                                notificar_ok("Sessão atualizada com sucesso", f"{n_ativ} de {NOMES_CURTOS[n_disc]}", "historico")
                                st.rerun()
                            else:
                                abrir_erros("Não foi possível atualizar a sessão.",
                                            [db.ultimo_erro() or "Erro desconhecido ao atualizar."],
                                            "Suas alterações continuam na tela. Tente novamente em instantes.")
                    if excluir and not _DIALOGO["aberto"]:
                        _DIALOGO["aberto"] = True
                        _dialogo_exclusao(id_sel, rotulo_sel.split("  ", 1)[1])

# =============================================================================
# METAS
# =============================================================================
with tab_metas, ui.protegido("Metas"):
    ui.secao("Parâmetros", "Ponto de partida editável. Valem enquanto a página estiver aberta; para mudar o padrão, edite config.py.")
    m1, m2, m3 = st.columns(3)
    m1.number_input("Meta de horas por semana", 1.0, 100.0, META_HORAS_SEMANAL_PADRAO, 1.0, key="meta_horas")
    m2.number_input("Meta de questões por semana", 10, 2000, META_QUESTOES_SEMANAL_PADRAO, 10, key="meta_questoes")
    m3.slider("Referência pessoal de aproveitamento (%)", 30, 100, APROVEITAMENTO_REFERENCIA, 1, key="ref_aprov",
              help="Usada só para destacar pontos fracos nos gráficos. Não é nota de corte.")

    seg = HOJE - pd.Timedelta(days=HOJE.weekday())
    dom = seg + pd.Timedelta(days=6)
    sem_atual = df_all[(df_all["data"] >= seg) & (df_all["data"] <= dom)]
    horas_sem = float(sem_atual["horas"].sum())
    q_sem = int(sem_atual["questoes"].sum())
    ui.secao(f"Semana atual, {seg:%d/%m} a {dom:%d/%m}")
    with ui.caixa("metas-semana"):
        ui.barra_progresso("Horas líquidas", horas_sem, META_H, f"{an.br(horas_sem)} h de {an.br(META_H, 0)} h")
        ui.barra_progresso("Questões", q_sem, META_Q, f"{q_sem} de {META_Q}")

    ui.secao("Horas por tipo de atividade", "Meta inicial: 12 h de teoria, 9,5 h de questões e 3,5 h de revisão. Simulado conta como Questões.")
    with ui.caixa("metas-tipos"):
        for ativ, alvo in META_HORAS_POR_ATIVIDADE.items():
            tipos = ["Questões", "Simulado"] if ativ == "Questões" else [ativ]
            feito = float(sem_atual.loc[sem_atual["atividade"].isin(tipos), "horas"].sum())
            ui.barra_progresso(ativ, feito, alvo, f"{an.br(feito)} h de {an.br(alvo)} h")

    ui.secao("Últimas 12 semanas")
    hist = an.com_semana(df_all[df_all["data"] >= HOJE - pd.Timedelta(weeks=12)])
    if hist.empty:
        st.caption("Sem sessões nas últimas 12 semanas.")
    else:
        hs = an.agrupar(hist, "semana").sort_values("semana", ascending=False)
        hs["Semana"] = hs["semana"].dt.strftime("%d/%m/%Y")
        hs["Meta de horas"] = META_H
        tabela = hs[["Semana", "horas", "Meta de horas", "questoes", "acertos", "erros", "aprov"]]
        tabela.columns = ["Semana (segunda)", "Horas", "Meta de horas", "Questões", "Acertos", "Erros", "Aproveitamento"]
        st.dataframe(tabela, hide_index=True, width="stretch", column_config={
            "Horas": st.column_config.NumberColumn(format="%.1f h"),
            "Meta de horas": st.column_config.NumberColumn(format="%.0f h"),
            "Aproveitamento": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100)})

# =============================================================================
# SOBRE
# =============================================================================
with tab_sobre, ui.protegido("Sobre"):
    i = CONCURSO_INFO
    ui.secao("O concurso")
    st.markdown(f"""
**Cargo de referência:** {i['cargo']}  
**Banca:** {i['banca']}  
**Vagas:** {i['vagas_analista']} para Analista-Tributário e {i['vagas_auditor']} para Auditor-Fiscal  
**Autorização:** {i['autorizacao']}  
**Programa:** {i['programa']}  
**Edital:** {i['edital']}. **Prova:** {i['data_prova']}.  
**Fonte oficial:** [{i['fonte_oficial']}]({i['fonte_oficial']})
""")
    st.warning("O programa é provisório. Só vale o conteúdo do edital de abertura. Pesos, número de questões "
               "e critérios de aprovação ainda não foram divulgados e não estão no sistema.")
    if not PESOS_PROVA:
        st.caption("Pesos da prova: aguardando edital (preencha PESOS_PROVA em config.py).")

    ui.secao("Disciplinas do programa provisório")
    for modulo, discs_m in MODULOS.items():
        st.markdown(f"**{modulo}**")
        st.markdown("\n".join(f"- {d}: {len(DISCIPLINAS[d])} assuntos" for d in discs_m))

    ui.secao("Como ler os indicadores")
    st.markdown(f"""
- **Aproveitamento:** acertos divididos por questões, no período filtrado.
- **Cobertura do edital:** assuntos com ao menos uma sessão, divididos pelo total de assuntos do programa.
- **Praticado:** assunto com {MIN_QUESTOES_TOPICO} ou mais questões resolvidas. **Em andamento:** qualquer sessão registrada.
- **Comparação com o período anterior:** o período imediatamente anterior, com o mesmo número de dias.
- **Referência pessoal de aproveitamento:** linha de apoio que você define em Metas. Não é nota de corte; o critério oficial só existirá no edital.
- **Sequência:** dias seguidos com alguma sessão registrada. Continua válida se o último estudo foi hoje ou ontem.
""")
    ui.secao("Método")
    st.markdown("Teoria, fixação, questões, correção (classificando a causa do erro), caderno de erros, "
                "revisão espaçada e avaliação periódica por simulados.")
    st.caption(f"Versão {VERSAO} ({DATA_VERSAO}). Python, PostgreSQL (Supabase), Streamlit, Pandas e Plotly.")
