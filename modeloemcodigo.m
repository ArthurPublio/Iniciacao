% ===== 1. Sua tabela original (IMPORTANTE) =====
% Substitua 'T' pelo nome da sua tabela
% Ex: data, dataset, etc.

u = df_final_lags;  

% ===== 2. Selecionar as variáveis corretas =====
X = u(:, trainedModel.RequiredVariables);

% ===== 3. Valores reais (saída)
% Substitua pelo nome da sua variável alvo
Y_real = u.vento_WTG;

% ===== 4. Fazer previsão (SEM treinar de novo)
Y_pred = trainedModel.predictFcn(X);

% ===== 5. Criar eixo X (igual ao gráfico do app)
X_plot = (1:length(Y_real))';

% ===== 6. Salvar os dados =====
T_export = table(X_plot, Y_real, Y_pred);
writetable(T_export, 'daddos_GPR22features.csv');

% (Opcional) salvar em .mat também
save('dados_plot.mat', 'X_plot', 'Y_real', 'Y_pred');

% ===== 7. (Opcional) recriar o gráfico =====
figure
scatter(X_plot, Y_real, 'b')
hold on
scatter(X_plot, Y_pred, 'y')
legend('Real', 'Previsto')
xlabel('Record number')
ylabel('Valor')
title('Real vs Previsto')