"""Consistência do config e sincronia entre código e README."""
import re
from pathlib import Path

import config

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
ASSUNTOS = sum(len(v) for k, v in config.DISCIPLINAS.items() if k != "Simulado Geral")


def test_versao_tem_formato_semantico():
    assert re.fullmatch(r"\d+\.\d+\.\d+", config.VERSAO)
    assert re.fullmatch(r"\d{2}/\d{2}/\d{4}", config.DATA_VERSAO)


def test_readme_cita_a_versao_e_a_data_do_codigo():
    assert f"**Versão {config.VERSAO}**" in README
    assert config.DATA_VERSAO in README
    assert f"| **{config.VERSAO}** | {config.DATA_VERSAO} |" in README       # linha do histórico de versões


def test_readme_cita_o_total_de_assuntos():
    assert f"{ASSUNTOS} assuntos" in README


def test_onze_disciplinas_do_edital_em_dois_modulos():
    todas = [d for ds in config.MODULOS.values() for d in ds]
    assert len(todas) == 11 and len(set(todas)) == 11
    assert set(todas) | {"Simulado Geral"} == set(config.LISTA_DISCIPLINAS)


def test_assuntos_sem_repeticao_dentro_da_disciplina():
    for disciplina, assuntos in config.DISCIPLINAS.items():
        assert len(assuntos) == len(set(assuntos)), disciplina


def test_tabelas_auxiliares_cobrem_todas_as_disciplinas():
    assert set(config.CORES_DISCIPLINAS) == set(config.LISTA_DISCIPLINAS)
    assert set(config.NOMES_CURTOS) == set(config.LISTA_DISCIPLINAS)


def test_cores_do_tema_sao_hexadecimais():
    assert all(re.fullmatch(r"#[0-9A-Fa-f]{6}", v) for v in config.TEMA.values())


def test_pesos_so_existem_para_disciplinas_conhecidas():
    assert set(config.PESOS_PROVA) <= set(config.LISTA_DISCIPLINAS)   # vazio até o edital sair


def test_metas_por_atividade_usam_tipos_validos():
    assert set(config.META_HORAS_POR_ATIVIDADE) <= set(config.TIPOS_ATIVIDADE)
    assert config.REVISAO_INTERVALOS == sorted(config.REVISAO_INTERVALOS)
