# Estudos Receita Federal – Analista-Tributário

**Versão 3.0.0** (10/12/2026). A versão do código está em `config.VERSAO`; este README e o código devem sempre citar a mesma.

Sistema web pessoal para registrar e medir a preparação do Jonathan para o concurso da **Receita Federal**
(banca **FGV**, cargo **Analista-Tributário**), com dashboard no estilo de BI, pensado para celular e computador.
Também é a **base** de outros projetos de estudo do mesmo autor.

> **O programa do concurso é PROVISÓRIO** (divulgado em 27/11/2026) e só vale o que constar no **edital de abertura**.
> Pesos, número de questões, notas de corte e datas **não** constam do programa provisório e **não foram inventados**.

## Índice

1. [Ficha rápida](#1-ficha-rápida)
2. [Como usar este README com uma IA](#2-como-usar-este-readme-com-uma-ia)
3. [Contexto do projeto](#3-contexto-do-projeto)
4. [Estado atual e pendências](#4-estado-atual-e-pendências)
5. [Entrega pendente: análise crítica da preparação](#5-entrega-pendente-análise-crítica-da-preparação)
6. [O sistema (telas e dashboard)](#6-o-sistema-telas-e-dashboard)
7. [Arquitetura e referência técnica](#7-arquitetura-e-referência-técnica)
8. [Instalação, testes e publicação](#8-instalação-testes-e-publicação)
9. [Como validar mudanças (procedimento para IA)](#9-como-validar-mudanças-procedimento-para-ia)
10. [Armadilhas já encontradas](#10-armadilhas-já-encontradas)
11. [Segurança e privacidade](#11-segurança-e-privacidade)
12. [Histórico de versões](#12-histórico-de-versões)
13. [Regras de ouro para quem altera o projeto](#13-regras-de-ouro-para-quem-altera-o-projeto)

---

## 1. Ficha rápida

| Item | Valor |
|---|---|
| Versão | **3.0.0** (10/12/2026) |
| Repositório | GitHub `Jonathan-Cdev/concurso_receita_federal`, privado, branch `main` |
| Hospedagem | Streamlit Community Cloud, Python **3.12**, deploy automático a cada `git push` |
| Banco | Supabase (PostgreSQL), plano gratuito, **Session pooler**; tabelas `rfb_sessoes` e `rfb_revisoes` |
| Segredo necessário | `DATABASE_URL` em *Secrets* (nuvem) ou `.streamlit/secrets.toml` (local). **Nunca** colar no chat |
| Stack | Python 3.12, Streamlit ≥ 1.50, pandas, plotly, psycopg2-binary, openpyxl |
| Ambiente do usuário | Windows, VS Code, PowerShell, ambiente virtual `.venv` |
| Idioma | Português do Brasil (código, interface e conversa) |
| Projeto anterior | `concurso_queimados` (concurso municipal de Queimados/RJ). Independente: tabela `sessoes_estudo`, não usada aqui |

## 2. Como usar este README com uma IA

### Mensagem sugerida para abrir um novo chat

```
Anexei o README.md do meu projeto de estudos para a Receita Federal. Leia-o por completo antes de responder.
Tarefa de hoje: <descreva o que quer>.
Se precisar do código, peça o .zip ou os arquivos específicos.
```

### Para a IA que recebeu este arquivo

1. **Leia tudo antes de agir.** Este README descreve contexto, decisões, arquitetura e pendências. Ele **não contém o código**:
   para alterar o sistema, peça ao usuário o `.zip` do projeto (ou os arquivos envolvidos).
2. **Confira a versão.** Com o código em mãos, compare `config.VERSAO` com a versão acima. Se divergirem, avise antes de mexer.
3. **Seu papel** (quando a tarefa for de estudo/planejamento): segundo mentor e assessor de preparação para concursos fiscais,
   com **pensamento crítico**. Sem respostas genéricas ou motivacionais. Pode e deve discordar de outras análises
   (o usuário também consulta o ChatGPT), sempre justificando e propondo alternativa.
4. **Datas e fatos mudam.** Este documento foi escrito em 10/12/2026. Edital, retificações, vagas e normas devem ser
   **verificados de novo em fontes oficiais** antes de serem afirmados.
5. **Nunca invente** pesos de disciplinas, datas de prova, previsões de edital ou requisitos de escolaridade.
   Separe sempre: informação oficial, expectativa/rumor, opinião de professores e análise própria.
6. **Ao entregar código:** arquivos **completos** (não trechos para o usuário inserir à mão), testados, em `.zip`, com
   instruções de PowerShell passo a passo. O usuário não é especialista em deploy: explique com cuidado e peça captura de tela quando travar.
7. **Nunca** peça nem repita `DATABASE_URL`, senhas ou tokens.
8. **Ao terminar qualquer mudança:** atualize `config.VERSAO`/`DATA_VERSAO`, o histórico (seção 12) e este README. Existe um teste que falha se README e código divergirem.
9. **Para a análise crítica da preparação**, siga a seção 5.

### Preferências do usuário (observadas)

Quer algo **profissional, limpo e sustentável**; arquivos completos e prontos; passo a passo; mobile em primeiro lugar;
tratamento de erros com pop-up; mensagens de sucesso em verde. Valoriza honestidade sobre o que não foi possível testar.

## 3. Contexto do projeto

### 3.1 Perfil do candidato

> Dados pessoais incluídos para fins de planejamento. **Mantenha o repositório privado**; se ele for tornado público, remova esta subseção.

- 42 anos. Graduação tecnológica em Análise e Desenvolvimento de Sistemas (ADS); pós-graduação em Big Data e Ciência de Dados;
  Licenciatura em Matemática em andamento.
- Conhecimentos: programação, bancos de dados, Python e SQL (ainda em desenvolvimento), Matemática; Administração Pública de
  estudos anteriores; experiência com concursos municipais.
- Casado, pai de criança pequena. Precisa conciliar estudo, família e faculdade. **Não** quer sacrificar família nem abandonar a graduação.
- Horário relativamente flexível. Carga inicial: **25 horas líquidas por semana** (ajustável). Tem acesso ao **Qconcursos**.
- Horizonte estimado: **2 a 3 anos** de preparação consistente, sem garantia de aprovação.

### 3.2 Objetivo

Carreira fiscal, preferencialmente **Auditor-Fiscal**. Primeiro concurso de referência: **Analista-Tributário da Receita Federal 2026/2027**.
A base de estudo deve servir também para: Auditor-Fiscal da Receita, SEFAZ estaduais, auditoria fiscal municipal (ISS) e
outras carreiras tributárias.

### 3.3 Situação do concurso (verificada pelo usuário em 07/12/2026; conferida por busca em 10/12/2026)

- Concurso autorizado pela **Portaria MGI nº 5.505, de 03/07/2026**: **116 vagas** de Analista-Tributário e **30** de Auditor-Fiscal (146 no total).
- **FGV** contratada (formalizada em 07/12/2026). **Edital ainda em preparação.**
- Programas provisórios divulgados em **27/11/2026**. Não são o edital definitivo.
- Concurso anterior da Receita: **2022**, também FGV (não 2012). Útil como referência histórica do perfil da FGV, sem presumir que o próximo edital repetirá a estrutura.

Fontes oficiais:
- Página do concurso: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/servidores/concurso-publico-2026
- Contratação da FGV: https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/dezembro/comunicado-receita-federal-formaliza-contratacao-da-fgv-para-realizacao-do-concurso-da-carreira-tributaria-e-aduaneira
- Concurso de 2022: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/servidores/concurso-publico-2022
- PDF do programa provisório de Analista-Tributário (usado para montar `config.DISCIPLINAS`):
  `.../noticias/2026/novembro/comunicado-receita-federal-divulga-versoes-provisorias-dos-conteudos-programaticos-do-concurso-publico/rfb_analista_conteudo-programatico.pdf`
  (no site gov.br da Receita)

**Informações NÃO oficiais, a verificar** (portais de notícias e cursinhos, lidos em 10/12/2026):
- Retificações de dezembro atingiram o programa de **Auditor-Fiscal** (entrada de Economia e Finanças Públicas). Vários portais afirmam que o PDF de **Analista-Tributário não foi alterado**. Confirmar na página oficial.
- Um portal diz que o edital teria prazo até **03/01/2027** com provas previstas para **março**; outro diz "edital previsto para dezembro de 2026". **Nada disso é oficial.** Se for verdade, o horizonte real pode ser de meses, não de 2 a 3 anos, e isso muda o plano.
- Um agregador informa "nível superior em qualquer área" como requisito. **Verificar no edital** (o usuário é tecnólogo).
- Um portal cita o **Decreto nº 13.195/2026** (03/12), que detalharia as atribuições do Analista-Tributário. Verificar no DOU e avaliar impacto no edital.

### 3.4 Disciplinas do programa provisório de Analista-Tributário (11)

**Módulo I – Básicos:** Língua Portuguesa; Língua Inglesa; Raciocínio Lógico-Matemático e Estatística; Direito Constitucional;
Direito Administrativo; Administração Geral e Pública e Finanças Públicas; Fluência em Dados.
**Módulo II – Específicos:** Contabilidade Geral; Direito Tributário e Previdenciário; Legislação Tributária; Legislação Aduaneira.

São **184 assuntos** em `config.DISCIPLINAS` (mais o "Simulado Geral", que não faz parte do edital). **Fluência em Dados** cobre SQL, Python, R,
Big Data, nuvem, bancos de dados, ciência de dados, IA, governança e segurança da informação: **não presumir** que a formação em TI dispensa o estudo.
O programa inclui itens recentes (CBS e Imposto Seletivo, LC 225/2026, Portaria RFB 647/2026 sobre IA).

### 3.5 Análise de um vídeo de mentora (princípios aproveitáveis)

Começar conhecendo a estrutura da prova; não colocar todas as disciplinas desde o primeiro dia; começar por **Português, Constitucional,
Tributário e Administrativo**; introduzir **Contabilidade** cedo (extensa); Legislação Tributária/Aduaneira depois de fundamentos de Direito Tributário;
Raciocínio Lógico antes de aprofundar Matemática Financeira e Estatística; não dividir o tempo igualmente; priorizar rotina e contato frequente;
base teórica antes da prova discursiva; questões e revisões sistemáticas.
**Cuidado:** ela usa o edital de **2012**, com pesos e mínimos daquela época. Isso **não** se transporta para 2026.

### 3.6 Plano inicial (do outro mentor, ChatGPT), a ser avaliado criticamente

- 25 h líquidas por semana: **12 h teoria, 9,5 h questões e atividades práticas, 3,5 h revisão**.
- Semana: segunda Português; terça Constitucional; quarta Tributário; quinta Administrativo; sexta Português + Constitucional;
  sábado Tributário + Administrativo; domingo revisão geral e questões mistas.
- Primeiros 14 dias só com as quatro disciplinas. Semanas 3-4: Contabilidade. Semanas 5-6: Raciocínio Lógico e início de treino discursivo.
  Semanas 7-12: entrada gradual das demais (Fluência em Dados, Legislação Tributária, Previdenciário, Aduaneira, Administração Pública, Finanças Públicas, Estatística, Inglês).
- É uma proposta inicial, **não** uma regra. Deve-se avaliar se a velocidade de inclusão das matérias é adequada à proximidade do edital.

### 3.7 Método de estudo (ciclo)

Teoria → fixação (anotações só quando necessárias) → prática (questões) → correção (motivo de cada erro) → registro (caderno de erros) →
revisão em intervalos → avaliação. Diferenciar erros por: **falta de conhecimento, interpretação, atenção, esquecimento e aplicação prática**.
Medir **aprendizagem efetiva**, não páginas lidas nem volume de questões.

### 3.8 Qconcursos

Banco principal de questões (cadernos, curadoria do treinador, Raio X, caderno de erros, indicadores por assunto). Organizar por disciplina e
assunto **efetivamente estudado**; diferentes bancas na fase de base, questões da Receita e da FGV, simulados periódicos, revisão de erradas.
**Não** resolver questões aleatórias de assuntos ainda não estudados só para somar números.

### 3.9 O que monitorar

Receita Federal; SEFAZ estaduais; ISS municipais; concursos de controle com disciplinas aproveitáveis; **LONAT/LOAT** (lei orgânica nacional da administração tributária);
mudanças de escolaridade nas carreiras fiscais (preocupação: propostas que restrinjam o ingresso de **tecnólogos**).
Diferenciar sempre **minuta, proposta, projeto aprovado e legislação vigente**. Não afirmar exclusão de tecnólogos sem examinar a norma e o edital específicos.
Fontes prioritárias: Receita Federal, MGI, DOU, FGV, legislação oficial, editais e provas anteriores.

## 4. Estado atual e pendências

### Feito
- [x] Sistema no ar (Streamlit Cloud + Supabase), versão 3.0.0, com dashboard, registro, revisões, histórico, metas.
- [x] Identidade visual e layout para celular; validação com pop-ups; tratamento de falha de banco.
- [x] Testes automáticos dos cálculos, da validação e da consistência do `config`.

### Pendente
- [ ] **Análise crítica da preparação** (seção 5), a próxima entrega combinada.
- [ ] Planilha Excel de acompanhamento (opcional; o app já cobre grande parte).
- [ ] **Proteger o acesso ao app** (hoje sem login): restringir por e-mail no menu *Share* do Streamlit ou criar tela de senha.
- [ ] Verificar se o usuário **trocou a senha do Supabase** que esteve num arquivo `.txt` do repositório público antigo `concurso_queimados` (seção 11).
- [ ] Quando o edital sair: reconciliar `config.DISCIPLINAS`, preencher `PESOS_PROVA` e `CONCURSO_INFO`, verificar escolaridade.
- [ ] Conferir se o PDF oficial de Analista-Tributário mudou desde 27/11/2026 e comparar com `config.DISCIPLINAS`.
- [ ] Conferir o visual no celular real (a IA que desenvolveu **não** conseguiu visualizar em navegador).

### Decisões de projeto já tomadas
- Dashboard é a primeira aba; Registrar é a segunda (ordem fácil de trocar em `app.py`).
- Revisões espaçadas automáticas em **D+1, D+7 e D+30** após cada sessão de **Teoria** (`config.REVISAO_INTERVALOS`).
- Assunto **Praticado** = 10 ou mais questões resolvidas (`MIN_QUESTOES_TOPICO`); **Em andamento** = qualquer sessão; cobertura do edital = assuntos iniciados / total.
- "Referência pessoal de aproveitamento" (70% por padrão) é só linha de apoio nos gráficos. **Não é nota de corte.**
- Metas padrão: 25 h/semana (12 teoria, 9,5 questões, 3,5 revisão) e 100 questões/semana, editáveis na aba Metas. **Simulado conta como Questões** nas metas.
- Tabelas com prefixo `rfb_` para conviver com outros projetos no mesmo Supabase.

## 5. Entrega pendente: análise crítica da preparação

Quando o usuário pedir, produzir um **documento** (Word ou documento editável) e, se fizer sentido, uma **planilha Excel**, com:

1. Diagnóstico do perfil (seção 3.1).
2. Avaliação da estratégia de começar por 4 disciplinas.
3. Distribuição das 25 h semanais.
4. **Cronograma de 12 semanas** detalhado: dias da semana, matérias, **assuntos iniciais** (usar os nomes de `config.DISCIPLINAS`), horas e metas.
5. Separação de horas de teoria, questões e revisão.
6. Quantidade inicial de questões por disciplina.
7. Método de acompanhamento de erros e desempenho (alinhado às telas do sistema: causas de erro, cobertura, aproveitamento).
8. Estratégia para conciliar faculdade e família.
9. Preparação de longo prazo para **Auditor-Fiscal**.

Pontos que a análise **deve** enfrentar:
- Avaliar se 25 h são suficientes e sustentáveis; quais matérias precisam de mais carga; **quando** introduzir Contabilidade, Legislação Tributária e Aduaneira.
- Indicadores de desempenho e **avaliações mensais**.
- **Dois cenários de prazo**: edital em semanas/meses (rumores não oficiais) versus 2 a 3 anos. O plano deve ser robusto aos dois.
- Fluência em Dados: o que realmente exige estudo apesar da formação em TI.
- Confrontar o plano do ChatGPT (seção 3.6) com justificativas; **não** concordar automaticamente.
- Não gerar cronograma genérico, não prometer aprovação rápida, não usar pesos de 2012 como se fossem de 2026.

Mensagem sugerida para pedir essa entrega:

```
Com base no README anexo, faça a análise crítica da preparação descrita na seção 5, como segundo mentor.
Verifique primeiro as fontes oficiais mais recentes sobre o edital e o programa. Entregue em documento e, se útil, em planilha.
```

## 6. O sistema (telas e dashboard)

| Aba | Para que serve |
|---|---|
| **Dashboard** | Filtros de período (7, 30, 90 dias, tudo, personalizado), disciplina e atividade; quatro páginas |
| **Registrar** | Atividade, assunto, horas, questões, acertos, banca e **causa de cada erro**; botão **Salvar** compacto |
| **Revisões** | Fila de revisões espaçadas, atrasadas primeiro, com botão Concluir |
| **Histórico** | Consulta com filtros, exportação CSV/Excel, edição e exclusão (com confirmação) |
| **Metas** | Parâmetros editáveis e barras de progresso da semana |
| **Sobre** | Dados do concurso, como ler os indicadores e a versão do sistema |

**Dashboard:**
- *Visão geral*: seis indicadores com comparação contra o período anterior (horas, questões, aproveitamento, dias estudados, cobertura do edital, revisões atrasadas); evolução semanal; mix de estudo contra a meta; cobertura do edital por disciplina.
- *Disciplinas*: tabela-resumo (inclui dias sem estudar); esforço × resultado; aproveitamento por disciplina; mapa de horas por semana; detalhe de cada assunto.
- *Constância*: sequência atual e maior; calendário de 26 semanas; horas acumuladas × meta; horas por dia da semana.
- *Qualidade*: causas dos erros; assuntos mais fracos; aproveitamento por banca; simulados; causas por semana.

**Visual e celular:** azul-royal e azul vivo com coral de acento (cores em `config.TEMA`, tema do Streamlit em `.streamlit/config.toml`). Abaixo de 640 px:
indicadores em 2 colunas, espaçamento reduzido, botões maiores, campos curtos lado a lado (`ui.linha_compacta`); gráficos sem zoom/arrasto.

**Tratamento de erros:**

| Situação | O que o usuário vê |
|---|---|
| Formulário inválido | Pop-up com **todos** os problemas e o que é permitido; nada é gravado |
| Falha ao gravar/editar/excluir/concluir | Pop-up com a causa em português; dados continuam no formulário |
| Excluir sessão | Pop-up de confirmação |
| Banco indisponível ao abrir | Tela com a causa, orientações e botão **Tentar novamente** |
| Falha ao montar um painel | Aviso só naquele painel |
| Sucesso | Faixa **verde** junto ao botão e notificação (toast) |

As mensagens nunca expõem senha, host ou URL; o detalhe técnico vai para o log.

## 7. Arquitetura e referência técnica

```
rfb_estudos/
├── app.py          # Composição das telas (sem SQL)
├── analytics.py    # Cálculos do dashboard em pandas (sem Streamlit, sem banco)
├── validacao.py    # Regras de validação do formulário (Python puro)
├── ui.py           # CSS, componentes visuais, estilo de gráficos, proteção de painéis
├── database.py     # Persistência PostgreSQL + tradução de erros (sem UI)
├── config.py       # Versão, disciplinas, assuntos, método, metas, tema (só stdlib)
├── tests/          # test_analytics.py, test_validacao.py, test_config.py
├── requirements.txt, requirements-dev.txt, pytest.ini, iniciar.bat
└── .streamlit/     # config.toml (tema) e secrets.toml.example (modelo)
```

Dependências entre módulos: `config` → `database` / `analytics` / `validacao` → `ui` → `app`.

### Banco de dados

```sql
rfb_sessoes(id SERIAL PK, data DATE, disciplina TEXT, topico TEXT, atividade TEXT, horas REAL,
            questoes INT, acertos INT, erros INT, banca TEXT,
            err_conhecimento INT, err_interpretacao INT, err_atencao INT, err_esquecimento INT, err_aplicacao INT,
            observacoes TEXT, criado_em TIMESTAMP)
rfb_revisoes(id SERIAL PK, sessao_id INT FK -> rfb_sessoes ON DELETE CASCADE, disciplina TEXT, topico TEXT,
             data_prevista DATE, intervalo_dias INT, feita BOOL, feita_em DATE)
```

`erros` é sempre `questoes - acertos`. A soma das colunas `err_*` pode ser menor que `erros` (o resto é "não classificado"), nunca maior.
As tabelas são criadas sozinhas (`init_database()`, idempotente).

### API por módulo

- **`config.py`**: `VERSAO`, `DATA_VERSAO`, `DISCIPLINAS` (dict disciplina → lista de assuntos), `LISTA_DISCIPLINAS`, `MODULOS`, `PESOS_PROVA` (vazio até o edital),
  `TIPOS_ATIVIDADE` (Teoria, Questões, Revisão, Simulado), `TIPOS_ERRO`, `BANCAS`, `REVISAO_INTERVALOS`, `META_*`, `MIN_QUESTOES_TOPICO`,
  `TEMA`, `CORES_DISCIPLINAS`, `NOMES_CURTOS`, `APROVEITAMENTO_REFERENCIA`, `CONCURSO_INFO`.
- **`database.py`** (nunca levantam exceção; em falha retornam `None`/`False`/`[]` e deixam a causa em `ultimo_erro()`):
  `init_database()→bool`, `inserir_sessao(...)→id|None` (gera revisões se Teoria), `listar_sessoes(filtros)`, `obter_sessao(id)`,
  `atualizar_sessao(id, dados)→bool`, `deletar_sessao(id)→bool`, `listar_revisoes(apenas_pendentes, limite)`, `concluir_revisao(id)→bool`,
  `ultimo_erro()→str|None` (mensagem amigável, lida uma vez), mais agregações SQL `obter_estatisticas_*` (o app calcula em pandas).
  Conexão com `connect_timeout=10`; `DATABASE_URL` lida de `st.secrets` sem derrubar o app se faltar.
- **`analytics.py`** (pandas puro): `br`, `definir_periodo`, `filtrar`, `resumo`, `agrupar`, `com_semana`, `calcular_sequencias`,
  `tabela_cobertura`, `causas_de_erro`, `matriz_calendario`, `dias_desde`; constantes `STATUS`, `DISCIPLINAS_EDITAL`, `COLUNAS_ERRO`.
- **`validacao.py`**: `validar_sessao(atividade, horas, questoes, acertos, erros_tipo, data) → list[str]` (todos os problemas, sem repetição).
- **`ui.py`**: `aplicar_estilo`, `topo`, `caixa(chave)`, `linha_compacta(chave)`, `faixa_kpis`, `rodape`, `delta`, `painel`, `secao`,
  `aviso_ok`, `barra_progresso`, `protegido(nome)`, `estilizar(fig)`; paletas `CORES_ATIVIDADE`, `CORES_ERRO`, `CORES_STATUS`.
- **`app.py`**: `iniciar_banco`, `carregar_sessoes`, `carregar_revisoes` (cache de 120 s), `limpar_cache`, `tela_de_erro`, `carregar_dados`,
  `notificar_ok`, `abrir_erros` (um pop-up por execução, trava `_DIALOGO`), `campos_erros`.

### Convenções de interface

- **Chaves de widgets:** Registrar usa sufixo de reinício (`data_{r}`, `ativ_{r}`, `disc_{r}`, `top_{r}_{disc}`, `horas_{r}`, `q_{r}`, `a_{r}`, `et_{r}_...`);
  a edição usa prefixo `e{id}_` (trocar de sessão recarrega os valores). `r = st.session_state.form_reset`.
- **Containers com chave:** painéis `cx-<nome>` (estilo de painel) e `keeprow-<nome>` (colunas que não empilham no celular).
- **`st.session_state`:** `form_reset`, `notificacao` (sucesso pós-`rerun`), `erro_pendente`, `ultimo_dialogo_erros` (diagnóstico),
  `meta_horas`, `meta_questoes`, `ref_aprov` (lidos antes de os widgets existirem, com valor padrão).
- **Cache:** `st.cache_data(ttl=120)` para dados; `st.cache_resource` para criar tabelas (falhas não ficam em cache). Toda gravação chama `limpar_cache()`.

## 8. Instalação, testes e publicação

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml     # preencha DATABASE_URL (Session pooler do Supabase)
streamlit run app.py                                              # não use "python app.py"
```

- Se o PowerShell bloquear o `Activate.ps1`: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.
- Senha com `@`, `#`, `/`, `:` ou `%` na URI precisa de codificação percentual (`%40`, `%23`, `%2F`...), ou use uma senha só com letras e números.
- **Testes:** `pip install -r requirements-dev.txt` e depois `pytest`. Não precisam de banco nem de internet.
- **Publicar/atualizar:** `git add .`, `git commit -m "mensagem"`, `git push`. No Streamlit Cloud: app com `app.py`, Python 3.12, `DATABASE_URL` em *Secrets*.
  O repositório é privado e o Streamlit já foi autorizado a lê-lo. Antes do `git add`, conferir no `git status` que `secrets.toml` **não** aparece.
- **Supabase gratuito pausa** após alguns dias sem uso: *Restore project* no painel. O app mostra essa orientação na tela de erro.

## 9. Como validar mudanças (procedimento para IA)

1. `python -m py_compile *.py` e `pyflakes *.py tests/*.py` (sem saída = ok).
2. `pytest` (cálculos, validação, consistência do `config` e do README).
3. **Fluxos de interface** com `streamlit.testing.v1.AppTest` contra um PostgreSQL local (no ambiente de desenvolvimento da IA:
   `apt-get update && apt-get install -y postgresql`, `service postgresql start`, criar um banco, `.streamlit/secrets.toml` local, popular
   com dados simulados). Cobrir: renderização, cada filtro do dashboard, registro com sucesso (faixa verde + toast + revisões geradas),
   cada regra de validação (pop-up e nada gravado), banco fora do ar (trocar `db._ler_url`), edição, exclusão com confirmação, banco vazio.
4. Servidor real: `streamlit run app.py --server.headless true --server.port N` e `curl /_stcore/health` (200); ler o log em busca de avisos de configuração.
5. Repetir os passos 3 e 4 também na **versão mínima do Streamlit (1.50)**.
6. Conferir que os arquivos do pacote são **idênticos** aos testados; entregar o `.zip`; atualizar versão e README.

## 10. Armadilhas já encontradas

- **AppTest, rótulos repetidos:** "Atividade", "Disciplina", "Horas", "Questões" e "Acertos" existem em Registrar e em Editar. Selecione pela ordem ou pela chave
  (edição: regex `^e\d+_`). Para o botão de confirmação do pop-up de exclusão, use o **último** botão "Excluir".
- **AppTest, versão 1.50:** não reproduz o rerun parcial de `st.dialog`; o clique no botão *dentro* do pop-up não executa o tratador. O fluxo completo foi validado na versão mais nova.
  `Button.type` do AppTest retorna `"button"`, não `"primary"`.
- **Cache entre testes:** rode `st.cache_data.clear(); st.cache_resource.clear()` antes de cada execução do AppTest.
- **Um `st.dialog` por execução:** abrir dois lança `StreamlitDuplicateElementId`. Por isso `abrir_erros` tem trava; falhas ao *ler* dados na renderização viram `st.error` inline, não pop-up.
- **Exceções de controle do Streamlit** (`st.rerun`, `st.stop`) não são capturadas por `except Exception`; `ui.protegido` depende disso.
- **CSS de celular** depende de `data-testid` (`stHorizontalBlock`, `stColumn`) e de containers com `key` (Streamlit ≥ 1.39). Se o layout quebrar após atualização do Streamlit, revisar `ui._CSS`.
- **Ambiente de desenvolvimento da IA:** `pkill -f "streamlit run"` mata o próprio shell (o padrão aparece na linha de comando): use `fuser -k PORTA/tcp`.
  O PostgreSQL local pode parar entre etapas: reinicie. Expansão `{a,b}` não funciona no shell: liste os arquivos.
- **psycopg2-binary** pode falhar em versões muito novas do Python: manter 3.12 no Streamlit Cloud.
- **Layout no celular nunca foi visto em tela real** pela IA; ajustes visuais dependem de captura do usuário.

## 11. Segurança e privacidade

- `.gitignore` bloqueia `.streamlit/secrets.toml` e arquivos `*.txt` soltos. **Nunca** versionar credenciais.
- **Pendência:** o repositório antigo `concurso_queimados` (público) continha um `text.txt` com uma string que parecia senha. Se era a do Supabase, **resetar a senha**,
  atualizar *Secrets* e `secrets.toml`. Apagar o arquivo não basta (o histórico do Git guarda). Não foi confirmado se isso já foi feito.
- O app **não tem login**: quem tiver o link vê e altera os dados. Restringir no menu *Share* do Streamlit ou implementar tela de senha.
- Este README contém dados pessoais (seção 3.1): manter o repositório privado.
- Pelo plano gratuito do Supabase, ativar RLS nas tabelas é boa prática (`ALTER TABLE rfb_sessoes ENABLE ROW LEVEL SECURITY;` e o mesmo para `rfb_revisoes`);
  o app conecta direto pelo Postgres e não é afetado.

## 12. Histórico de versões

| Versão | Data | Mudanças |
|---|---|---|
| **3.0.0** | 10/12/2026 | Identidade visual (azul-royal, azul vivo, coral); layout para celular; botão Salvar compacto, faixa verde e toast; `validacao.py` com pop-up de erros; tradução de erros do banco e tela "Tentar novamente"; confirmação de exclusão; proteção por painel; barras de progresso em Metas; testes `pytest`; `VERSAO` no código |
| 2.0.0 | dez/2026 | Arquitetura em camadas (`analytics.py`, `ui.py`); dashboard de 4 páginas; cobertura do edital; calendário de estudo; cache de dados |
| 1.0.0 | dez/2026 | Primeira versão para a Receita Federal, evoluída de `concurso_queimados`: 11 disciplinas e 184 assuntos do programa provisório, tipo de atividade, causa do erro, revisões D+1/D+7/D+30, tabelas `rfb_*` |

## 13. Regras de ouro para quem altera o projeto

- Código, interface e mensagens em **português do Brasil**; entregar **arquivos completos**.
- Camadas: `config.py` só stdlib; `database.py` sem UI (só `streamlit` para `st.secrets`); `analytics.py` e `validacao.py` sem Streamlit; `ui.py` para CSS e componentes; `app.py` nunca usa SQL.
- Funções de banco **nunca levantam exceção** e deixam a causa em `ultimo_erro()`. Toda gravação chama `limpar_cache()`.
- Erros de formulário vão para `abrir_erros()`; sucesso vai para `notificar_ok()`. Painéis usam `ui.caixa("chave-unica")`.
- Não usar `st.form` com dropdown dependente (Disciplina → Assunto): use `key` dinâmica e `session_state`.
- Usar `width="stretch"` (não `use_container_width`). Versão mínima do Streamlit: 1.50.
- Cores e fontes vêm de `config.TEMA` e `ui.py`; não espalhar hexadecimais pelo `app.py`.
- Não inventar pesos, datas, previsões de edital nem requisitos; separar fonte oficial de opinião.
- **Reaproveitar como base de outro projeto:** é genérico o que está em `ui.py` (exceto `topo()`), a trava de pop-up, as notificações, a tradução de erros e a conexão em `database.py`, e o padrão
  `analytics.py` + `validacao.py` + testes. É específico do concurso: `config.py` (disciplinas, metas, metadados), as tabelas `rfb_*` e as telas.
- Ao finalizar qualquer mudança: subir `VERSAO`, registrar no histórico, atualizar este README e rodar `pytest`.
