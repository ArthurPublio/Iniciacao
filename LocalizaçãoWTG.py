import numpy as np
import pandas as pd
import matplotlib
import folium

# Carrega CSV
wtgs = pd.read_csv("E:\\INICIAÇÃO\\Pratica\\WTG_DEVICES.csv")
print(wtgs.head(10))

# Pega valores únicos da coluna 'ODBC_SOURCE'
primeira_coluna = wtgs['ODBC_SOURCE'] 
valores_unicos = primeira_coluna.unique()
print(valores_unicos)

wtgs_LRA = wtgs
print(wtgs_LRA)

'''
'L-III-01' 'L-III-02' 'L-III-03' 'L-III-04' 'L-III-05' 'L-III-06'
'L-III-07' 'L-III-08' 'L-III-09' 'L-III-10'
Coordinates -11.07205581665039°N -42.644195556640625°E LRA03
'''

# Média de coordenadas para centralizar o mapa
lat_mean = wtgs_LRA['LATITUDE'].mean()
lon_mean = wtgs_LRA['LONGITUDE'].mean()

# Cria mapa centralizado
mapa = folium.Map(location=[lat_mean, lon_mean], zoom_start=12)

# Adiciona marcadores do wtgs_LRA
for _, row in wtgs_LRA.iterrows():
    nome = row.iloc[2]
    
    if row.iloc[1] == "LAR-03":
        folium.Marker(
            location=[row['LATITUDE'], row['LONGITUDE']],
            popup=nome, 
            tooltip="WTG",
            icon=folium.Icon(color='red')
        ).add_to(mapa)
    else:
        folium.Marker(
            location=[row['LATITUDE'], row['LONGITUDE']],
            popup=nome, 
            tooltip="WTG"
        ).add_to(mapa)

# Carrega o segundo CSV
TMES = pd.read_csv("E:\\INICIAÇÃO\\Pratica\\TME_DEVICES.csv")
print(TMES[TMES.iloc[:, 0] == 'LAJ03'].head(10))
print(TMES[TMES.iloc[:, 0] == 'LAJ09'].head(10))

# Adiciona marcadores roxos do TMES
for _, row in TMES.iterrows():
    nome = row.iloc[0]  # Valor da primeira coluna da linha
    folium.Marker(
        location=[row['LATITUDE'], row['LONGITUDE']],
        popup=nome,
        tooltip="WTG",
        icon=folium.Icon(color='purple')  # Define cor roxa
    ).add_to(mapa)
v_lat=[-10.790861129760742, -10.790861129760742,  -11.07205581665039, -11.07205581665039]
v_long=[-42.8912353515625, -42.65252685546875, -42.883758544921875, -42.644195556640625]
for i in range(len(v_lat)):
    folium.Marker(
                location=[v_lat[i], v_long[i]],
                popup=nome, 
                tooltip=f"Localização Dado{i}",
                icon=folium.Icon(color='green')
                ).add_to(mapa)

# Salva o mapa como HTML
mapa.save("E:/INICIAÇÃO/Pratica/mapaLRA.html")
print(pd.read_parquet("E:\INICIAÇÃO\Pratica\Dados eras5\DadosAPI3.parquet").tail())
