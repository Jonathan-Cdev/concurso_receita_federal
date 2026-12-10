"""
=============================================================================
CONFIGURAÇÕES CENTRAIS - SISTEMA DE ESTUDOS RECEITA FEDERAL
=============================================================================
Cargo de referência: Analista-Tributário da Receita Federal do Brasil
Fonte dos assuntos: CONTEÚDO PROGRAMÁTICO PROVISÓRIO (divulgado em 27/11/2026)
  https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/servidores/concurso-publico-2026

⚠️ ATENÇÃO: o programa é PROVISÓRIO e pode mudar. Só vale o que constar no
edital de abertura. Pesos, número de questões, notas de corte e datas NÃO
constam do programa provisório e, por isso, NÃO foram inventados aqui.
Quando o edital sair, atualize PESOS_PROVA e CONCURSO_INFO.
=============================================================================
"""

# -----------------------------------------------------------------------------
# VERSÃO DO CÓDIGO (fonte única; o README deve citar a mesma versão -
# há um teste em tests/test_config.py que confere)
# Esquema: MAIOR.MENOR.CORREÇÃO. MAIOR = mudança de arquitetura ou de banco;
# MENOR = funcionalidade nova; CORREÇÃO = ajuste sem mudar o comportamento.
# -----------------------------------------------------------------------------
VERSAO = "3.0.0"
DATA_VERSAO = "10/12/2026"

# -----------------------------------------------------------------------------
# DISCIPLINAS E ASSUNTOS (11 disciplinas do programa provisório + simulados)
# Os assuntos agrupam os itens numerados do PDF oficial em unidades de estudo.
# -----------------------------------------------------------------------------
DISCIPLINAS: dict[str, list[str]] = {
    # ----------------------------- MÓDULO I ---------------------------------
    "Língua Portuguesa": [
        "Compreensão e interpretação de textos",
        "Tipos textuais (narração, descrição, argumentação)",
        "Coerência e coesão (referenciação, conectores, progressão)",
        "Semântica (sinonímia, antonímia, polissemia, sentido figurado)",
        "Morfologia (classes, formação, flexão, tempos e modos verbais)",
        "Sintaxe (frase, termos da oração, coordenação e subordinação)",
        "Concordância nominal e verbal",
        "Regência e transitividade",
        "Colocação dos pronomes átonos",
        "Ortografia e acentuação gráfica",
        "Crase",
        "Pontuação e efeitos de sentido",
        "Reescrita de frases e paralelismo",
        "Variação linguística e norma-padrão",
    ],
    "Língua Inglesa": [
        "Compreensão e interpretação de textos",
        "Vocabulário e estruturas gramaticais em contexto",
        "Ideias principais e secundárias",
        "Informações explícitas, implícitas e inferências",
        "Relações entre ideias e entre textos",
    ],
    "Raciocínio Lógico-Matemático e Estatística": [
        "Lógica proposicional (proposições, conectivos, equivalências)",
        "Quantificadores e predicados",
        "Conjuntos e diagramas",
        "Números, porcentagem e juros",
        "Proporcionalidade e medidas",
        "Estruturas lógicas e relações arbitrárias",
        "Raciocínio verbal, sequencial e orientação espacial/temporal",
        "Gráficos e tabelas",
        "Contagem e probabilidade básica",
        "Geometria básica e plano cartesiano",
        "Estatística descritiva (tendência, dispersão, posição)",
        "Probabilidade (condicional, independência, Bayes)",
        "Distribuições (binomial, Poisson, normal, exponencial)",
        "Inferência (amostragem, estimação, testes de hipóteses, valor-p)",
        "Correlação e regressão (simples, múltipla, logística)",
    ],
    "Direito Constitucional": [
        "Teoria Geral do Estado e Poderes",
        "Teoria da Constituição (conceito, classificação, hermenêutica)",
        "Supremacia e aplicabilidade das normas constitucionais",
        "Poder constituinte e emendas",
        "Princípios fundamentais",
        "Direitos e garantias fundamentais",
        "Controle de constitucionalidade",
        "Organização político-administrativa e competências",
        "Administração Pública e servidores (CF)",
        "Poder Legislativo, fiscalização, controle externo e TCU",
        "Processo legislativo",
        "Poder Executivo",
        "Poder Judiciário",
        "Funções essenciais à Justiça",
        "Defesa do Estado e das instituições democráticas",
        "Tributação e orçamento (Sistema Tributário Nacional, finanças públicas)",
        "Ordem econômica, financeira e ordem social",
        "ADCT e disposições constitucionais gerais",
    ],
    "Direito Administrativo": [
        "Princípios da Administração Pública",
        "Poderes administrativos",
        "Ato administrativo",
        "Organização administrativa (direta, indireta, entes)",
        "Consórcios públicos e órgãos públicos",
        "Servidores públicos (cargo, emprego, função)",
        "Lei 8.112/1990 - provimento, vacância, remoção",
        "Lei 8.112/1990 - direitos e vantagens",
        "Lei 8.112/1990 - regime disciplinar e PAD",
        "Processo administrativo (Lei 9.784/1999)",
        "Controle da Administração",
        "Responsabilidade extracontratual do Estado",
        "Improbidade administrativa (Lei 8.429/1992)",
        "Licitações e contratos (Lei 14.133/2021)",
        "Serviços públicos e delegação",
        "Bens públicos",
        "Intervenção do Estado na propriedade",
        "Terceiro Setor",
        "LGPD (Lei 13.709/2018)",
        "Lei de Acesso à Informação (Lei 12.527/2011)",
    ],
    "Administração Geral e Pública e Finanças Públicas": [
        "Abordagens da Administração (clássica, burocrática, sistêmica...)",
        "Funções administrativas e níveis de planejamento",
        "Comportamento organizacional",
        "Gestão de pessoas e desempenho",
        "Gestão por resultados e indicadores",
        "Gestão de processos e BPM",
        "Gestão de projetos",
        "Gestão de riscos",
        "Evolução da Administração Pública e NPM",
        "Governança pública",
        "Transparência, accountability e controle social",
        "Governo digital e serviços públicos",
        "Ciclo de políticas públicas",
        "Finanças públicas - funções econômicas do Estado",
        "Finanças públicas - receitas e financiamento do Estado",
    ],
    "Fluência em Dados": [
        "Conceitos, atributos, métricas e transformação de dados",
        "Análise de dados e conceitos de analytics",
        "Visualização de dados (Microsoft Fabric, bibliotecas Python/R/JS)",
        "Governança de dados",
        "Qualidade de dados",
        "Versionamento de código",
        "SQL",
        "Python",
        "R",
        "Bancos de dados relacionais, NoSQL e modelagem",
        "Big Data",
        "Computação em nuvem",
        "Ciência de dados",
        "IA e aprendizado de máquina",
        "IA generativa, LLMs e engenharia de prompts",
        "Ética, riscos e governança de IA (Portaria RFB 647/2026)",
        "Processamento de linguagem natural",
        "Segurança da informação aplicada a dados",
        "Criptografia e proteção técnica básica",
        "Engenharia social (phishing, smishing)",
        "Segurança em dados usados por IA e automação",
    ],
    # ----------------------------- MÓDULO II --------------------------------
    "Contabilidade Geral": [
        "Estrutura conceitual e patrimônio",
        "Fatos contábeis e variações patrimoniais",
        "Plano de contas, escrituração e SPED Contábil",
        "Balancete de verificação",
        "Ativos (conceito, avaliação e registro)",
        "Passivos (conceito, avaliação e registro)",
        "Patrimônio líquido e reservas",
        "Provisões e contingências (NBC TG 25)",
        "Depreciação, amortização e exaustão (NBC TG 27)",
        "Operações financeiras e ajuste a valor presente",
        "Despesas e receitas antecipadas",
        "Folha de pagamento e encargos",
        "Operações com mercadorias e CMV (NBC TG 16)",
        "Ativos intangíveis (NBC TG 04)",
        "Apuração e destinação do resultado (Lei 6.404/76)",
        "Balanço Patrimonial",
        "DRE e Demonstração do Resultado Abrangente",
        "DMPL",
        "Demonstração do Fluxo de Caixa",
        "Demonstração do Valor Adicionado",
    ],
    "Direito Tributário e Previdenciário": [
        "Competência tributária e limitações ao poder de tributar",
        "Tributos: conceito, espécies e competência por ente",
        "Legislação tributária (fontes, vigência, aplicação, interpretação)",
        "Obrigação tributária e fato gerador",
        "Sujeição ativa/passiva e domicílio tributário",
        "Responsabilidade tributária",
        "Crédito tributário e lançamento",
        "Suspensão, extinção e exclusão do crédito",
        "Repetição do indébito e compensação",
        "Garantias e privilégios do crédito",
        "Administração tributária (fiscalização, dívida ativa, certidões, sigilo)",
        "Código de Defesa do Contribuinte (LC 225/2026)",
        "Processo Administrativo Fiscal (Decreto 70.235/1972)",
        "Seguridade Social: conceitos e princípios",
        "Legislação previdenciária e aplicação das normas",
        "RGPS: segurados e dependentes",
        "RGPS: filiação, carência e qualidade de segurado",
        "Custeio (Lei 8.212/1991) e salário de contribuição",
        "Arrecadação, responsabilidade solidária, isenções e parcelamentos",
        "Ilícitos e crimes previdenciários",
    ],
    "Legislação Tributária": [
        "IR - princípios e conceitos (renda, proventos, acréscimo patrimonial)",
        "IRPF",
        "IRPJ - Lucro Real",
        "IRPJ - Lucro Presumido e Arbitrado",
        "IRPJ - exterior, preços de transferência, MEP e reorganizações",
        "IR - tributação na fonte",
        "CSLL",
        "PIS/Cofins - regime cumulativo",
        "PIS/Cofins - regime não cumulativo",
        "IPI",
        "IOF",
        "ITR",
        "CIDE-Combustíveis",
        "CBS (Reforma Tributária)",
        "Imposto Seletivo",
        "Simples Nacional",
    ],
    "Legislação Aduaneira": [
        "Jurisdição aduaneira e sujeitos do comércio exterior",
        "Controle aduaneiro de veículos",
        "Despacho aduaneiro (importação e exportação)",
        "Portal Único e casos especiais",
        "Normas especiais (abandono, tráfego postal, não autorizada)",
        "Regimes especiais - trânsito e permanência temporária",
        "Regimes especiais - depósito aduaneiro",
        "Regimes especiais - aperfeiçoamento (drawback, Recof) e Repetro",
        "Áreas especiais (ZFM, ALC, ZPE)",
        "Imposto de Importação",
        "Imposto de Exportação",
        "IPI e Imposto Seletivo vinculados à importação",
        "CBS na importação e na exportação",
        "CIDE, AFRMM e taxas (Siscomex, Mercante)",
        "Regimes de tributação diferenciada (RTE, RTS, RTU)",
        "Extravio, acréscimo, restituição e compensação",
        "Infrações e penalidades aduaneiras",
        "Processos administrativos aduaneiros",
        "Facilitação do comércio (AFC/OMC, Convenção de Quioto)",
        "Programas de conformidade (OEA, Remessa Conforme)",
    ],
    # ------------------------- NÃO FAZ PARTE DO EDITAL ----------------------
    "Simulado Geral": [
        "Simulado completo",
        "Simulado parcial (Módulo I)",
        "Simulado parcial (Módulo II)",
    ],
}

LISTA_DISCIPLINAS = list(DISCIPLINAS.keys())

MODULOS: dict[str, list[str]] = {
    "Módulo I - Conhecimentos Básicos": LISTA_DISCIPLINAS[:7],
    "Módulo II - Conhecimentos Específicos": LISTA_DISCIPLINAS[7:11],
}

# -----------------------------------------------------------------------------
# PESOS DA PROVA - AGUARDANDO EDITAL (não invente; preencha quando sair)
# Exemplo futuro: {"Língua Portuguesa": 10, ...}
# -----------------------------------------------------------------------------
PESOS_PROVA: dict[str, int] = {}

# -----------------------------------------------------------------------------
# MÉTODO DE ESTUDO
# -----------------------------------------------------------------------------
TIPOS_ATIVIDADE = ["Teoria", "Questões", "Revisão", "Simulado"]

# Classificação dos erros (chave usada no banco -> rótulo na tela)
TIPOS_ERRO: dict[str, str] = {
    "conhecimento": "Falta de conhecimento",
    "interpretacao": "Erro de interpretação",
    "atencao": "Falta de atenção",
    "esquecimento": "Esquecimento",
    "aplicacao": "Dificuldade de aplicação",
}

BANCAS = ["Não se aplica", "FGV", "FGV - Receita Federal (2022)", "Cebraspe",
          "FCC", "Vunesp", "Outra"]

# Revisões espaçadas geradas automaticamente após cada sessão de Teoria (dias)
REVISAO_INTERVALOS = [1, 7, 30]

# -----------------------------------------------------------------------------
# METAS PADRÃO (editáveis na aba Metas) - ponto de partida, não regra fixa
# -----------------------------------------------------------------------------
META_HORAS_SEMANAL_PADRAO = 25.0
META_HORAS_POR_ATIVIDADE = {"Teoria": 12.0, "Questões": 9.5, "Revisão": 3.5}
META_QUESTOES_SEMANAL_PADRAO = 100
MIN_QUESTOES_TOPICO = 10   # mínimo de questões para um tópico entrar no ranking

# -----------------------------------------------------------------------------
# IDENTIDADE VISUAL
# Mistura inspirada em varejo/edtech brasileiros: azul-royal (Casas Bahia e
# Estratégia), azul vivo (Magalu) e coral como acento. Verde, âmbar e vermelho
# são reservados para SINALIZAR situação (bom / atenção / crítico).
# Módulo I do edital em azuis/verdes/violeta; Módulo II em tons quentes.
# -----------------------------------------------------------------------------
TEMA = {
    "primaria": "#0A3FD0",      # azul-royal: botões, destaques
    "tinta": "#0B2A6F",         # azul-marinho: títulos e barras escuras
    "azul": "#0086FF",          # azul vivo: séries secundárias
    "azul_claro": "#9FC4FF",
    "coral": "#F0524A",         # acento (abas, selos)
    "verde": "#0E9F6E",
    "ambar": "#F5A524",
    "vermelho": "#E02D3C",
    "cinza": "#8A97AD",
    "fundo": "#F2F6FC",         # fundo da página
    "faixa": "#EAF1FF",         # tinta clara de apoio
    "borda": "#D6E0F0",
    "grade": "#E6ECF6",
    "texto": "#14213D",
    "texto_suave": "#5A6A85",
}

CORES_DISCIPLINAS = {
    "Língua Portuguesa": "#0B2A6F",
    "Língua Inglesa": "#0A3FD0",
    "Raciocínio Lógico-Matemático e Estatística": "#0086FF",
    "Direito Constitucional": "#0E9F9F",
    "Direito Administrativo": "#4CC3B5",
    "Administração Geral e Pública e Finanças Públicas": "#9AD9CF",
    "Fluência em Dados": "#7A5AF8",
    "Contabilidade Geral": "#F0524A",
    "Direito Tributário e Previdenciário": "#C2255C",
    "Legislação Tributária": "#F5A524",
    "Legislação Aduaneira": "#9C6B30",
    "Simulado Geral": "#8A97AD",
}

# Nomes curtos para eixos de gráfico
NOMES_CURTOS = {
    "Língua Portuguesa": "Português",
    "Língua Inglesa": "Inglês",
    "Raciocínio Lógico-Matemático e Estatística": "RLM e Estatística",
    "Direito Constitucional": "Constitucional",
    "Direito Administrativo": "Administrativo",
    "Administração Geral e Pública e Finanças Públicas": "Adm. Geral, Pública e Finanças",
    "Fluência em Dados": "Fluência em Dados",
    "Contabilidade Geral": "Contabilidade",
    "Direito Tributário e Previdenciário": "Tributário e Previdenciário",
    "Legislação Tributária": "Leg. Tributária",
    "Legislação Aduaneira": "Leg. Aduaneira",
    "Simulado Geral": "Simulados",
}

# Referência PESSOAL de aproveitamento para destacar pontos fracos nos gráficos.
# NÃO é nota de corte: o critério de aprovação só existirá no edital.
APROVEITAMENTO_REFERENCIA = 70

# -----------------------------------------------------------------------------
# METADADOS DO CONCURSO (somente fatos oficiais já publicados)
# -----------------------------------------------------------------------------
CONCURSO_INFO = {
    "nome": "Concurso Público Receita Federal 2026/2027",
    "cargo": "Analista-Tributário da Receita Federal do Brasil",
    "banca": "FGV (contratação formalizada em 07/12/2026)",
    "vagas_analista": 116,
    "vagas_auditor": 30,
    "autorizacao": "Portaria MGI nº 5.505, de 03/07/2026",
    "programa": "Provisório, divulgado em 27/11/2026 (não vincula o edital)",
    "edital": "A publicar",
    "data_prova": "A definir",
    "fonte_oficial": "https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/servidores/concurso-publico-2026",
}
