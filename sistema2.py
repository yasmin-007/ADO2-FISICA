import numpy as np

'''
m → massa
v → velocidade tangencial
R → raio da trajetória
t → vetor de tempo
'''

def funcao_centripeta(m, v, R, t):
    """
    SISTEMA 2 — força centrípeta (MCU).
    Entradas:
        m (kg), v (m/s), R (m), t (vetor, s)
    Retorna:
        x(t), y(t), omega (rad/s), Fc (N)
    """
    # Velocidade angular ω = v / R
    omega = v / R

    # Trajetória circular: x(t) = R cos(ωt), y(t) = R sin(ωt)
    x = R * np.cos(omega * t)
    y = R * np.sin(omega * t)

    # Força centrípeta Fc = m v² / R = m ω² R
    Fc = m * v**2 / R

    return x, y, omega, Fc