"""
=============================================================================
INTERFACE STREAMLIT - SISTEMA DE ESTUDOS RECEITA FEDERAL
=============================================================================
Abas: Registrar | Revisões | Dashboard | Caderno de Erros | Consultar |
      Editar/Excluir | Metas | Sobre
Regras: sem st.form (dropdown dependente), sem SQL aqui, tudo via `database`.
=============================================================================
"""

from datetime import date, datetime, timedelta
from io import BytesIO

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import database as db
from config import (
    DISCIPLINAS, LISTA_DISCIPLINAS, MODULOS, CORES_DISCIPLINAS, TIPOS_ATIVIDADE,
    TIPOS_ERRO, BANCAS, REVISAO_INTERVALOS, META_HORAS_SEMANAL_PADRAO,
    META_HORAS_POR_ATIVIDADE, META_QUESTOES_SEMANAL_PADRAO, MIN_QUESTOES_TOPICO,
    PESOS_PROVA, CONCURSO_INFO,
)

st.set_page_config(page_title="Estudos Receita Federal", page_icon="🏛️",
                   layout="wide", initial_sidebar_state="collapsed")
db.init_database()
st.session_state.setdefault("form_reset", 0)

st.markdown("""
<style>
    .main-header {font-size: 2rem; font-weight: bold; color: #1F4E78; margin-bottom: 0;}
    .sub-header {color: #666; font-size: 1rem; margin-top: 0;}
    .kpi-card {background: linear-gradient(135deg, #D9E1F2 0%, #F2F6FC 100%);
               padding: 20px; border-radius: 12px; border-left: 5px solid #1F4E78; text-align: center;}
    .kpi-value {font-size: 1.8rem; font-weight: bold; color: #1F4E78;}
    .kpi-label {font-size: 0.85rem; color: #555; text-transform: uppercase; letter-spacing: 1px;}
</style>
""", unsafe_allow_html=True)


def kpi(col, rotulo: str, valor: str) -> None:
    col.markdown(f'<div class="kpi-card"><div class="kpi-label">{rotulo}</div>'
                 f'<div class="kpi-value">{valor}</div></div>', unsafe_allow_html=True)


def campos_erros(erros: int, chave: str, valores: dict | None = None) -> dict:
    """Inputs para classificar os erros por tipo (soma <= erros)."""
    if erros <= 0:
        return {}
    valores = valores or {}
    st.caption(f"🔎 Classifique os {erros} erro(s). O que não for classificado fica como 'não classificado'.")
    out = {}
    for col, (k, rotulo) in zip(st.columns(len(TIPOS_ERRO)), TIPOS_ERRO.items()):
        out[k] = col.number_input(rotulo, 0, erros, min(int(valores.get(k, 0)), erros), 1,
                                  key=f"{chave}_{k}_{erros}")
    return out


def df_sessoes(filtros: dict | None = None) -> pd.DataFrame:
    df = pd.DataFrame(db.listar_sessoes(filtros))
    if not df.empty:
        df["data"] = pd.to_datetime(df["data"])
    return df


# ------------------------------- HEADER --------------------------------------
c1, c2, c3 = st.columns([3, 1, 1])
c1.markdown('<p class="main-header">🏛️ Sistema de Estudos</p>', unsafe_allow_html=True)
c1.markdown(f'<p class="sub-header">{CONCURSO_INFO["cargo"]} • programa <b>provisório</b></p>',
            unsafe_allow_html=True)
c2.metric("Banca", "FGV")
c3.metric("Edital", CONCURSO_INFO["edital"])

(tab_reg, tab_rev, tab_dash, tab_err, tab_cons,
 tab_edit, tab_metas, tab_sobre) = st.tabs([
    "📝 Registrar", "🔁 Revisões", "📊 Dashboard", "🧠 Caderno de Erros",
    "🔍 Consultar", "✏️ Editar/Excluir", "🎯 Metas", "ℹ️ Sobre"])

# =============================================================================
# ABA 1: REGISTRAR
# =============================================================================
with tab_reg:
    st.subheader("📝 Nova sessão de estudo")
    r = st.session_state.form_reset

    a, b, c = st.columns(3)
    data_in = a.date_input("Data", value=date.today(), max_value=date.today(), key=f"data_{r}")
    atividade_in = b.selectbox("Atividade", TIPOS_ATIVIDADE, key=f"ativ_{r}")
    disc_in = c.selectbox("Disciplina", LISTA_DISCIPLINAS, key=f"disc_{r}")

    d, e, f = st.columns(3)
    top_in = d.selectbox("Assunto", DISCIPLINAS[disc_in], key=f"top_{r}_{disc_in}")
    horas_in = e.number_input("Horas líquidas", 0.0, 24.0, 1.0, 0.25, format="%.2f",
                              help="0.5 = 30min • 1.5 = 1h30", key=f"horas_{r}")
    banca_in = f.selectbox("Banca das questões", BANCAS, key=f"banca_{r}")

    g, h = st.columns(2)
    quest_in = g.number_input("Questões feitas", 0, 1000, 0, 1, key=f"q_{r}")
    acert_in = h.number_input("Acertos", 0, 1000, 0, 1, key=f"a_{r}")
    erros_calc = max(quest_in - acert_in, 0)
    if quest_in > 0:
        st.caption(f"📊 Erros: **{erros_calc}** • Aproveitamento: **{acert_in / quest_in * 100:.1f}%**")

    erros_tipo = campos_erros(erros_calc, f"et_{r}")
    obs_in = st.text_area("Observações (opcional)", height=80, key=f"obs_{r}",
                          placeholder="Ex: confundi lançamento x apuração; revisar NBC TG 27...")
    if atividade_in == "Teoria":
        st.info(f"🔁 Esta sessão gerará revisões automáticas em D+{', D+'.join(map(str, REVISAO_INTERVALOS))}.")

    if st.button("💾 Salvar sessão", type="primary", width="stretch"):
        if acert_in > quest_in:
            st.error("❌ Acertos não pode ser maior que o total de questões.")
        elif sum(erros_tipo.values()) > erros_calc:
            st.error("❌ A soma dos erros classificados excede o total de erros.")
        elif horas_in <= 0 and quest_in <= 0:
            st.warning("⚠️ Preencha pelo menos horas OU questões.")
        else:
            novo_id = db.inserir_sessao(
                data=data_in.strftime("%Y-%m-%d"), disciplina=disc_in, topico=top_in,
                atividade=atividade_in, horas=horas_in, questoes=quest_in, acertos=acert_in,
                banca=banca_in, erros_tipo=erros_tipo, observacoes=obs_in)
            if novo_id:
                st.session_state.form_reset += 1
                st.rerun()
            else:
                st.error("❌ Erro ao salvar. Verifique os logs.")

    st.divider()
    st.subheader("🕐 Últimas 5 sessões")
    ult = db.listar_sessoes({"limite": 5})
    if ult:
        st.dataframe(pd.DataFrame(ult)[["id", "data", "atividade", "disciplina", "topico",
                                        "horas", "questoes", "acertos", "erros"]],
                     width="stretch", hide_index=True)
    else:
        st.info("Nenhuma sessão registrada ainda.")

# =============================================================================
# ABA 2: REVISÕES
# =============================================================================
with tab_rev:
    st.subheader("🔁 Revisões espaçadas")
    revs = db.listar_revisoes(apenas_pendentes=True)
    hoje = date.today()
    atrasadas = [x for x in revs if x["data_prevista"] < hoje]
    do_dia = [x for x in revs if x["data_prevista"] == hoje]
    k1, k2, k3 = st.columns(3)
    k1.metric("⚠️ Atrasadas", len(atrasadas))
    k2.metric("📅 Para hoje", len(do_dia))
    k3.metric("⏳ Próximas", len(revs) - len(atrasadas) - len(do_dia))

    if not revs:
        st.success("🎉 Nenhuma revisão pendente.")
    for x in revs[:60]:
        dias = (x["data_prevista"] - hoje).days
        marca = "⚠️" if dias < 0 else ("📅" if dias == 0 else "⏳")
        situ = f"{-dias}d de atraso" if dias < 0 else ("hoje" if dias == 0 else f"em {dias}d")
        col_txt, col_btn = st.columns([5, 1])
        col_txt.markdown(f"{marca} **{x['disciplina']}** — {x['topico']}  \n"
                         f"<small>D+{x['intervalo_dias']} • {x['data_prevista']:%d/%m} • {situ}</small>",
                         unsafe_allow_html=True)
        if col_btn.button("✅ Feita", key=f"rev_{x['id']}"):
            db.concluir_revisao(x["id"])
            st.rerun()
    if len(revs) > 60:
        st.caption(f"Mostrando 60 de {len(revs)} revisões pendentes.")

# =============================================================================
# ABA 3: DASHBOARD
# =============================================================================
with tab_dash:
    st.subheader("📊 Dashboard de desempenho")
    s = db.obter_estatisticas_gerais()
    k = st.columns(4)
    kpi(k[0], "Horas líquidas", f"{s['total_horas']:.1f}h")
    kpi(k[1], "Questões", f"{int(s['total_questoes'])}")
    kpi(k[2], "Aproveitamento", f"{s['percentual_acerto'] * 100:.1f}%")
    kpi(k[3], "Dias estudados", f"{s['dias_estudados']}")
    st.divider()

    dfd = pd.DataFrame(db.obter_estatisticas_por_disciplina())
    if not dfd.empty:
        c1, c2 = st.columns(2)
        fig = px.bar(dfd, x="disciplina", y="horas", color="disciplina",
                     color_discrete_map=CORES_DISCIPLINAS, title="⏱️ Horas por disciplina",
                     text_auto=".1f")
        fig.update_layout(showlegend=False, height=420, xaxis_title=None)
        c1.plotly_chart(fig, width="stretch")

        dfd["perc"] = dfd["percentual_acerto"] * 100
        fig = px.bar(dfd[dfd["questoes"] > 0], x="disciplina", y="perc", color="disciplina",
                     color_discrete_map=CORES_DISCIPLINAS, title="🎯 Aproveitamento (%) por disciplina",
                     text_auto=".1f")
        fig.update_layout(showlegend=False, height=420, xaxis_title=None)
        fig.update_yaxes(range=[0, 100])
        c2.plotly_chart(fig, width="stretch")

    sess = df_sessoes({"limite": 5000})
    if not sess.empty:
        c1, c2 = st.columns(2)
        por_ativ = sess.groupby("atividade", as_index=False)["horas"].sum()
        fig = px.pie(por_ativ, names="atividade", values="horas", hole=0.4,
                     title="🥧 Horas por tipo de atividade")
        fig.update_layout(height=380)
        c1.plotly_chart(fig, width="stretch")

        sem = pd.DataFrame(db.obter_estatisticas_semanais(12))
        if not sem.empty:
            sem["perc"] = sem["percentual_acerto"] * 100
            fig = px.line(sem, x="data_inicio", y="perc", markers=True,
                          title="📈 Aproveitamento semanal (%) - evolução")
            fig.update_yaxes(range=[0, 100])
            fig.update_layout(height=380, xaxis_title="Início da semana")
            c2.plotly_chart(fig, width="stretch")

        st.subheader("📈 Evolução diária (60 dias)")
        dia = pd.DataFrame(db.obter_estatisticas_diarias(60))
        if not dia.empty:
            dia["data"] = pd.to_datetime(dia["data"])
            fig = go.Figure()
            fig.add_trace(go.Bar(x=dia["data"], y=dia["questoes"], name="Questões", yaxis="y2",
                                 marker_color="rgba(241,143,1,0.6)"))
            fig.add_trace(go.Scatter(x=dia["data"], y=dia["horas"], name="Horas",
                                     mode="lines+markers", line=dict(color="#1F4E78", width=3)))
            fig.update_layout(height=400, yaxis=dict(title="Horas"), hovermode="x unified",
                              yaxis2=dict(title="Questões", overlaying="y", side="right"),
                              legend=dict(orientation="h", yanchor="bottom", y=1.02))
            st.plotly_chart(fig, width="stretch")

        st.subheader("🗓️ Horas: disciplina × semana (12 semanas)")
        recente = sess[sess["data"] >= pd.Timestamp(date.today() - timedelta(weeks=12))]
        if recente["data"].dt.strftime("%G-%V").nunique() > 1:
            recente = recente.assign(semana=recente["data"].dt.strftime("%G-%V"))
            pivot = recente.pivot_table(index="disciplina", columns="semana", values="horas",
                                        aggfunc="sum", fill_value=0)
            fig = px.imshow(pivot, aspect="auto", color_continuous_scale="Blues",
                            labels=dict(x="Semana ISO", y="Disciplina", color="Horas"))
            fig.update_layout(height=420)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("Dados insuficientes para o heatmap (mínimo 2 semanas).")
    else:
        st.info("Sem dados ainda. Registre suas primeiras sessões!")

# =============================================================================
# ABA 4: CADERNO DE ERROS
# =============================================================================
with tab_err:
    st.subheader("🧠 Caderno de erros: por que estou errando?")
    err = pd.DataFrame(db.obter_erros_por_disciplina())
    if err.empty or err["erros"].sum() == 0:
        st.info("Ainda não há erros registrados.")
    else:
        for kk in TIPOS_ERRO:
            err[f"err_{kk}"] = err[f"err_{kk}"].astype(int)
        cols_err = [f"err_{kk}" for kk in TIPOS_ERRO]
        err["Não classificado"] = (err["erros"] - err[cols_err].sum(axis=1)).clip(lower=0)
        longo = err.rename(columns={f"err_{kk}": rot for kk, rot in TIPOS_ERRO.items()}).melt(
            id_vars="disciplina", value_vars=list(TIPOS_ERRO.values()) + ["Não classificado"],
            var_name="Tipo de erro", value_name="Erros")
        fig = px.bar(longo, x="disciplina", y="Erros", color="Tipo de erro",
                     title="Erros por disciplina e causa")
        fig.update_layout(height=450, xaxis_title=None)
        st.plotly_chart(fig, width="stretch")

        tot = longo.groupby("Tipo de erro", as_index=False)["Erros"].sum()
        fig = px.pie(tot, names="Tipo de erro", values="Erros", hole=0.4,
                     title="Distribuição geral das causas")
        fig.update_layout(height=380)
        st.plotly_chart(fig, width="stretch")

    st.subheader(f"📉 Assuntos mais fracos (mín. {MIN_QUESTOES_TOPICO} questões)")
    top = pd.DataFrame(db.obter_estatisticas_por_topico())
    if not top.empty:
        top = top[top["questoes"] >= MIN_QUESTOES_TOPICO].copy()
    if top.empty:
        st.info(f"Nenhum assunto com {MIN_QUESTOES_TOPICO}+ questões ainda.")
    else:
        top["% acerto"] = (top["percentual_acerto"] * 100).round(1)
        st.dataframe(top.sort_values("% acerto")[["disciplina", "topico", "questoes", "acertos",
                                                  "erros", "% acerto"]].head(15),
                     width="stretch", hide_index=True)

# =============================================================================
# ABA 5: CONSULTAR
# =============================================================================
with tab_cons:
    st.subheader("🔍 Consultar histórico")
    f1, f2, f3, f4, f5 = st.columns(5)
    ini = f1.date_input("De:", value=date.today() - timedelta(days=90), key="f_ini")
    fim = f2.date_input("Até:", value=date.today(), key="f_fim")
    f_disc = f3.selectbox("Disciplina:", ["Todas"] + LISTA_DISCIPLINAS, key="f_disc")
    f_ativ = f4.selectbox("Atividade:", ["Todas"] + TIPOS_ATIVIDADE, key="f_ativ")
    lim = f5.number_input("Máx. registros:", 10, 5000, 500, 50, key="f_lim")

    filtros = {"data_inicio": ini.strftime("%Y-%m-%d"), "data_fim": fim.strftime("%Y-%m-%d"),
               "limite": int(lim)}
    if f_disc != "Todas":
        filtros["disciplina"] = f_disc
    if f_ativ != "Todas":
        filtros["atividade"] = f_ativ
    sess = db.listar_sessoes(filtros)

    if sess:
        df = pd.DataFrame(sess)
        df["% Acerto"] = (df["acertos"] / df["questoes"].where(df["questoes"] > 0) * 100).round(1)
        vis = df[["id", "data", "atividade", "disciplina", "topico", "horas", "questoes",
                  "acertos", "erros", "% Acerto", "banca", "observacoes"]]
        st.caption(f"📋 {len(vis)} registros")
        st.dataframe(vis, width="stretch", hide_index=True, height=450)
        st.download_button("⬇️ Baixar CSV", vis.to_csv(index=False).encode("utf-8"),
                           f"estudos_rfb_{date.today().isoformat()}.csv", "text/csv")
        buf = BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            vis.to_excel(w, index=False, sheet_name="Estudos")
        st.download_button("⬇️ Baixar Excel", buf.getvalue(),
                           f"estudos_rfb_{date.today().isoformat()}.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    else:
        st.info("Nenhum registro com esses filtros.")

# =============================================================================
# ABA 6: EDITAR / EXCLUIR
# =============================================================================
with tab_edit:
    st.subheader("✏️ Editar ou excluir uma sessão")
    todas = db.listar_sessoes({"limite": 500})
    if not todas:
        st.info("Nenhuma sessão para editar.")
    else:
        ops = {f"#{x['id']} • {x['data']} • {x['atividade']} • {x['disciplina'][:22]} • {x['topico'][:28]}": x["id"]
               for x in todas}
        id_sel = ops[st.selectbox("Selecione a sessão:", list(ops.keys()))]
        s = db.obter_sessao(id_sel)
        if s:
            kx = f"e{id_sel}"  # a key inclui o id: trocar de sessão recarrega os valores
            a, b, c = st.columns(3)
            n_data = a.date_input("Data", value=datetime.strptime(str(s["data"]), "%Y-%m-%d").date(),
                                  key=f"{kx}_data")
            n_ativ = b.selectbox("Atividade", TIPOS_ATIVIDADE,
                                 index=TIPOS_ATIVIDADE.index(s["atividade"]) if s["atividade"] in TIPOS_ATIVIDADE else 0,
                                 key=f"{kx}_ativ")
            n_disc = c.selectbox("Disciplina", LISTA_DISCIPLINAS,
                                 index=LISTA_DISCIPLINAS.index(s["disciplina"]) if s["disciplina"] in LISTA_DISCIPLINAS else 0,
                                 key=f"{kx}_disc")
            topicos = DISCIPLINAS[n_disc]
            d, e, f = st.columns(3)
            n_top = d.selectbox("Assunto", topicos,
                                index=topicos.index(s["topico"]) if s["topico"] in topicos else 0,
                                key=f"{kx}_top_{n_disc}")
            n_horas = e.number_input("Horas", 0.0, 24.0, float(s["horas"]), 0.25, key=f"{kx}_h")
            n_banca = f.selectbox("Banca", BANCAS,
                                  index=BANCAS.index(s["banca"]) if s["banca"] in BANCAS else 0,
                                  key=f"{kx}_banca")
            g, h = st.columns(2)
            n_q = g.number_input("Questões", 0, 1000, int(s["questoes"]), 1, key=f"{kx}_q")
            n_a = h.number_input("Acertos", 0, 1000, int(s["acertos"]), 1, key=f"{kx}_a")
            n_erros = max(n_q - n_a, 0)
            n_et = campos_erros(n_erros, f"{kx}_et", {k: s.get(f"err_{k}", 0) for k in TIPOS_ERRO})
            n_obs = st.text_area("Observações", s.get("observacoes") or "", height=80, key=f"{kx}_obs")

            ca, cb = st.columns(2)
            if ca.button("💾 Salvar alterações", type="primary", width="stretch"):
                if n_a > n_q:
                    st.error("❌ Acertos não pode ser maior que questões.")
                elif sum(n_et.values()) > n_erros:
                    st.error("❌ A soma dos erros classificados excede o total de erros.")
                else:
                    dados = {"data": n_data.strftime("%Y-%m-%d"), "atividade": n_ativ,
                             "disciplina": n_disc, "topico": n_top, "horas": n_horas,
                             "questoes": n_q, "acertos": n_a, "erros": n_erros,
                             "banca": n_banca, "observacoes": n_obs}
                    dados.update({f"err_{k}": n_et.get(k, 0) for k in TIPOS_ERRO})
                    if db.atualizar_sessao(id_sel, dados):
                        st.success("✅ Sessão atualizada!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao atualizar.")
            if cb.button("🗑️ Excluir sessão", width="stretch"):
                if db.deletar_sessao(id_sel):
                    st.success("🗑️ Sessão excluída (revisões associadas também).")
                    st.rerun()
                else:
                    st.error("❌ Erro ao excluir.")

# =============================================================================
# ABA 7: METAS
# =============================================================================
with tab_metas:
    st.subheader("🎯 Metas semanais")
    st.caption("Ponto de partida editável: 25h líquidas = 12h teoria + 9,5h questões + 3,5h revisão. "
               "Simulados contam como Questões.")
    m1, m2 = st.columns(2)
    meta_h = m1.number_input("Meta de horas (semana)", 1.0, 100.0, META_HORAS_SEMANAL_PADRAO, 1.0)
    meta_q = m2.number_input("Meta de questões (semana)", 10, 2000, META_QUESTOES_SEMANAL_PADRAO, 10)

    hoje = date.today()
    seg = hoje - timedelta(days=hoje.weekday())
    dom = seg + timedelta(days=6)
    sem = df_sessoes({"data_inicio": seg.strftime("%Y-%m-%d"), "data_fim": dom.strftime("%Y-%m-%d")})
    horas_sem = float(sem["horas"].sum()) if not sem.empty else 0.0
    q_sem = int(sem["questoes"].sum()) if not sem.empty else 0

    st.markdown(f"### Semana atual: {seg:%d/%m} a {dom:%d/%m}")
    p1, p2 = st.columns(2)
    p1.metric("⏱️ Horas", f"{horas_sem:.1f}h / {meta_h:.0f}h")
    p1.progress(min(horas_sem / meta_h, 1.0))
    p2.metric("📝 Questões", f"{q_sem} / {meta_q}")
    p2.progress(min(q_sem / meta_q, 1.0))

    st.markdown("#### Horas por tipo de atividade (esta semana)")
    cols = st.columns(len(META_HORAS_POR_ATIVIDADE))
    for col, (ativ, alvo) in zip(cols, META_HORAS_POR_ATIVIDADE.items()):
        if sem.empty:
            feito = 0.0
        else:
            tipos = ["Questões", "Simulado"] if ativ == "Questões" else [ativ]
            feito = float(sem.loc[sem["atividade"].isin(tipos), "horas"].sum())
        col.metric(ativ, f"{feito:.1f}h / {alvo:.1f}h")
        col.progress(min(feito / alvo, 1.0))

    st.divider()
    st.subheader("📅 Últimas 12 semanas")
    hist = pd.DataFrame(db.obter_estatisticas_semanais(12))
    if not hist.empty:
        hist["% Acerto"] = (hist["percentual_acerto"] * 100).round(1)
        st.dataframe(hist[["data_inicio", "data_fim", "horas", "questoes", "acertos", "erros", "% Acerto"]],
                     width="stretch", hide_index=True)

# =============================================================================
# ABA 8: SOBRE
# =============================================================================
with tab_sobre:
    st.subheader("ℹ️ Sobre este sistema")
    i = CONCURSO_INFO
    st.markdown(f"""
    ### 🏛️ {i['nome']}
    **Cargo de referência:** {i['cargo']}  
    **Banca:** {i['banca']}  
    **Vagas:** {i['vagas_analista']} Analista-Tributário • {i['vagas_auditor']} Auditor-Fiscal  
    **Autorização:** {i['autorizacao']}  
    **Programa:** {i['programa']}  
    **Edital:** {i['edital']} • **Prova:** {i['data_prova']}  
    **Fonte oficial:** [{i['fonte_oficial']}]({i['fonte_oficial']})

    > ⚠️ O programa é provisório. Só vale o conteúdo do **edital de abertura**.
    > Pesos, número de questões e critérios de aprovação ainda não foram divulgados
    > e não estão no sistema.
    """)
    for modulo, discs in MODULOS.items():
        st.markdown(f"**{modulo}**")
        for d in discs:
            st.markdown(f"- {d} — {len(DISCIPLINAS[d])} assuntos")
    if not PESOS_PROVA:
        st.info("Pesos da prova: aguardando edital (preencha `PESOS_PROVA` em `config.py`).")
    st.markdown("""
    ### 🔁 Método
    Teoria → Fixação → Questões → Correção (classificar o erro) → Caderno de erros → Revisão espaçada → Avaliação.
    """)
    st.caption("Stack: Python • PostgreSQL (Supabase) • Streamlit • Pandas • Plotly")
