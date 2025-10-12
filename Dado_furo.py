import pandas as pd
import sys

# --- CONFIGURAÇÃO ---
# Coloque o nome do seu arquivo Parquet aqui
NOME_DO_ARQUIVO = "E:\INICIAÇÃO\Pratica\Dados eras5\DadosAPI3.parquet"

# Coloque o nome da sua coluna de data/hora aqui
NOME_DA_COLUNA_TEMPO = "date"
# --------------------


try:
    # 1. Carrega o arquivo Parquet
    df = pd.read_parquet(NOME_DO_ARQUIVO)

    # 2. Converte a coluna de tempo para o formato de data/hora
    # Se algum valor não puder ser convertido, será marcado como inválido (NaT)
    # e removido na linha seguinte.
    df[NOME_DA_COLUNA_TEMPO] = pd.to_datetime(df[NOME_DA_COLUNA_TEMPO], errors='coerce')
    df.dropna(subset=[NOME_DA_COLUNA_TEMPO], inplace=True)

    if df.empty:
        print("❌ Erro: O arquivo está vazio ou a coluna de tempo não contém datas válidas.")
        sys.exit()

    # 3. Calcula o número de registros que deveriam existir
    df = df.sort_values(NOME_DA_COLUNA_TEMPO)
    tempo_inicio = df[NOME_DA_COLUNA_TEMPO].min()
    tempo_fim = df[NOME_DA_COLUNA_TEMPO].max()

    # Calcula a diferença em horas e adiciona 1 (para incluir o ponto inicial)
    duracao_em_horas = (tempo_fim - tempo_inicio).total_seconds() / 3600
    registros_esperados = int(duracao_em_horas) + 1

    # 4. Pega o número de registros que realmente existem
    registros_reais = len(df)

    # 5. Compara e informa o resultado
    print("-" * 40)
    print(f"Analisando o arquivo: {NOME_DO_ARQUIVO}")
    print(f"Período de: {tempo_inicio} a {tempo_fim}")
    print(f"Registros esperados (um por hora): {registros_esperados}")
    print(f"Registros encontrados no arquivo:   {registros_reais}")
    print("-" * 40)

    if registros_reais < registros_esperados:
        furos = registros_esperados - registros_reais
        print(f"🚨 SIM, HÁ FUROS. Faltam {furos} registros na sequência temporal.")
    else:
        print("✅ NÃO, NÃO HÁ FUROS na sequência temporal.")

except FileNotFoundError:
    print(f"❌ Erro: O arquivo '{NOME_DO_ARQUIVO}' não foi encontrado.")
    print("   Por favor, verifique se o nome está correto e na pasta certa.")
except KeyError:
    print(f"❌ Erro: A coluna '{NOME_DA_COLUNA_TEMPO}' não foi encontrada no arquivo.")
    print(f"   As colunas disponíveis são: {list(df.columns)}")
except Exception as e:
    print(f"❌ Ocorreu um erro inesperado: {e}")