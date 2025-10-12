import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
import sys
from statsmodels.tsa.stattools import ccf

# ======================================================================
# FUNÇÃO PRINCIPAL
# ======================================================================

def plotar_correlacao_cruzada_perfis_mensais(
    media_horaria_df1: pd.DataFrame, 
    media_horaria_df2: pd.DataFrame,
    nome1: str,
    nome2: str,
    max_lags: int = 12
):
    """
    Calcula e plota a Correlação Cruzada (CCF) entre o perfil horário médio de 
    dois DataFrames (media_horaria_df) para todos os 12 meses, em 12 subplots.
    
    Args:
        media_horaria_df1 (pd.DataFrame): Tabela 24x12 do primeiro perfil médio (X).
        media_horaria_df2 (pd.DataFrame): Tabela 24x12 do segundo perfil médio (Y).
        nome1 (str): Nome descritivo para o primeiro conjunto de dados (X).
        nome2 (str): Nome descritivo para o segundo conjunto de dados (Y).
        max_lags (int): Número máximo de lags a plotar (máximo de 23, 12 é comum).
    """
    print(f"\n--- Analisando Correlação Cruzada dos Perfis Médios: {nome1} vs {nome2} ---")
    
    # Identifica os meses em comum
    meses_validos = list(set(media_horaria_df1.columns) & set(media_horaria_df2.columns))
    
    # Garante a ordem Jan, Fev, Mar, etc.
    ordem_meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    meses_plot = [m for m in ordem_meses if m in meses_validos]
    
    if not meses_plot:
        print("Erro: Não há meses em comum para comparação nos dois perfis médios.")
        return

    # Cria a figura com 12 subplots (3 linhas x 4 colunas)
    fig, axes = plt.subplots(3, 4, figsize=(20, 14), sharex=True, sharey=True)
    axes = axes.flatten()

    for i, mes in enumerate(meses_plot):
        # Séries temporais de 24 horas (dia típico) para o mês
        perfil1 = media_horaria_df1[mes].values
        perfil2 = media_horaria_df2[mes].values
        
        # Remove valores NaN se existirem
        perfil1 = np.nan_to_num(perfil1, nan=0.0)
        perfil2 = np.nan_to_num(perfil2, nan=0.0)
        
        # Verifica se as séries têm variância suficiente
        if np.std(perfil1) == 0 or np.std(perfil2) == 0:
            print(f"Aviso: Série com variância zero no mês {mes}. Pulando...")
            axes[i].text(0.5, 0.5, f"Dados\nconstantes\nem {mes}", 
                        ha='center', va='center', transform=axes[i].transAxes)
            axes[i].set_title(f"Mês: {mes}", fontsize=12, weight='bold')
            continue
        
        # --- Cálculo do CCF usando statsmodels ---
        # Calcula CCF para lags positivos e negativos
        ccf_vals = []
        
        # Lags negativos (Y lidera X)
        for lag in range(-max_lags, 0):
            if lag < 0:
                # Para lag negativo: compara X[t] com Y[t+lag]
                x_temp = perfil1[-lag:]
                y_temp = perfil2[:lag] if lag != 0 else perfil2
                if len(x_temp) > 1 and len(y_temp) > 1:  # Precisa de pelo menos 2 pontos
                    correlation = np.corrcoef(x_temp, y_temp)[0, 1]
                    ccf_vals.append(correlation if not np.isnan(correlation) else 0)
                else:
                    ccf_vals.append(0)
        
        # Lag zero
        correlation = np.corrcoef(perfil1, perfil2)[0, 1]
        ccf_vals.append(correlation if not np.isnan(correlation) else 0)
        
        # Lags positivos (X lidera Y)
        for lag in range(1, max_lags + 1):
            if lag > 0:
                # Para lag positivo: compara X[t] com Y[t-lag]
                x_temp = perfil1[:-lag] if lag != 0 else perfil1
                y_temp = perfil2[lag:]
                if len(x_temp) > 1 and len(y_temp) > 1:  # Precisa de pelo menos 2 pontos
                    correlation = np.corrcoef(x_temp, y_temp)[0, 1]
                    ccf_vals.append(correlation if not np.isnan(correlation) else 0)
                else:
                    ccf_vals.append(0)
        
        lags_full = np.arange(-max_lags, max_lags + 1)
        ccf_full = np.array(ccf_vals)
        
        ax = axes[i]
        cor = cm.tab10(i / 12)  # Cor baseada no mês
        
        # ESTILO ACF: Linhas verticais com pontos
        for lag_idx, (lag, corr_val) in enumerate(zip(lags_full, ccf_full)):
            # Linha vertical da base até o valor de correlação
            ax.plot([lag, lag], [0, corr_val], color=cor, linewidth=2.5, alpha=0.8)
            
            # Ponto no topo da linha
            ax.scatter(lag, corr_val, color=cor, s=80, alpha=0.9, edgecolors='white', linewidth=1.5, zorder=5)
        
        ax.set_title(f"Mês: {mes}", fontsize=13, weight='bold', pad=15)
        ax.axhline(0, color='black', linestyle='-', linewidth=1)
        
        # Define os limites de significância
        N = len(perfil1)
        limite = 2 / np.sqrt(N)
        ax.axhline(limite, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='Limite 95%')
        ax.axhline(-limite, color='red', linestyle='--', linewidth=1.5, alpha=0.7)
        
        # Grade estilo ACF
        ax.grid(True, which='both', linestyle=':', linewidth=0.7, alpha=0.6)
        ax.set_xlim(-max_lags-0.5, max_lags+0.5)
        ax.set_ylim(-1.1, 1.1)
        
        # Configurações dos eixos no estilo ACF
        ax.set_xticks(np.arange(-max_lags, max_lags + 1, 2))
        ax.set_yticks([-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0])
        
        # Background mais claro
        ax.set_facecolor('#f8f9fa')

    # Configurações globais para toda a figura
    for i in range(len(meses_plot), len(axes)):
        axes[i].set_visible(False)  # Esconde subplots não utilizados
    
    # Adiciona labels globais
    fig.text(0.5, 0.02, "Lag (Horas) - Deslocamento de Y", ha='center', fontsize=14, weight='bold')
    fig.text(0.04, 0.5, "Correlação Cruzada", va='center', rotation='vertical', fontsize=14, weight='bold')
    
    # Título principal
    fig.suptitle(f"Correlação Cruzada (CCF) - {nome1} vs {nome2}", 
                 fontsize=18, weight='bold', y=0.98)
    
    # Subtítulo
    fig.text(0.5, 0.94, "Estilo ACF - Linhas verticais com pontos", 
             ha='center', fontsize=12, style='italic', alpha=0.8)
    
    plt.tight_layout(rect=[0.04, 0.04, 0.96, 0.94])
    plt.show()

    # ======================================================================
    # FUNÇÃO ADICIONAL: Plot individual para um mês específico (estilo mais limpo)
    # ======================================================================

def plotar_ccf_mes_especifico(
    media_horaria_df1: pd.DataFrame, 
    media_horaria_df2: pd.DataFrame,
    nome1: str,
    nome2: str,
    mes: str,
    max_lags: int = 12
):
    """
    Plota a CCF para um mês específico no estilo ACF clássico.
    """
    if mes not in media_horaria_df1.columns or mes not in media_horaria_df2.columns:
        print(f"Erro: Mês {mes} não encontrado nos dados.")
        return
    
    perfil1 = media_horaria_df1[mes].values
    perfil2 = media_horaria_df2[mes].values
    
    # Remove valores NaN
    perfil1 = np.nan_to_num(perfil1, nan=0.0)
    perfil2 = np.nan_to_num(perfil2, nan=0.0)
    
    # Cálculo da CCF
    ccf_vals = []
    for lag in range(-max_lags, 0):
        x_temp = perfil1[-lag:]
        y_temp = perfil2[:lag] if lag != 0 else perfil2
        if len(x_temp) > 1 and len(y_temp) > 1:
            correlation = np.corrcoef(x_temp, y_temp)[0, 1]
            ccf_vals.append(correlation if not np.isnan(correlation) else 0)
        else:
            ccf_vals.append(0)
    
    correlation = np.corrcoef(perfil1, perfil2)[0, 1]
    ccf_vals.append(correlation if not np.isnan(correlation) else 0)
    
    for lag in range(1, max_lags + 1):
        x_temp = perfil1[:-lag] if lag != 0 else perfil1
        y_temp = perfil2[lag:]
        if len(x_temp) > 1 and len(y_temp) > 1:
            correlation = np.corrcoef(x_temp, y_temp)[0, 1]
            ccf_vals.append(correlation if not np.isnan(correlation) else 0)
        else:
            ccf_vals.append(0)
    
    lags_full = np.arange(-max_lags, max_lags + 1)
    ccf_full = np.array(ccf_vals)
    
    # Plot individual no estilo ACF
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Estilo ACF clássico
    for lag_idx, (lag, corr_val) in enumerate(zip(lags_full, ccf_full)):
        # Linha vertical
        ax.plot([lag, lag], [0, corr_val], color='blue', linewidth=3, alpha=0.8)
        # Ponto no topo
        ax.scatter(lag, corr_val, color='blue', s=100, alpha=0.9, edgecolors='white', linewidth=2, zorder=5)
    
    ax.axhline(0, color='black', linestyle='-', linewidth=1)
    
    # Limites de significância
    N = len(perfil1)
    limite = 2 / np.sqrt(N)
    ax.axhline(limite, color='red', linestyle='--', linewidth=2, alpha=0.8, label=f'Limite 95% (±{limite:.3f})')
    ax.axhline(-limite, color='red', linestyle='--', linewidth=2, alpha=0.8)
    
    # Configurações do gráfico
    ax.grid(True, which='both', linestyle=':', linewidth=0.8, alpha=0.6)
    ax.set_xlim(-max_lags-0.5, max_lags+0.5)
    ax.set_ylim(-1.1, 1.1)
    
    ax.set_xlabel("Lag (Horas) - Deslocamento de Y", fontsize=12, weight='bold')
    ax.set_ylabel("Correlação Cruzada", fontsize=12, weight='bold')
    ax.set_title(f"Correlação Cruzada (CCF) - {nome1} vs {nome2} - Mês: {mes}", 
                 fontsize=14, weight='bold', pad=20)
    
    ax.set_xticks(np.arange(-max_lags, max_lags + 1, 2))
    ax.set_yticks([-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0])
    
    ax.legend(loc='upper right')
    ax.set_facecolor('#f8f9fa')
    
    plt.tight_layout()
    plt.show()

# ======================================================================
# FUNÇÃO DE CARREGAMENTO MELHORADA
# ======================================================================

def carregar_tabela_12x24(caminho_arquivo: str) -> pd.DataFrame:
    """
    Carrega uma tabela de perfil médio 24x12 com tratamento robusto de erros.
    """
    try:
        # Tenta carregar o arquivo CSV
        df = pd.read_csv(caminho_arquivo, index_col=0)
        
        print(f"\nArquivo carregado: '{caminho_arquivo.split('/')[-1]}'")
        print(f"Forma da tabela: {df.shape}")
        print(f"Colunas: {list(df.columns)}")
        print(f"Índice: {list(df.index)}")
        
        # Verifica se o índice representa horas (0-23)
        if df.shape[0] != 24:
            print(f"Aviso: A tabela tem {df.shape[0]} linhas, esperava 24 (horas 0-23)")
        
        # Tenta mapear para meses padrão se necessário
        meses_padrao = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
        
        # Verifica se as colunas correspondem aos meses
        colunas_atuais = list(df.columns)
        if not all(m in colunas_atuais for m in meses_padrao):
            print("Aviso: Colunas não correspondem exatamente aos meses padrão.")
            # Tenta mapear numericamente se houver 12 colunas
            if len(colunas_atuais) == 12:
                df.columns = meses_padrao
                print("Colunas renomeadas para meses padrão.")
        
        return df
    
    except FileNotFoundError:
        print(f"\nERRO: O arquivo '{caminho_arquivo}' não foi encontrado.")
        return None
    except Exception as e:
        print(f"\nERRO ao carregar o perfil: {e}")
        return None

# ======================================================================
# SEÇÃO DE USO (main)
# ======================================================================

def main():
    """Configura os caminhos e executa a Correlação Cruzada de Perfis."""

    # ------------------------------------------------------------------
    # 1. CONFIGURAÇÃO DE ENTRADA (MUDE AQUI!)
    # ------------------------------------------------------------------
    
    # Caminho do primeiro arquivo CSV que contém o perfil médio 24x12
    caminho_tabela_1 = r"D:\INICIAÇÃO\Tabelapt2\Media_Anual_wind_speed_100m_2019-01-01.csv"
    nome_dados_1 = "Sensor de Vento"
    
    # Caminho do segundo arquivo CSV que contém o perfil médio 24x12
    caminho_tabela_2 = r"D:\INICIAÇÃO\Tabelapt2\Media_Anual_WIND_SPD_03_2019-01-01.csv" 
    nome_dados_2 = "Modelo ERA5"
    
    # ------------------------------------------------------------------
    
    # 2. Carrega as tabelas
    print("Carregando tabelas...")
    df_perfil_1 = carregar_tabela_12x24(caminho_tabela_1)
    df_perfil_2 = carregar_tabela_12x24(caminho_tabela_2)
    
    if df_perfil_1 is None or df_perfil_2 is None:
        print("\nNão foi possível carregar uma ou ambas as tabelas.")
        print("Verifique os caminhos e o formato dos arquivos.")
        
        # Cria dados de exemplo apenas para demonstração
        print("\nCriando dados de exemplo para demonstração...")
        horas = np.arange(24)
        base_pattern = np.sin(2 * np.pi * horas / 24) * 5 + 10
        
        df_perfil_1 = pd.DataFrame()
        df_perfil_2 = pd.DataFrame()
        
        meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
        
        for mes in meses:
            # Adiciona alguma variação sazonal
            seasonal_var = np.random.normal(0, 1, 24)
            df_perfil_1[mes] = base_pattern + seasonal_var
            # Cria perfil 2 com um atraso de 2 horas e ruído
            df_perfil_2[mes] = np.roll(base_pattern, -2) + seasonal_var * 0.8 + np.random.normal(0, 0.5, 24)
        
        nome_dados_1 = "Perfil Simulado A"
        nome_dados_2 = "Perfil Simulado B (Atrasado 2h)"
        print("Dados de exemplo criados com sucesso.")

    # 3. Executa a Correlação Cruzada para todos os meses
    plotar_correlacao_cruzada_perfis_mensais(
        media_horaria_df1=df_perfil_1,
        media_horaria_df2=df_perfil_2,
        nome1=nome_dados_1,
        nome2=nome_dados_2,
        max_lags=6
    )
    
    # 4. Opcional: Plot individual para um mês específico
    # plotar_ccf_mes_especifico(
    #     media_horaria_df1=df_perfil_1,
    #     media_horaria_df2=df_perfil_2,
    #     nome1=nome_dados_1,
    #     nome2=nome_dados_2,
    #     mes='Jan',
    #     max_lags=6
    # )
    print(pd.read_csv(caminho_tabela_1))
    print(pd.read_csv(caminho_tabela_2))

if __name__ == "__main__":
    main()