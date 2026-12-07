# 🏛️ Sistema de Estudos – Receita Federal (Analista-Tributário)

Aplicação web pessoal (Streamlit + PostgreSQL/Supabase) para registrar e medir a preparação
para o concurso da **Receita Federal** (banca **FGV**), cargo **Analista-Tributário**.
Evoluído do projeto `concurso_queimados`, mantendo a arquitetura em 3 camadas.

> ⚠️ **O programa é PROVISÓRIO** (divulgado em 27/11/2026) e só vale o que constar no **edital de abertura**.
> Pesos, nº de questões, notas de corte e datas **não** constam do programa provisório e **não foram inventados**.
> Fonte oficial: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/servidores/concurso-publico-2026

## O que mudou em relação ao projeto de Queimados

| Antes (Queimados) | Agora (Receita Federal) |
|---|---|
| 3 disciplinas, 58 tópicos | **11 disciplinas** do programa provisório (+ "Simulado Geral"), 184 assuntos |
| Registro: horas, questões, acertos | Também: **tipo de atividade** (Teoria/Questões/Revisão/Simulado), **banca** e **causa de cada erro** |
| Sem revisões | **Revisões espaçadas** automáticas (D+1, D+7, D+30) após cada sessão de Teoria |
| Dashboard de volume | Dashboard de **aprendizagem**: aproveitamento semanal, horas por atividade, assuntos mais fracos |
| Sem análise de erros | **Caderno de erros**: conhecimento × interpretação × atenção × esquecimento × aplicação |
| Pesos da prova fixos | `PESOS_PROVA` vazio até o edital sair |
| Tabela `sessoes_estudo` | Tabelas **novas** `rfb_sessoes` e `rfb_revisoes` (os dados de Queimados ficam intactos) |

Correções herdadas: conexões ao banco agora são sempre fechadas; a aba Editar recarrega os valores ao trocar de sessão;
o heatmap e a query semanal usam a mesma semana ISO.

## Estrutura

```
rfb_estudos/
├── app.py          # Interface (8 abas) - sem SQL
├── database.py     # Persistência PostgreSQL - sem UI
├── config.py       # Disciplinas, assuntos, método, metas, metadados (só stdlib)
├── requirements.txt
├── iniciar.bat     # Atalho Windows
└── .streamlit/secrets.toml.example
```

## Disciplinas (programa provisório de Analista-Tributário)

**Módulo I – Básicos:** Língua Portuguesa • Língua Inglesa • Raciocínio Lógico-Matemático e Estatística •
Direito Constitucional • Direito Administrativo • Administração Geral e Pública e Finanças Públicas • Fluência em Dados

**Módulo II – Específicos:** Contabilidade Geral • Direito Tributário e Previdenciário • Legislação Tributária • Legislação Aduaneira

## Instalação local

```bash
python -m venv .venv && .\.venv\Scripts\Activate.ps1     # Windows (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   # e preencha DATABASE_URL
streamlit run app.py
```

As tabelas são criadas sozinhas na primeira execução. Pode usar o **mesmo projeto Supabase** do app anterior.

## Deploy (Streamlit Community Cloud)

1. Suba o código para o GitHub (**confira que `secrets.toml` não aparece no `git status`**).
2. share.streamlit.io → *Create app* → `app.py` → *Advanced settings*: Python **3.12** e Secrets com `DATABASE_URL`.
3. A cada `git push` o app é reconstruído.

## Rotina

- **Diária:** aba *Registrar* (atividade, assunto, horas, questões, acertos, causa dos erros) e aba *Revisões* (marcar as do dia).
- **Semanal:** *Dashboard* e *Metas* (aproveitamento da semana, horas por tipo de atividade).
- **Mensal:** *Caderno de Erros* → assuntos mais fracos; baixar Excel em *Consultar* como backup.

## Metas padrão (editáveis)

25 h líquidas/semana = 12 h teoria + 9,5 h questões + 3,5 h revisão; 100 questões/semana.
São um ponto de partida, não regra fixa: ajuste em `config.py` conforme a estratégia evoluir.

## Quando o edital sair

1. Comparar o edital com `DISCIPLINAS` em `config.py` e ajustar assuntos.
2. Preencher `PESOS_PROVA` e `CONCURSO_INFO` (data da prova, nº de questões).
3. Verificar requisitos de escolaridade e demais regras diretamente no edital.

## Notas para agentes de IA

- Código, UI e mensagens em **português do Brasil**; entregar **arquivos completos**.
- Camadas: `config.py` (só stdlib) → `database.py` (sem UI; só importa `streamlit` para `st.secrets`) → `app.py` (nunca acessa o banco direto).
- Funções de banco **nunca levantam exceção** (retornam `None`/`False`/`[]`) e registram via `logging`.
- Não usar `st.form` onde houver dropdown dependente (Disciplina → Assunto): usar `key` dinâmica + `session_state`.
- Não inventar pesos, datas, previsões de edital nem requisitos; diferenciar fonte oficial de opinião.
- Nunca commitar `secrets.toml` nem credenciais em arquivos soltos.
