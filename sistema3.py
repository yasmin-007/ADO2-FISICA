import numpy as np

def funcao_arrasto(m, coef, modo, t, g):
    """
    Entradas: m (kg), coef (b ou c), modo ("Linear"/"Quadrático"), t (s), g (m/s²)
    Retorna:  v, y (com arrasto), v_term, v_livre, y_livre (queda livre)
    y positivo para baixo, partindo do repouso.
    """
    t = np.asarray(t, dtype=float)

    # Queda livre: m·a = m·g (MRUV)
    v_livre = g * t
    y_livre = 0.5 * g * t**2

    if modo == "Linear":
        # Arrasto -b·v: m·dv/dt = m·g - b·v
        b = coef
        v_term = m * g / b   # a = 0
        tau = m / b
        v = v_term * (1 - np.exp(-t / tau))
        y = v_term * t - v_term * tau * (1 - np.exp(-t / tau)) # ∫v dt
    else:
        # Arrasto -c·v|v|: m·dv/dt = m·g - c·v²
        c = coef
        v_term = np.sqrt(m * g / c)  # a = 0
        x = g * t / v_term
        v = v_term * np.tanh(x)
        y = (v_term**2 / g) * (np.logaddexp(x, -x) - np.log(2.0))   # ∫v dt

    return v, y, float(v_term), v_livre, y_livre