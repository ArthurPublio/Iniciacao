import pandas as pd
import numpy as np

# --- Leia seu arquivo e verifique por dados nulos ---

# Altere esta linha para o nome do seu arquivo
nome_arquivo = "E:\INICIAÇÃO\Pratica\Dados eras5\DadosAPI3.parquet"

try:
    # Carregar os dados do arquivo Parquet
    df = pd.read_parquet(nome_arquivo)

    print(f"Analisando o arquivo: '{nome_arquivo}'...")

    # Verificar se há algum dado nulo em cada coluna
    colunas_com_nulos = df.isnull().any()

    if colunas_com_nulos.any():
        print("\nResultado: Sim, existem dados nulos em pelo menos uma coluna.")
        print("As seguintes colunas contêm valores nulos:")
        # Filtra e mostra apenas as colunas que retornaram True
        print(colunas_com_nulos[colunas_com_nulos == True])
    else:
        print("\nResultado: Não foram encontrados dados nulos em nenhuma coluna.")

except FileNotFoundError:
    print(f"Erro: O arquivo '{nome_arquivo}' não foi encontrado.")
except Exception as e:
    print(f"Ocorreu um erro ao ler o arquivo: {e}")