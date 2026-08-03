# -*- coding: utf-8 -*-
"""
Created on Wed Dec 18 20:03:47 2024

@author: daniel friedemann
"""

import numpy as np
import pandas as pd

# Dados de entrada do sistema
a = 1 # tap do regulador; tap zero = 1, pois não tem alteração de tensão de um lado para o outro
tap = 0

#Grandezas base
Ibase = 2510 #A
Vbase = 23 #kV
Sbase = 100e3 #kVA 

#Regulador 301
# Faixa de 2V, RTP de 191,7, nível 122V
V301 = 23.3874 #V
V301_pu = V301 / Vbase

#Regulador 313
# Faixa de 1,5V, RTP de 192,5, nível 123V
V313 = 23.6775
V313_pu = V313 / Vbase

#Regulador 309
# Faixa de 1,5%, nível 23250V
V309 = 23.25
faixa_309 = 1./100
V309_pu = V309 / Vbase
Nsteps = 16 # 16 steps pra cima ou pra baixo, total 32 steps
V_reg_max = 10/100 #regulação de 10%
V_reg_step = V_reg_max / Nsteps
V309_pu_lim_superior = V309_pu + faixa_309
V309_pu_lim_inferior = V309_pu - faixa_309
corrente_insensibilidade = 2/100*200 #costuma ser 2% da corrente nominal do banco regulador
corrente_insensibilidade_pu = corrente_insensibilidade / Ibase

# impedâncias de entrada
Z1 = complex(0.0930, 1.736)
Z2 = complex(0.0950, 1.774)
Z3 = complex(1.316, 2.101)
Z4 = complex(2.744, 3.13)
Z5 = Z4 #considerando o banco regulador ideal
Z6 = complex(4.09, 3.865)
Z7 = complex(2.910, 3.222)

Z12 = Z2 - Z1
Z23 = Z3 - Z2
Z34 = Z4 - Z3
Z45 = Z5 - Z4
Z56 = Z6 - Z5
Z57 = Z7 - Z5

S_558_max = complex(np.sum([847, 841, 347]), np.sum([162, 220, 80]))
S_579_max = complex(np.sum([2620, 1624, 2210]), np.sum([618,389,378]))
S_504_max = complex(np.sum([862, 881, 596]), np.sum([235, 232, 139]))
S_86522_max = complex(840, 375)

S_max_GD_PlanaltoAlegre = complex(2500, 0)
S_max_GD_PlanaltoAlegre_pu = S_max_GD_PlanaltoAlegre / Sbase

S_max_GD_Barra7 = complex(700, 0)
S_max_GD_Barra7_pu = S_max_GD_Barra7 / Sbase

S_max_GD_SaoCarlos = complex(5600, 0)
S_max_GD_SaoCarlos_pu = S_max_GD_SaoCarlos / Sbase

PMS_6_Smax = np.array([0, S_579_max - S_558_max - S_504_max, S_504_max, 0, 0, S_86522_max, S_558_max - S_86522_max])
PMS_6_SMax_pu = PMS_6_Smax / Sbase

# aplicando um fator de redução da carga pra ficar mais típico
# cargas estão concentradas e para levar o alimentador para carga leve
indice_reducao_PMS = 1
PMS_6_SMax_pu = PMS_6_SMax_pu * indice_reducao_PMS
PMS_6_Smax = PMS_6_Smax * indice_reducao_PMS

indice_GD_On_PlanaltoAlegre = 0
indice_GD_On_Barra7 = 0
indice_GD_On_SaoCarlos = 0.3


# print(PMS_6_Smax)
# print(PMS_6_SMax_pu)

modo_309 = 2 # 1 = cogeração e 2 = bidirecional
if (modo_309 == 1): print("Modo Cogeração")
elif(modo_309 == 2): print("Modo bidirecional")

# início dos cálculos:
#iteração FORWARD

V_PMS = np.array([complex(1,0), complex(1,0), complex(1,0), complex(1,0), complex(1,0), complex(1,0), complex(1,0)])
V_controle = 3
j = 0
# for j in range(0,14):
while((V_controle > V309_pu_lim_superior or V_controle < V309_pu_lim_inferior) and j <= 20 and tap <= 16 and tap >= -16):
    
    f_correcao = 3
    erro = 1
    i = 0
    # V_PMS = np.array([complex(1,0), complex(1,0), complex(1,0), complex(1,0), complex(1,0), complex(1,0), complex(1,0)])
    while (erro > 0.0001 and i <= 100):    
        i = i + 1
        I7 = (PMS_6_SMax_pu[7-1] / V_PMS[7-1]).conjugate()  
        
        V_PMS[5-1] = V_PMS[7-1] + Z57*I7
        # print("V5 = " , abs(V_PMS[5-1]))
        
        I6 = ((PMS_6_SMax_pu[6-1] - S_max_GD_PlanaltoAlegre_pu * indice_GD_On_PlanaltoAlegre) / V_PMS[6-1]).conjugate()
        # print(I6)
        V_PMS[6-1] = V_PMS[5-1] - Z56 * I6
        # print("V6 = " , abs(V_PMS[6-1]))
        
        V_PMS[4-1] = V_PMS[5-1] / a
        I45 = (I6 + I7)
        
        I34 = (I45) * a
        V_PMS[3-1] = V_PMS[4-1] + Z34 * I34
        
        I3 = ((PMS_6_SMax_pu[3-1]) / V_PMS[3-1]).conjugate() #carga da barra 3
        I23 = I3 + I34
        V_PMS[2-1] = V_PMS[3-1] + Z23 * I23
        
        I2 = ((PMS_6_SMax_pu[2-1] - S_max_GD_SaoCarlos_pu * indice_GD_On_SaoCarlos)/ V_PMS[2-1]).conjugate() #carga da barra 2
        I12 = I2 + I23
        V_PMS[1-1] = V_PMS[2-1] + Z12 * I12
    
        
        f_correcao = abs(V313_pu) / abs(V_PMS[1-1])
        erro = abs(f_correcao - 1)
        V_PMS = V_PMS * f_correcao
    
    # print("I45 ", I45, abs(I45), np.angle(I45))
    if (I45.real > 0): print('Fluxo direto')
    elif(I45.real < 0): print('Fluxo reverso')
    txt = "[B1={:.4f}, B2={:.4f}, B3={:.4f}, B4={:.4f}, B5={:.4f}, B6={:.4f}, B7={:.4f}] "
    
    print(txt.format(abs(V_PMS[0]), abs(V_PMS[1]), abs(V_PMS[2]), abs(V_PMS[3]), abs(V_PMS[4]), abs(V_PMS[5]), abs(V_PMS[6])))
    
    
    if (modo_309 == 1 or (modo_309 == 2 and I45.real > 0)): 
        # print('Modo cogeração')
        V_controle = abs(V_PMS[5-1])
        txt = 'V_controle: {:.4f} | V_lim_inferior: {:.4f} | V_lim_superior: {:.4f}'
        print(txt.format(V_controle, V309_pu_lim_inferior, V309_pu_lim_superior))
        if (V_controle < V309_pu_lim_inferior and abs(I45) > corrente_insensibilidade_pu):
            j = j + 1 # um comutamento a mais
            a = a + V_reg_step
            tap = tap + 1
            txt = 'cont comutações: {:d}->{:d} Tap: {:d}->{:d} a: {:.5f}->{:.5f}'
            print(txt.format(j-1, j, tap-1, tap, a-V_reg_step, a))
            print('\n-------------------------------------------')
        elif (V_controle > V309_pu_lim_superior and abs(I45) > corrente_insensibilidade_pu): 
            j = j + 1 # um comutamento a mais
            a = a - V_reg_step
            tap = tap - 1
            txt = 'cont comutações: {:d}->{:d} Tap: {:d}->{:d} a: {:.5f}->{:.5f}'
            print(txt.format(j-1, j, tap+1, tap, a+V_reg_step, a))
            print('\n-------------------------------------------')
    elif (modo_309 == 2 and I45.real < 0): 
        # preciso analisar o sentido da corrente para definir qual será o lado do banco regulador utilizado como referência para comutação
        # caso o sentido seja normal, regula o lado carga do banco. Neste estudo, barra 5.
        # caso o sentido seja reverso, regula o lado fonte do banco. Neste estudo, barra 4
        V_controle = abs(V_PMS[4-1])
        txt = 'V_controle: {:.4f} | V_lim_inferior: {:.4f} | V_lim_superior: {:.4f}'
        print(txt.format(V_controle, V309_pu_lim_inferior, V309_pu_lim_superior))
        if (V_controle < V309_pu_lim_inferior and abs(I45) > corrente_insensibilidade_pu):
            j = j + 1 # um comutamento a mais
            a = a - V_reg_step
            tap = tap - 1
            txt = 'cont comutações: {:d}->{:d} Tap: {:d}->{:d} a: {:.5f}->{:.5f}'
            print(txt.format(j-1, j, tap+1, tap, a+V_reg_step, a))
            print('\n-------------------------------------------')
        elif (V_controle > V309_pu_lim_superior and abs(I45) > corrente_insensibilidade_pu): 
            j = j + 1 # um comutamento a mais
            a = a + V_reg_step
            tap = tap + 1
            txt = 'cont comutações: {:d}->{:d} Tap: {:d}->{:d} a: {:.5f}->{:.5f}'
            print(txt.format(j-1, j, tap-1, tap, a-V_reg_step, a))
            print('\n-------------------------------------------')

if (tap > 16 or tap < -16): 
    txt = "\nFIM - REGULADOR DE TENSÃO BLOQUEADO!! \nQtde de comutações totais: {:d}, TAP final: {:d}"
    print(txt.format(j-1, tap-1))
else:
    txt = "\nFIM\nQtde de comutações totais: {:d}, TAP final: {:d}"
    print(txt.format(j, tap))
    
    # txt = 'V_controle: {:.4f} | Vajuste: {:.4f}'
    # print(txt.format(V_controle, V309_pu_lim_inferior))
    # txt = 'cont comutações: {:d} Tap: {:d} a: {:.5f}'
    # print(txt.format(j, tap, a))
    # # print('cont comutações: ' , j, ' Tap: ', tap, ' a: ', a)
    # print('------------------------')
    
# np.array([Z2-Z1, Z3-Z2, Z4-Z3, Z5-Z4, Z6-Z4])

# np.array([[0, 0, 0], [0, 1, 0]])


# [1, 0, 0, 0, 0, 0, 0]
# []