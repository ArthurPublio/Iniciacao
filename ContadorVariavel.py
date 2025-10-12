import pandas as pd
from pathlib import Path
import sys

# --- INÍCIO DO SCRIPT ---

print("--- Analisador de Arquivo Parquet ---")
print("Este script conta quantas linhas cada variável (da coluna 'MEASURE') possui em um arquivo específico.")
print("-" * 35)

# 1. Solicitar o caminho do arquivo ao usuário
caminho_input = (r"D:\INICIAÇÃO\Pratica\Parqueturbina\part.1-LRA0301.parquet")

# Limpa o input do usuário (remove espaços extras e aspas que podem ser copiadas)
caminho_arquivo = Path(caminho_input.strip().strip('"'))

# 2. Validar se o arquivo realmente existe no caminho fornecido
if not caminho_arquivo.is_file():
    print(f"\n❌ ERRO: Arquivo não encontrado!")
    print(f"   O caminho '{caminho_arquivo}' não parece ser válido ou não aponta para um arquivo.")
    print("   Dica: Certifique-se de copiar o caminho completo do arquivo.")
    sys.exit() # Encerra o script se o arquivo não existir

try:
    print(f"\n🔄 Lendo o arquivo: {caminho_arquivo.name}...")
    
    # 3. Ler o arquivo Parquet para um DataFrame do pandas
    df = pd.read_parquet(caminho_arquivo)

    # 4. Verificar se a coluna 'MEASURE' existe
    if 'MEASURE' not in df.columns:
        print(f"\n❌ ERRO: A coluna 'MEASURE' não foi encontrada no arquivo '{caminho_arquivo.name}'.")
        sys.exit()

    print("📊 Calculando a contagem de linhas por variável...")
    
    # 5. Usar o método value_counts() para contar as ocorrências de cada valor na coluna 'MEASURE'
    contagem_variaveis = df['MEASURE'].value_counts()

    # 6. Exibir os resultados para o usuário
    if contagem_variaveis.empty:
        print("\n✅ O arquivo foi lido, mas a coluna 'MEASURE' está vazia ou não contém dados.")
    else:
        print("\n--- 📈 Resultado da Contagem ---")
        print(f"Arquivo: {caminho_arquivo.name}\n")
        print(contagem_variaveis)
        print("---------------------------------")

except Exception as e:
    print(f"\n❌ Ocorreu um erro inesperado ao tentar ler ou processar o arquivo: {e}")