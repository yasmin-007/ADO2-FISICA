import numpy as np


def funcao_centripeta(m, v, R, t):
    """Calcula a trajetória circular, a velocidade angular e a força centrípeta."""

    # No movimento circular uniforme, v = ωR.
    omega = v / R

    # A posição angular é ωt. A massa começa no ponto (R, 0).
    x = R * np.cos(omega * t)
    y = R * np.sin(omega * t)

    # Pela segunda lei de Newton, Fc = m * ac, com ac = v²/R.
    forca_centripeta = m * v**2 / R

    return x, y, omega, forca_centripeta