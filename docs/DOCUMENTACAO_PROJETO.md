# Sistema de Analise de Bilhetes de Transporte

## Visao Geral
- Objetivo: gerar insights acionaveis sobre vendas, cancelamentos e operacao de Transportes Rodoviarios.
- Aplicacao: painel Streamlit com agente LangChain conectado a PostgreSQL e DeepSeek.
- Publico alvo: analistas de negocio, time operacional, diretoria executiva.

## Funcionalidades
- Navegacao por modulos (documentacao, analises pre-definidas, chat, informacoes do banco, contexto do agente).
- Relatorios prontos de vendas, cancelamentos, performance, receita e operacao.
- Chat inteligente que interpreta perguntas em portugues brasileiro e executa consultas SQL.
- Exportacao do historico de conversa.
- Monitores de status do agente, conexao e contexto carregado.

## Arquitetura de Alto Nivel
```mermaid
graph TD
    subgraph UI["Camada UI (Streamlit) - app.py"]
        subgraph Pages["Paginas e Fluxos"]
            Doc["show_business_documentation()"]
            Analise["show_predefined_analysis()"]
            Chat["show_chat_interface()"]
            DB["show_database_info()"]
            Ctx["show_agent_context_info()"]
        end
        LoadEnv["load_environment()"]
        Init["initialize_agent()"]
        Export["export_chat_history()"]
    end

    subgraph AgentLayer["Camada de Inteligencia - agents/bilhetes_agent.py"]
        Agent["BilhetesQAAgent"]
        Analyzer["BilhetesAnalyzer"]
        subgraph Context["Documentacao - docs/business_docs.py"]
            BizInfo["BilhetesBusinessInfo"]
            Tables["BilhetesTableStructure"]
        end
    end

    subgraph Infra["Infraestrutura Externa"]
        DBPostgres["PostgreSQL (public)"]
        DeepSeek["DeepSeek API via LangChain"]
    end

    LoadEnv --> Init
    Init -->|instancia| Agent
    BizInfo --> Agent
    Tables --> Agent
    Agent -->|usa| Analyzer
    Pages -->|requer agente| Agent
    Chat --> Agent
    Analise --> Analyzer
    Agent -->|SQLAlchemy/SQLDatabase| DBPostgres
    Agent -->|ChatOpenAI| DeepSeek
```

## Fluxo do Chat Inteligente
```mermaid
sequenceDiagram
    participant U as Usuario
    participant UI as show_chat_interface()
    participant A as BilhetesQAAgent.ask()
    participant LLM as DeepSeek via LangChain
    participant DB as PostgreSQL public

    U->>UI: Envia pergunta
    UI->>A: agent.ask(pergunta)
    A->>LLM: Monta contexto PT-BR e executa
    LLM->>DB: Roda consultas SQL (toolkit)
    DB-->>LLM: Retorna resultados
    LLM-->>A: Redige resposta
    A-->>UI: Devolve texto em portugues
    UI-->>U: Atualiza historico e exibe
```

## Estrutura de Diretorios
```
prototipo/
├── app.py                # Interface Streamlit principal
├── requirements.txt      # Dependencias Python
├── agents/
│   └── bilhetes_agent.py # Agente LangChain e analisador
├── docs/
│   └── business_docs.py  # Documentacao de negocio e dados
├── utils/                # Espaco reservado para utilitarios
└── .env                  # Variaveis de ambiente (fora do controle de versao)
```

## Configuracao do Ambiente
### Requisitos
- Python 3.10 ou superior
- Acesso a banco PostgreSQL com schema `public`
- Chave de API DeepSeek com acesso ao modelo `deepseek-chat`

### Instalacao
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Variaveis de Ambiente (.env)
```
DB_HOST=<host-do-banco>
DB_PORT=5432
DB_NAME=<nome-do-banco>
DB_USER=<usuario>
DB_PASSWORD=<senha>
DEEPSEEK_API_KEY=<chave-da-deepseek>
```

## Execucao
```powershell
streamlit run .\app.py
```

Passos recomendados apos iniciar:
1. Abrir a pagina inicial no navegador (URL exibida pelo Streamlit).
2. Clicar em "Inicializar Sistema" para criar o agente e testar a conexao.
3. Navegar pelos modulos via barra lateral conforme a necessidade.

## Componentes Principais
### app.py
- Carrega e valida variaveis de ambiente.
- Configura layout e navegacao Streamlit.
- Controla estado do agente em `st.session_state`.
- Encaminha requisicoes para funcoes de UI especificas por modulo.

### agents/bilhetes_agent.py
- `BilhetesQAAgent`: monta contexto de negocio, configura conexao SQLAlchemy, cria agente LangChain com ChatOpenAI apontando para DeepSeek e garante respostas em portugues.
- `BilhetesAnalyzer`: encapsula prompts prontos para analises recorrentes reaproveitando o agente.

### docs/business_docs.py
- Centraliza informacoes de negocio, regras, KPIs e dicionario de dados.
- Disponibiliza templates de analise e funcoes auxiliares para montar contexto do agente.

## Banco de Dados
- Dialeto: PostgreSQL.
- Schema alvo: `public`.
- Tabelas foco:
  - `fato_bilhetes`: vendas, cancelamentos, canal, classe, valores.
  - `fato_servicos`: rotas, horario, empresa, capacidade, distancia.
- Relacionamento chave: `fato_bilhetes.IdServico = fato_servicos.IdServico`.

## Fluxo de Dados Resumido
1. Usuario interage com a interface Streamlit.
2. Modulos de UI invocam o agente para responder perguntas ou gerar relatorios.
3. O agente monta prompt com contexto, gera SQL via LangChain Toolkit e consulta o banco.
4. Resultados sao interpretados pelo LLM e retornados em portugues.
5. UI apresenta a resposta e opcionalmente registra no historico.

## Boas Praticas e Cuidados
- Garantir preenchimento do `.env` antes de subir o app.
- Inicializar o agente apenas apos confirmar credenciais e rede.
- Nao exibir queries SQL diretamente para usuarios finais.
- Acompanhar logs (logging INFO/ERROR) para diagnosticar problemas de conexao ou API.

## Extensoes Futuras Sugeridas
1. Adicionar testes automatizados para prompts e conexoes.
2. Criar paines adicionais de KPIs usando `st.metric` e graficos.
3. Implementar cache de dados com `st.cache_data` para consultas repetidas.
4. Integrar autenticacao no Streamlit para uso corporativo.

- Tecnologias principais: Python, Streamlit, LangChain, PostgreSQL, DeepSeek API.
