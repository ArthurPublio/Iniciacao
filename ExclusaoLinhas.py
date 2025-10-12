import pandas as pd
import pyarrow.parquet as pq

def excluir_dados_ate_data(caminho_arquivo, data_limite):
  """
  Lê um arquivo Parquet, exclui todos os dados até a data e hora limite
  e salva o arquivo novamente.

  Args:
    caminho_arquivo (str): O caminho completo para o arquivo Parquet.
    data_limite (str): A data e hora limite no formato 'YYYY-MM-DD HH:MM:SS'.
  """
  try:
    # Lê o arquivo Parquet para um DataFrame do Pandas
    df = pd.read_parquet(caminho_arquivo)

    # Garante que a coluna de data/hora ('date') seja do tipo datetime
    df['date'] = pd.to_datetime(df['date'])

    # Converte a data limite para o formato datetime
    data_limite_dt = pd.to_datetime(data_limite)

    # --- CORREÇÃO DO ERRO DE FUSO HORÁRIO ---
    # Verifica se a coluna do DataFrame tem um fuso horário e aplica o mesmo à data limite
    if df['date'].dt.tz is not None:
      timezone = df['date'].dt.tz
      data_limite_dt = data_limite_dt.tz_localize(timezone)

    # Filtra o DataFrame para manter apenas os dados *após* a data limite
    df_filtrado = df[df['date'] > data_limite_dt]

    # Salva o DataFrame filtrado de volta no mesmo caminho, sobrescrevendo
    df_filtrado.to_parquet(caminho_arquivo, index=False)

    print(f"Dados excluídos com sucesso. O arquivo em '{caminho_arquivo}' foi atualizado.")
    print(f"Agora ele contém dados a partir de {data_limite}.")

  except FileNotFoundError:
    print(f"Erro: O arquivo não foi encontrado no caminho especificado: {caminho_arquivo}")
  except KeyError:
    # A mensagem de erro foi atualizada para o novo nome da coluna
    print("Erro: A coluna de data/hora ('date') não foi encontrada. Por favor, verifique o nome da coluna no seu arquivo.")
  except Exception as e:
    print(f"Ocorreu um erro inesperado: {e}")

# --- Exemplo de uso com os seus nomes e caminho ---
caminho_do_arquivo = r"D:\INICIAÇÃO\Pratica\Dados eras5\ErasProximo.parquet"
data_limite_para_exclusao = '2018-08-04 07:20:00'

excluir_dados_ate_data(caminho_do_arquivo, data_limite_para_exclusao)