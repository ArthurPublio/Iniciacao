import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# --- Definição de Variáveis (OK) ---
# As variáveis abaixo definem as datas e as colunas de interesse
DATA_INICIO = '2023-07-10'
DATA_FIM = '2023-07-17'
VARIAVEL_TME = 'WIND_SPD_03'
VARIAVEL_ERAS = 'wind_speed_100m'
COLUNA_DATA_ERAS = 'date'        # Nome da coluna de data no arquivo ERAS
COLUNA_DATA_TME = 'TIMESTAMP_LOCAL' # Nome da coluna de data no arquivo TME
# -----------------------------------

# 1. CARREGAR DADOS (Assumindo que esta parte funciona)
file1 = pd.read_parquet(r"E:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora\TMELRA.parquet")
file2 = pd.read_parquet(r"E:\INICIAÇÃO\Pratica\Dados eras5\ErasProximo.parquet")

# 2. PRÉ-PROCESSAMENTO: CONVERTER DATAS
# É crucial que as colunas de data/hora sejam do tipo datetime para fazer o filtro.
file1[COLUNA_DATA_TME] = pd.to_datetime(file1[COLUNA_DATA_TME])
file2[COLUNA_DATA_ERAS] = pd.to_datetime(file2[COLUNA_DATA_ERAS])

# 3. FILTRAGEM DOS DADOS (Janela de Tempo)

# Cria a máscara de filtro (Booleana)
filtro_tme = (file1[COLUNA_DATA_TME] >= DATA_INICIO) & (file1[COLUNA_DATA_TME] <= DATA_FIM)
filtro_eras = (file2[COLUNA_DATA_ERAS] >= DATA_INICIO) & (file2[COLUNA_DATA_ERAS] <= DATA_FIM)

# Aplica o filtro e seleciona APENAS a coluna de interesse
dados_tme_plot = file1.loc[filtro_tme, [COLUNA_DATA_TME, VARIAVEL_TME]]
dados_eras_plot = file2.loc[filtro_eras, [COLUNA_DATA_ERAS, VARIAVEL_ERAS]]

# Opcional: Renomear a coluna de data para fazer o merge e plotar no mesmo eixo X
dados_tme_plot = dados_tme_plot.rename(columns={COLUNA_DATA_TME: 'Data'})
dados_eras_plot = dados_eras_plot.rename(columns={COLUNA_DATA_ERAS: 'Data'})

# 4. PLOTAGEM DOS DADOS

plt.figure(figsize=(15, 7))

# Plot da primeira variável
plt.plot(dados_tme_plot['Data'], dados_tme_plot[VARIAVEL_ERAS5], 
         label=f'TMELRA ({VARIAVEL_TME})', linewidth=2, markersize=3, linestyle='--')

# Plot da segunda variável
plt.plot(dados_eras_plot['Data'], dados_eras_plot[VARIAVEL_ERAS], 
         label=f'ERA5 ({VARIAVEL_ERAS})', linewidth=2, linestyle='--')

# Configuração do Gráfico
plt.title(f'Comparação de Velocidade do Vento: {VARIAVEL_TME} vs {VARIAVEL_ERAS}', fontsize=16)
plt.xlabel('Data/Hora', fontsize=14)
plt.ylabel('Velocidade do Vento (m/s ou unidade correspondente)', fontsize=14)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(fontsize=12)
plt.xticks(rotation=45, ha='right') # Rotaciona labels do eixo X para melhor visualização
plt.tight_layout() # Ajusta o layout para evitar cortes
plt.show()