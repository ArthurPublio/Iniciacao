% Ler arquivos Parquet
arqTME = parquetread("D:\INICIAÇÃO\Pratica\Parqueturbina\DadosPorHora-Copia\TMELRA.parquet");
arqERAS = parquetread("D:\INICIAÇÃO\Pratica\Dados eras5\ErasProximo.parquet");
arqWTG= parquetread('D:\INICIAÇÃO\Pratica\Parqueturbina\FILTRADO\L-III-01_filtrado.parquet')
disp(head(arqERAS))
disp(tail(arqTME))
% Definir variáveis
datainicio = "2024-01-15 01:00:00";
datafinal = "2025-01-09 00:00:00";
colunatempoTME = 'TIMESTAMP_LOCAL';
colunatempoERAS = 'TIMESTAMP_AJUSTADO';
ColunaVentoTME = 'WIND_SPD_01';
ColunaVentoEras = 'wind_speed_100m';

% Converter datas para datetime
datainicio_dt = datetime(datainicio, 'InputFormat', 'yyyy-MM-dd HH:mm:ss');
datafinal_dt = datetime(datafinal, 'InputFormat', 'yyyy-MM-dd HH:mm:ss');

% Extrair dados
tempoTME = arqTME.(colunatempoTME);
ventoTME = arqTME.(ColunaVentoTME);
tempoERAS = arqERAS.(colunatempoERAS);
ventoERAS = arqERAS.(ColunaVentoEras);

% Filtrar por período
idxTME = tempoTME >= datainicio_dt & tempoTME <= datafinal_dt;
idxERAS = tempoERAS >= datainicio_dt & tempoERAS <= datafinal_dt;

ventoTME_filtrado = ventoTME(idxTME);
ventoERAS_filtrado = ventoERAS(idxERAS);

% Encontrar datas comuns
[tempo_comum, idx_TME, idx_ERAS] = intersect(tempoTME(idxTME), tempoERAS(idxERAS));

% Dados nas datas comuns
x = double(ventoTME_filtrado(idx_TME));
y = double(ventoERAS_filtrado(idx_ERAS));

% Remover NaN
mask = ~isnan(x) & ~isnan(y);
x = x(mask);
y = y(mask);

% Número máximo de lags = total de linhas - 1
numLags = length(x) - 1;

% Correlação cruzada com crosscorr
[corr_val, lags, bounds] = crosscorr(x, y, 'NumLags', numLags);

% Gráfico
figure;
plot(lags, corr_val, 'b-', 'LineWidth', 2);
xlabel('Lag (horas)');
ylabel('Correlação');
title('Correlação Cruzada - Velocidade do Vento (TME vs ERAS)');
grid on;

% Máxima correlação
[max_corr, idx] = max(corr_val);
lag_otimo = lags(idx);
hold on;
plot(lag_otimo, max_corr, 'ro', 'MarkerSize', 8, 'MarkerFaceColor', 'red');

% Linhas de confiança
plot(lags, bounds(1)*ones(size(lags)), 'r--', 'LineWidth', 1);
plot(lags, bounds(2)*ones(size(lags)), 'r--', 'LineWidth', 1);

legend('Correlação', 'Máxima correlação', 'Limites de confiança');

% Resultados
fprintf('Total de pontos: %d\n', length(x));
fprintf('Número de lags: %d\n', numLags);
fprintf('Máxima correlação: %.4f no lag %d horas\n', max_corr, lag_otimo);
%%
% Dados básicos (use os mesmos dados do código anterior)
ventoTME_filtrado = ventoTME(idxTME);
ventoERAS_filtrado = ventoERAS(idxERAS);
tempoTME_filtrado = tempoTME(idxTME);
tempoERAS_filtrado = tempoERAS(idxERAS);

% Encontrar datas comuns
[tempo_comum, idx_TME, idx_ERAS] = intersect(tempoTME_filtrado, tempoERAS_filtrado);

% Dados nas datas comuns
x = double(ventoTME_filtrado(idx_TME));
y = double(ventoERAS_filtrado(idx_ERAS));
tempo_comum = tempo_comum;

% Remover NaN
mask = ~isnan(x) & ~isnan(y);
x = x(mask);
y = y(mask);
tempo_comum = tempo_comum(mask);

% Número máximo de lags = total de linhas - 1
numLags = length(x) - 1;

% Plotar autocorrelações
figure('Position', [100, 100, 800, 600]);

% Autocorrelação TME
subplot(2,1,1);
autocorr(x, 'NumLags', numLags);
title('Autocorrelação - TME (Velocidade do Vento)');
grid on;

% Autocorrelação ERAS
subplot(2,1,2);
autocorr(y, 'NumLags', numLags);
title('Autocorrelação - ERAS (Velocidade do Vento)');
grid on;

% Resultados
fprintf('Período: %s a %s\n', datainicio, datafinal);
fprintf('Datas comuns encontradas: %d\n', length(tempo_comum));
fprintf('Total de pontos após remover NaN: %d\n', length(x));
fprintf('Número de lags: %d\n', numLags);
fprintf('Primeira data: %s\n', tempo_comum(1));
fprintf('Última data: %s\n', tempo_comum(end));
fprintf('TME - Média: %.3f m/s, Desvio: %.3f m/s\n', mean(x), std(x));
fprintf('ERAS - Média: %.3f m/s, Desvio: %.3f m/s\n', mean(y), std(y));
%%
filter = 'VARIABLE';  % nome da coluna
valores = unique(arqWTG.(filter));
disp(valores);
arqWTG_USED = arqWTG(arqWTG.FILTER == "01-USED", :);
arqWTG_USED = arqWTG_USED(arqWTG_USED.VARIABLE == "P_ACT", :)
arqWTG_USED = arqWTG_USED(arqWTG_USED.AGGREGATE == "AVG", :)

% Extrair componentes de data e hora (sem os minutos e segundos)
arqWTG_USED.HourGroup = dateshift(arqWTG_USED.TIMESTAMP_LOCAL, 'start', 'hour');

hourly_avg = varfun(@mean, arqWTG_USED, ...
                   'GroupingVariables', 'HourGroup', ...
                   'InputVariables', 'VALUE');

% Renomear as colunas para melhor entendimento
hourly_avg.Properties.VariableNames = {'TIMESTAMP_HOURLY', 'Count', 'VALUE_MEAN'};

% Ordenar por timestamp (opcional)
hourly_avg = sortrows(hourly_avg, 'TIMESTAMP_HOURLY');

% Remover a coluna de contagem se não for necessária
hourly_avg.Count = [];

% Exibir resultados
disp(tail(hourly_avg));

disp(head(arqWTG_USED))
MEDIA_HORARIA_WTG=hourly_avg.VALUE_MEAN
%%

% Criar tabelas temporárias com as colunas necessárias
tbl_wtg = table(...
    hourly_avg.TIMESTAMP_HOURLY, ...
    hourly_avg.VALUE_MEAN, ...
    'VariableNames', {'horario_WTG', 'MEDIA_HORARIA_WTG'});

tbl_tme = table(...
    arqTME.TIMESTAMP_LOCAL, ...
    arqTME.WIND_SPD_01, ...
    'VariableNames', {'horarioTME_defasado', 'MEDIA_HORARIA_TME'});

% Fazer inner join pelos horários
tabela_alinhada = innerjoin(tbl_wtg, tbl_tme, ...
    'LeftKeys', 'horario_WTG', ...
    'RightKeys', 'horarioTME_defasado');
head(tabela_alinhada)
scatter( tabela_alinhada.MEDIA_HORARIA_TME,tabela_alinhada.MEDIA_HORARIA_WTG)
xlabel("Wind Speed (m/s)")
ylabel("Power (kW)")
% Número de lags desejados
numLags = 10;

% Nome da variável original no resultado do join
varName = 'MEDIA_HORARIA_TME';

% Criar lags e adicionar na tabela
for k = 1:numLags
    novoNome = sprintf('%s_lag%d', varName, k);
    tabela_alinhada.(novoNome) = [nan(k,1); tabela_alinhada.(varName)(1:end-k)];
end
tabela_alinhada = rmmissing(tabela_alinhada)


