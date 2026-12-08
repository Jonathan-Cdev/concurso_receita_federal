"""
=============================================================================
CÁLCULOS DO DASHBOARD (pandas puro: sem Streamlit, sem banco)
=============================================================================
Recebe DataFrames e devolve DataFrames/números. Por não depender de UI nem de
banco, pode ser testado isoladamente.
=============================================================================
"""

from datetime import date
from typing import Optional

import pandas as pd

from config import DISCIPLINAS, MIN_QUESTOES_TOPICO, TIPOS_ERRO

STATUS = ["Não iniciado", "Em andamento", "Praticado"]
DISCIPLINAS_EDITAL = [d for d in DISCIPLINAS if d != "Simulado Geral"]
COLUNAS_ERRO = [f"err_{k}" for k in TIPOS_ERRO]


# -----------------------------------------------------------------------------
# Formatação
# -----------------------------------------------------------------------------
def br(valor: float, casas: int = 1) -> str:
    """Formato brasileiro: 1.234,5."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


# -----------------------------------------------------------------------------
# Período e filtros
# -----------------------------------------------------------------------------
def definir_periodo(opcao: str, df: pd.DataFrame, custom=None):
    """
    Devolve (ini, fim, ini_anterior, fim_anterior). O período anterior tem o
    mesmo tamanho e termina na véspera de `ini`; em "Tudo" não há anterior.
    """
    hoje = pd.Timestamp(date.today())
    if opcao == "Tudo":
        ini = df["data"].min() if not df.empty else hoje
        return ini, hoje, None, None
    if opcao == "Personalizado" and custom is not None and len(custom) == 2:
        ini, fim = pd.Timestamp(custom[0]), pd.Timestamp(custom[1])
    else:
        dias = {"7 dias": 7, "30 dias": 30, "90 dias": 90}.get(opcao, 30)
        ini, fim = hoje - pd.Timedelta(days=dias - 1), hoje
    n = (fim - ini).days + 1
    fim_ant = ini - pd.Timedelta(days=1)
    ini_ant = fim_ant - pd.Timedelta(days=n - 1)
    return ini, fim, ini_ant, fim_ant


def filtrar(df: pd.DataFrame, ini, fim, disciplinas, atividades) -> pd.DataFrame:
    """Aplica período (inclusivo), disciplinas e atividades."""
    mascara = (
        (df["data"] >= ini) & (df["data"] <= fim)
        & df["disciplina"].isin(disciplinas) & df["atividade"].isin(atividades)
    )
    return df[mascara]


# -----------------------------------------------------------------------------
# Agregações
# -----------------------------------------------------------------------------
def resumo(df: pd.DataFrame) -> dict:
    """KPIs de um conjunto de sessões. `aprov` é None quando não há questões."""
    questoes = int(df["questoes"].sum())
    acertos = int(df["acertos"].sum())
    return {
        "horas": float(df["horas"].sum()),
        "questoes": questoes,
        "acertos": acertos,
        "aprov": (acertos / questoes * 100) if questoes else None,
        "dias": int(df["data"].dt.normalize().nunique()),
    }


def agrupar(df: pd.DataFrame, chave) -> pd.DataFrame:
    """Soma horas/questões/acertos/erros por `chave` e calcula `aprov` (%)."""
    g = df.groupby(chave, as_index=False).agg(
        horas=("horas", "sum"), questoes=("questoes", "sum"),
        acertos=("acertos", "sum"), erros=("erros", "sum"), sessoes=("id", "count"),
    )
    g["aprov"] = g["acertos"] / g["questoes"].where(g["questoes"] > 0) * 100
    return g


def com_semana(df: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta `semana` = segunda-feira da semana de cada sessão."""
    d = df.copy()
    d["semana"] = d["data"] - pd.to_timedelta(d["data"].dt.weekday, unit="D")
    return d


def calcular_sequencias(datas: pd.Series) -> tuple[int, int]:
    """(sequência atual, maior sequência) de dias seguidos com estudo.
    A sequência atual continua válida se o último estudo foi hoje ou ontem."""
    dias = sorted({d.date() for d in pd.to_datetime(datas)})
    if not dias:
        return 0, 0
    maior = corrida = 1
    for anterior, atual in zip(dias, dias[1:]):
        corrida = corrida + 1 if (atual - anterior).days == 1 else 1
        maior = max(maior, corrida)
    ativa = (date.today() - dias[-1]).days <= 1
    return (corrida if ativa else 0), maior


def tabela_cobertura(df: pd.DataFrame) -> pd.DataFrame:
    """
    Uma linha por assunto do programa (Simulado Geral fica de fora).
    Situação: Praticado (>= MIN_QUESTOES_TOPICO questões), Em andamento
    (alguma sessão) ou Não iniciado.
    """
    base = pd.DataFrame(
        [(d, t) for d in DISCIPLINAS_EDITAL for t in DISCIPLINAS[d]],
        columns=["disciplina", "topico"],
    )
    if df.empty:
        agg = pd.DataFrame(columns=["disciplina", "topico", "horas", "questoes",
                                    "acertos", "sessoes", "ultimo"])
    else:
        agg = df.groupby(["disciplina", "topico"], as_index=False).agg(
            horas=("horas", "sum"), questoes=("questoes", "sum"),
            acertos=("acertos", "sum"), sessoes=("id", "count"), ultimo=("data", "max"),
        )
    cob = base.merge(agg, on=["disciplina", "topico"], how="left")
    for c in ["horas", "questoes", "acertos", "sessoes"]:
        cob[c] = cob[c].fillna(0)
    cob["aprov"] = cob["acertos"] / cob["questoes"].where(cob["questoes"] > 0) * 100
    cob["status"] = "Não iniciado"
    cob.loc[cob["sessoes"] > 0, "status"] = "Em andamento"
    cob.loc[cob["questoes"] >= MIN_QUESTOES_TOPICO, "status"] = "Praticado"
    return cob


def causas_de_erro(df: pd.DataFrame, por=None) -> pd.DataFrame:
    """
    Soma as causas de erro (colunas err_*) e calcula `nao_classificado`
    (erros sem causa informada). `por`: coluna(s) de agrupamento ou None.
    """
    colunas = ["erros"] + COLUNAS_ERRO
    if por is None:
        s = df[colunas].sum().to_frame().T
    else:
        s = df.groupby(por, as_index=False)[colunas].sum()
    s["nao_classificado"] = (s["erros"] - s[COLUNAS_ERRO].sum(axis=1)).clip(lower=0)
    return s


def matriz_calendario(df: pd.DataFrame, semanas: int = 26):
    """
    Matriz 7 (seg..dom) x `semanas` de horas por dia, terminando na semana
    atual. Dias futuros ficam None. Devolve (z, textos, rótulos_das_semanas).
    """
    hoje = pd.Timestamp(date.today())
    inicio = hoje - pd.Timedelta(days=hoje.weekday()) - pd.Timedelta(weeks=semanas - 1)
    por_dia = df.groupby(df["data"].dt.normalize())["horas"].sum() if not df.empty else pd.Series(dtype=float)
    z = [[None] * semanas for _ in range(7)]
    textos = [[""] * semanas for _ in range(7)]
    for w in range(semanas):
        for d in range(7):
            dia = inicio + pd.Timedelta(days=7 * w + d)
            if dia > hoje:
                continue
            horas = float(por_dia.get(dia, 0.0))
            z[d][w] = horas
            textos[d][w] = f"{dia:%d/%m/%Y}: {br(horas)} h"
    rotulos = [f"{inicio + pd.Timedelta(weeks=w):%d/%m}" for w in range(semanas)]
    return z, textos, rotulos


def dias_desde(data: Optional[pd.Timestamp]) -> Optional[int]:
    """Dias corridos desde `data` até hoje (None se nunca estudou)."""
    if data is None or pd.isna(data):
        return None
    return (pd.Timestamp(date.today()) - pd.Timestamp(data).normalize()).days
