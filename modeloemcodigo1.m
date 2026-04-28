% --- DICA: Edite a função 'trainRegressionModel.m' e mude a primeira linha para:
% function [trainedModel, validationRMSE, validationPredictions] = trainRegressionModel(trainingData)
% (Apenas adicione o 'validationPredictions' nos outputs da função)

% 3. Agora chame a função alterada:
[modelo, rmse, vPred] = trainRegressionModel(df_final_lags);

% 4. Agora você tem os vetores perfeitos para o CSV e para o Plot!
Y_real = df_final_lags.vento_WTG;
Y_pred = vPred; 
X_plot = (1:length(Y_real))';

% Salvar no CSV
T_export = table(X_plot, Y_real, Y_pred);
writetable(T_export, 'dados_identicos_ao_app.csv');

% Criar o Plot idêntico
figure('Color', 'w');
plot(X_plot, Y_real, '.', 'Color', [0 0.447 0.741], 'MarkerSize', 8); hold on;
plot(X_plot, Y_pred, '.', 'Color', [0.929 0.694 0.125], 'MarkerSize', 8);
legend('True', 'Predicted');
xlabel('Record number');
ylabel('Response (vento\_WTG)');
title(['Predictions: model 3 (Optimizable GPR) - RMSE: ', num2str(rmse)]);
grid on;