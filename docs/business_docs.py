"""
SISTEMA DE ANÁLISE DE BILHETES DE TRANSPORTE
============================================

Este módulo contém a documentação completa do sistema de análise de dados de bilhetes,
incluindo detalhes do negócio, estrutura das tabelas e dicionário de dados ATUALIZADO.
"""

import pandas as pd
import os
from typing import Dict, List, Any
from datetime import datetime
import logging

class BilhetesBusinessInfo:
    """
    Classe que centraliza todas as informações de negócio do sistema de bilhetes
    """
    
    @staticmethod
    def get_business_overview() -> Dict[str, Any]:
        """
        Retorna visão geral do negócio de bilhetes de transporte
        """
        return {
            "nome_sistema": "Sistema de Análise de Bilhetes de Transporte",
            "descricao": "Sistema para análise de vendas, cancelamentos e performance de bilhetes de transporte",
            "dominio": "Transporte e Mobilidade",
            "objetivo_principal": "Fornecer insights sobre vendas de bilhetes e otimização de operações",
            "usuarios_alvo": [
                "Gerentes de operações",
                "Analistas de negócio",
                "Equipe comercial",
                "Diretoria executiva"
            ],
            "casos_uso_principais": [
                "Análise de vendas por período",
                "Identificação de rotas mais populares",
                "Análise de cancelamentos",
                "Performance de canais de venda",
                "Otimização de preços",
                "Planejamento de capacidade"
            ]
        }
    
    @staticmethod
    def get_business_rules() -> Dict[str, List[str]]:
        """
        Retorna regras de negócio importantes
        """
        return {
            "vendas": [
                "Bilhetes podem ser vendidos através de múltiplos canais (online, balcão, parceiros)",
                "Cada bilhete tem um preço baseado na distância, classe de serviço e demanda",
                "Bilhetes podem ser vendidos antecipadamente ou no dia da viagem",
                "Diferentes empresas podem operar no mesmo sistema"
            ],
            "cancelamentos": [
                "Bilhetes podem ser cancelados até determinado prazo antes da viagem",
                "Cancelamentos podem ter taxas associadas",
                "Alguns tipos de bilhetes são não-reembolsáveis",
                "Cancelamentos afetam a receita efetiva"
            ],
            "operacional": [
                "Cada viagem tem origem, destino e distância definidos",
                "Classes de serviço podem variar (econômica, executiva, premium)",
                "Horários de partida influenciam na demanda e preços",
                "Capacidade limitada por veículo/horário"
            ],
            "financeiro": [
                "Receita = Valor do bilhete - Taxas - Cancelamentos",
                "Comissões podem ser pagas a canais de venda",
                "Impostos incidem sobre as vendas",
                "Métricas de conversão são importantes para otimização"
            ]
        }
    
    @staticmethod
    def get_kpis() -> Dict[str, str]:
        """
        Retorna principais KPIs do negócio
        """
        return {
            "receita_total": "Soma de todos os valores de bilhetes vendidos (excluindo cancelados)",
            "volume_vendas": "Quantidade total de bilhetes vendidos",
            "ticket_medio": "Valor médio por bilhete (receita total / volume vendas)",
            "taxa_cancelamento": "Percentual de bilhetes cancelados sobre o total vendido",
            "taxa_ocupacao": "Percentual de ocupação dos veículos",
            "receita_por_km": "Receita dividida pela distância total percorrida",
            "conversao_por_canal": "Taxa de conversão de cada canal de venda",
            "sazonalidade": "Variação de demanda por período (dia, semana, mês)",
            "customer_lifetime_value": "Valor médio por cliente ao longo do tempo",
            "churn_rate": "Taxa de perda de clientes"
        }
    
    @staticmethod
    def get_analysis_guidelines() -> Dict[str, List[str]]:
        """
        Diretrizes para análise de dados - FOCA NOS RESULTADOS
        """
        return {
            "metricas_financeiras": [
                "SEMPRE calcule valores totais excluindo bilhetes cancelados",
                "Apresente valores monetários em formato brasileiro (R$ X.XXX,XX)",
                "Compare receitas entre períodos para identificar tendências",
                "Calcule ticket médio para entender valor por transação"
            ],
            "analise_temporal": [
                "Identifique padrões sazonais (dia da semana, mês, feriados)",
                "Compare período atual vs período anterior",
                "Destaque crescimento ou declínio em percentual",
                "Mostre evolução mensal/semanal em tabelas claras"
            ],
            "segmentacao": [
                "Analise performance por empresa/operadora",
                "Compare canais de venda (online vs presencial)",
                "Segmente por classe de serviço",
                "Identifique rotas mais e menos lucrativas"
            ],
            "apresentacao_resultados": [
                "Use tabelas formatadas para facilitar leitura",
                "Destaque números importantes em negrito",
                "Forneça insights actionáveis, não apenas números",
                "Explique o que os números significam para o negócio"
            ]
        }

class BilhetesTableStructure:
    """
    Classe que define a estrutura das tabelas do sistema - OTIMIZADA PARA ANÁLISE
    """
    
    @staticmethod
    def get_main_tables_schema() -> Dict[str, Any]:
        """
        Retorna o schema das tabelas principais
        """
        return {
            "fato_servicos": {
                "nome_tabela": "fato_servicos",
                "descricao": "Informações sobre os serviços de transporte oferecidos",
                "tipo_banco": "PostgreSQL",
                "estimativa_registros": "100K+ registros",
                "frequencia_atualizacao": "Diário",
                "retenção_dados": "5 anos"
            },
            "fato_bilhetes": {
                "nome_tabela": "fato_bilhetes",
                "descricao": "Informações sobre as vendas de passagens",
                "tipo_banco": "PostgreSQL", 
                "estimativa_registros": "10M+ registros",
                "frequencia_atualizacao": "Tempo real",
                "retenção_dados": "7 anos"
            }
        }
    
    @staticmethod
    def get_servicos_dictionary() -> Dict[str, Dict[str, Any]]:
        """
        Dicionário da tabela SERVIÇOS - FOCADO EM ANÁLISE
        """
        return {
            "IdServico": {
                "tipo": "SERIAL PRIMARY KEY",
                "descricao": "Identificador único do serviço",
                "contexto_analise": "Chave para relacionar com vendas de bilhetes"
            },
            "KmRodado": {
                "tipo": "DECIMAL(8,2)",
                "descricao": "Quilometragem total percorrida no serviço",
                "contexto_analise": "Usado para calcular receita por quilômetro e eficiência"
            },
            "Empresa": {
                "tipo": "VARCHAR(100)",
                "descricao": "Nome da empresa de transporte",
                "contexto_analise": "Segmentação por operadora para comparar performance"
            },
            "Origem": {
                "tipo": "VARCHAR(100)",
                "descricao": "Cidade de origem da viagem",
                "contexto_analise": "Análise de demanda por origem e fluxo de passageiros"
            },
            "Destino": {
                "tipo": "VARCHAR(100)",
                "descricao": "Cidade de destino da viagem",
                "contexto_analise": "Identificação de destinos mais populares e lucrativos"
            },
            "DataViagem": {
                "tipo": "DATE",
                "descricao": "Data de realização da viagem",
                "contexto_analise": "Análise temporal de demanda e sazonalidade"
            },
            "HoraViagem": {
                "tipo": "TIME",
                "descricao": "Horário de partida",
                "contexto_analise": "Identificação de horários de pico e preferências"
            },
            "Capacidade": {
                "tipo": "INTEGER",
                "descricao": "Número máximo de passageiros",
                "contexto_analise": "Cálculo de taxa de ocupação e otimização de capacidade"
            },
            "ClasseServico": {
                "tipo": "VARCHAR(50)",
                "descricao": "Classe de conforto (Econômica, Executiva, etc)",
                "contexto_analise": "Análise de mix de produtos e preferências de classe"
            }
        }
    
    @staticmethod
    def get_bilhetes_dictionary() -> Dict[str, Dict[str, Any]]:
        """
        Dicionário da tabela BILHETES - FOCADO EM ANÁLISE
        """
        return {
            "DataSaidaTrecho": {
                "tipo": "DATE",
                "descricao": "Data de saída da viagem",
                "contexto_analise": "Principal campo para análise temporal de vendas"
            },
            "TipoPassagem": {
                "tipo": "VARCHAR(30)",
                "descricao": "Categoria da passagem (Inteira, Meia, etc)",
                "contexto_analise": "Segmentação tarifária e análise de descontos"
            },
            "PontoDeVenda": {
                "tipo": "VARCHAR(100)",
                "descricao": "Local físico/virtual onde foi vendido",
                "contexto_analise": "Performance de pontos de venda específicos"
            },
            "CanalDeVenda": {
                "tipo": "VARCHAR(50)",
                "descricao": "Meio de venda (Online, Balcão, App, etc)",
                "contexto_analise": "Comparação de eficiência entre canais digitais e físicos"
            },
            "ClasseServico": {
                "tipo": "VARCHAR(50)",
                "descricao": "Classe de conforto do bilhete vendido",
                "contexto_analise": "Análise de mix de produtos e rentabilidade por classe"
            },
            "Cancelado": {
                "tipo": "BOOLEAN",
                "descricao": "Indica se o bilhete foi cancelado (true/false)",
                "contexto_analise": "CRÍTICO: sempre excluir cancelados de receita e performance"
            },
            "Distancia": {
                "tipo": "DECIMAL(8,2)",
                "descricao": "Distância total do trajeto em quilômetros",
                "contexto_analise": "Cálculo de receita por quilômetro e análise de rotas"
            },
            "IdServico": {
                "tipo": "INTEGER FK",
                "descricao": "Referência ao serviço na tabela fato_servicos",
                "contexto_analise": "Chave para relacionar bilhete com detalhes do serviço"
            },
            "Empresa": {
                "tipo": "VARCHAR(100)",
                "descricao": "Empresa que emitiu o bilhete",
                "contexto_analise": "Comparação de performance entre operadoras"
            },
            "LocalidadeVenda": {
                "tipo": "VARCHAR(100)",
                "descricao": "Cidade onde o bilhete foi vendido",
                "contexto_analise": "Análise geográfica de origem das vendas"
            },
            "EstadoVenda": {
                "tipo": "VARCHAR(2)",
                "descricao": "Estado (UF) onde foi vendido",
                "contexto_analise": "Distribuição regional das vendas"
            },
            "TaxaEmbarque": {
                "tipo": "DECIMAL(8,2)",
                "descricao": "Valor da taxa de embarque em reais",
                "contexto_analise": "Componente da receita total, análise de taxas"
            },
            "Pedagio": {
                "tipo": "DECIMAL(8,2)",
                "descricao": "Valor do pedágio incluído em reais",
                "contexto_analise": "Análise de composição de custos por rota"
            },
            "Total": {
                "tipo": "DECIMAL(10,2)",
                "descricao": "Valor total final pago pelo passageiro",
                "contexto_analise": "PRINCIPAL MÉTRICA: receita, ticket médio, análise financeira"
            }
        }
    
    @staticmethod
    def get_key_relationships() -> Dict[str, str]:
        """
        Relacionamentos importantes entre tabelas
        """
        return {
            "bilhetes_servicos": "fato_bilhetes.IdServico = fato_servicos.IdServico",
            "finalidade": "Relaciona cada bilhete vendido com detalhes do serviço (rota, horário, capacidade)",
            "uso_principal": "Permite análise completa combinando dados de venda com dados operacionais"
        }

class BilhetesAnalysisTemplates:
    """
    Templates para análises padronizadas - SEM MOSTRAR SQL
    """
    
    @staticmethod
    def get_financial_analysis_template() -> Dict[str, str]:
        """
        Template para análises financeiras
        """
        return {
            "receita_periodo": "Calcular receita total de bilhetes não cancelados no período",
            "ticket_medio": "Calcular valor médio por bilhete (receita / quantidade)",
            "crescimento": "Comparar receita atual vs período anterior (% crescimento)",
            "distribuicao_valores": "Mostrar distribuição de valores por faixas de preço"
        }
    
    @staticmethod
    def get_operational_analysis_template() -> Dict[str, str]:
        """
        Template para análises operacionais
        """
        return {
            "rotas_populares": "Identificar rotas com maior volume de passageiros",
            "taxa_ocupacao": "Calcular ocupação média por rota (vendidos / capacidade)",
            "horarios_pico": "Identificar horários com maior demanda",
            "performance_empresas": "Comparar volume e receita entre operadoras"
        }
    
    @staticmethod
    def get_customer_analysis_template() -> Dict[str, str]:
        """
        Template para análises de cliente/canal
        """
        return {
            "canais_venda": "Comparar performance entre canais (online vs presencial)",
            "pontos_venda": "Ranking de pontos de venda por volume e receita",
            "classes_servico": "Análise de preferência e rentabilidade por classe",
            "origem_vendas": "Distribuição geográfica das vendas por estado/cidade"
        }

def get_business_context_for_agent() -> str:
    """
    Retorna contexto de negócio formatado para o agente IA
    """
    context = """
    CONTEXTO DE NEGÓCIO - SISTEMA DE BILHETES DE TRANSPORTE
    
    OBJETIVO: Fornecer insights acionáveis sobre vendas de bilhetes.    
    
    REGRAS CRÍTICAS PARA ANÁLISE:
    1. SEMPRE excluir bilhetes cancelados (Cancelado = false) de análises de receita
    2. NUNCA apresentar a consulta SQL ou query.
    3. Apresentar valores monetários em formato brasileiro (R$ X.XXX,XX)
    4. Focar em insights de negócio, não em detalhes técnicos
    5. Usar tabelas formatadas para apresentar resultados
    6. Destacar tendências e comparações percentuais
    7. Trazer as informações apenas em PT-BR.
    8. Use emojis para facilitar a leitura.
    
    PRINCIPAIS MÉTRICAS:
    - Receita Total: Soma do campo "Total" para bilhetes não cancelados
    - Volume de Vendas: Contagem de bilhetes não cancelados
    - Ticket Médio: Receita Total / Volume de Vendas
    - Taxa de Cancelamento: Percentual de bilhetes cancelados
    - Taxa de Ocupação: Bilhetes vendidos / Capacidade do veículo
    
    RELACIONAMENTO PRINCIPAL:
    - fato_bilhetes (vendas) conecta com fato_servicos (operacional) via IdServico
    - Permite análise completa de vendas + dados operacionais
    
    SEGMENTAÇÕES IMPORTANTES:
    - Por empresa/operadora
    - Por canal de venda (Online, Balcão, etc)
    - Por classe de serviço (Econômica, Executiva)
    - Por rota (Origem-Destino)
    - Por período temporal
    """
    return context

def print_business_documentation():
    """
    Função para imprimir documentação otimizada para análise
    """
    print("=" * 80)
    print("DOCUMENTAÇÃO DE NEGÓCIO - SISTEMA DE BILHETES")
    print("VERSÃO OTIMIZADA PARA ANÁLISE IA")
    print("=" * 80)
    
    # Contexto para IA
    print("\n🤖 CONTEXTO PARA AGENTE IA")
    print("-" * 40)
    print(get_business_context_for_agent())
    
    # Guidelines de Análise
    business_info = BilhetesBusinessInfo()
    guidelines = business_info.get_analysis_guidelines()
    
    print("\n📊 DIRETRIZES PARA ANÁLISE")
    print("-" * 40)
    for categoria, regras in guidelines.items():
        print(f"\n🔹 {categoria.upper().replace('_', ' ')}")
        for regra in regras:
            print(f"   • {regra}")
    
    # Templates de Análise
    templates = BilhetesAnalysisTemplates()
    
    print("\n📋 TEMPLATES DE ANÁLISE")
    print("-" * 40)
    
    print("\n💰 ANÁLISES FINANCEIRAS:")
    financial = templates.get_financial_analysis_template()
    for nome, descricao in financial.items():
        print(f"   • {nome}: {descricao}")
    
    print("\n⚙️ ANÁLISES OPERACIONAIS:")
    operational = templates.get_operational_analysis_template()
    for nome, descricao in operational.items():
        print(f"   • {nome}: {descricao}")
    
    print("\n👥 ANÁLISES DE CLIENTE/CANAL:")
    customer = templates.get_customer_analysis_template()
    for nome, descricao in customer.items():
        print(f"   • {nome}: {descricao}")
    
    print("\n" + "=" * 80)
    print("Documentação otimizada para análise gerada em:", datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    print("=" * 80)

def get_data_dictionary() -> Dict[str, Dict[str, str]]:
    """
    Retorna dicionário de dados focado em análise
    """
    table_structure = BilhetesTableStructure()
    
    return {
        "fato_servicos": {col: info["contexto_analise"] for col, info in table_structure.get_servicos_dictionary().items()},
        "fato_bilhetes": {col: info["contexto_analise"] for col, info in table_structure.get_bilhetes_dictionary().items()}
    }

if __name__ == "__main__":
    # Executa a documentação otimizada
    print_business_documentation()
    
    # Exemplo de uso
    print("\n\n🔍 EXEMPLO DE USO:")
    print("-" * 40)
    
    # Context para agente
    context = get_business_context_for_agent()
    print("Contexto carregado para agente IA")
    
    # Dicionário otimizado
    data_dict = get_data_dictionary()
    print(f"Dicionário com contexto analítico carregado para {len(data_dict)} tabelas")