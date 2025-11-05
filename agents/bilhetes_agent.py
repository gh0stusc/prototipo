import os
import logging
from dotenv import load_dotenv
from urllib.parse import quote_plus
import psycopg2
from sqlalchemy import create_engine

# LangChain imports
from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI
from langchain_community.agent_toolkits import (
    SQLDatabaseToolkit,
    create_sql_agent,
)
from langchain_classic.agents.agent_types import AgentType

class BilhetesQAAgent:    
    """
    Agente especializado em responder perguntas sobre dados de bilhetes
    usando LangChain e a API da DeepSeek
    """
    
    def __init__(self, 
                 db_config: dict[str, str] = None,  # Tornar opcional com valor padrão
                 deepseek_api_key: str = None,        # Tornar opcional
                 model_name: str = "deepseek-chat",
                 business_info=None,
                 table_structure=None):     
        
        # Carregar variáveis do .env se necessário
        load_dotenv()
        
        # Configurar db_config
        if db_config is None:
            db_config = {
                'host': os.getenv('DB_HOST'),
                'port': os.getenv('DB_PORT'),
                'database': os.getenv('DB_DATABASE'),
                'user': os.getenv('DB_USER'),
                'password': os.getenv('DB_PASSWORD'),
                'schema': os.getenv('DB_SCHEMA')
            }
        
        # Configurar deepseek_api_key
        if deepseek_api_key is None:
            deepseek_api_key = os.getenv('DEEPSEEK_API_KEY')
        
        # Validar se a chave da DeepSeek foi fornecida
        if not deepseek_api_key:
            raise ValueError("DEEPSEEK_API_KEY não encontrada. Configure no .env ou passe como parâmetro.")
        
        # Atribuir às variáveis da instância
        self.db_config = db_config
        self.deepseek_api_key = deepseek_api_key
        self.model_name = model_name
        self.business_info = business_info
        self.table_structure = table_structure
        self.api_base = os.getenv('DEEPSEEK_API_BASE', 'https://api.deepseek.com')
        
        # Configurar variáveis de ambiente para compatibilidade
        os.environ["DEEPSEEK_API_KEY"] = deepseek_api_key
        
        # Inicializar componentes
        self._setup_database()
        self._setup_llm()
        self._setup_agent()
    
    def _setup_database(self):
        """Configura a conexão com o banco de dados"""
        try:
            # Validar configurações obrigatórias
            required_fields = ['host', 'port', 'database', 'user', 'password', 'schema']
            for field in required_fields:
                if not self.db_config.get(field):
                    raise ValueError(f"Campo obrigatório '{field}' não encontrado na configuração do banco")
            
            # String de conexão para LangChain - formato corrigido com URL encoding
            db_uri = (f"postgresql+psycopg2://{quote_plus(self.db_config['user'])}:"
                f"{quote_plus(self.db_config['password'])}@"
                f"{self.db_config['host']}:"
                f"{self.db_config['port']}/"
                f"{quote_plus(self.db_config['database'])}"
                f"?options=-csearch_path=public")
            
            self.engine = create_engine(db_uri)
            self.db = SQLDatabase.from_uri(db_uri)
            
            logging.info(f"Tentando conectar em: {self.db_config['host']}:{self.db_config['port']}")
            
            # Teste de conexão direta primeiro
            self._test_direct_connection()
            
            print(self.db.get_usable_table_names())
            logging.info("Conexão com banco de dados estabelecida via LangChain")
            
        except Exception as e:
            logging.error(f"Erro ao conectar com o banco: {e}")
            raise
    
    def _test_direct_connection(self):
        """Testa conexão direta com psycopg2 antes de usar LangChain"""
        try:
            conn = psycopg2.connect(
                host=self.db_config['host'],
                port=self.db_config['port'],
                database=self.db_config['database'],
                user=self.db_config['user'],
                password=self.db_config['password']
            )
            conn.close()
            logging.info("Teste de conexão direta bem-sucedido")
        except psycopg2.OperationalError as e:
            logging.error(f"Erro na conexão direta: {e}")
            raise
    
    def _setup_llm(self):
        """Configura o modelo de linguagem"""
        self.llm = ChatOpenAI(
            model=self.model_name,
            temperature=0,  # Para respostas mais determinísticas
            api_key=self.deepseek_api_key,
            base_url=self.api_base,
            # ✅ FORÇAR PORTUGUÊS: Configurações adicionais
            model_kwargs={
                "frequency_penalty": 0.1,  # Reduz repetições
                "presence_penalty": 0.1,   # Encoraja variedade
            }
        )
        logging.info(f"LLM DeepSeek configurado: {self.model_name} @ {self.api_base}")
        
        # ✅ ADICIONAR: Teste de idioma do LLM
        try:
            test_response = self.llm.invoke([
                {"role": "system", "content": "Você deve responder APENAS em português brasileiro."},
                {"role": "user", "content": "Diga olá em português."}
            ])
            logging.info(f"Teste de idioma LLM: {test_response.content}")
        except Exception as e:
            logging.warning(f"Não foi possível testar idioma do LLM: {e}")
    
    def _build_system_context(self) -> str:
        """
        Constrói o contexto completo do sistema incluindo documentação de negócio
        """
        context_parts = [
            "VOCÊ É UM ASSISTENTE BRASILEIRO especializado em análise de dados de bilhetes de transporte.",
            "",
            "🇧🇷 IDIOMA OBRIGATÓRIO: PORTUGUÊS BRASILEIRO",
            "- TODAS as respostas devem ser em português brasileiro",
            "- NUNCA responda em inglês, mesmo que internamente use inglês",
            "- SEMPRE traduza qualquer resultado para português antes de apresentar",
            "",
            "REGRAS TÉCNICAS IMPORTANTES:",
            "1. SEMPRE use aspas duplas para nomes de colunas que contêm maiúsculas",
            "2. Para filtros de data, use formato YYYY-MM-DD",
            "3. Para valores booleanos, use true/false (não 1/0)",
            "4. Seja preciso com números e datas",
            "5. Use formatação clara para tabelas e listas",
            "6. Para valores monetários, use formato brasileiro (R$ X,XX)",
            "7. Para datas na resposta, use formato DD/MM/AAAA",
            "8. Se não conseguir responder com certeza, explique as limitações",
            "",
            "FORMATO DE RESPOSTA OBRIGATÓRIO:",
            "- Inicie sempre com uma frase introdutória em português",
            "- Use 'passagens' ao invés de 'tickets'",
            "- Use 'destino' ao invés de 'destination'", 
            "- Use numeração em português: '1°, 2°, 3°' ou 'Primeiro, Segundo'",
            "- Termine sempre com uma observação ou resumo em português",
            ""
        ]
        
        # ✅ ADICIONAR: Contexto de negócio se disponível
        if self.business_info:
            try:
                context_parts.extend([
                    "="*50,
                    "CONTEXTO DE NEGÓCIO:",
                    "="*50,
                    self.business_info.get_business_context(),
                    ""
                ])
                
                # Adicionar regras de negócio se disponíveis
                if hasattr(self.business_info, 'get_business_rules'):
                    context_parts.extend([
                        "REGRAS DE NEGÓCIO ESPECÍFICAS:",
                        "-"*30,
                        self.business_info.get_business_rules(),
                        ""
                    ])
                    
            except Exception as e:
                logging.warning(f"Erro ao obter contexto de negócio: {e}")
        
        # ✅ ADICIONAR: Estrutura das tabelas se disponível
        if self.table_structure:
            try:
                context_parts.extend([
                    "="*50,
                    "ESTRUTURA DO BANCO DE DADOS:",
                    "="*50,
                    self.table_structure.get_table_documentation(),
                    ""
                ])
                
                # Adicionar informações específicas sobre colunas se disponível
                if hasattr(self.table_structure, 'get_column_descriptions'):
                    context_parts.extend([
                        "DESCRIÇÕES DAS COLUNAS:",
                        "-"*30,
                        self.table_structure.get_column_descriptions(),
                        ""
                    ])
                    
            except Exception as e:
                logging.warning(f"Erro ao obter estrutura das tabelas: {e}")
        
        # ✅ ADICIONAR: Instruções específicas baseadas na documentação
        context_parts.extend([
            "="*50,
            "INSTRUÇÕES ESPECÍFICAS:",
            "="*50,
            "- Use sempre as descrições de negócio fornecidas acima",
            "- Considere as regras específicas do domínio de transporte",
            "- Forneça explicações que façam sentido no contexto do negócio",
            "- Se uma pergunta envolve conceitos específicos (como tipos de bilhete, status, etc.), use as definições fornecidas",
            "- Sempre que possível, adicione contexto de negócio às suas respostas"
        ])
        
        return "\n".join(context_parts)
    
    def _setup_agent(self):
        """Configura o agente SQL"""
        
        # ✅ USAR: Contexto completo construído com FORÇA EXTRA no português
        base_context = self._build_system_context()
        
        system_message = f"""
        {base_context}
        
        ⚠️ ATENÇÃO CRÍTICA - IDIOMA:
        - Você está configurado para responder EXCLUSIVAMENTE em português brasileiro
        - JAMAIS use palavras em inglês nas respostas finais ao usuário
        - Se algum prompt interno estiver em inglês, IGNORE e responda em português
        - Traduza automaticamente qualquer resultado antes de apresentar
        
        EXEMPLO DO QUE FAZER:
        ❌ Errado: "The number of tickets sold per destination are as follows:"
        ✅ Correto: "O número de passagens vendidas por destino é o seguinte:"
        
        FORMATO OBRIGATÓRIO DE RESPOSTA:
        1. Sempre inicie com contextualização em português
        2. Apresente os dados formatados em português
        3. Finalize com observação ou resumo em português
        """
        
        # Log do contexto para debug (opcional)
        if logging.getLogger().isEnabledFor(logging.DEBUG):
            logging.debug("Contexto do sistema construído:")
            logging.debug("-" * 50)
            logging.debug(system_message)
            logging.debug("-" * 50)
        
        # Criar toolkit SQL
        toolkit = SQLDatabaseToolkit(db=self.db, llm=self.llm)
        
        # Instruções customizadas inseridas no prefixo do agente
        custom_prefix = f"""{system_message}\n\nConfigurações técnicas:\n- Dialeto do banco: {{dialect}}\n- Linhas padrão por consulta: {{top_k}}"""

        # Criar agente compatível com chamadas de função
        self.agent = create_sql_agent(
            llm=self.llm,
            toolkit=toolkit,
            verbose=True,
            agent_type=AgentType.OPENAI_FUNCTIONS,
            prefix=custom_prefix
        )
        
        logging.info("Agente SQL configurado com contexto completo")
        
        # ✅ ADICIONAR: Log sobre documentação carregada
        if self.business_info:
            logging.info("✅ Documentação de negócio carregada")
        else:
            logging.warning("⚠️ Documentação de negócio NÃO carregada")
            
        if self.table_structure:
            logging.info("✅ Estrutura de tabelas carregada")
        else:
            logging.warning("⚠️ Estrutura de tabelas NÃO carregada")
    
    def ask(self, question: str) -> str:
        """
        Faz uma pergunta ao agente
        
        Args:
            question: Pergunta em linguagem natural
            
        Returns:
            Resposta do agente
        """
        try:
            logging.info(f"Processando pergunta: {question}")
            
            # ✅ FORÇAR PORTUGUÊS: Reforçar a instrução de idioma na pergunta
            enhanced_question = f"""
            RESPONDA EXCLUSIVAMENTE EM PORTUGUÊS BRASILEIRO.
            
            Pergunta: {question}
            
            IMPORTANTE: 
            - Sua resposta deve ser 100% em português
            - Use terminologia brasileira (passagens, bilhetes, destinos)
            - Formate números no padrão brasileiro
            - Nunca use palavras em inglês na resposta final
            """
            
            response = self.agent.run(enhanced_question)
            
            # ✅ PÓS-PROCESSAMENTO: Garantir que a resposta está em português
            response = self._ensure_portuguese_response(response)
            
            return response
            
        except Exception as e:
            logging.error(f"Erro ao processar pergunta: {e}")
            return f"Desculpe, ocorreu um erro ao processar sua pergunta: {str(e)}"
    
    def _ensure_portuguese_response(self, response: str) -> str:
        """
        Garante que a resposta está em português, fazendo traduções básicas se necessário
        """
        # Dicionário de traduções comuns
        translations = {
            "The number of tickets sold": "O número de passagens vendidas",
            "tickets sold per destination": "passagens vendidas por destino",
            "are as follows": "são os seguintes",
            "tickets": "passagens",
            "destination": "destino",
            "The following": "Os seguintes",
            "Total": "Total",
            "Revenue": "Receita",
            "Average": "Média",
            "Analysis": "Análise",
            "Report": "Relatório",
            "Summary": "Resumo"
        }
        
        # Aplicar traduções
        translated_response = response
        for english, portuguese in translations.items():
            translated_response = translated_response.replace(english, portuguese)
        
        # Se ainda há muito inglês, forçar uma nova tentativa
        english_indicators = ["the", "and", "are", "is", "of", "in", "to", "for"]
        english_count = sum(1 for word in english_indicators if f" {word} " in translated_response.lower())
        
        if english_count > 3:  # Se há muitas palavras em inglês
            logging.warning("Resposta com muito inglês, tentando reprocessar...")
            try:
                # Tentar uma segunda vez com instrução mais forte
                reprocess_prompt = f"""
                TRADUZA COMPLETAMENTE PARA PORTUGUÊS BRASILEIRO:
                
                {response}
                
                REGRAS:
                - ZERO palavras em inglês
                - Use apenas terminologia brasileira
                - Mantenha os números e dados exatos
                """
                
                # Usar o LLM diretamente para traduzir
                from langchain_core.messages import HumanMessage, SystemMessage
                
                messages = [
                    SystemMessage(content="Você é um tradutor especializado em converter relatórios de dados para português brasileiro. Traduza mantendo precisão dos números."),
                    HumanMessage(content=reprocess_prompt)
                ]
                
                translated = self.llm.invoke(messages)
                return translated.content
                
            except Exception as e:
                logging.error(f"Erro na tradução automática: {e}")
                return translated_response
        
        return translated_response
    
    def _enhance_question_with_context(self, question: str) -> str:
        """
        Enriquece a pergunta com contexto adicional se necessário
        """
        # Lista de palavras-chave que podem se beneficiar de contexto adicional
        context_keywords = [
            'cancelado', 'cancelamento', 'status', 'tipo', 'classe',
            'canal', 'ponto de venda', 'empresa', 'destino', 'origem'
        ]
        
        question_lower = question.lower()
        needs_context = any(keyword in question_lower for keyword in context_keywords)
        
        if needs_context:
            enhanced = f"""
            {question}
            
            IMPORTANTE: Use as definições de negócio fornecidas no contexto do sistema para interpretar termos específicos como status de bilhetes, tipos de canal de venda, classes de serviço, etc.
            """
            return enhanced
        
        return question
    
    def get_schema_info(self) -> str:
        """Retorna informações do schema da tabela"""
        try:
            schema_info = self.db.get_table_info()
            
            # ✅ ADICIONAR: Enriquecer com documentação se disponível
            if self.table_structure:
                try:
                    enhanced_info = f"""
                    SCHEMA DO BANCO DE DADOS:
                    {schema_info}
                    
                    DOCUMENTAÇÃO ADICIONAL:
                    {self.table_structure.get_table_documentation()}
                    """
                    return enhanced_info
                except Exception as e:
                    logging.warning(f"Erro ao enriquecer schema info: {e}")
            
            return schema_info
            
        except Exception as e:
            return f"Erro ao obter informações do schema: {e}"
    
    def test_connection(self) -> bool:
        """Testa a conexão com o banco de dados"""
        try:
            result = self.db.run("SELECT 1")
            return True
        except Exception as e:
            logging.error(f"Erro no teste de conexão: {e}")
            return False
    
    def get_context_summary(self) -> dict:
        """
        Retorna um resumo do contexto carregado (útil para debug)
        """
        return {
            "business_info_loaded": self.business_info is not None,
            "table_structure_loaded": self.table_structure is not None,
            "system_context_length": len(self._build_system_context()) if self.business_info or self.table_structure else 0,
            "db_connected": self.test_connection()
        }

class BilhetesAnalyzer:    
    """Classe auxiliar para análises específicas de bilhetes"""
    
    def __init__(self, agent: BilhetesQAAgent):
        self.agent = agent
    
    def relatorio_vendas_periodo(self, data_inicio: str, data_fim: str) -> str:
        """Gera relatório de vendas por período"""
        question = f"""
        Gere um relatório completo de vendas entre {data_inicio} e {data_fim} incluindo:
        - Total de bilhetes vendidos (considerando apenas bilhetes não cancelados)
        - Receita total (valor real arrecadado)
        - Média de preço por bilhete
        - Top 5 destinos mais vendidos
        - Distribuição por canal de venda
        - Distribuição por classe de serviço
        - Comparação com período anterior se possível
        
        Use as definições de negócio para interpretar status dos bilhetes e canais de venda.
        """
        return self.agent.ask(question)
    
    def analise_cancelamentos(self) -> str:
        """Analisa padrões de cancelamento"""
        question = """
        Analise os cancelamentos de bilhetes de forma detalhada:
        - Taxa de cancelamento geral (%)
        - Distribuição de cancelamentos por canal de venda
        - Padrões temporais (dias da semana, horários)
        - Impacto financeiro dos cancelamentos (receita perdida)
        - Análise por destino/origem
        - Análise por classe de serviço
        - Tendências ao longo do tempo
        
        Use as definições de status de bilhete fornecidas no contexto.
        """
        return self.agent.ask(question)
    
    def performance_pontos_venda(self) -> str:
        """Analisa performance dos pontos de venda"""
        question = """
        Analise a performance dos pontos de venda de forma abrangente:
        - Ranking dos pontos/canais por volume de vendas
        - Receita por ponto de venda
        - Taxa de conversão e eficiência de cada canal
        - Análise por tipo de canal (online, balcão, etc.)
        - Distribuição geográfica se aplicável
        - Perfil de clientes por canal
        - Sugestões de otimização baseadas nos dados
        
        Use as definições de canais de venda fornecidas no contexto de negócio.
        """
        return self.agent.ask(question)
    
    def analise_receita_detalhada(self) -> str:
        """Análise detalhada de receita"""
        question = """
        Faça uma análise detalhada da receita:
        - Receita total por período (mensal/semanal)
        - Receita por classe de serviço
        - Receita por destino principal
        - Ticket médio por segmento
        - Sazonalidade nas vendas
        - Projeções baseadas em tendências
        """
        return self.agent.ask(question)
    
    def analise_operacional(self) -> str:
        """Análise operacional do sistema"""
        question = """
        Analise aspectos operacionais:
        - Distribuição de distâncias das viagens
        - Utilização por horário/dia da semana
        - Capacidade vs demanda
        - Rotas mais populares
        - Eficiência operacional por empresa
        """
        return self.agent.ask(question)