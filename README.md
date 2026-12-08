# Estudos Receita Federal – Analista-Tributário

Aplicação web pessoal (Streamlit + PostgreSQL/Supabase) para registrar a preparação para o concurso da
**Receita Federal** (banca **FGV**, cargo **Analista-Tributário**) e acompanhar a evolução com um
dashboard no estilo de BI, pensada para uso no **celular** e no computador.

> **O programa é provisório** (divulgado em 27/11/2026) e só vale o que constar no **edital de abertura**.
> Pesos, número de questões, notas de corte e datas **não** constam do programa provisório e **não foram inventados**.
> Fonte oficial: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/servidores/concurso-publico-2026

## Telas

| Aba | Para que serve |
|---|---|
| **Dashboard** | Painel com filtros de período, disciplina e atividade, em quatro páginas (abaixo) |
| **Registrar** | Lança a sessão: atividade, assunto, horas, questões, acertos, banca e **causa de cada erro** |
| **Revisões** | Fila de revisões espaçadas (D+1, D+7, D+30), geradas após cada sessão de Teoria |
| **Histórico** | Consulta com filtros, exportação CSV/Excel, edição e exclusão (com confirmação) |
| **Metas** | Metas semanais com barras de progresso e referência pessoal de aproveitamento |
| **Sobre** | Dados oficiais do concurso e definição de cada indicador |

### Dashboard

- **Visão geral:** seis indicadores com comparação contra o período anterior; evolução semanal; mix de estudo contra a
  meta; **cobertura do edital** por disciplina.
- **Disciplinas:** tabela-resumo (horas, aproveitamento, cobertura, dias sem estudar); esforço × resultado;
  aproveitamento por disciplina; mapa de horas por semana; detalhamento de cada assunto do programa.
- **Constância:** sequência atual e maior sequência; calendário de 26 semanas; horas acumuladas × meta.
- **Qualidade:** causas dos erros; assuntos mais fracos; desempenho por banca; evolução dos simulados.

## Visual e celular

- Identidade azul-royal e azul vivo com **coral** como acento (inspirada em varejo e edtech brasileiros); as cores ficam
  em `config.TEMA` e o tema do Streamlit em `.streamlit/config.toml`.
- Em telas abaixo de 640 px: indicadores em duas colunas, espaçamento reduzido, botões com área de toque maior e
  campos curtos (data/atividade, horas/questões/acertos, causas dos erros) **lado a lado**, em vez de empilhados.
- Gráficos sem zoom/arrasto, para não atrapalhar a rolagem com o dedo.
- O botão **Salvar** é compacto; ao concluir aparece uma **faixa verde** junto ao botão e uma notificação (toast).

## Tratamento de erros

| Situação | O que o usuário vê |
|---|---|
| Formulário inválido (acertos > questões, causas > erros, atividade sem questões/horas, data futura...) | **Pop-up** listando *todos* os problemas, cada um dizendo o que é permitido; nada é gravado |
| Falha ao gravar/editar/excluir/concluir | Pop-up com a causa em português; os dados continuam no formulário |
| Excluir sessão | Pop-up de confirmação antes de apagar |
| Banco indisponível ao abrir (Supabase pausado, senha errada, `DATABASE_URL` ausente, sem internet) | Tela de erro com a causa, orientações e botão **Tentar novamente** |
| Falha ao montar um painel | Aviso naquele painel; o resto da página continua funcionando |

As mensagens nunca mostram senha, host ou URL; o detalhe técnico vai para o log. As regras de validação ficam em
`validacao.py` e a tradução de erros do banco em `database.py` (`ultimo_erro()`).

## Estrutura

```
rfb_estudos/
├── app.py          # Composição das telas (sem SQL)
├── analytics.py    # Cálculos do dashboard em pandas (sem Streamlit, sem banco)
├── validacao.py    # Regras de validação do formulário (Python puro)
├── ui.py           # CSS, componentes visuais, estilo de gráficos, proteção de painéis
├── database.py     # Persistência PostgreSQL + tradução de erros (sem UI)
├── config.py       # Disciplinas, assuntos, método, metas, tema (só stdlib)
├── tests/          # Testes automáticos (analytics e validação)
├── requirements.txt / requirements-dev.txt / pytest.ini
├── iniciar.bat     # Atalho Windows
└── .streamlit/
    ├── config.toml            # Tema do Streamlit
    └── secrets.toml.example   # Modelo (o secrets.toml real NÃO vai para o Git)
```

Dependências: `config` → `database` / `analytics` / `validacao` → `ui` → `app`.

## Disciplinas (programa provisório de Analista-Tributário)

**Módulo I – Básicos:** Língua Portuguesa • Língua Inglesa • Raciocínio Lógico-Matemático e Estatística •
Direito Constitucional • Direito Administrativo • Administração Geral e Pública e Finanças Públicas • Fluência em Dados

**Módulo II – Específicos:** Contabilidade Geral • Direito Tributário e Previdenciário • Legislação Tributária • Legislação Aduaneira

São 184 assuntos, mais o "Simulado Geral" para registrar simulados.

## Instalação local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   # preencha DATABASE_URL
streamlit run app.py
```

As tabelas (`rfb_sessoes` e `rfb_revisoes`) são criadas sozinhas na primeira execução. Dá para usar o mesmo
projeto Supabase de outros apps: as tabelas têm prefixo `rfb_`.

## Testes

```powershell
pip install -r requirements-dev.txt
pytest
```

Cobrem os cálculos do dashboard e as regras de validação (não precisam de banco nem de internet).

## Publicação (Streamlit Community Cloud)

1. Envie o código ao GitHub (confira no `git status` que `secrets.toml` **não** aparece).
2. share.streamlit.io → app com `app.py`, Python **3.12** e `DATABASE_URL` em *Secrets*.
3. Para atualizar: `git add .`, `git commit -m "mensagem"`, `git push`. O app se reconstrói sozinho.

> O app não tem login. Restrinja o acesso no menu *Share* do Streamlit ou adicione uma tela de senha.

## Desempenho

Os dados são lidos uma vez e guardados em cache por 2 minutos; o cache é limpo a cada gravação, edição, exclusão
ou revisão concluída. As tabelas são criadas uma única vez por processo. Se você alterar dados direto no
Supabase, a tela pode levar até 2 minutos para refletir.

## Rotina sugerida

- **Diária:** registrar as sessões (com a causa de cada erro) e concluir as revisões do dia.
- **Semanal:** Dashboard → Visão geral e Metas.
- **Mensal:** Dashboard → Qualidade (assuntos fracos, simulados) e backup em Excel pelo Histórico.

## Quando o edital sair

1. Comparar o edital com `DISCIPLINAS` em `config.py` e ajustar os assuntos.
2. Preencher `PESOS_PROVA` e `CONCURSO_INFO` (data da prova, número de questões).
3. Verificar requisitos de escolaridade e demais regras diretamente no edital.

## Usar como base para outros projetos

O que é genérico e pode ser copiado sem mudanças: `ui.py` (exceto `topo()`), a trava de pop-up e as notificações
em `app.py`, a tradução de erros e a conexão em `database.py`, o padrão `analytics.py` + `validacao.py` + testes.
O que é específico do concurso: `config.py` (disciplinas, metas, metadados), as tabelas `rfb_*` e as telas.
Para um novo projeto: troque `config.py`, ajuste `topo()`, renomeie as tabelas e reaproveite o restante.

## Notas para agentes de IA

- Código, interface e mensagens em **português do Brasil**; entregar **arquivos completos**.
- Camadas: `config.py` (só stdlib); `database.py` (sem UI, só importa `streamlit` para `st.secrets`);
  `analytics.py` e `validacao.py` (sem Streamlit); `ui.py` (CSS e componentes); `app.py` (nunca usa SQL).
- Funções de banco **nunca levantam exceção** (retornam `None`/`False`/`[]`) e deixam a causa em `ultimo_erro()`.
- Toda gravação no banco deve chamar `limpar_cache()` em seguida.
- Erros de formulário vão para `abrir_erros()` (um pop-up por execução); sucesso vai para `notificar_ok()`.
- Painéis visuais usam `ui.caixa("chave-unica")`; campos curtos lado a lado no celular usam `ui.linha_compacta`.
- Não usar `st.form` onde houver dropdown dependente: usar `key` dinâmica e `session_state`.
- Usar `width="stretch"` (e não `use_container_width`); versão mínima do Streamlit: 1.50.
- Cores e fontes vêm de `config.TEMA` e `ui.py`; não espalhar valores hexadecimais pelo `app.py`.
- Não inventar pesos, datas, previsões de edital nem requisitos; separar fonte oficial de opinião.
- Nunca commitar `secrets.toml` nem credenciais em arquivos soltos.
