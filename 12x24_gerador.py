import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
import sys
# NOVAS IMPORTAÇÕES PARA AUTOCORRELAÇÃO
from statsmodels.graphics.tsaplots import plot_acf
import statsmodels.api as sm

def carregar_dados(caminho_arquivo: str) -> pd.DataFrame:
    """Carrega o arquivo parquet, define e ordena o índice de data/hora."""
    try:
        df = pd.read_parquet(caminho_arquivo)
        
        # Garante que o índice seja datetime, essencial para as análises
        time_col = next((col for col in df.columns if 'time' in col.lower() or 'date' in col.lower()), None)
        if time_col:
            df[time_col] = pd.to_datetime(df[time_col])
            df = df.set_index(time_col)
        elif not isinstance(df.index, pd.DatetimeIndex):
            raise ValueError("Índice do DataFrame não é do tipo DatetimeIndex.")
            
        # --- LINHA DE CORREÇÃO ADICIONADA ---
        # Ordena o DataFrame pelo índice para garantir que ele seja monotônico (cronológico)
        df = df.sort_index()
        
        print("Dados carregados e ordenados com sucesso. Prévia:")
        print(df.head())
        
        # Opcional: Verificar se o índice agora está ordenado
        if df.index.is_monotonic_increasing:
            print("\nO índice de datas agora está em ordem cronológica (monotônico).")
        
        return df
        
    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho_arquivo}' não foi encontrado.", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Erro de processamento de dados: {e}", file=sys.stderr)
        sys.exit(1)

def preparar_dados(df: pd.DataFrame, data_inicio: str, data_fim: str, coluna_valor: str) -> pd.DataFrame:
    """Prepara os dados para o cálculo do perfil médio anual."""
    print(f"\nFiltrando dados no período de 1 ano: de {data_inicio} a {data_fim}...")
    df_filtrado = df.loc[data_inicio:data_fim].copy()
    if df_filtrado.empty:
        print("Aviso: Nenhum dado encontrado para o intervalo de datas especificado.", file=sys.stderr)
        sys.exit(1)
    df_filtrado['hora'] = df_filtrado.index.hour
    df_filtrado['mes'] = df_filtrado.index.month
    df_proc = df_filtrado[['hora', 'mes', coluna_valor]]
    return df_proc

def calcular_media_horaria(df: pd.DataFrame, coluna_valor: str) -> pd.DataFrame:
    """Calcula a média horária por mês, criando um perfil 12x24."""
    media_horaria = df.groupby(['hora', 'mes'])[coluna_valor].mean().unstack('mes')
    nomes_meses = {1: 'Jan', 2: 'Fev', 3: 'Mar', 4: 'Abr', 5: 'Mai', 6: 'Jun', 7: 'Jul', 8: 'Ago', 9: 'Set', 10: 'Out', 11: 'Nov', 12: 'Dez'}
    media_horaria = media_horaria.rename(columns=nomes_meses)
    return media_horaria

def plotar_media_horaria(media_horaria: pd.DataFrame, coluna_valor: str):
    """Plota o perfil médio diário da velocidade do vento por mês."""
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(14, 8))
    cores = cm.viridis(np.linspace(0, 1, len(media_horaria.columns)))
    media_horaria.plot(ax=ax, color=cores, linewidth=2)
    ax.set_xlabel("Hora do Dia", fontsize=12)
    ax.set_ylabel(f"Média de {coluna_valor.replace('_', ' ').title()} (m/s)", fontsize=12)
    ax.set_title(f"Perfil Médio Horário de {coluna_valor.replace('_', ' ').title()} por Mês", fontsize=16, weight='bold')
    ax.legend(title="Mês", bbox_to_anchor=(1.02, 1), loc='upper left')
    ax.grid(True, which='both', linestyle='--', linewidth=0.5)
    ax.set_xticks(range(0, 24)); ax.set_xlim(0, 23)
    plt.tight_layout(); plt.show()

def salvar_resultados(media_horaria: pd.DataFrame, caminho_saida: str):
    """Salva a tabela de médias horárias em CSV."""
    print("\nMatriz de Correlação entre os Perfis Médios dos Meses:")
    print(media_horaria.corr().round(2))
    try:
        media_horaria.to_csv(caminho_saida)
        print(f"\nResultados salvos com sucesso em: '{caminho_saida}'")
    except Exception as e:
        print(f"\nErro ao salvar o arquivo: {e}", file=sys.stderr)

# --- FUNÇÕES DE AUTOCORRELAÇÃO ---

def plotar_autocorrelacao_periodo(df: pd.DataFrame, coluna_valor: str, data_inicio: str, data_fim: str):
    """
    Calcula e plota a autocorrelação (ACF) da série temporal bruta
    para um intervalo de datas específico.
    """
    print(f"\n--- Analisando Autocorrelação para o período de {data_inicio} a {data_fim} ---")
    
    # Filtra os dados para o período desejado
    serie_temporal = df.loc[data_inicio:data_fim, coluna_valor].copy()
    
    if serie_temporal.empty:
        print(f"Aviso: Nenhum dado encontrado no período de {data_inicio} a {data_fim} para a análise de ACF.")
        return

    # Plota a autocorrelação
    fig, ax = plt.subplots(figsize=(12, 6))
    plot_acf(serie_temporal, ax=ax, lags=min(72, len(serie_temporal) - 1), title=f"Autocorrelação (ACF) de {coluna_valor.replace('_', ' ').title()}\nPeríodo: {data_inicio} a {data_fim}")
    ax.set_xlabel("Lags (horas)")
    ax.set_ylabel("Autocorrelação")
    ax.grid(True)
    plt.tight_layout()
    plt.show()

def plotar_autocorrelacao_perfil_mensal(media_horaria_df: pd.DataFrame, mes_desejado: str):
    """
    Calcula e plota a autocorrelação (ACF) do perfil médio horário 
    ("dia típico") de um mês específico.
    """
    print(f"\n--- Analisando Autocorrelação do Perfil Médio ('Dia Típico') de {mes_desejado} ---")

    if mes_desejado not in media_horaria_df.columns:
        print(f"Erro: Mês '{mes_desejado}' não encontrado na tabela de médias. Meses disponíveis: {list(media_horaria_df.columns)}")
        return

    # Seleciona o perfil médio do mês (série de 24h)
    perfil_mensal = media_horaria_df[mes_desejado]
    
    # Plota a autocorrelação
    fig, ax = plt.subplots(figsize=(12, 6))
    # Para uma série de 24 pontos, mostramos todos os lags possíveis
    plot_acf(perfil_mensal, ax=ax, lags=len(perfil_mensal)-1, title=f"Autocorrelação (ACF) do Perfil Horário Médio - {mes_desejado}")
    ax.set_xlabel("Lags (horas)")
    ax.set_ylabel("Autocorrelação")
    ax.grid(True)
    plt.tight_layout()
    plt.show()

# --- NOVA FUNÇÃO DE ANÁLISE TEMPORAL (3 DIAS) ---

def plotar_serie_temporal_periodo(df: pd.DataFrame, coluna_valor: str, data_inicio: str, data_fim: str):
    """
    Plota a série temporal bruta para um intervalo de datas específico
    para visualizar a evolução dos dados.
    """
    print(f"\n--- Analisando Série Temporal Bruta para o período de {data_inicio} a {data_fim} ---")

    # Filtra os dados para o período desejado
    serie_temporal = df.loc[data_inicio:data_fim, coluna_valor].copy()

    if serie_temporal.empty:
        print(f"Aviso: Nenhum dado encontrado no período de {data_inicio} a {data_fim} para a análise temporal.")
        return

    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(14, 6))
    
    serie_temporal.plot(ax=ax, linewidth=1.5, color='darkblue', marker='o', markersize=3, linestyle='-')
    
    ax.set_xlabel("Data e Hora", fontsize=12)
    ax.set_ylabel(f"{coluna_valor.replace('_', ' ').title()} (m/s)", fontsize=12)
    ax.set_title(f"Série Temporal de {coluna_valor.replace('_', ' ').title()}\nPeríodo: {data_inicio} a {data_fim}", 
                 fontsize=16, weight='bold')
    
    # Formatação do eixo X para melhor visualização em curtos períodos
    ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d/%m %Hh'))
    ax.tick_params(axis='x', rotation=45)
    
    ax.grid(True, which='both', linestyle='--', linewidth=0.5)
    plt.tight_layout()
    plt.show()

def main():
    """Função principal para orquestrar todas as análises."""
    # --- 1. CONFIGURAÇÕES GERAIS ---
    caminho_arquivo = r"Pratica\Parqueturbina\DadosPorHora\TMELRA.parquet"
    # ATENÇÃO: Verifique o nome exato da coluna com os dados de vento
    coluna_dados_vento = 'WIND_SPD_03' 
    
    # --- 2. CONFIGURAÇÃO PARA ANÁLISE DO PERFIL ANUAL ---
    # Defina a data de início para a análise de 1 ano
    data_inicio_perfil_anual = "2019-01-01" # Ajustado para ter o formato completo (YYYY-MM-DD)

    # --- 3. CARREGAMENTO DOS DADOS ---
    df_inicial = carregar_dados(caminho_arquivo)

    # --- 4. ANÁLISE DE PERFIL MÉDIO ANUAL ---
    data_inicio_dt = pd.to_datetime(data_inicio_perfil_anual)
    # Calcula a data de fim como um dia antes do início do ano seguinte
    data_fim_dt = data_inicio_dt + pd.DateOffset(years=1) - pd.Timedelta(hours=1) 
    data_fim_str = data_fim_dt.strftime('%Y-%m-%d %H:%M:%S') # Formato mais preciso
    caminho_saida = rf"D:\INICIAÇÃO\Tabelapt2\Media_Anual_{coluna_dados_vento}_{data_inicio_perfil_anual}.csv"
    
    df_processado = preparar_dados(df_inicial, data_inicio_perfil_anual, data_fim_str, coluna_dados_vento)
    media_horaria = calcular_media_horaria(df_processado, coluna_dados_vento)
    
    print("\nTabela de Média Horária (hora × mês):")
    print(media_horaria.round(2))
    
    plotar_media_horaria(media_horaria, coluna_dados_vento)
    salvar_resultados(media_horaria, caminho_saida)
    
    # --- 5. ANÁLISE DE AUTOCORRELAÇÃO E TEMPORAL ---
    print("\n" + "="*50)
    print("INICIANDO ANÁLISES DE AUTOCORRELAÇÃO E TEMPORAL")
    print("="*50)

    # Exemplo 1: Autocorrelação de uma semana específica (série bruta)
    plotar_autocorrelacao_periodo(
        df=df_inicial,
        coluna_valor=coluna_dados_vento,
        data_inicio="2023-07-10",
        data_fim="2023-07-17"
    )

    # Exemplo 2: Autocorrelação do perfil médio ("dia típico") de Janeiro
    plotar_autocorrelacao_perfil_mensal(
        media_horaria_df=media_horaria,
        mes_desejado='Jan'
    )
    
    # Exemplo 3: Autocorrelação do perfil médio ("dia típico") de Julho
    plotar_autocorrelacao_perfil_mensal(
        media_horaria_df=media_horaria,
        mes_desejado='Jul'
    )
    
    # --- NOVO: ANÁLISE TEMPORAL DE 3 DIAS ---
    data_inicio_3dias = "2023-07-10"
    # Calcula a data de fim para 3 dias (do início do dia 10 ao final do dia 12)
    data_fim_3dias_dt = pd.to_datetime(data_inicio_3dias) + pd.Timedelta(days=3) - pd.Timedelta(hours=1)
    data_fim_3dias_str = data_fim_3dias_dt.strftime('%Y-%m-%d %H:%M:%S')
    
    plotar_serie_temporal_periodo(
        df=df_inicial,
        coluna_valor=coluna_dados_vento,
        data_inicio=data_inicio_3dias,
        data_fim=data_fim_3dias_str
    )


if __name__ == "__main__":
    main()