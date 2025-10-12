import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import correlate
import os

# Caminho base dos arquivos
base_path = r"E:\INICIAÇÃO\Tabela"

# Carregar todos os arquivos LRA_03_01 até LRA_03_10
arquivos = [os.path.join(base_path, f"Média_12x24_LRA_03_{str(i).zfill(2)}.csv") for i in range(1, 11)]

# Lista para armazenar DataFrames
dfs = [pd.read_csv(arq) for arq in arquivos]

# Criar matriz de correlação (10 x 10)
n = len(dfs)
matriz_corr = np.zeros((n, n))

# Calcular correlação normalizada entre todos os pares
for i in range(n):
    for j in range(n):
        df1 = dfs[i].iloc[:, 1:].values.flatten()  # ignora primeira coluna (índice/hora)
        df2 = dfs[j].iloc[:, 1:].values.flatten()

        # Correlação cruzada
        corr = correlate(df1 - np.mean(df1), df2 - np.mean(df2), mode="full")
        corr /= (np.std(df1) * np.std(df2) * len(df1))  # normalização

        # Pega o valor máximo da correlação como índice representativo
        matriz_corr[i, j] = np.max(corr)

# Criar DataFrame da matriz
df_corr_matrix = pd.DataFrame(
    matriz_corr,
    index=[f"LRA_03_{str(i).zfill(2)}" for i in range(1, 11)],
    columns=[f"LRA_03_{str(i).zfill(2)}" for i in range(1, 11)]
)

print("\nMatriz de Correlação Normalizada:")
print(df_corr_matrix)

# --------- Plotar como tabela gráfica ---------
fig, ax = plt.subplots(figsize=(10, 8))
cax = ax.matshow(df_corr_matrix, cmap="YlOrBr")  # 🔴 tons de vermelho

# Adicionar rótulos
ax.set_xticks(range(n))
ax.set_yticks(range(n))
ax.set_xticklabels(df_corr_matrix.columns, rotation=45, ha="left")
ax.set_yticklabels(df_corr_matrix.index)

# Adicionar valores dentro da matriz (com mais precisão)
for i in range(n):
    for j in range(n):
        ax.text(j, i, f"{df_corr_matrix.iloc[i, j]:.4f}",
                ha="center", va="center", 
                color="black")  # sempre preto p/ contraste no vermelho

# Remover barra de cores
cax.axes.get_images()[0].colorbar = None  

plt.title("Matriz de Correlação Normalizada(LRA_03_01 a LRA_03_10)", pad=20)
plt.tight_layout()
plt.show()
a aa a a a a a a zzzzzzzzzzbbbbbbbbbbbcccccxxxxAAXCVA    a a a a a a a a a a a aa a a a a a  aa a  