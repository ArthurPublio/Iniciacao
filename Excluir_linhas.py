import pandas as pd
import pathlib

# Diretórios
diretorio_entrada = pathlib.Path(r"D:/INICIAÇÃO/Pratica/Parqueturbina/DadosPorHora")
diretorio_saida = pathlib.Path(r"D:/INICIAÇÃO/Pratica/Parqueturbina/Repaginados")

# Certifique-se de que o diretório de saída existe
diretorio_saida.mkdir(parents=True, exist_ok=True)

# Lista de variáveis que queremos manter
variaveis_desejadas = [
    'T_AMB_Avg', 'T_AMB_Max', 'T_AMB_Min',
    'V_WIN_Avg', 'V_WIN_Max', 'V_WIN_Min',
    'POS_NAC_Avg', 'WIND_DEV_1SEC_Avg'
]

# Iterar sobre todos os arquivos .parquet
for arquivo_path in diretorio_entrada.glob("*.parquet"):
    # Carrega o arquivo
    df = pd.read_parquet(arquivo_path)

    # Filtra pelas variáveis desejadas
    df_filtrado = df[df['MEASURE'].isin(variaveis_desejadas)].reset_index()

    # Caminho de saída com o mesmo nome
    caminho_saida = diretorio_saida / arquivo_path.name

    # Salva o DataFrame filtrado no novo diretório
    df_filtrado.to_parquet(caminho_saida, index=False)

    print(f"Arquivo salvo: {caminho_saida}")


pd.set_option('display.max_rows', None)
df=pd.read_parquet(r"D:\INICIAÇÃO\Pratica\Parqueturbina\Repaginados\part.1-LRA0302.parquet")
print(df)

    