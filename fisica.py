from sistema1 import calcular_sistema, calcular_tracao
from sistema2 import funcao_centripeta
from sistema3 import funcao_arrasto


def funcao_plano(m1, m2, theta, mu, t):
    # O controle da interface usa o mesmo valor para o atrito estático e o cinético.
    aceleracao, _, _, situacao = calcular_sistema(m1, m2, theta, mu, mu)
    tracao = calcular_tracao(m2, aceleracao)

    # Movimento com aceleração constante, partindo do repouso e da posição zero.
    posicao = 0.5 * aceleracao * t**2
    velocidade = aceleracao * t

    return posicao, velocidade, aceleracao, tracao, situacao