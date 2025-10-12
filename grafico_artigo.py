import matplotlib.pyplot as plt
import numpy as np

# Parâmetros
plt.rcParams.update({
    'lines.linewidth':2,
    'axes.spines.bottom': False,
    'axes.spines.left': False,
    'axes.spines.right': False,
    'axes.spines.top': False,
    'grid.linewidth': 3,
    'font.size': 16,
    'legend.fontsize': 10,
    'axes.labelsize': 14,
    'axes.titlesize':14,
    'xtick.labelsize':12,
    'ytick.labelsize':12,
    "contour.negative_linestyle":'solid',
    })
# Concatenando tudo
velocidade_vento = [
    0, 1, 6, 7, 8.5, 12.5, 14.5, 18.5, 5, 12, 21, 25.5, 10, 17.5, 27,
    9.5, 2, 4, 7.5, 21.5, 22, 13.5, 26, 11, 2.5,
    6.5, 24, 11.5, 16, 1.5, 3, 8, 9, 17, 19, 19.5, 20.5, 5.5, 13,
    15.5, 3.5, 4.5, 10.5, 15, 20, 23, 18, 26.5, 23.5, 0.5, 14, 22.5, 24.5,
    25, 16.5
]
potencia= [
    0, 0, 555, 890, 1581, 2500, 2500, 2500, 306, 2500, 2500, 0, 2261, 2500, 0, 0,
    2078, 0, 0, 133, 1097, 0, 2500, 2500, 2500, 0, 0, 2468, 0, 0, 0, 0, 712, 2500,
    0, 2500, 2500, 0, 0, 7, 1330, 1832, 2500, 2500, 2500, 423, 2500, 0,
    68, 212, 2389, 2500, 0, 0, 
    0
]
x_grafico=np.sort(velocidade_vento)
y_grafico=np.sort(potencia)
print(x_grafico)
print(y_grafico)
vp=10.5
vn=19
vc=27
Pn=2500
# Plotagem
plt.figure(figsize=(6, 5))
plt.plot(x_grafico, y_grafico, color='red')
plt.plot([vc,vc],[Pn,0],color='red')
plt.plot([vc,35],[0,0],color='red')

# Rótulos dos eixos
plt.xlabel('Velocidade do Vento')
plt.ylabel('Potência gerada')
plt.xticks([0, vp, vn, vc], ['$0$', '$v_p$', '$v_n$', '$v_c$'])
plt.yticks([0, 2500], ['$0$', '$P_n$'])
plt.grid(True,linewidth=1)
plt.title('Curva de potência gerada')

for xpos in [vp,vn,vc]:
    plt.plot([xpos, xpos], [0, Pn], 'b--')  # linha vermelha tracejada

# Adicionando os textos das regiões
plt.text(vp/2 ,Pn / 2, 'Região 1', ha='center', fontsize=18)
plt.text((vp + vn) / 2, Pn / 2, 'Região 2', ha='center', fontsize=18)
plt.text((vn + vc) / 2, Pn / 2, 'Região 3', ha='center', fontsize=18)
plt.text(vc+3, Pn / 2, 'Região 4', ha='center', fontsize=18)

plt.tight_layout()
plt.show()