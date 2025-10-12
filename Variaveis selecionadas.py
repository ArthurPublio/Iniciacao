# Importar as bibliotecas necessárias
import pandas as pd
from pathlib import Path

# --- CONFIGURAÇÃO ---

# 1. Defina o diretório onde os arquivos estão
diretorio = Path(r"D:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora")

# 2. Crie a lista com os valores exatos das variáveis que você quer MANTER
#    Qualquer linha cuja coluna 'MEASURE' não esteja nesta lista será removida.
VARIAVEIS_PARA_MANTER = [
    'T_AMB_Avg', 'T_AMB_Max', 'T_AMB_Min',
    'V_WIN_Avg', 'V_WIN_Max', 'V_WIN_Min',
    'POS_NAC_Avg', 'WIND_DEV_1SEC_Avg'
]

# --- EXECUÇÃO DO SCRIPT ---

print(f"Iniciando processo de filtragem no diretório: {diretorio}")
print(f"Mantendo apenas as seguintes variáveis: {VARIAVEIS_PARA_MANTER}\n")

# Contador para resumir o total de arquivos processados
arquivos_processados = 0

# Loop em todos os arquivos parquet do diretório
for arquivo_path in diretorio.glob("*.parquet"):
    try:
        print(f"-> Processando arquivo: {arquivo_path.name}")

        # Ler o arquivo parquet
        df = pd.read_parquet(arquivo_path)
        linhas_antes = len(df)

        # Verificar se a coluna 'MEASURE' existe no DataFrame
        if 'MEASURE' not in df.columns:
            print(f"  ⚠️  AVISO: Coluna 'MEASURE' não encontrada em {arquivo_path.name}. Arquivo ignorado.")
            continue # Pula para o próximo arquivo

        # --- O Passo Mais Importante: A Filtragem ---
        # Usa o método .isin() para selecionar apenas as linhas onde o valor de 'MEASURE'
        # está presente na nossa lista VARIAVEIS_PARA_MANTER.
        df_filtrado = df[df['MEASURE'].isin(VARIAVEIS_PARA_MANTER)].copy()
        linhas_depois = len(df_filtrado)

        # Salvar o DataFrame filtrado, sobrescrevendo o arquivo original
        df_filtrado.to_parquet(arquivo_path, index=False)

        print(f"  ✅ Concluído: {arquivo_path.name} | Linhas Antes: {linhas_antes} -> Linhas Depois: {linhas_depois}")
        arquivos_processados += 1

    except Exception as e:
        print(f"  ❌ ERRO ao processar o arquivo {arquivo_path.name}: {e}")

print(f"\nFiltragem concluída! {arquivos_processados} arquivos foram processados e sobrescritos.")