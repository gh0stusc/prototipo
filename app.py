import streamlit as st
import os
import logging
from dotenv import load_dotenv
from datetime import datetime, date, timedelta
from agents.bilhetes_agent import BilhetesQAAgent, BilhetesAnalyzer
from docs.business_docs import BilhetesBusinessInfo, BilhetesTableStructure

# Configuração da página
st.set_page_config(
    page_title="Sistema de Análise de Bilhetes",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logging = logging.getLogger(__name__)

def load_environment():
    """Carrega e valida variáveis de ambiente"""
    load_dotenv()
    
    required_vars = ['DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DEEPSEEK_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        st.error(f"❌ Variáveis de ambiente obrigatórias não encontradas: {', '.join(missing_vars)}")
        st.info("💡 Certifique-se de que o arquivo .env contém todas as variáveis necessárias")
        return None
    
    return {
        'host': os.getenv('DB_HOST'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME'),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
    'deepseek_api_key': os.getenv('DEEPSEEK_API_KEY')
    }

@st.cache_resource
def initialize_agent(config: dict[str, str]):
    """Inicializa o agente de bilhetes com documentação (cached para performance)"""
    try:
        db_config = {
            'host': config['host'],
            'port': config['port'],
            'database': config['database'],
            'user': config['user'],
            'password': config['password'],
            'schema': 'public'
        }
        
        business_info = BilhetesBusinessInfo()
        table_structure = BilhetesTableStructure()
        
        agent = BilhetesQAAgent(
            db_config, 
            config['deepseek_api_key'],
            business_info=business_info,
            table_structure=table_structure
        )
        
        # Testar conexão
        if agent.test_connection():
            return agent
        else:
            st.error("❌ Não foi possível conectar ao banco de dados")
            return None
            
    except Exception as e:
        st.error(f"❌ Erro ao inicializar agente: {str(e)}")
        logging.error(f"Erro ao inicializar agente: {e}")
        return None

def show_business_documentation():
    """Mostra a documentação do negócio"""
    st.header("📋 Documentação do Sistema")
    
    business_info = BilhetesBusinessInfo()
    table_structure = BilhetesTableStructure()    
 
    # Informações de Negócio
    st.subheader("🏢 Informações do Negócio")
    with st.expander("Ver detalhes do negócio", expanded=True):
        st.markdown(business_info.get_business_context())
    
    # Estrutura das Tabelas
    st.subheader("🗄️ Estrutura das Tabelas")
    with st.expander("Ver estrutura do banco", expanded=True):
        st.markdown(table_structure.get_table_documentation())
    
    # Regras de Negócio
    st.subheader("📋 Regras de Negócio")
    with st.expander("Ver regras específicas"):
        if hasattr(business_info, 'get_business_rules'):
            st.markdown(business_info.get_business_rules())
        else:
            st.info("Regras de negócio não definidas na classe BilhetesBusinessInfo")

def show_predefined_analysis(agent: BilhetesQAAgent):
    """Mostra análises pré-definidas"""
    st.header("📊 Análises Pré-definidas")
    
    analyzer = BilhetesAnalyzer(agent)
    
    # Grid de análises em 2 linhas
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📈 Relatório de Vendas", use_container_width=True):
            with st.spinner("Gerando relatório de vendas..."):
                data_fim = date.today()
                data_inicio = data_fim - timedelta(days=30)
                
                resultado = analyzer.relatorio_vendas_periodo(
                    data_inicio.strftime('%Y-%m-%d'),
                    data_fim.strftime('%Y-%m-%d')
                )
                
                st.markdown("### 📈 Relatório de Vendas (Últimos 30 dias)")
                with st.expander("📋 Ver relatório completo", expanded=True):
                    st.markdown(resultado)
    
    with col2:
        if st.button("❌ Análise de Cancelamentos", use_container_width=True):
            with st.spinner("Analisando cancelamentos..."):
                resultado = analyzer.analise_cancelamentos()
                
                st.markdown("### ❌ Análise de Cancelamentos")
                with st.expander("📋 Ver análise completa", expanded=True):
                    st.markdown(resultado)
    
    with col3:
        if st.button("🏪 Performance de Pontos de Venda", use_container_width=True):
            with st.spinner("Analisando performance..."):
                resultado = analyzer.performance_pontos_venda()
                
                st.markdown("### 🏪 Performance dos Pontos de Venda")
                with st.expander("📋 Ver análise completa", expanded=True):
                    st.markdown(resultado)
    
    # Segunda linha de análises
    st.markdown("---")
    col4, col5, col6 = st.columns(3)
    
    with col4:
        if st.button("💰 Análise de Receita", use_container_width=True):
            with st.spinner("Analisando receita..."):
                resultado = analyzer.analise_receita_detalhada()
                
                st.markdown("### 💰 Análise Detalhada de Receita")
                with st.expander("📋 Ver análise completa", expanded=True):
                    st.markdown(resultado)
    
    with col5:
        if st.button("⚙️ Análise Operacional", use_container_width=True):
            with st.spinner("Analisando operações..."):
                resultado = analyzer.analise_operacional()
                
                st.markdown("### ⚙️ Análise Operacional")
                with st.expander("📋 Ver análise completa", expanded=True):
                    st.markdown(resultado)
    
    with col6:
        st.info("🔜 Mais análises em breve...")

def export_chat_history():
    """Exporta histórico do chat"""
    if 'chat_history' not in st.session_state:
        st.warning("Nenhum histórico para exportar")
        return
    
    # Criar texto formatado do histórico
    export_text = "# Histórico da Conversa - Sistema de Análise de Bilhetes\n\n"
    export_text += f"Exportado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
    
    current_pair = 1
    for item in st.session_state.chat_history:
        timestamp = item['timestamp'].strftime("%H:%M:%S")
        
        if item['tipo'] == 'pergunta':
            export_text += f"## Pergunta {current_pair} ({timestamp})\n"
            export_text += f"{item['conteudo']}\n\n"
        else:
            export_text += f"## Resposta {current_pair} ({timestamp})\n"
            export_text += f"{item['conteudo']}\n\n"
            export_text += "---\n\n"
            current_pair += 1
    
    # Mostrar para download
    st.download_button(
        label="💾 Baixar Histórico (MD)",
        data=export_text,
        file_name=f"chat_bilhetes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
        mime="text/markdown"
    )

def show_chat_interface(agent: BilhetesQAAgent):
    """Interface de chat com o agente"""
    st.header("🤖 Chat com Agente de Bilhetes")
    
    # Exemplos de perguntas em grid mais compacto
    with st.expander("💡 Exemplos de Perguntas", expanded=False):
        perguntas_exemplo = [
            "Quantos bilhetes foram vendidos no total?",
            "Qual a receita total de bilhetes não cancelados?",
            "Quais são os 5 destinos mais populares?",
            "Qual o canal de venda mais utilizado?",
            "Qual a taxa de cancelamento por empresa?",
            "Qual o valor médio dos bilhetes por classe de serviço?",
            "Quantos bilhetes foram vendidos online vs balcão?",
            "Qual a distância média das viagens?"
        ]
        
        # Organizar em colunas para melhor layout
        cols = st.columns(2)
        for i, pergunta in enumerate(perguntas_exemplo):
            col = cols[i % 2]
            with col:
                if st.button(f"💭 {pergunta}", key=f"exemplo_{i}", use_container_width=True):
                    st.session_state.pergunta_selecionada = pergunta
    
    # Input da pergunta
    pergunta = st.text_input(
        "💬 Faça sua pergunta:",
        value=st.session_state.get('pergunta_selecionada', ''),
        placeholder="Ex: Qual foi a receita total do mês passado?"
    )
    
    # Limpar pergunta selecionada após usar
    if 'pergunta_selecionada' in st.session_state:
        del st.session_state.pergunta_selecionada
    
    col1, col2 = st.columns([3, 1])
    with col1:
        enviar = st.button("🚀 Perguntar", use_container_width=True, type="primary")
    with col2:
        limpar = st.button("🗑️ Limpar Chat", use_container_width=True)
    
    if limpar:
        if 'chat_history' in st.session_state:
            del st.session_state.chat_history
        st.rerun()
    
    if enviar and pergunta.strip():
        # Inicializar histórico se não existir
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # Adicionar pergunta ao histórico
        st.session_state.chat_history.append({
            'tipo': 'pergunta',
            'conteudo': pergunta,
            'timestamp': datetime.now()
        })
        
        # Processar pergunta
        with st.spinner("🤖 Processando sua pergunta..."):
            try:
                resposta = agent.ask(pergunta)
                
                # Adicionar resposta ao histórico
                st.session_state.chat_history.append({
                    'tipo': 'resposta',
                    'conteudo': resposta,
                    'timestamp': datetime.now()
                })
                
                # Rerun para atualizar a interface
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Erro ao processar pergunta: {str(e)}")
    
    # Mostrar histórico do chat com visual melhorado
    if 'chat_history' in st.session_state and st.session_state.chat_history:
        st.markdown("---")
        st.subheader("💬 Conversa")
        
        # Container scrollável para o chat
        chat_container = st.container()
        
        with chat_container:
            # Mostrar as últimas 20 interações em ordem reversa (mais novo em cima)
            chat_items = list(reversed(st.session_state.chat_history[-20:]))
            
            for item in chat_items:
                timestamp = item['timestamp'].strftime("%H:%M:%S")
                
                if item['tipo'] == 'pergunta':
                    # Pergunta do usuário com estilo diferenciado
                    st.markdown(f"""
                    <div style="background-color: #f0f2f6; padding: 10px; border-radius: 10px; margin: 10px 0; border-left: 4px solid #1f77b4;">
                        <strong>👤 Você</strong> <small style="color: #666;">({timestamp})</small><br>
                        <div style="margin-top: 5px; font-size: 14px;">{item['conteudo']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                else:
                    # Resposta do agente com rich formatting
                    st.markdown(f"""
                    <div style="background-color: #ffffff; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 4px solid #28a745; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        <strong>🤖 Agente</strong> <small style="color: #666;">({timestamp})</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Resposta em container expansível para respostas longas
                    with st.expander("📋 Ver resposta completa", expanded=True):
                        # Tentar renderizar como markdown primeiro
                        try:
                            st.markdown(item['conteudo'])
                        except:
                            # Se falhar, usar text area para preservar formatação
                            st.text_area(
                                "Resposta:",
                                value=item['conteudo'],
                                height=200,
                                key=f"resposta_{item['timestamp'].timestamp()}",
                                disabled=True
                            )

def show_database_info(agent: BilhetesQAAgent):
    """Mostra informações do banco de dados"""
    st.header("🗄️ Informações do Banco de Dados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Status da Conexão")
        if agent.test_connection():
            st.success("✅ Conectado ao banco de dados")
        else:
            st.error("❌ Falha na conexão com o banco")
    
    with col2:
        st.subheader("Ações")
        if st.button("🔄 Testar Conexão"):
            if agent.test_connection():
                st.success("✅ Conexão testada com sucesso!")
            else:
                st.error("❌ Falha no teste de conexão")
    
    # Schema do banco
    with st.expander("📋 Schema da Tabela"):
        try:
            schema_info = agent.get_schema_info()
            st.code(schema_info, language='sql')
        except Exception as e:
            st.error(f"Erro ao obter schema: {str(e)}")

def show_agent_context_info(agent: BilhetesQAAgent):
    """Mostra informações sobre o contexto do agente"""
    st.header("🔍 Contexto do Agente")
    
    # Verificar status da documentação
    context_summary = agent.get_context_summary()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if context_summary["business_info_loaded"]:
            st.success("✅ Business Info")
        else:
            st.error("❌ Business Info")
    
    with col2:
        if context_summary["table_structure_loaded"]:
            st.success("✅ Table Structure")
        else:
            st.error("❌ Table Structure")
    
    with col3:
        if context_summary["db_connected"]:
            st.success("✅ DB Conectado")
        else:
            st.error("❌ DB Desconectado")
    
    with col4:
        st.info(f"📝 Contexto: {context_summary['system_context_length']} chars")
    
    # Mostrar contexto completo
    if st.button("🔍 Ver Contexto Completo"):
        st.text_area("Contexto do Sistema:", agent._build_system_context(), height=300)

def main():
    """Função principal da aplicação Streamlit"""
    
    # Título principal
    st.title("🎫 Sistema de Análise de Bilhetes de Transporte")
    st.markdown("---")
    
    # Carregar configurações
    config = load_environment()
    if not config:
        st.stop()
    
    # Sidebar para navegação
    with st.sidebar:
        st.header("🧭 Navegação")
        
        opcoes = [
            "🏠 Início",
            "📋 Documentação",
            "📊 Análises Pré-definidas", 
            "🤖 Chat com Agente",
            "🗄️ Informações do BD",
            "🔍 Contexto do Agente"
        ]
        
        opcao_selecionada = st.selectbox(
            "Escolha uma opção:",
            opcoes,
            key="navegacao"
        )
        
        st.markdown("---")
        
        # Informações do sistema
        st.write("**Configuração Atual:**")
        st.write(f"🏠 Host: {config['host']}")
        st.write(f"🗄️ DB: {config['database']}")
        st.write(f"👤 User: {config['user']}")
        
        # Status do agente
        st.write("**Status do Sistema:**")
        if 'agent_status' not in st.session_state:
            st.session_state.agent_status = "Não inicializado"
        
        if st.session_state.agent_status == "Conectado":
            st.success("✅ Agente Ativo")
        else:
            st.warning("⏳ Agente Inativo")
        
        # Estatísticas do chat na sidebar (só aparece se há histórico)
        if 'chat_history' in st.session_state and st.session_state.chat_history:
            st.markdown("---")
            st.subheader("📊 Estatísticas do Chat")
            
            perguntas = [item for item in st.session_state.chat_history if item['tipo'] == 'pergunta']
            respostas = [item for item in st.session_state.chat_history if item['tipo'] == 'resposta']
            
            st.metric("Perguntas feitas", len(perguntas))
            st.metric("Respostas obtidas", len(respostas))
            
            if perguntas:
                primeira_pergunta = perguntas[0]['timestamp']
                tempo_sessao = datetime.now() - primeira_pergunta
                st.metric("Tempo de sessão", f"{tempo_sessao.seconds//60} min")
    
    # Conteúdo principal baseado na seleção
    if opcao_selecionada == "🏠 Início":
        st.header("🏠 Bem-vindo ao Sistema de Análise de Bilhetes")
        
        st.write("""
        Este sistema permite analisar dados de bilhetes de transporte usando inteligência artificial.
        
        **Funcionalidades disponíveis:**
        - 📋 Documentação completa do sistema
        - 📊 Análises pré-definidas (vendas, cancelamentos, performance)
        - 🤖 Chat inteligente para perguntas personalizadas
        - 🗄️ Informações técnicas do banco de dados
        - 🔍 Verificação do contexto do agente
        """)
        
        # Inicializar agente na página inicial
        if st.button("🚀 Inicializar Sistema", use_container_width=True):
            with st.spinner("Inicializando agente..."):
                agent = initialize_agent(config)
                if agent:
                    st.session_state.agent = agent
                    st.session_state.agent_status = "Conectado"
                    st.success("✅ Sistema inicializado com sucesso!")
                    st.balloons()
                else:
                    st.session_state.agent_status = "Erro na conexão"
    
    elif opcao_selecionada == "📋 Documentação":
        show_business_documentation()
    
    else:
        # Para outras opções, verificar se o agente está inicializado
        if 'agent' not in st.session_state:
            st.warning("⚠️ Sistema não inicializado. Vá para a página inicial para inicializar.")
            st.stop()
        
        agent = st.session_state.agent
        
        if opcao_selecionada == "📊 Análises Pré-definidas":
            show_predefined_analysis(agent)
        
        elif opcao_selecionada == "🤖 Chat com Agente":
            show_chat_interface(agent)
        
        elif opcao_selecionada == "🗄️ Informações do BD":
            show_database_info(agent)
            
        elif opcao_selecionada == "🔍 Contexto do Agente":
            show_agent_context_info(agent)

if __name__ == "__main__":
    main()