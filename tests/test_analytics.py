from datetime import date, timedelta

import pandas as pd
import pytest

import analytics as A

HOJE = pd.Timestamp(date.today())


def _linha(i, dias_atras, disc, topico, ativ, horas, q, a, **erros):
    r = dict(id=i, data=HOJE - pd.Timedelta(days=dias_atras), disciplina=disc, topico=topico,
             atividade=ativ, horas=horas, questoes=q, acertos=a, erros=q - a, banca="FGV")
    r.update({c: 0 for c in A.COLUNAS_ERRO})
    r.update(erros)
    return r


@pytest.fixture
def df():
    return pd.DataFrame([
        _linha(1, 0, "Contabilidade Geral", "Balanço Patrimonial", "Questões", 1.0, 12, 9, err_conhecimento=2),
        _linha(2, 1, "Contabilidade Geral", "Balanço Patrimonial", "Teoria", 2.0, 0, 0),
        _linha(3, 2, "Legislação Tributária", "IRPF", "Questões", 1.5, 20, 10, err_atencao=3),
        _linha(4, 9, "Legislação Tributária", "IRPF", "Questões", 1.0, 10, 4),
        _linha(5, 40, "Língua Portuguesa", "Crase", "Teoria", 1.0, 0, 0),
    ])


def test_periodo_e_comparacao():
    vazio = pd.DataFrame(columns=["data"])
    ini, fim, ini_ant, fim_ant = A.definir_periodo("7 dias", vazio)
    assert (fim - ini).days == 6 and (ini - fim_ant).days == 1 and (fim_ant - ini_ant).days == 6
    assert A.definir_periodo("Tudo", vazio)[2] is None
    custom = (date.today() - timedelta(days=4), date.today())
    assert A.definir_periodo("Personalizado", vazio, custom)[0] == HOJE - pd.Timedelta(days=4)
    # seleção incompleta do intervalo cai no padrão de 30 dias
    assert A.definir_periodo("Personalizado", vazio, (date.today(),))[0] == HOJE - pd.Timedelta(days=29)


def test_filtro_e_resumo(df):
    ini, fim, *_ = A.definir_periodo("7 dias", df)
    f = A.filtrar(df, ini, fim, A.DISCIPLINAS_EDITAL, ["Teoria", "Questões"])
    r = A.resumo(f)
    assert (r["horas"], r["questoes"], r["acertos"], r["dias"]) == (4.5, 32, 19, 3)
    assert r["aprov"] == pytest.approx(19 / 32 * 100)
    assert A.resumo(df.iloc[0:0])["aprov"] is None


def test_agrupar(df):
    g = A.agrupar(df, "disciplina").set_index("disciplina")
    assert g.loc["Contabilidade Geral", "aprov"] == 75
    assert pd.isna(g.loc["Língua Portuguesa", "aprov"])        # sem questões -> sem aproveitamento


def test_sequencias(df):
    assert A.calcular_sequencias(df["data"]) == (3, 3)
    antigas = df["data"][df["data"] < HOJE - pd.Timedelta(days=5)]
    assert A.calcular_sequencias(antigas) == (0, 1)             # sequência quebrada
    assert A.calcular_sequencias(pd.Series([], dtype="datetime64[ns]")) == (0, 0)


def test_cobertura(df):
    cob = A.tabela_cobertura(df)
    total = sum(len(v) for k, v in A.DISCIPLINAS.items() if k != "Simulado Geral")
    assert len(cob) == total
    st = cob.set_index(["disciplina", "topico"])["status"]
    assert st[("Contabilidade Geral", "Balanço Patrimonial")] == "Praticado"     # 12 questões >= 10
    assert st[("Língua Portuguesa", "Crase")] == "Em andamento"                  # só teoria
    assert (cob["status"] == "Não iniciado").sum() == total - 3
    assert A.tabela_cobertura(df.iloc[0:0])["status"].eq("Não iniciado").all()


def test_causas_de_erro(df):
    c = A.causas_de_erro(df)
    assert c.loc[0, "erros"] == 19 and c.loc[0, "nao_classificado"] == 14
    por_disc = A.causas_de_erro(df, "disciplina")
    assert len(por_disc) == 3 and (por_disc["nao_classificado"] >= 0).all()


def test_calendario(df):
    z, textos, rotulos = A.matriz_calendario(df, 26)
    assert len(z) == 7 and len(z[0]) == 26 and len(rotulos) == 26
    assert sum(v for linha in z for v in linha if v is not None) == pytest.approx(6.5)


def test_semana_dias_desde_e_formato():
    d = pd.DataFrame({"data": pd.to_datetime(["2026-12-02", "2026-12-06"])})
    assert (A.com_semana(d)["semana"].dt.weekday == 0).all()
    assert A.dias_desde(HOJE - pd.Timedelta(days=5)) == 5
    assert A.dias_desde(None) is None and A.dias_desde(pd.NaT) is None
    assert (A.br(1234.56), A.br(7, 0), A.br(0.5)) == ("1.234,6", "7", "0,5")
