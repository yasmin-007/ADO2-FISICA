import numpy as np


'''
g → gravidade
m1 → massa do bloco no plano
m2 → massa pendurada
theta → ângulo do plano
mu_s → coeficiente de atrito estático
mu_k → coeficiente de atrito cinético
'''
def calcular_sistema(m1,m2,theta,mu_s,mu_k):

    g = 9.81

    theta_rad = np.radians(theta)

    #CALCULANDO A NORMAL
    N = m1 * g * np.cos(theta_rad)
    #CALCULANDO A FORÇA MOTRIZ
    F_motriz = m2 * g - m1 * g * np.sin(theta_rad)

    #CALCULANDO ATRITO ESTÁTICO MÁXIMO
    F_atrito_max = mu_s * N

    #Verificando se o bloco consegue ficar parado

    if abs(F_motriz) <= F_atrito_max:
        a = 0
        estado = "Equilíbrio estático"
    else:
        a = (F_motriz - mu_k * N * np.sign(F_motriz)) / (m1 + m2)
        estado = "Movimento"

    return a, N, F_motriz, estado

#CALCULANDO O MOVIMENTO ATRÁVES DO MRUV

def calcular_movimento(a, x0=0, v0=0, tempo_max=10, pontos=200):
    t = np.linspace(0, tempo_max, pontos)

    x = x0 + v0 * t + 0.5 * a * t ** 2

    v = v0 + a * t

    return t, x, v

#CALCULANDO A TRAÇÃO

def calcular_tracao(m2,a):

    g=9.81

    T = m2 * (g-a)

    return T


# ---------------------------------------------------------------
# CONEXÃO COM A INTERFACE
# A interface chama funcao_plano(m1, m2, theta, mu, t) e espera
# receber: x, v, a, tracao, situacao
# (a interface tem um único slider de atrito, então mu_s = mu_k = mu)
# ---------------------------------------------------------------
def funcao_plano(m1, m2, theta, mu, t):
    a, N, F_motriz, estado = calcular_sistema(m1, m2, theta, mu, mu)
    tracao = calcular_tracao(m2, a)

    # MRUV sobre o vetor de tempo da interface (mesmas fórmulas de calcular_movimento)
    t = np.asarray(t, dtype=float)
    x = 0.5 * a * t ** 2
    v = a * t

    return x, v, float(a), float(tracao), estado