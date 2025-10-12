import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import correlate
import os

# ----------------------------------------------------------------------------------
# CORREÇÃO 1: Usando pd.read_csv para arquivos .csv
file1_path = r"e:\INICIAÇÃO\Tabelapt2\Media_Anual_wind_speed_100m_2019-01-1.csv"
file2_path = r"e:\INICIAÇÃO\Tabelapt2\Media_Anual_WIND_SPD_03_2019-01-1.csv"

try:
    # CORREÇÃO 2: Adicionando encoding='latin-1' para evitar erro de codificação
    df1 = pd.read_csv(file1_path, encoding='latin-1')
    df2 = pd.read_csv(file2_path, encoding='latin-1')
except FileNotFoundError:
    print("ERRO: Um dos arquivos não foi encontrado no caminho especificado.")
    exit()
except Exception as e:
    print(f"ERRO DE LEITURA CSV: {e}")
    print("Verifique a codificação do seu arquivo. Tente mudar 'latin-1' para 'cp1252' ou ajuste o separador (e.g., sep=';').")
    exit()

# ----------------------------------------------------------------------------------
# CORREÇÃO 3: Filtra para usar APENAS colunas NUMÉRICAS
df1_data = df1.select_dtypes(include=np.number)
df2_data = df2.select_dtypes(include=np.number)

# Se houver apenas uma coluna de dados (por exemplo, a coluna 0, que é o índice) e a
# coluna de dados, vamos tentar usar o índice 1 em diante, caso o filtro acima não funcione bem.
if df1_data.empty:
    print("Aviso: Select_dtypes não encontrou colunas numéricas. Tentando colunas 1 em diante.")
    df1_data = df1.iloc[:, 1:] 
    df2_data = df2.iloc[:, 1:]

cols1 = df1_data.columns
cols2 = df2_data.columns
total_correlations = len(cols1) * len(cols2)
print(f"Calculando {total_correlations} correlações cruzadas entre colunas numéricas...")

# Garante que temos dados para trabalhar
if total_correlations == 0:
    print("ERRO FATAL: Os DataFrames não contêm colunas numéricas válidas para correlação.")
    exit()
    
# ----------------------------------------------------------------------------------
# O restante do código de correlação
# ----------------------------------------------------------------------------------

# Configurar a figura para mostrar uma amostra (3x3 = 9 plots)
n_plots_to_show = 9
n_rows_plot = int(np.ceil(np.sqrt(n_plots_to_show)))
n_cols_plot = int(np.ceil(n_plots_to_show / n_rows_plot))
fig, axes = plt.subplots(n_rows_plot, n_cols_plot, figsize=(18, 18))
axes = axes.flatten() # Achatar para iterar facilmente

plot_counter = 0
results = [] # Para armazenar os lags de correlação máxima

# Calcular e plotar correlação para todos os pares de colunas
for i, col1 in enumerate(cols1):
    for j, col2 in enumerate(cols2):
        # 1. Extrair e padronizar dados (remover a média)
        data1 = df1_data[col1].values
        data2 = df2_data[col2].values

        # Limpeza e alinhamento (simples, assume mesma frequência)
        min_len = min(len(data1), len(data2))
        
        # Centralizar os dados (remover a média)
        x1 = data1[:min_len] - np.mean(data1[:min_len])
        x2 = data2[:min_len] - np.mean(data2[:min_len])

        # 2. Correlação Cruzada
        corr = correlate(x1, x2, mode="full")

        # 3. Normalização (consistente com a abordagem anterior)
        std_prod = np.std(x1) * np.std(x2)
        if std_prod == 0:
             continue

        corr_normalized = corr / (std_prod * min_len)

        # Determinar o eixo de lag
        lags = np.arange(-min_len + 1, min_len)

        # Encontrar o lag com a correlação máxima (em valor absoluto)
        max_corr_idx = np.argmax(np.abs(corr_normalized))
        max_lag = lags[max_corr_idx]
        max_corr_val = corr_normalized[max_corr_idx]
        
        results.append({
            'col1': col1,
            'col2': col2,
            'max_corr': max_corr_val,
            'lag': max_lag
        })

        # 4. Plotar (apenas para os primeiros 9 pares)
        if plot_counter < n_plots_to_show:
            ax = axes[plot_counter]
            ax.plot(lags, corr_normalized)

            # Destacar o lag de correlação máxima
            ax.plot(max_lag, max_corr_val, 'ro') # Ponto vermelho no máximo

            ax.set_title(f"{col1} vs {col2}\nMax Corr({max_lag}): {max_corr_val:.3f}", fontsize=8)
            ax.axvline(0, color='gray', linestyle='--')
            ax.axhline(0, color='gray', linestyle='--')
            ax.set_xlabel("Lag (Unidades de Tempo)", fontsize=7)
            ax.set_ylabel("Correlação Normalizada", fontsize=7)
            ax.tick_params(axis='both', which='major', labelsize=6)

            plot_counter += 1

plt.suptitle(f"Correlação Cruzada para os primeiros {n_plots_to_show} pares", fontsize=16)
plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig("cross_correlation_plots_all_pairs_sample.png")
plt.show() # Habilitado show() para fins de teste local

# Exibir tabela resumida dos resultados
df_results = pd.DataFrame(results)
print("\nResumo das Correlações Máximas (Lag e Valor):")
print(df_results.head(10))