import pandas as pd
import pyarrow.parquet as pq
import sys
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_squared_error
#from statsmodels.tsa.stattools import *
#from statsmodels.graphics.tsaplots import plot_acf
import seaborn as sns
from scipy.signal import correlate  
def GMTTRANSFER(nometempo:str, nomedoarquivo:str,quantidadehoras:int):
    df=pd.read_parquet(nomedoarquivo)
    ColunaDesejada=df[nometempo]
    df[f'TIMESTAMP_AJUSTADO {quantidadehoras}']=ColunaDesejada+pd.Timedelta(hours=quantidadehoras)
    df[f'TIMESTAMP_AJUSTADO {quantidadehoras}']=df[f'TIMESTAMP_AJUSTADO {quantidadehoras}'].dt.tz_localize(None)
    print(df.head(48))
    df.to_parquet(nomedoarquivo, index=False)
    print(f"\nDataFrame modificado salvo em: {nomedoarquivo}")
def PlotUnicoTemporal(arquivo:str, ColunaTempo:str , ColunaDesejada:str , data_inicio:pd.Timestamp , data_final:pd.Timestamp):
    df=pd.read_parquet(arquivo)
    mascara = (df[ColunaTempo] >= data_inicio) & (df[ColunaTempo] <= data_final)
    intervalo=df[ColunaTempo][mascara]
    variavel_plot=df[ColunaDesejada][mascara]
    plt.figure(figsize=(12, 6))
    plt.plot(intervalo, variavel_plot, color='#1A2B81', marker='.', markersize=4, linestyle='-')
    plt.title(f'Série Temporal de WIND_SPD_03\n Periodo:datainicio={data_inicio} datafinal={data_final}""', fontsize=14, pad=20)
    plt.xlabel('Data e Hora', fontsize=12)
    plt.ylabel('Wind Speed 100M (m/s)', fontsize=12)
    plt.grid(True, linestyle=':', alpha=0.7, color='lightgray')
    plt.tick_params(axis='x', rotation=45)
    plt.yticks(np.arange(0, variavel_plot.max() + 1, 1))
    plt.margins(x=0.01) # Reduz o espaço em branco nas laterais do gráfico
    plt.tight_layout() # Ajusta o layout para evitar sobreposição
    plt.show()

def PlotDuploTemporal(arquivo:str , arquivo2:str, ColunaTempoarq1:str , ColunaTempoarq2:str , ColunaDesejadaarq1:str, ColunaDesejadarq2:str, data_inicio:pd.Timestamp, data_final:pd.Timestamp):
    df_arq1=pd.read_parquet(arquivo)
    df_arq2=pd.read_parquet(arquivo2)
    mascara1=(df_arq1[ColunaTempoarq1] >= data_inicio) & (df_arq1[ColunaTempoarq1] <= data_final)
    mascara2=(df_arq2[ColunaTempoarq2] >= data_inicio) & (df_arq2[ColunaTempoarq2] <= data_final)
    print("Arquivo1 min:", df_arq1[ColunaTempoarq1].min())
    print("Arquivo1 max:", df_arq1[ColunaTempoarq1].max())
    print("Arquivo2 min:", df_arq2[ColunaTempoarq2].min())
    print("Arquivo2 max:", df_arq2[ColunaTempoarq2].max())
    VariavelPlot1=df_arq1[ColunaDesejadaarq1][mascara1]
    VariavelPlot2=df_arq2[ColunaDesejadarq2][mascara2]
    intervalo=df_arq1[ColunaTempoarq1][mascara1]
    print(VariavelPlot1)
    print(VariavelPlot2)
    plt.figure(figsize=(12, 6))
    plt.plot(intervalo, VariavelPlot1, color='#1A2B81', marker='.', markersize=4, linestyle='-')
    plt.plot(intervalo, VariavelPlot2, color="#FF1500", marker='.', markersize=4, linestyle='-')
    plt.title(f'Série Temporal TME & ERAS5 \n Periodo:datainicio={data_inicio} datafinal={data_final}""', fontsize=14, pad=20)
    plt.xlabel('Data e Hora', fontsize=12)
    plt.ylabel('Velocidade do vento', fontsize=12)
    plt.text(0.05, 0.95, f'Azul:{ColunaDesejadaarq1},Vermelho{ColunaDesejadarq2}', 
             transform=plt.gca().transAxes, bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8),
             verticalalignment='top')
    plt.grid(True, linestyle=':', alpha=0.7, color='lightgray')
    plt.tick_params(axis='x', rotation=45)
    plt.yticks(np.arange(0, VariavelPlot1.max() + 1, 1))
    plt.margins(x=0.01) # Reduz o espaço em branco nas laterais do gráfico
    plt.tight_layout() # Ajusta o layout para evitar sobreposição
    plt.show()
def Modelolinear(arq1, arq2, ColunaTempoarq1, ColunaTempoarq2, ColunaDesejada1, ColunaDesejada2, data_inicio, data_final):
    df_arq1 = pd.read_parquet(arq1)
    df_arq2 = pd.read_parquet(arq2)
    
    # Aplicar filtro de tempo
    mascara1 = (df_arq1[ColunaTempoarq1] >= data_inicio) & (df_arq1[ColunaTempoarq1] <= data_final)
    mascara2 = (df_arq2[ColunaTempoarq2] >= data_inicio) & (df_arq2[ColunaTempoarq2] <= data_final)
    
    df_filtrado1 = df_arq1[mascara1]
    df_filtrado2 = df_arq2[mascara2]
    
    print("Arquivo1 min:", df_arq1[ColunaTempoarq1].min())
    print("Arquivo1 max:", df_arq1[ColunaTempoarq1].max())
    print("Arquivo2 min:", df_arq2[ColunaTempoarq2].min())
    print("Arquivo2 max:", df_arq2[ColunaTempoarq2].max())
    
    # Fazer merge para garantir os mesmos tempos
    df_merged = pd.merge(
        df_filtrado1[[ColunaTempoarq1, ColunaDesejada1]], 
        df_filtrado2[[ColunaTempoarq2, ColunaDesejada2]], 
        left_on=ColunaTempoarq1, 
        right_on=ColunaTempoarq2, 
        how='inner'
    )
    
    # Remover NaN
    df_merged = df_merged.dropna(subset=[ColunaDesejada1, ColunaDesejada2])
    
    delta_horas = (pd.to_datetime(data_final) - pd.to_datetime(data_inicio)).total_seconds() / 3600
    print(f"Período total em horas: {delta_horas}")
    print(f"Quantidade de pontos após merge: {len(df_merged)}")
    
    # CORREÇÃO: Definir claramente X e Y
    X = df_merged[ColunaDesejada1].values.reshape(-1, 1)  # Variável independente
    y = df_merged[ColunaDesejada2].values                 # Variável dependente
    
    # Treinar modelo
    modelo = LinearRegression()
    modelo.fit(X, y)
    
    # Fazer previsões
    y_pred = modelo.predict(X)
    
    # Calcular métricas
    r2 = r2_score(y, y_pred)
    rmse = np.sqrt(mean_squared_error(y, y_pred))
    coef_angular = modelo.coef_[0]
    intercepto = modelo.intercept_
    
    print(f"\n--- RESULTADOS DA REGRESSÃO ---")
    print(f"Coeficiente angular: {coef_angular:.4f}")
    print(f"Intercepto: {intercepto:.4f}")
    print(f"R²: {r2:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"Equação: y = {coef_angular:.4f}x + {intercepto:.4f}")
    
    # CORREÇÃO: Gráfico de dispersão com linha de regressão
    plt.figure(figsize=(10, 6))
    
    # Pontos originais
    plt.scatter(X, y, color='red', alpha=0.6, s=20, label='Dados observados')
    
    # Linha de regressão
    x_range = np.linspace(X.min(), X.max(), 100)
    y_range = modelo.predict(x_range.reshape(-1, 1))
    plt.plot(x_range, y_range, color='green', linewidth=2, 
             label=f'Regressão: y = {coef_angular:.2f}x + {intercepto:.2f}')
    
    plt.title(f'Regressão Linear: {ColunaDesejada1} vs {ColunaDesejada2}', fontsize=14, pad=20)
    plt.xlabel(f'{ColunaDesejada1}', fontsize=12)
    plt.ylabel(f'{ColunaDesejada2}', fontsize=12)
    plt.grid(True, linestyle=':', alpha=0.7, color='lightgray')
    plt.legend()
    
    # Adicionar métricas no gráfico
    plt.text(0.05, 0.95, f'R² = {r2:.3f}\nRMSE = {rmse:.3f}', 
             transform=plt.gca().transAxes, bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8),
             verticalalignment='top')
    
    plt.tight_layout()
    plt.show()

def autocorrelacao(arq, ColunaTemporal, ColunaInteresse, datainicio, datafim):
    df = pd.read_parquet(arq)
    
    # Filtro (supondo que as datas já estão em datetime)
    df = df[(df[ColunaTemporal] >= datainicio) & (df[ColunaTemporal] <= datafim)]
    
    serie = df[ColunaInteresse].dropna()
    
    # CORREÇÃO: Limitar número de lags
    nlags =  len(serie) - 1
    
    plt.figure(figsize=(12, 6))
    plot_acf(serie, lags=nlags)  # Usar nlags limitado
    plt.title(f'Autocorrelação entre {datainicio} e {datafim}, variável {ColunaInteresse}')
    plt.show()
def correlacaocruzada(arquivo:str, arquivo2:str,
                      ColunaTempoarq1:str, ColunaTempoarq2:str,
                      ColunaDesejadaarq1:str, ColunaDesejadarq2:str,
                      data_inicio:pd.Timestamp, data_final:pd.Timestamp):

    # Carregar dados
    df1 = pd.read_parquet(arquivo)
    df2 = pd.read_parquet(arquivo2)

    # Filtrar pelo intervalo de tempo
    df1_filtrado = df1[(df1[ColunaTempoarq1] >= data_inicio) & (df1[ColunaTempoarq1] <= data_final)]
    df2_filtrado = df2[(df2[ColunaTempoarq2] >= data_inicio) & (df2[ColunaTempoarq2] <= data_final)]

    # Juntar os dados pelas colunas de tempo
    df_merged = pd.merge(
        df1_filtrado[[ColunaTempoarq1, ColunaDesejadaarq1]], 
        df2_filtrado[[ColunaTempoarq2, ColunaDesejadarq2]], 
        left_on=ColunaTempoarq1, 
        right_on=ColunaTempoarq2, 
        how='inner'
    )

    # Extrair as séries como arrays NumPy
    serie1 = df_merged[ColunaDesejadaarq1].dropna().values
    serie2 = df_merged[ColunaDesejadarq2].dropna().values

    # Remover médias (centralizar)
    serie1 = serie1 - np.mean(serie1)
    serie2 = serie2 - np.mean(serie2)

    # Calcular correlação cruzada
    cross_corr = np.correlate(serie1, serie2, mode='full')

    # Normalizar entre -1 e 1
    norm_factor = np.sqrt(np.dot(serie1, serie1) * np.dot(serie2, serie2))
    cross_corr = cross_corr / norm_factor

    # Calcular os lags
    lags = np.arange(-len(serie2) + 1, len(serie1))

    # Plotar
    plt.figure(figsize=(12, 5))
    plt.stem(lags, cross_corr, basefmt=" ")
    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    plt.xlabel('Lag')
    plt.ylabel('Correlação Cruzada Normalizada')
    plt.title(f'Correlação Cruzada Normalizada: {ColunaDesejadaarq1} vs {ColunaDesejadarq2}')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
def correlacaocruzada1(arquivo:str, arquivo2:str,
                      ColunaTempoarq1:str, ColunaTempoarq2:str,
                      ColunaDesejadaarq1:str, ColunaDesejadarq2:str,
                      data_inicio:pd.Timestamp, data_final:pd.Timestamp):

    # Carregar dados
    df1 = pd.read_parquet(arquivo)
    df2 = pd.read_parquet(arquivo2)

    # Filtrar pelo intervalo de tempo
    df1_filtrado = df1[(df1[ColunaTempoarq1] >= data_inicio) & (df1[ColunaTempoarq1] <= data_final)]
    df2_filtrado = df2[(df2[ColunaTempoarq2] >= data_inicio) & (df2[ColunaTempoarq2] <= data_final)]

    # Juntar os dados pelas colunas de tempo
    df_merged = pd.merge(
        df1_filtrado[[ColunaTempoarq1, ColunaDesejadaarq1]], 
        df2_filtrado[[ColunaTempoarq2, ColunaDesejadarq2]], 
        left_on=ColunaTempoarq1, 
        right_on=ColunaTempoarq2, 
        how='inner'
    )

    # Extrair as séries como arrays NumPy
    serie1 = df_merged[ColunaDesejadaarq1].dropna().values
    serie2 = df_merged[ColunaDesejadarq2].dropna().values
    serie1_std = serie1.std()
    serie2_std = serie2.std()
    serie1_norm = (serie1 - serie1.mean()) / serie1_std if serie1_std != 0 else np.zeros_like(serie1)
    serie2_norm = (serie2 - serie2.mean()) / serie2_std if serie2_std != 0 else np.zeros_like(serie2)

    # Calcular correlação cruzada usando as séries normalizadas
    cross_corr = np.correlate(serie1_norm, serie2_norm, mode='full')


    # Calcular os lags
    lags = np.arange(-len(serie2) + 1, len(serie1))

    # Plotar
    plt.figure(figsize=(12, 5))
    plt.stem(lags, cross_corr, basefmt=" ")
    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    plt.xlabel('Lag')
    plt.ylabel('Correlação Cruzada Normalizada')
    plt.title(f'Correlação Cruzada Normalizada: {ColunaDesejadaarq1} vs {ColunaDesejadarq2}')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
def analisar_vento(TME, ERAS5, colunatempoTME, ColunaVentoTME, colunatempoERAS, ColunaVentoEras, passo=10):
    setores = np.arange(0, 360, passo)

    lag_max_vec = []
    corr_max_vec = []
    velocidade_media_vec = []
    contagem_dados_vec = []  # Nova lista para armazenar a contagem de dados

    for angulo in setores:
        # --- Filtra por setor ---
        df_tme_setor = SeparadorGraus(TME, "WIND_DIR_01", angulo)
        df_era_setor = SeparadorGraus(ERAS5, "wind_direction_10m", angulo)

        # --- Merge temporal ---
        df_merge = pd.merge(
            df_tme_setor[[colunatempoTME, ColunaVentoTME]],
            df_era_setor[[colunatempoERAS, ColunaVentoEras]],
            left_on=colunatempoTME,
            right_on=colunatempoERAS,
            how="inner"
        ).dropna()

        # Proteção
        if len(df_merge) < 10:
            lag_max_vec.append(np.nan)
            corr_max_vec.append(np.nan)
            velocidade_media_vec.append(np.nan)
            contagem_dados_vec.append(0)  # Contagem de dados zero
            continue

        # --- Correlação cruzada ---
        lags, corr = correlacao_cruzada_basica(
            df_merge[ColunaVentoTME],
            df_merge[ColunaVentoEras]
        )

        idx = np.argmax(corr)
        lag_max_vec.append(lags[idx])
        corr_max_vec.append(corr[idx])
        
        # --- Calcula a velocidade média do vento ---
        velocidade_media = df_merge[ColunaVentoTME].mean()
        velocidade_media_vec.append(velocidade_media)

        # --- Conta dados disponíveis ---
        contagem_dados_vec.append(len(df_merge))

    # 🔹 PLOT de Contagem de Dados em Cada Setor
    plt.figure(figsize=(10, 10))
    
    # Contagem de Dados
    plt.subplot(2, 1, 1)
    plt.plot(setores, contagem_dados_vec, color='lightblue')
    plt.xlabel("Direção do vento (graus)")
    plt.ylabel("Quantidade de dados")
    plt.title("Contagem de dados por setor de vento")
    plt.grid(True)

    # Velocidade do Vento
    plt.subplot(2, 1, 2)
    plt.plot(setores, velocidade_media_vec, marker='o', color='orange')
    plt.xlabel("Direção do vento (graus)")
    plt.ylabel("Velocidade média do vento")
    plt.title("Velocidade do vento por direção")
    plt.grid(True)

    plt.tight_layout()  # Ajusta o layout
    plt.show()
def PlotDuploTemporalDefasado(arquivo:str , arquivo2:str, ColunaTempoarq1:str , ColunaTempoarq2:str , ColunaDesejadaarq1:str, ColunaDesejadarq2:str, data_inicio:pd.Timestamp, data_final:pd.Timestamp, defasagem_horaria: int = 0):
    df_arq1=pd.read_parquet(arquivo)
    df_arq2=pd.read_parquet(arquivo2)
    
    # Aplicar defasagem horária no arquivo inteiro antes do filtro
    if defasagem_horaria != 0:
        # Criar cópia para não modificar o original
        df_arq2_defasado = df_arq2.copy()
        
        # Aplicar defasagem na coluna de tempo
        df_arq2_defasado[f'TIMESTAMP-{defasagem_horaria}'] = df_arq2_defasado[ColunaTempoarq2] + pd.Timedelta(hours=defasagem_horaria)
        
        # Salvar NO MESMO ARQUIVO com a nova coluna
        df_arq2_defasado.to_parquet(arquivo2, index=False)
        print(f"Arquivo {arquivo2} atualizado com coluna defasada: TIMESTAMP-{defasagem_horaria}")
        
        # Usar o dataframe defasado para o plot
        df_arq2 = df_arq2_defasado
        ColunaTempoarq2 = f'TIMESTAMP-{defasagem_horaria}'  # Usar a coluna defasada
    
    mascara1=(df_arq1[ColunaTempoarq1] >= data_inicio) & (df_arq1[ColunaTempoarq1] <= data_final)
    mascara2=(df_arq2[ColunaTempoarq2] >= data_inicio) & (df_arq2[ColunaTempoarq2] <= data_final)
    
    print("Arquivo1 min:", df_arq1[ColunaTempoarq1].min())
    print("Arquivo1 max:", df_arq1[ColunaTempoarq1].max())
    print("Arquivo2 min:", df_arq2[ColunaTempoarq2].min())
    print("Arquivo2 max:", df_arq2[ColunaTempoarq2].max())
    
    VariavelPlot1=df_arq1[ColunaDesejadaarq1][mascara1]
    VariavelPlot2=df_arq2[ColunaDesejadarq2][mascara2]
    intervalo=df_arq1[ColunaTempoarq1][mascara1]
    
    print(VariavelPlot1)
    print(VariavelPlot2)
    
    plt.figure(figsize=(12, 6))
    plt.plot(intervalo, VariavelPlot1, color='#1A2B81', marker='.', markersize=4, linestyle='-', label=f'{ColunaDesejadaarq1} (Original)')
    
    # Ajustar o label para mostrar a defasagem
    label_arq2 = f'{ColunaDesejadarq2}'
    if defasagem_horaria != 0:
        label_arq2 += f' (Defasado {defasagem_horaria}h)'
    
    plt.plot(intervalo, VariavelPlot2, color="#FF1500", marker='.', markersize=4, linestyle='-', label=label_arq2)
    
    plt.title(f'Série Temporal TME & ERAS5 \n Periodo: {data_inicio} a {data_final} | Defasagem: {defasagem_horaria}h', fontsize=14, pad=20)
    plt.xlabel('Data e Hora', fontsize=12)
    plt.ylabel('Velocidade do vento', fontsize=12)
    
    # Adicionar legenda
    plt.legend()
    
    plt.grid(True, linestyle=':', alpha=0.7, color='lightgray')
    plt.tick_params(axis='x', rotation=45)
    plt.yticks(np.arange(0, VariavelPlot1.max() + 1, 1))
    plt.margins(x=0.01)
    plt.tight_layout()
    plt.show()
def FastFourierTransform(arquivo:str, ColunaTempo:str , ColunaDesejada:str , data_inicio:pd.Timestamp , data_final:pd.Timestamp):
    df=pd.read_parquet(arquivo)
    mascara = (df[ColunaTempo] >= data_inicio) & (df[ColunaTempo] <= data_final)
    variavel_transformada=df[ColunaDesejada][mascara].values
    fft = np.fft.fft(variavel_transformada)
    freq = np.fft.fftfreq(len(variavel_transformada), d=1)  # d = intervalo de amostragem
    print("FFT:", fft)
    print("Frequências:", freq)
def SeparadorGraus(arquivo:str,colunagraus:str,anguloDesejado: float,):
    faixaGraus = 22.5/2
    df = pd.read_parquet(arquivo)
    graus = df[colunagraus] % 360
    diff = np.abs((graus - anguloDesejado + 180) % 360 - 180)
    mascara = diff <= faixaGraus
    df_filtrado = df.loc[mascara]
    return df_filtrado
def correlacao_cruzada_basica(serie1, serie2):
    serie1 = np.asarray(serie1)
    serie2 = np.asarray(serie2)

    serie1 = (serie1 - serie1.mean()) / serie1.std()
    serie2 = (serie2 - serie2.mean()) / serie2.std()

    corr = np.correlate(serie1, serie2, mode="full")
    lags = np.arange(-len(serie2) + 1, len(serie1))

    return lags, corr
def filtrar_por_faixa(arquivo, coluna_vento, limite_inferior, limite_superior):

    '''
    Filtra as linhas do DataFrame com base em uma faixa específica de valores de vento.

    Args:
    df (pd.DataFrame): DataFrame contendo os dados de vento.
    coluna_vento (str): Nome da coluna que contém os valores de vento.
    limite_inferior (float): Limite inferior da faixa de vento.
    limite_superior (float): Limite superior da faixa de vento.

    Returns:
    pd.DataFrame: DataFrame filtrado com as linhas que estão dentro da faixa de vento especificada.
    '''
    df=pd.read_parquet(arquivo)
    # Filtra os dados com base na faixa
    df_filtrado = df[(df[coluna_vento] >= limite_inferior) & (df[coluna_vento] <= limite_superior)]
    return df_filtrado
def gerar_mapa_calor_correlacao(TME, ERAS, col_tempo_tme, col_tempo_eras):
    df_tme=pd.read_parquet(TME)
    df_eras=pd.read_parquet(ERAS)
    """
    Realiza o merge dos dataframes e gera um mapa de calor de correlação.
    """
    # 1. Cruzamento dos dados (Merge Inner)
    df_relacional = pd.merge(
        df_tme, 
        df_eras, 
        left_on=col_tempo_tme, 
        right_on=col_tempo_eras, 
        how='inner'
    )

    # 2. Selecionar apenas colunas numéricas para a correlação
    # Isso exclui colunas de data/hora que causariam erro no .corr()
    df_numerico = df_relacional.select_dtypes(include=['number'])

    # 3. Calcular a matriz de correlação (Pearson)
    corr_matrix = df_numerico.corr()

    # 4. Configuração do gráfico
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        corr_matrix, 
        annot=True,          # Mostra os valores dentro dos quadrados
        cmap='RdBu_r',       # Paleta de cores (Vermelho para Negativo, Azul para Positivo)
        fmt=".2f",           # Duas casas decimais
        linewidths=0.5, 
        vmin=-1, vmax=1      # Escala fixa da correlação
    )
    
    plt.title('Mapa de Calor: Correlação entre Variáveis TME e ERAS5')
    plt.tight_layout()
    plt.show()

    return corr_matrix
def main():
    TME=r"C:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora-Copia\TMELRA.parquet"
    ERAS5=r"C:\Users\aia_x\Desktop\Arthur Publio\Pratica-20260305T204127Z-3-001\Pratica\Dados eras5\DadosAPI1.parquet"
    WTG=r"C:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora-Copia\L-III_V_WIN_HORARIO.parquet"
    datainicio="2018-08-03 18:00:00"
    datafinal="2025-01-12 14:00:00"
    colunatempoTME='TIMESTAMP_LOCAL'
    colunatempoERAS= 'TIMESTAMP_AJUSTADO -3'
    ColunaVentoTME='WIND_SPD_01'
    ColunaVentoEras='wind_speed_100m'
    ColunaTempoDefasadaTME='TIMESTAMP--5'
    ColunaGrausTME='WIND_DIR_01'

    #PlotUnicoTemporal(WTG,'TIMESTAMP_LOCAL','VALUE',"2024-01-01 00:00:00","2025-01-09 00:00:00")
    GMTTRANSFER('TIMESTAMP_LOCAL',r"C:\Users\Usuário\Desktop\Arthur Publio\Arthur Publio-20260413T155723Z-3-001\Arthur Publio\Pratica-20260305T204127Z-3-001\Pratica\Parqueturbina\TMELRA.parquet",0)
    #PlotUnicoTemporal(TME, colunatempoTME,ColunaVentoTME, datainicio, datafinal)
    #PlotDuploTemporal(ERAS5,TME , colunatempoERAS, ColunaTempoDefasadaTME , ColunaVentoEras,ColunaVentoTME,datainicio, datafinal)
    #Modelolinear(ERAS5,TME , colunatempoERAS, ColunaTempoDefasadaTME, ColunaVentoEras,ColunaVentoTME,datainicio, datafinal)
    #autocorrelacao(ERAS5,colunatempoERAS,ColunaVentoEras,datainicio,datafinal)
    #print('TRANSFORMADA FOURIER TME')
    #FastFourierTransform(TME, colunatempoTME,ColunaVentoTME, datainicio, datafinal )
    #print('TRANSFORMADA FOURIER ERAS5')
    #FastFourierTransform(TME, colunatempoTME,ColunaVentoTME, datainicio, datafinal )
    #analisar_vento(TME, ERAS5, colunatempoTME, ColunaVentoTME, colunatempoERAS, ColunaVentoEras)
    #df=filtrar_por_faixa(TME,ColunaGrausTME,100,140)
    #matriz = gerar_mapa_calor_correlacao(TME, ERAS5,ColunaTempoDefasadaTME, colunatempoERAS)

    '''
    passo = 22.5
    setores = np.arange(0, 360, passo)

    lag_max_vec = []
    corr_max_vec = []

    for angulo in setores:
        # --- Filtra por setor ---
        df_tme_setor = SeparadorGraus(TME, "WIND_DIR_01", angulo)
        df_era_setor = SeparadorGraus(ERAS5, "wind_direction_10m", angulo)

        # --- Merge temporal ---
        df_merge = pd.merge(
            df_tme_setor[[colunatempoTME, ColunaVentoTME]],
            df_era_setor[[colunatempoERAS, ColunaVentoEras]],
            left_on=colunatempoTME,
            right_on=colunatempoERAS,
            how="inner"
        ).dropna()

        # Proteção
        if len(df_merge) < 10:
            lag_max_vec.append(np.nan)
            corr_max_vec.append(np.nan)
            continue

        # --- Correlação cruzada ---
        lags, corr = correlacao_cruzada_basica(
            df_merge[ColunaVentoTME],
            df_merge[ColunaVentoEras]
        )

        idx = np.argmax(corr)
        lag_max_vec.append(lags[idx])
        corr_max_vec.append(corr[idx])

    # 🔹 PLOT (fora do loop!)
    plt.figure(figsize=(10, 5))
    plt.plot(setores, lag_max_vec, marker='o')
    plt.xlabel("Direção do vento (graus)")
    plt.ylabel("Lag de máxima correlação")
    plt.title("Delay vento SCADA × ERA5 por setor")
    plt.grid(True)
    plt.show()
    '''
    
if __name__ == "__main__":
    main()