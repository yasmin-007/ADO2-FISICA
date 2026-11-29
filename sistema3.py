import numpy as np


def funcao_arrasto(m, coef, modo, t, g):
    """Calcula a queda a partir do repouso, com o sentido positivo para baixo."""

    if modo == "Linear":
        # Arrasto linear: m * dv/dt = mg - b*v.
        # Na velocidade terminal, o peso e o arrasto têm o mesmo módulo.
        b = coef
        tempo_caracteristico = m / b
        velocidade_terminal = m * g / b

        # Solução fechada: v(t) = vt * (1 - exp(-t/τ)).
        # expm1 mantém a precisão para tempos próximos de zero.
        velocidade = -velocidade_terminal * np.expm1(-t / tempo_caracteristico)
        distancia = velocidade_terminal * t - tempo_caracteristico * velocidade

    elif modo == "Quadrático":
        # Arrasto quadrático durante a queda: m * dv/dt = mg - c*v².
        c = coef
        velocidade_terminal = np.sqrt(m * g / c)
        z = g * t / velocidade_terminal

        velocidade = velocidade_terminal * np.tanh(z)

        # A integral de tanh(z) é ln(cosh(z)).
        # Esta forma evita estouro numérico para valores grandes de z.
        log_cosh = np.logaddexp(z, -z) - np.log(2)
        distancia = velocidade_terminal**2 / g * log_cosh

    else:
        raise ValueError("Escolha o modo 'Linear' ou 'Quadrático'.")

    # Queda livre a partir do repouso, para comparação nos gráficos.
    velocidade_livre = g * t
    distancia_livre = 0.5 * g * t**2

    return velocidade, distancia, velocidade_terminal, velocidade_livre, distancia_livre