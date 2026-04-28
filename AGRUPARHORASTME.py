import pandas as pd
import pyarrow.parquet as pq

def calcular_media_horaria_e_sobrescrever(caminho_arquivo):
  """
  Calcula a média horária de um arquivo Parquet, usando a coluna 'TIMESTAMP'
  para agrupar os dados e calcular a média das demais colunas.

  Args:
    caminho_arquivo (str): O caminho completo para o arquivo Parquet.

  Returns:
    pandas.DataFrame: Um DataFrame com a média horária das variáveis.
  """
  try:
    # Lê o arquivo Parquet
    tabela = pq.read_table(caminho_arquivo)
    df = tabela.to_pandas()

    # Garante que a coluna 'TIMESTAMP' seja do tipo datetime
    df['TIMESTAMP_LOCAL'] = pd.to_datetime(df['TIMESTAMP_LOCAL'])

    # Define 'TIMESTAMP' como índice
    df.set_index('TIMESTAMP_LOCAL', inplace=True)

    # Agrupa por hora e calcula a média das variáveis restantes
    df_media_horaria = df.resample('H').mean()

    print("Média horária calculada com sucesso!")

    # Sobrescreve o arquivo original
    df_media_horaria.to_parquet(caminho_arquivo, index=True)
    
    print(f"Arquivo original sobrescrito com a média horária em: {caminho_arquivo}")
    
    return df_media_horaria

  except FileNotFoundError:
    print(f"Erro: O arquivo não foi encontrado no caminho especificado: {caminho_arquivo}")
    return None
  except KeyError:
    print("Erro: A coluna 'TIMESTAMP' não foi encontrada no arquivo. Verifique o nome da coluna.")
    return None
  except Exception as e:
    print(f"Ocorreu um erro inesperado: {e}")
    return None

# --- Exemplo de uso ---
caminho_do_arquivo = 'E:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora-Copia\TMELRA.parquet'

df_media_final = calcular_media_horaria_e_sobrescrever(caminho_do_arquivo)

# Exibe o resultado se o cálculo for bem-sucedido
if df_media_final is not None:
  print("\nPrimeiras 5 linhas do DataFrame sobrescrito:")
  print(df_media_final.head())