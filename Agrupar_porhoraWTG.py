from pathlib import Path
import pandas as pd
#Variavéis Eras5 ['date', 'temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'wind_speed_100m', 'wind_direction_10m', 'wind_direction_100m', 'wind_gusts_10m', 'surface_pressure']  
#Variaveis Turbina[T_AMB_Avg, T_AMB_Max, T_AMB_Min][V_WIN_Avg, V_WIN_Max, V_WIN_Min][POS_NAC_Avg, WIND_DEV_1SEC_Avg]
#A menor data é: 2023-12-31 00:00:00
# maior data 2025-01-09 03:00:00
# Definir o diretório onde os arquivos estão
diretorio = Path(r"D:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora")

print(f"Iniciando processamento no diretório: {diretorio}")

# Loop em todos os arquivos parquet do diretório
for arquivo_path in diretorio.glob("*.parquet"):
    try:
        print(f"  -> Lendo arquivo: {arquivo_path.name}")

        # Ler o arquivo parquet
        df = pd.read_parquet(arquivo_path)

        # Garantir que a coluna de data/hora está no formato correto
        df["TIMESTAMP"] = pd.to_datetime(df["TIMESTAMP"])

        # Identificar colunas numéricas para calcular a média
        colunas_numericas = df.select_dtypes(include="number").columns

        # Identificar colunas não numéricas
        colunas_texto = df.select_dtypes(exclude="number").columns

        # --- CORREÇÃO 1: Excluir 'MEASURE' da agregação ---
        # Agora removemos tanto 'TIMESTAMP' quanto 'MEASURE' da lista de colunas a serem agregadas,
        # pois ambas serão usadas como chaves de agrupamento.
        colunas_a_remover = ['TIMESTAMP', 'MEASURE']
        colunas_texto = colunas_texto.drop(colunas_a_remover, errors='ignore')

        # --- CORREÇÃO 2: Agrupar por HORA e também pela coluna 'MEASURE' ---
        df_por_hora = df.groupby(
            [df["TIMESTAMP"].dt.floor("h"), "MEASURE"]  # Lista de colunas para agrupar
        ).agg(
            {
                # Dicionário para agregar colunas numéricas (calcula a média)
                **{col: "mean" for col in colunas_numericas},
                # Dicionário para agregar colunas de texto (pega o primeiro valor)
                **{col: "first" for col in colunas_texto}
            }
        ).reset_index() # Transforma os índices (TIMESTAMP e MEASURE) de volta em colunas

        # Salvar o novo DataFrame agrupado, sobrescrevendo o arquivo original
        df_por_hora.to_parquet(arquivo_path, index=False)

        print(f"  ✅ Arquivo processado e salvo: {arquivo_path.name}")

    except Exception as e:
        print(f"  ❌ Erro ao processar o arquivo {arquivo_path.name}: {e}")

print("\nProcessamento de todos os arquivos concluído.")