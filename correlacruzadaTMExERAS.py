import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from statsmodels.tsa.stattools import ccf
import warnings
warnings.filterwarnings('ignore')

def carregar_serie_horaria(
    caminho_arquivo: str,
    nome_variavel: str = None,
    coluna_data: str = None
) -> pd.Series:
    """
    Carrega série temporal com tratamento de timezone.
    """
    try:
        df = pd.read_parquet(caminho_arquivo)
        print(f"\n✓ Arquivo: {caminho_arquivo.split('/')[-1]}")
        print(f"  Colunas disponíveis: {list(df.columns)}")
        
        # Para TMELRA (já tem índice datetime)
        if 'TIMESTAMP_LOCAL' in df.index.names or df.index.name == 'TIMESTAMP_LOCAL':
            print("  → TMELRA detectado (índice datetime)")
            serie = df[nome_variavel] if nome_variavel else df.iloc[:, 0]
        
        # Para ERA5 (tem coluna 'date' com timezone)
        elif 'date' in df.columns:
            print("  → ERA5 detectado (coluna date com timezone)")
            # Remove timezone para compatibilidade
            df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None)
            df = df.set_index('date')
            serie = df[nome_variavel] if nome_variavel else df.iloc[:, 0]
        
        else:
            # Caso geral
            if coluna_data:
                df[coluna_data] = pd.to_datetime(df[coluna_data])
                # Remove timezone se existir
                if hasattr(df[coluna_data].dtype, 'tz'):
                    df[coluna_data] = df[coluna_data].dt.tz_localize(None)
                df = df.set_index(coluna_data)
                serie = df[nome_variavel] if nome_variavel else df.iloc[:, 0]
            else:
                serie = df.iloc[:, 0]  # Primeira coluna
        
        serie = serie.sort_index().dropna()
        print(f"  Período: {serie.index.min()} a {serie.index.max()}")
        print(f"  Pontos: {len(serie)}")
        print(f"  Variável: {serie.name}")
        
        return serie
        
    except Exception as e:
        print(f"  ✗ Erro: {e}")
        return None

def plotar_correlacao_cruzada_horaria(
    serie1: pd.Series,
    serie2: pd.Series,
    nome1: str,
    nome2: str,
    data_inicio: str,
    data_fim: str,
    max_lags: int = 48
):
    """Plota correlação cruzada entre duas séries horárias em um período específico."""
    print(f"\n--- Correlação Cruzada: {nome1} vs {nome2} ---")
    print(f"Período selecionado: {data_inicio} a {data_fim}")
    
    # Filtra as séries pelo período escolhido
    try:
        serie1_periodo = serie1.loc[data_inicio:data_fim]
        serie2_periodo = serie2.loc[data_inicio:data_fim]
    except Exception as e:
        print(f"Erro ao filtrar período: {e}")
        return
    
    print(f"Pontos no período - {nome1}: {len(serie1_periodo)}")
    print(f"Pontos no período - {nome2}: {len(serie2_periodo)}")
    
    if len(serie1_periodo) == 0 or len(serie2_periodo) == 0:
        print("✗ Nenhum dado encontrado no período selecionado!")
        return
    
    # Encontra datas comuns no período
    idx_comum = serie1_periodo.index.intersection(serie2_periodo.index)
    print(f"Datas comuns no período: {len(idx_comum)}")
    
    if len(idx_comum) < max_lags:
        print(f"✗ Poucos dados comuns para análise (mínimo {max_lags} pontos)")
        return
    
    serie1_common = serie1_periodo.loc[idx_comum]
    serie2_common = serie2_periodo.loc[idx_comum]
    
    # Calcula CCF
    ccf_values = ccf(serie1_common, serie2_common, adjusted=False)
    lags = np.arange(-max_lags, max_lags + 1)
    ccf_symmetric = np.concatenate([
        ccf_values[:max_lags][::-1],
        [ccf_values[0]],
        ccf_values[1:max_lags + 1]
    ])
    
    # Plot
    fig, ax = plt.subplots(figsize=(14, 7))
    
    for lag, corr_val in zip(lags, ccf_symmetric):
        ax.plot([lag, lag], [0, corr_val], color='blue', linewidth=2, alpha=0.7)
        ax.scatter(lag, corr_val, color='blue', s=50, alpha=0.8, edgecolors='white')
    
    ax.axhline(0, color='black', linewidth=1)
    
    N = len(serie1_common)
    limite = 2 / np.sqrt(N)
    ax.axhline(limite, color='red', linestyle='--', linewidth=1.5, 
               label=f'Limite 95% (±{limite:.3f})')
    ax.axhline(-limite, color='red', linestyle='--', linewidth=1.5)
    
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.set_xlim(-max_lags-0.5, max_lags+0.5)
    ax.set_ylim(-1.1, 1.1)
    ax.set_xlabel("Lag (Horas)", fontsize=12, weight='bold')
    ax.set_ylabel("Correlação Cruzada", fontsize=12, weight='bold')
    
    # Título com informações do período
    titulo = f"Correlação Cruzada ({max_lags} horas)\n{nome1} vs {nome2}\n{data_inicio} a {data_fim}"
    ax.set_title(titulo, fontsize=14, weight='bold', pad=20)
    
    ax.set_xticks(np.arange(-max_lags, max_lags + 1, 6))  # Ticks a cada 6 horas
    ax.legend()
    
    # Adiciona informações no gráfico
    info_text = f"Período: {data_inicio} a {data_fim}\nTotal de pontos: {len(idx_comum)}"
    ax.text(0.02, 0.98, info_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.tight_layout()
    plt.show()
    
    # Resultados
    max_idx = np.argmax(np.abs(ccf_symmetric))
    lag_otimo = lags[max_idx]
    corr_otima = ccf_symmetric[max_idx]
    
    print(f"\n--- RESULTADO ---")
    print(f"Lag de máxima correlação: {lag_otimo} horas")
    print(f"Valor da correlação: {corr_otima:.4f}")
    
    if lag_otimo < 0:
        print(f"→ {nome2} está {abs(lag_otimo)} horas ATRÁS de {nome1}")
    elif lag_otimo > 0:
        print(f"→ {nome2} está {lag_otimo} horas À FRENTE de {nome1}")
    else:
        print(f"→ As séries estão sincronizadas")

def mostrar_periodos_disponiveis(serie1, serie2):
    """Mostra os períodos disponíveis para escolha."""
    print(f"\n=== PERÍODOS DISPONÍVEIS ===")
    print(f"Série 1 ({serie1.name}): {serie1.index.min()} a {serie1.index.max()}")
    print(f"Série 2 ({serie2.name}): {serie2.index.min()} a {serie2.index.max()}")
    
    # Período comum
    inicio_comum = max(serie1.index.min(), serie2.index.min())
    fim_comum = min(serie1.index.max(), serie2.index.max())
    print(f"\nPeríodo comum: {inicio_comum} a {fim_comum}")
    
    # Sugere alguns períodos interessantes
    print(f"\nSugestões de períodos:")
    
    # Últimos 30 dias
    fim_30d = fim_comum
    inicio_30d = fim_30d - pd.Timedelta(days=30)
    if inicio_30d >= inicio_comum:
        print(f"  - Últimos 30 dias: {inicio_30d.strftime('%Y-%m-%d')} a {fim_30d.strftime('%Y-%m-%d')}")
    
    # Primeiro mês completo
    inicio_1mes = inicio_comum
    fim_1mes = inicio_1mes + pd.Timedelta(days=30)
    if fim_1mes <= fim_comum:
        print(f"  - Primeiro mês: {inicio_1mes.strftime('%Y-%m-%d')} a {fim_1mes.strftime('%Y-%m-%d')}")
    
    # Mês específico (ex: Janeiro 2023)
    try:
        mes_janeiro = pd.Timestamp('2023-01-01')
        if inicio_comum <= mes_janeiro <= fim_comum:
            print(f"  - Janeiro 2023: 2023-01-01 a 2023-01-31")
    except:
        pass

def main():
    # Carrega as séries
    serie1 = carregar_serie_horaria(
        caminho_arquivo=r"D:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora\TMELRA.parquet",
        nome_variavel="WIND_SPD_03"
    )
    
    serie2 = carregar_serie_horaria(
        caminho_arquivo=r"D:\INICIAÇÃO\Pratica\Dados eras5\ErasProximo.parquet", 
        nome_variavel="wind_speed_100m"
    )
    
    if serie1 is None or serie2 is None:
        print("Erro: Não foi possível carregar as séries.")
        return
    
    # Mostra períodos disponíveis
    mostrar_periodos_disponiveis(serie1, serie2)
    
    # CONFIGURAÇÃO DO PERÍODO (ALTERE AQUI!)
    print(f"\n=== CONFIGURAÇÃO DO PERÍODO ===")
    
    # ESCOLHA O PERÍODO QUE VOCÊ QUER ANALISAR:
    data_inicio = "2023-07-10"   # ALTERE: Data de início (formato: YYYY-MM-DD)
    data_fim = "2023-07-12"      # ALTERE: Data de fim (formato: YYYY-MM-DD)
    
    # Número de lags (sempre 48 horas)
    max_lags = 48
    
    print(f"Período selecionado: {data_inicio} a {data_fim}")
    print(f"Lags analisados: {max_lags} horas (±{max_lags} horas)")
    
    # Executa a correlação cruzada
    plotar_correlacao_cruzada_horaria(
        serie1=serie1,
        serie2=serie2,
        nome1="TMELRA",
        nome2="ERA5",
        data_inicio=data_inicio,
        data_fim=data_fim,
        max_lags=max_lags
    )

if __name__ == "__main__":
    main()