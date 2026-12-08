"""
=============================================================================
CAMADA DE PERSISTÊNCIA (PostgreSQL / Supabase) - RECEITA FEDERAL
=============================================================================
Toda a comunicação com o banco acontece aqui. Nenhuma lógica de UI.

Contratos:
- Funções públicas nunca levantam exceção: retornam None / False / [] / dict zerado
- Quando algo falha, `ultimo_erro()` devolve UMA mensagem amigável (em português,
  sem senha nem host) explicando a causa; a interface a mostra ao usuário
- Detalhes técnicos vão para o log (módulo logging)
- Conexão lida de st.secrets["DATABASE_URL"]

Tabelas (prefixo rfb_):
- rfb_sessoes  : cada sessão de estudo (teoria, questões, revisão, simulado)
- rfb_revisoes : revisões espaçadas (D+1, D+7, D+30) geradas após cada Teoria
=============================================================================
"""

import logging
import threading
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from typing import Any, Optional

import psycopg2
from psycopg2.extras import RealDictCursor
import streamlit as st

from config import TIPOS_ERRO, REVISAO_INTERVALOS

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Colunas de classificação de erro: err_conhecimento, err_interpretacao, ...
COLUNAS_ERRO = [f"err_{k}" for k in TIPOS_ERRO]

_estado = threading.local()   # cada execução do Streamlit tem a sua própria "última falha"


class ConfiguracaoAusente(Exception):
    """DATABASE_URL não está configurada nos Secrets."""


def _ler_url() -> Optional[str]:
    """Lê DATABASE_URL dos Secrets sem derrubar o app se estiver ausente."""
    try:
        return st.secrets["DATABASE_URL"]
    except Exception:
        return None


# =============================================================================
# TRATAMENTO DE ERROS
# =============================================================================
def _traduzir_erro(e: Exception) -> str:
    """Converte uma exceção técnica em mensagem amigável (sem dados sensíveis)."""
    texto = str(e).lower()
    if isinstance(e, ConfiguracaoAusente):
        return ("A variável DATABASE_URL não está configurada. Adicione-a em Secrets "
                "(Streamlit Cloud) ou em .streamlit/secrets.toml (uso local).")
    if isinstance(e, psycopg2.OperationalError):
        if "password authentication failed" in texto or "authentication failed" in texto:
            return "O banco recusou o usuário ou a senha. Confira a senha no DATABASE_URL."
        if "could not translate host name" in texto or "name or service not known" in texto \
                or "temporary failure in name resolution" in texto:
            return ("O endereço do banco não foi encontrado. Confira o DATABASE_URL e use a "
                    "string do Session pooler do Supabase.")
        if "timeout" in texto or "timed out" in texto or "refused" in texto \
                or "could not connect" in texto or "server closed the connection" in texto:
            return ("Sem conexão com o banco. O projeto do Supabase pode estar pausado "
                    "(acontece no plano gratuito após alguns dias sem uso) ou a internet está instável.")
        if "ssl" in texto:
            return "Falha na conexão segura (SSL) com o banco. Tente novamente em instantes."
        return "Não foi possível conectar ao banco de dados. Tente novamente em instantes."
    if isinstance(e, psycopg2.errors.UndefinedTable):
        return "As tabelas do sistema ainda não existem no banco. Recarregue a página para criá-las."
    if isinstance(e, (psycopg2.DataError, psycopg2.IntegrityError)):
        return "O banco recusou os dados informados. Revise os valores e tente de novo."
    return "Erro inesperado no banco de dados. Os detalhes técnicos foram gravados no log."


def _falha(e: Exception, contexto: str) -> None:
    """Registra o erro técnico no log e guarda a versão amigável."""
    logger.error("%s: %s", contexto, e)
    _estado.erro = _traduzir_erro(e)


def ultimo_erro() -> Optional[str]:
    """Mensagem amigável da última falha desta execução (e a limpa). None se não houve."""
    erro = getattr(_estado, "erro", None)
    _estado.erro = None
    return erro


# =============================================================================
# INFRAESTRUTURA
# =============================================================================
@contextmanager
def _conexao():
    """Abre conexão (timeout de 10 s), faz commit/rollback e SEMPRE fecha."""
    _estado.erro = None
    url = _ler_url()
    if not url:
        raise ConfiguracaoAusente()
    conn = psycopg2.connect(url, cursor_factory=RealDictCursor, connect_timeout=10)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _consultar(sql: str, params: tuple | list = ()) -> list[dict]:
    """SELECT genérico. Retorna lista de dicts ([] em caso de erro)."""
    try:
        with _conexao() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]
    except Exception as e:
        _falha(e, "Erro em consulta")
        return []


def _executar(sql: str, params: tuple | list = ()) -> int:
    """INSERT/UPDATE/DELETE genérico. Retorna linhas afetadas (-1 em erro)."""
    try:
        with _conexao() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.rowcount
    except Exception as e:
        _falha(e, "Erro em comando")
        return -1


def _com_percentual(linhas: list[dict], q: str = "questoes") -> list[dict]:
    """Acrescenta percentual_acerto (acertos / questões) a cada linha."""
    for d in linhas:
        total = d.get(q) or 0
        d["percentual_acerto"] = (d["acertos"] / total) if total else 0.0
    return linhas


# =============================================================================
# CRIAÇÃO DAS TABELAS
# =============================================================================
def init_database() -> bool:
    """Cria tabelas e índices se não existirem. Idempotente. True se deu certo."""
    colunas_erro_sql = ",\n".join(f"{c} INTEGER NOT NULL DEFAULT 0" for c in COLUNAS_ERRO)
    try:
        with _conexao() as conn, conn.cursor() as cur:
            cur.execute(f"""
                CREATE TABLE IF NOT EXISTS rfb_sessoes (
                    id          SERIAL PRIMARY KEY,
                    data        DATE    NOT NULL,
                    disciplina  TEXT    NOT NULL,
                    topico      TEXT    NOT NULL,
                    atividade   TEXT    NOT NULL DEFAULT 'Questões',
                    horas       REAL    NOT NULL DEFAULT 0,
                    questoes    INTEGER NOT NULL DEFAULT 0,
                    acertos     INTEGER NOT NULL DEFAULT 0,
                    erros       INTEGER NOT NULL DEFAULT 0,
                    banca       TEXT    NOT NULL DEFAULT 'Não se aplica',
                    {colunas_erro_sql},
                    observacoes TEXT,
                    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rfb_revisoes (
                    id            SERIAL PRIMARY KEY,
                    sessao_id     INTEGER NOT NULL REFERENCES rfb_sessoes(id) ON DELETE CASCADE,
                    disciplina    TEXT NOT NULL,
                    topico        TEXT NOT NULL,
                    data_prevista DATE NOT NULL,
                    intervalo_dias INTEGER NOT NULL,
                    feita         BOOLEAN NOT NULL DEFAULT FALSE,
                    feita_em      DATE
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_rfb_data ON rfb_sessoes(data)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_rfb_disc ON rfb_sessoes(disciplina)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_rfb_rev ON rfb_revisoes(feita, data_prevista)")
        logger.info("Banco inicializado com sucesso.")
        return True
    except Exception as e:
        _falha(e, "Erro ao inicializar banco")
        return False


# =============================================================================
# SESSÕES: INSERT / SELECT / UPDATE / DELETE
# =============================================================================
def inserir_sessao(
    data: str,
    disciplina: str,
    topico: str,
    atividade: str,
    horas: float,
    questoes: int,
    acertos: int,
    banca: str = "Não se aplica",
    erros_tipo: Optional[dict[str, int]] = None,
    observacoes: str = "",
) -> Optional[int]:
    """
    Insere uma sessão. `erros` é sempre calculado (questoes - acertos).
    `erros_tipo`: {"conhecimento": 2, "atencao": 1, ...} (soma <= erros).
    Se atividade == "Teoria", gera as revisões espaçadas (REVISAO_INTERVALOS).
    Retorna o id inserido, ou None em caso de erro (veja `ultimo_erro()`).
    """
    erros = max(int(questoes) - int(acertos), 0)
    et = erros_tipo or {}
    valores_erro = [int(et.get(k, 0)) for k in TIPOS_ERRO]
    colunas = ["data", "disciplina", "topico", "atividade", "horas", "questoes",
               "acertos", "erros", "banca", "observacoes"] + COLUNAS_ERRO
    params = [data, disciplina, topico, atividade, float(horas), int(questoes),
              int(acertos), erros, banca, observacoes] + valores_erro
    marcadores = ", ".join(["%s"] * len(colunas))
    try:
        with _conexao() as conn, conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO rfb_sessoes ({', '.join(colunas)}) VALUES ({marcadores}) RETURNING id",
                params,
            )
            novo_id = cur.fetchone()["id"]
            if atividade == "Teoria":
                base = date.fromisoformat(data)
                for dias in REVISAO_INTERVALOS:
                    cur.execute(
                        """INSERT INTO rfb_revisoes
                           (sessao_id, disciplina, topico, data_prevista, intervalo_dias)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (novo_id, disciplina, topico, base + timedelta(days=dias), dias),
                    )
        logger.info("Sessão inserida com id=%s", novo_id)
        return novo_id
    except Exception as e:
        _falha(e, "Erro ao inserir sessão")
        return None


def listar_sessoes(filtros: Optional[dict[str, Any]] = None) -> list[dict]:
    """
    Filtros: data_inicio, data_fim, disciplina, topico, atividade, limite (500).
    Ordenado por data DESC.
    """
    filtros = filtros or {}
    sql = "SELECT * FROM rfb_sessoes WHERE 1=1"
    params: list[Any] = []
    for chave, condicao in [("data_inicio", "data >= %s"), ("data_fim", "data <= %s"),
                            ("disciplina", "disciplina = %s"), ("topico", "topico = %s"),
                            ("atividade", "atividade = %s")]:
        if filtros.get(chave):
            sql += f" AND {condicao}"
            params.append(filtros[chave])
    sql += " ORDER BY data DESC, id DESC LIMIT %s"
    params.append(int(filtros.get("limite", 500)))
    return _consultar(sql, params)


def obter_sessao(id_: int) -> Optional[dict]:
    """Retorna uma sessão pelo ID, ou None."""
    linhas = _consultar("SELECT * FROM rfb_sessoes WHERE id = %s", (id_,))
    return linhas[0] if linhas else None


def atualizar_sessao(id_: int, dados: dict[str, Any]) -> bool:
    """Atualiza qualquer subconjunto de campos. `erros` é recalculado se preciso."""
    permitidos = {"data", "disciplina", "topico", "atividade", "horas", "questoes",
                  "acertos", "erros", "banca", "observacoes", *COLUNAS_ERRO}
    campos = {k: v for k, v in dados.items() if k in permitidos}
    if not campos:
        return False
    if ("questoes" in campos and "acertos" in campos) and "erros" not in campos:
        campos["erros"] = max(int(campos["questoes"]) - int(campos["acertos"]), 0)
    set_clause = ", ".join(f"{k} = %s" for k in campos)
    n = _executar(f"UPDATE rfb_sessoes SET {set_clause} WHERE id = %s",
                  list(campos.values()) + [id_])
    return n > 0


def deletar_sessao(id_: int) -> bool:
    """Remove a sessão (e, em cascata, suas revisões)."""
    return _executar("DELETE FROM rfb_sessoes WHERE id = %s", (id_,)) > 0


# =============================================================================
# REVISÕES ESPAÇADAS
# =============================================================================
def listar_revisoes(apenas_pendentes: bool = True, limite: int = 200) -> list[dict]:
    """Revisões ordenadas por data prevista (as atrasadas aparecem primeiro)."""
    sql = "SELECT * FROM rfb_revisoes"
    if apenas_pendentes:
        sql += " WHERE feita = FALSE"
    sql += " ORDER BY data_prevista ASC, id ASC LIMIT %s"
    return _consultar(sql, (int(limite),))


def concluir_revisao(id_: int) -> bool:
    """Marca a revisão como feita hoje."""
    return _executar(
        "UPDATE rfb_revisoes SET feita = TRUE, feita_em = CURRENT_DATE WHERE id = %s", (id_,)
    ) > 0


# =============================================================================
# AGREGAÇÕES / ESTATÍSTICAS (usadas por scripts e testes; o app calcula em pandas)
# =============================================================================
def obter_estatisticas_gerais() -> dict:
    """KPIs: total_horas, total_questoes, total_acertos, total_erros, percentual_acerto, dias_estudados."""
    vazio = {"total_horas": 0, "total_questoes": 0, "total_acertos": 0,
             "total_erros": 0, "percentual_acerto": 0.0, "dias_estudados": 0}
    linhas = _consultar("""
        SELECT COALESCE(SUM(horas), 0)    AS total_horas,
               COALESCE(SUM(questoes), 0) AS total_questoes,
               COALESCE(SUM(acertos), 0)  AS total_acertos,
               COALESCE(SUM(erros), 0)    AS total_erros,
               COUNT(DISTINCT data)       AS dias_estudados
        FROM rfb_sessoes
    """)
    if not linhas:
        return vazio
    row = linhas[0]
    tq = row["total_questoes"]
    row["percentual_acerto"] = (row["total_acertos"] / tq) if tq else 0.0
    return row


def obter_estatisticas_por_disciplina() -> list[dict]:
    """Uma linha por disciplina: horas, questoes, acertos, erros, percentual_acerto."""
    return _com_percentual(_consultar("""
        SELECT disciplina,
               COALESCE(SUM(horas), 0)    AS horas,
               COALESCE(SUM(questoes), 0) AS questoes,
               COALESCE(SUM(acertos), 0)  AS acertos,
               COALESCE(SUM(erros), 0)    AS erros
        FROM rfb_sessoes GROUP BY disciplina ORDER BY horas DESC
    """))


def obter_estatisticas_por_topico(disciplina: Optional[str] = None) -> list[dict]:
    """Agrupado por (disciplina, tópico); filtra a disciplina se informada."""
    sql = """
        SELECT disciplina, topico,
               COALESCE(SUM(horas), 0)    AS horas,
               COALESCE(SUM(questoes), 0) AS questoes,
               COALESCE(SUM(acertos), 0)  AS acertos,
               COALESCE(SUM(erros), 0)    AS erros
        FROM rfb_sessoes
    """
    params: list[Any] = []
    if disciplina:
        sql += " WHERE disciplina = %s"
        params.append(disciplina)
    sql += " GROUP BY disciplina, topico ORDER BY disciplina, horas DESC"
    return _com_percentual(_consultar(sql, params))


def obter_erros_por_disciplina() -> list[dict]:
    """Por disciplina: erros totais e soma de cada tipo de erro classificado."""
    somas = ", ".join(f"COALESCE(SUM({c}), 0) AS {c}" for c in COLUNAS_ERRO)
    return _consultar(f"""
        SELECT disciplina, COALESCE(SUM(erros), 0) AS erros, {somas}
        FROM rfb_sessoes GROUP BY disciplina ORDER BY erros DESC
    """)


def obter_estatisticas_diarias(dias: int = 60) -> list[dict]:
    """Soma diária de horas, questões e acertos (últimos `dias` dias)."""
    limite = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d")
    return _com_percentual(_consultar("""
        SELECT data,
               COALESCE(SUM(horas), 0)    AS horas,
               COALESCE(SUM(questoes), 0) AS questoes,
               COALESCE(SUM(acertos), 0)  AS acertos
        FROM rfb_sessoes WHERE data >= %s GROUP BY data ORDER BY data ASC
    """, (limite,)))


def obter_estatisticas_semanais(semanas: int = 12) -> list[dict]:
    """Agregado por semana ISO (segunda a domingo) das últimas `semanas`."""
    limite = (datetime.now() - timedelta(weeks=semanas)).strftime("%Y-%m-%d")
    return _com_percentual(_consultar("""
        SELECT TO_CHAR(data, 'IYYY-IW') AS semana,
               MIN(data) AS data_inicio, MAX(data) AS data_fim,
               COALESCE(SUM(horas), 0)    AS horas,
               COALESCE(SUM(questoes), 0) AS questoes,
               COALESCE(SUM(acertos), 0)  AS acertos,
               COALESCE(SUM(erros), 0)    AS erros
        FROM rfb_sessoes WHERE data >= %s GROUP BY semana ORDER BY semana ASC
    """, (limite,)))


if __name__ == "__main__":
    ok = init_database()
    print("✅ Banco inicializado." if ok else f"❌ Falha: {ultimo_erro()}")
