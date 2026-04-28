%% 1. Importação dos Dados
% Nota: Use strings "" no MATLAB para caminhos de arquivo
path_eras = "C:\Users\aia_x\Desktop\Arthur Publio\Pratica-20260305T204127Z-3-001\Pratica\Dados eras5\";
path_turb = "C:\Users\aia_x\Desktop\Arthur Publio\Pratica-20260305T204127Z-3-001\Pratica\Parqueturbina\DadosPorHora-Copia\";

eras0 = parquetread(path_eras + "DadosAPI0.parquet");
eras1 = parquetread(path_eras + "DadosAPI1.parquet");
eras2 = parquetread(path_eras + "DadosAPI2.parquet");
eras3 = parquetread(path_eras + "DadosAPI3.parquet");
    
df_TME = parquetread(path_turb + "TMELRA.parquet");
df_WTG = parquetread(path_turb + "L-III_V_WIN_HORARIO.parquet");

%% 2. Definição das Variáveis de Coluna
vento = "wind_speed_100m";
tempo = "TIMESTAMP_AJUSTADO0";     % MATLAB costuma trocar espaços por underscores
tempo_3 = "TIMESTAMP_AJUSTADO_3";
tempo_5 = "TIMESTAMP_AJUSTADO_5";
colunatempoTME = "TIMESTAMP_AJUSTADO0";
colunaTempoWTG = "TIMESTAMP_AJUSTADO0";
colunaVentoTME = "WIND_SPD_01";
colunaVentoWTG = "VALUE";

%% 3. Preparação das Tabelas (Seleção e Renomeação)

% Para os ERAS (Sempre pegando tempo e vento)
% Usamos {2} para renomear a segunda coluna (vento), independente do nome original
e0 = eras0(:, [tempo, vento]); e0.Properties.VariableNames{2} = 'vento_api0';
e1 = eras1(:, [tempo, vento]); e1.Properties.VariableNames{2} = 'vento_api1';
e2 = eras2(:, [tempo, vento]); e2.Properties.VariableNames{2} = 'vento_api2';
e3 = eras3(:, [tempo, vento]); e3.Properties.VariableNames{2} = 'vento_api3';

% Variações de Tempo (Lags)
e0_3 = eras0(:, [tempo_3, vento]); e0_3.Properties.VariableNames{2} = 'vento_api0_3';
e0_5 = eras0(:, [tempo_5, vento]); e0_5.Properties.VariableNames{2} = 'vento_api0_5';

e1_3 = eras1(:, [tempo_3, vento]); e1_3.Properties.VariableNames{2} = 'vento_api1_3';
e1_5 = eras1(:, [tempo_5, vento]); e1_5.Properties.VariableNames{2} = 'vento_api1_5';

e2_3 = eras2(:, [tempo_3, vento]); e2_3.Properties.VariableNames{2} = 'vento_api2_3';
e2_5 = eras2(:, [tempo_5, vento]); e2_5.Properties.VariableNames{2} = 'vento_api2_5';

e3_3 = eras3(:, [tempo_3, vento]); e3_3.Properties.VariableNames{2} = 'vento_api3_3';
e3_5 = eras3(:, [tempo_5, vento]); e3_5.Properties.VariableNames{2} = 'vento_api3_5';

% TME e WTG
Tme = df_TME(:, [colunatempoTME, colunaVentoTME]); 
Tme.Properties.VariableNames{2} = 'vento_TME';

Wtg = df_WTG(:, [colunaTempoWTG, colunaVentoWTG]); 
Wtg.Properties.VariableNames{2} = 'vento_WTG';

% Adicionando as variações de Lag para TME e WTG se existirem
Tme_3 = df_TME(:, [tempo_3, colunaVentoTME]); Tme_3.Properties.VariableNames{2} = 'vento_TME_3';
Tme_5 = df_TME(:, [tempo_5, colunaVentoTME]); Tme_5.Properties.VariableNames{2} = 'vento_TME_5';

Wtg_3 = df_WTG(:, [tempo_3, colunaVentoWTG]); Wtg_3.Properties.VariableNames{2} = 'vento_WTG_3';
Wtg_5 = df_WTG(:, [tempo_5, colunaVentoWTG]); Wtg_5.Properties.VariableNames{2} = 'vento_WTG_5';

%% 4. Realização do Merge Corrigido e Robusto
df_final = e0; % Começamos com a primeira tabela

% Lista de todas as outras tabelas (certifique-se de que todas foram criadas na seção 3)
outras_tabelas = {e1, e2, e3, Tme, Wtg, ...
                  e0_3, e1_3, e2_3, e3_3, Tme_3, Wtg_3, ...
                  e0_5, e1_5, e2_5, e3_5, Tme_5, Wtg_5};

for k = 1:length(outras_tabelas)
    tabela_atual = outras_tabelas{k};
    
    % Pega o nome da PRIMEIRA coluna de cada tabela (que é o Tempo)
    nome_chave_esquerda = df_final.Properties.VariableNames{1}; 
    nome_chave_direita = tabela_atual.Properties.VariableNames{1};
    
    % Executa o join
    df_final = outerjoin(df_final, tabela_atual, ...
        'LeftKeys', nome_chave_esquerda, ...
        'RightKeys', nome_chave_direita, ...
        'MergeKeys', true);
end

% Garante que a coluna de tempo consolidada tenha o nome original
df_final.Properties.VariableNames(1) = tempo; % Usar parênteses ( ) para strings
% Ordenar cronologicamente
df_final = sortrows(df_final, tempo);
%% 5. Limpeza de NaNs (Equivalente ao dropna)
% rmmissing remove linhas que contenham qualquer valor ausente (NaN ou NaT)
df_limpo = rmmissing(df_final);

%% 6. Exibição de Resultados
disp("Merge completo!");
head(df_limpo);
fprintf('Total de linhas: %d\n', size(df_limpo, 1));
fprintf('Total de colunas: %d\n', size(df_limpo, 2));

%% 7. Criação de 10 Lags apenas para as colunas de Vento das APIs
% Filtramos para pegar apenas as colunas que começam com 'vento_api'
% Isso ignora 'vento_TME' e 'vento_WTG'
colunas_originais = df_limpo.Properties.VariableNames;
colunas_api = colunas_originais(contains(colunas_originais, 'vento_api'));

n_lags = 10;
df_com_lags = df_limpo;

for j = 1:length(colunas_api)
    nome_col = colunas_api{j};
    dados_originais = df_com_lags.(nome_col);
    
    for i = 1:n_lags
        % Cria o nome da nova coluna (ex: vento_api0_lag1)
        novo_nome = sprintf('%s_lag%d', nome_col, i);
        
        % Cria o deslocamento (lag) preenchendo com NaN no topo
        dados_lagados = [nan(i, 1); dados_originais(1:end-i)];
        
        % Insere na tabela
        df_com_lags.(novo_nome) = dados_lagados;
    end
end

% Limpeza: remove as primeiras 10 linhas que ficaram com NaN devido aos lags
df_final_lags = rmmissing(df_com_lags);

disp("Criação de lags das APIs concluída!");
fprintf('Total de colunas após lags: %d\n', size(df_final_lags, 2));
head(df_final_lags);