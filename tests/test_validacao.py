from datetime import date, timedelta

from validacao import validar_sessao as v


def test_sessao_valida():
    assert v("Questões", 1.5, 20, 15, {"conhecimento": 3, "atencao": 2}) == []
    assert v("Teoria", 2.0, 0, 0) == []
    assert v("Revisão", 0.0, 10, 8) == []          # revisão só com questões é permitida
    assert v("Simulado", 3.0, 60, 40, {}) == []    # erros sem causa são permitidos


def test_acertos_maior_que_questoes():
    msgs = v("Questões", 1, 10, 12)
    assert any("maior que as questões" in m for m in msgs)


def test_soma_das_causas_excede_erros():
    msgs = v("Questões", 1, 10, 6, {"conhecimento": 3, "esquecimento": 2})   # 5 > 4
    assert any("classificou 5" in m and "só há 4" in m for m in msgs)


def test_varios_problemas_de_uma_vez():
    msgs = v("Questões", 0, 0, 0)
    assert any("pelo menos 1 questão" in m for m in msgs)
    assert any("horas ou as questões" in m for m in msgs)
    assert len(msgs) == 2


def test_teoria_exige_horas():
    assert any("precisa de horas" in m for m in v("Teoria", 0, 5, 3))


def test_limites_e_data():
    assert any("fora do limite" in m for m in v("Teoria", 30, 0, 0))
    assert any("futuro" in m for m in v("Teoria", 1, 0, 0, data=date.today() + timedelta(days=1)))
    assert v("Teoria", 1, 0, 0, data=date.today()) == []


def test_atividade_e_causa_invalidas():
    assert any("Atividade inválida" in m for m in v("Outra", 1, 0, 0))
    assert any("desconhecida" in m for m in v("Questões", 1, 10, 5, {"sorte": 1}))
    assert any("negativas" in m for m in v("Questões", 1, 10, 5, {"atencao": -1}))


def test_sem_mensagens_repetidas():
    msgs = v("Questões", 0, 0, 0)
    assert len(msgs) == len(set(msgs))
