"""
=============================================================================
COMPONENTES VISUAIS (CSS, componentes HTML, estilo dos gráficos, proteção)
=============================================================================
Direção visual: marketplace brasileiro. Cabeçalho em faixa azul (azul-royal ao
azul vivo), fundo azulado claro, painéis brancos arredondados e coral como
acento. Verde, âmbar e vermelho só sinalizam situação. Mobile primeiro: abaixo
de 640 px os indicadores viram 2 colunas, o espaçamento encolhe e os botões
ganham área de toque maior.

Reuso: nada aqui é específico do concurso, exceto topo(). Para outro projeto,
troque config.TEMA e o conteúdo de topo().
=============================================================================
"""

import logging
from contextlib import contextmanager

import streamlit as st

from config import TEMA, CONCURSO_INFO

logger = logging.getLogger(__name__)

FONTE = "'Nunito Sans', 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

CORES_ATIVIDADE = {"Teoria": TEMA["tinta"], "Questões": TEMA["azul"],
                   "Revisão": TEMA["verde"], "Simulado": TEMA["coral"]}

CORES_ERRO = {"Falta de conhecimento": TEMA["vermelho"], "Erro de interpretação": TEMA["ambar"],
              "Falta de atenção": TEMA["azul"], "Esquecimento": "#7A5AF8",
              "Dificuldade de aplicação": TEMA["verde"], "Não classificado": TEMA["cinza"]}

CORES_STATUS = {"Não iniciado": "#DCE5F3", "Em andamento": TEMA["azul_claro"],
                "Praticado": TEMA["primaria"]}

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;600;700;800&display=swap');
:root {--primaria:@primaria; --tinta:@tinta; --azul:@azul; --coral:@coral; --verde:@verde;
       --ambar:@ambar; --vermelho:@vermelho; --borda:@borda; --faixa:@faixa; --grade:@grade;
       --texto:@texto; --suave:@texto_suave;}
html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea,
.stApp button, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {font-family: @fonte;}
.block-container {padding-top: 1rem; padding-bottom: 4rem; max-width: 1360px;}
footer, #MainMenu, header[data-testid="stHeader"] {display: none !important;}

/* cabeçalho em faixa */
.topo {display:flex; justify-content:space-between; align-items:center; gap:.8rem; flex-wrap:wrap;
       background:linear-gradient(120deg, var(--primaria) 0%, var(--azul) 100%); color:#fff;
       border-radius:12px; padding:1.1rem 1.4rem; margin-bottom:.9rem;
       box-shadow:0 2px 8px rgba(10,63,208,.18);}
.topo-titulo {font-size:1.45rem; font-weight:800; letter-spacing:-0.01em; line-height:1.2; color:#fff;}
.topo-sub {font-size:.9rem; color:rgba(255,255,255,.88); margin-top:.1rem;}
.selos {display:flex; gap:.4rem; flex-wrap:wrap;}
.selo {font-size:.76rem; font-weight:700; color:#fff; border:1px solid rgba(255,255,255,.45);
       background:rgba(255,255,255,.14); border-radius:999px; padding:.2rem .7rem;}
.selo-aviso {background:var(--coral); border-color:var(--coral);}

/* abas */
.stTabs [data-baseweb="tab-list"] {gap:1.4rem; border-bottom:1px solid var(--borda);
       overflow-x:auto; scrollbar-width:none;}
.stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {display:none;}
.stTabs [data-baseweb="tab"] {padding:.7rem 0; height:auto; background:transparent; white-space:nowrap;}
.stTabs [data-baseweb="tab"] p {font-weight:700; font-size:.95rem; color:var(--suave);}
.stTabs [aria-selected="true"] p {color:var(--primaria);}
.stTabs [data-baseweb="tab-highlight"] {background-color:var(--coral); height:3px; border-radius:3px 3px 0 0;}

/* faixa de indicadores (separadores de 1 px em qualquer número de colunas) */
.kpis {display:grid; grid-template-columns:repeat(auto-fit, minmax(160px, 1fr)); gap:1px;
       background:var(--borda); border:1px solid var(--borda); border-radius:10px;
       overflow:hidden; margin:.6rem 0 .3rem; box-shadow:0 1px 3px rgba(11,42,111,.06);}
.kpi {background:#fff; padding:.95rem 1.1rem;}
.kpi-rotulo {font-size:.82rem; font-weight:600; color:var(--suave); margin-bottom:.15rem;}
.kpi-valor {font-size:1.65rem; font-weight:800; color:var(--primaria); line-height:1.15;
            font-variant-numeric:tabular-nums; letter-spacing:-0.01em;}
.kpi-rodape {font-size:.78rem; margin-top:.3rem; color:var(--suave);}
.kpi-rodape.pos {color:var(--verde); font-weight:600;} .kpi-rodape.neg {color:var(--vermelho); font-weight:600;}
.kpi-rodape.aviso {color:#B77400; font-weight:600;}

/* painéis (st.container com key "cx-...") */
div[class*="st-key-cx-"] {background:#fff; border:1px solid var(--borda); border-radius:10px;
       padding:1rem 1.1rem; box-shadow:0 1px 3px rgba(11,42,111,.06);}
.painel-titulo {font-size:1rem; font-weight:800; color:var(--tinta); margin:0;}
.painel-sub {font-size:.83rem; color:var(--suave); margin:.1rem 0 .5rem;}
.secao {font-size:1.12rem; font-weight:800; color:var(--tinta); margin:1.3rem 0 .15rem;}
.nota {font-size:.8rem; color:var(--suave); margin:.2rem 0 .8rem;}

/* avisos */
.aviso {display:flex; gap:.7rem; align-items:flex-start; border-radius:8px; padding:.75rem .95rem;
        margin:.7rem 0; font-size:.93rem; line-height:1.4;}
.aviso small {display:block; opacity:.85; margin-top:.1rem;}
.aviso-icone {font-weight:800; font-size:1.15rem; line-height:1.2;}
.aviso-ok {background:#E7F7EF; border:1px solid #9BDCBF; border-left:4px solid var(--verde); color:#0B5D40;}

/* barras de progresso */
.barra {margin:.5rem 0 .9rem;}
.barra-topo {display:flex; justify-content:space-between; gap:.5rem; font-size:.88rem; margin-bottom:.3rem;}
.barra-nome {font-weight:700; color:var(--texto);}
.barra-valor {color:var(--suave); font-variant-numeric:tabular-nums; text-align:right;}
.barra-trilho {height:10px; background:var(--grade); border-radius:999px; overflow:hidden;}
.barra-preench {height:100%; border-radius:999px; background:var(--primaria);}
.barra-preench.completa {background:var(--verde);}

/* botões (compactos por padrão) */
.stButton > button, .stDownloadButton > button {border-radius:8px; font-weight:700;
       padding:.4rem 1.1rem; min-height:2.5rem;}
.linha-rev {font-size:.93rem; color:var(--texto); line-height:1.35;}
.linha-rev small {color:var(--suave);}

/* celular */
@media (max-width: 640px) {
  .block-container {padding: .7rem .75rem 3rem !important;}
  .topo {padding:.9rem 1rem; border-radius:10px;}
  .topo-titulo {font-size:1.2rem;}
  .kpis {grid-template-columns:repeat(2, 1fr);}
  .kpi {padding:.7rem .8rem;}
  .kpi-valor {font-size:1.28rem;}
  .kpi-rotulo {font-size:.76rem;}
  div[class*="st-key-cx-"] {padding:.75rem .8rem;}
  .stTabs [data-baseweb="tab-list"] {gap:1.1rem;}
  .stButton > button, .stDownloadButton > button {min-height:2.75rem;}
  /* linhas de campos curtos ficam lado a lado no celular (containers "keeprow-...") */
  div[class*="st-key-keeprow"] [data-testid="stHorizontalBlock"] {flex-wrap:nowrap !important; gap:.5rem !important;}
  div[class*="st-key-keeprow"] [data-testid="stColumn"],
  div[class*="st-key-keeprow"] [data-testid="column"] {min-width:0 !important; width:auto !important; flex:1 1 0 !important;}
}
</style>
"""


def aplicar_estilo() -> None:
    """Injeta o CSS da aplicação (os tokens vêm de config.TEMA)."""
    css = _CSS.replace("@fonte", FONTE)
    for chave in sorted(TEMA, key=len, reverse=True):
        css = css.replace(f"@{chave}", TEMA[chave])
    st.markdown(css, unsafe_allow_html=True)


def topo() -> None:
    """Cabeçalho em faixa: nome do sistema e situação do concurso."""
    st.markdown(
        '<div class="topo"><div>'
        '<div class="topo-titulo">Estudos Receita Federal</div>'
        f'<div class="topo-sub">{CONCURSO_INFO["cargo"]}</div></div>'
        '<div class="selos"><span class="selo">Banca FGV</span>'
        '<span class="selo">Programa provisório</span>'
        f'<span class="selo selo-aviso">Edital: {CONCURSO_INFO["edital"].lower()}</span></div></div>',
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# Componentes
# -----------------------------------------------------------------------------
def caixa(chave: str):
    """Painel branco arredondado. `chave` deve ser única na página."""
    return st.container(key=f"cx-{chave}")


def linha_compacta(chave: str):
    """Container cujas colunas NÃO empilham no celular (use para 2-3 campos curtos)."""
    return st.container(key=f"keeprow-{chave}")


def rodape(texto: str, tom: str = "") -> str:
    """HTML do texto pequeno sob o valor de um indicador. tom: pos, neg, aviso."""
    return f'<div class="kpi-rodape {tom}">{texto}</div>'


def delta(atual, anterior, formato, inverso: bool = False) -> str:
    """Variação do período atual contra o anterior. `inverso`: menor é melhor."""
    if atual is None or anterior is None:
        return rodape("sem período anterior para comparar")
    diferenca = atual - anterior
    if abs(diferenca) < 1e-9:
        return rodape("igual ao período anterior")
    bom = (diferenca > 0) != inverso
    sinal = "+" if diferenca > 0 else "−"
    return rodape(f"{sinal}{formato(abs(diferenca))} vs. período anterior", "pos" if bom else "neg")


def faixa_kpis(itens: list[tuple[str, str, str]]) -> None:
    """Faixa de indicadores: (rótulo, valor, rodapé_html)."""
    blocos = "".join(
        f'<div class="kpi"><div class="kpi-rotulo">{r}</div><div class="kpi-valor">{v}</div>{d}</div>'
        for r, v, d in itens
    )
    st.markdown(f'<div class="kpis">{blocos}</div>', unsafe_allow_html=True)


def painel(titulo: str, subtitulo: str = "") -> None:
    """Título (e explicação curta) no topo de um painel."""
    st.markdown(f'<p class="painel-titulo">{titulo}</p>'
                + (f'<p class="painel-sub">{subtitulo}</p>' if subtitulo else ""),
                unsafe_allow_html=True)


def secao(titulo: str, nota: str = "") -> None:
    st.markdown(f'<div class="secao">{titulo}</div>'
                + (f'<div class="nota">{nota}</div>' if nota else ""), unsafe_allow_html=True)


def aviso_ok(titulo: str, detalhe: str = "") -> None:
    """Faixa verde de sucesso."""
    extra = f"<small>{detalhe}</small>" if detalhe else ""
    st.markdown(f'<div class="aviso aviso-ok"><span class="aviso-icone">✓</span>'
                f'<div><b>{titulo}</b>{extra}</div></div>', unsafe_allow_html=True)


def barra_progresso(nome: str, atual: float, meta: float, texto_valor: str) -> None:
    """Barra de progresso em HTML (azul; verde ao atingir a meta)."""
    pct = 0.0 if meta <= 0 else min(atual / meta, 1.0) * 100
    completa = " completa" if meta > 0 and atual >= meta else ""
    st.markdown(
        f'<div class="barra"><div class="barra-topo"><span class="barra-nome">{nome}</span>'
        f'<span class="barra-valor">{texto_valor}</span></div>'
        f'<div class="barra-trilho"><div class="barra-preench{completa}" style="width:{pct:.0f}%"></div></div></div>',
        unsafe_allow_html=True)


@contextmanager
def protegido(nome: str):
    """
    Isola uma seção: se algo falhar ao montá-la, mostra um aviso e o resto da
    página continua funcionando. (st.rerun / st.stop não são capturados.)
    """
    try:
        yield
    except Exception as e:  # noqa: BLE001 - fronteira de interface
        logger.exception("Falha ao montar a seção '%s'", nome)
        st.error(f"Não foi possível montar a seção '{nome}'. As demais continuam funcionando. "
                 f"Detalhe técnico: {type(e).__name__}.")


def estilizar(fig, altura: int = 340, legenda: bool = True):
    """Estilo padrão dos gráficos Plotly (sem zoom/arrasto, para não travar a rolagem no celular)."""
    fig.update_layout(
        height=altura, margin=dict(l=4, r=4, t=42 if legenda else 12, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONTE, size=12, color=TEMA["texto"]),
        hoverlabel=dict(font_family=FONTE, bgcolor="white", bordercolor=TEMA["borda"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None),
        showlegend=legenda, dragmode=False,
    )
    fig.update_xaxes(showgrid=False, linecolor=TEMA["borda"], tickcolor=TEMA["borda"], title=None, fixedrange=True)
    fig.update_yaxes(gridcolor=TEMA["grade"], zeroline=False, linecolor=TEMA["borda"], title=None, fixedrange=True)
    return fig
