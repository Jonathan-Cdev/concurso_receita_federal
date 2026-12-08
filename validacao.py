"""
=============================================================================
VALIDAÇÃO DE SESSÕES DE ESTUDO (Python puro: sem Streamlit, sem banco)
=============================================================================
Devolve TODOS os problemas de uma vez, cada um dizendo o que está errado e o
que é permitido, para a interface mostrá-los juntos num pop-up.
=============================================================================
"""

from datetime import date
from typing import Optional

from config import TIPOS_ATIVIDADE, TIPOS_ERRO

HORAS_MAX = 24.0
QUESTOES_MAX = 1000


def validar_sessao(
    atividade: str,
    horas: float,
    questoes: int,
    acertos: int,
    erros_tipo: Optional[dict[str, int]] = None,
    data: Optional[date] = None,
) -> list[str]:
    """Lista de problemas encontrados (vazia = sessão válida)."""
    problemas: list[str] = []
    erros_tipo = erros_tipo or {}

    if atividade not in TIPOS_ATIVIDADE:
        problemas.append(f"Atividade inválida. Escolha uma destas: {', '.join(TIPOS_ATIVIDADE)}.")
    if data is not None and data > date.today():
        problemas.append("A data não pode estar no futuro. Use hoje ou uma data anterior.")
    if horas < 0 or horas > HORAS_MAX:
        problemas.append(f"Horas fora do limite ({horas:g}). Informe um valor entre 0 e {HORAS_MAX:g}.")
    if questoes < 0 or questoes > QUESTOES_MAX:
        problemas.append(f"Quantidade de questões fora do limite ({questoes}). Informe de 0 a {QUESTOES_MAX}.")
    if acertos < 0:
        problemas.append("Acertos não pode ser negativo.")

    if acertos > questoes:
        problemas.append(f"Acertos ({acertos}) é maior que as questões feitas ({questoes}). "
                         "Os acertos devem ser menores ou iguais ao total de questões.")

    erros = max(questoes - acertos, 0)
    classificados = sum(int(v) for v in erros_tipo.values())
    if classificados > erros:
        problemas.append(f"Você classificou {classificados} erro(s) por causa, mas só há {erros}. "
                         "A soma das causas não pode passar do total de erros.")
    if any(int(v) < 0 for v in erros_tipo.values()):
        problemas.append("As causas dos erros não podem ser negativas.")
    desconhecidas = set(erros_tipo) - set(TIPOS_ERRO)
    if desconhecidas:
        problemas.append(f"Causa de erro desconhecida: {', '.join(sorted(desconhecidas))}.")

    if atividade in ("Questões", "Simulado") and questoes == 0:
        problemas.append(f"A atividade '{atividade}' precisa de pelo menos 1 questão. "
                         "Preencha o campo 'Questões' ou escolha Teoria/Revisão.")
    if atividade == "Teoria" and horas <= 0:
        problemas.append("A atividade 'Teoria' precisa de horas. Informe um valor maior que zero.")
    if horas <= 0 and questoes <= 0:
        problemas.append("Preencha pelo menos as horas ou as questões.")

    return list(dict.fromkeys(problemas))   # sem repetidos, na mesma ordem
