import numpy as np
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg



# APARÊNCIA

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")



# FUNÇÕES
#        from fisica import funcao_plano, funcao_centripeta, funcao_arrasto
# ============================================================

def funcao_plano(m1, m2, theta, mu, t):
    """
    receber função do SISTEMA 1 — plano inclinado com atrito e tração.
    Entradas: m1, m2 (kg), theta (graus), mu (µs = µk), t (vetor, s)
    Retorna:  x (vetor), v (vetor), a (float, m/s²),
              tracao (float, N), situacao (texto: "Movimento" ou
              "Equilíbrio estático")
    """
    # receber função do plano inclinado
    x = np.zeros_like(t)
    v = np.zeros_like(t)
    a = 0.0
    tracao = 0.0
    situacao = "— (aguardando função)"
    return x, v, a, tracao, situacao


def funcao_centripeta(m, v, R, t):
    """
    receber função do SISTEMA 2 — força centrípeta (MCU).
    Entradas: m (kg), v (m/s), R (m), t (vetor, s)
    Retorna:  x (vetor), y (vetor), omega (float, rad/s), Fc (float, N)
    """
    # receber função da força centrípeta
    x = np.zeros_like(t)
    y = np.zeros_like(t)
    omega = 1.0   # não pode ser 0 (a interface usa para calcular o período)
    Fc = 0.0
    return x, y, omega, Fc


def funcao_arrasto(m, coef, modo, t, g):
    """
    receber função do SISTEMA 3 — queda com força de arrasto.
    Entradas: m (kg), coef (b ou c), modo ("Linear" ou "Quadrático"),
              t (vetor, s), g (m/s²)
    Retorna:  v (vetor, com arrasto), y (vetor, com arrasto),
              v_term (float, velocidade terminal),
              v_livre (vetor, queda livre), y_livre (vetor, queda livre)
    """
    # receber função do arrasto
    v = np.zeros_like(t)
    y = np.zeros_like(t)
    v_term = 1.0  # não pode ser 0 (a interface usa para escalar o gráfico)
    v_livre = np.zeros_like(t)
    y_livre = np.zeros_like(t)
    return v, y, v_term, v_livre, y_livre



# FUNÇÕES AUXILIARES DA INTERFACE


def formatar(valor, casas=2):
    """Número com vírgula decimal (padrão brasileiro)."""
    return f"{valor:.{casas}f}".replace(".", ",")


SISTEMAS = [
    "Plano inclinado",
    "Força centrípeta",
    "Força de arrasto"
]

TEMPO_PLANO = 5.0  # duração (s) do gráfico do plano inclinado


class Aplicativo(ctk.CTk):


    # CONSTRUÇÃO DE WIDGETS REUTILIZÁVEIS

    def criar_slider(self, pai, texto, minimo, maximo, inicial, unidade, comando):
        """Título + valor atual + slider. Chama `comando()` ao mover."""

        linha = ctk.CTkFrame(pai, fg_color="transparent")
        linha.pack(fill="x", padx=20, pady=(8, 2))

        rotulo = ctk.CTkLabel(
            linha,
            text=texto,
            font=("Segoe UI", 13),
            text_color="#A8A8A8"
        )
        rotulo.pack(side="left")

        valor = ctk.CTkLabel(
            linha,
            text="",
            font=("Segoe UI", 13, "bold"),
            text_color="white"
        )
        valor.pack(side="right")

        slider = ctk.CTkSlider(pai, from_=minimo, to=maximo)
        slider.set(inicial)
        slider.pack(padx=20, pady=(0, 8), fill="x")

        # Guarda referências no próprio slider para poder atualizá-las depois
        slider.info_rotulo = rotulo
        slider.info_valor = valor
        slider.info_unidade = unidade

        def ao_mover(_valor):
            self.mostrar_valor(slider)
            comando()

        slider.configure(command=ao_mover)
        self.mostrar_valor(slider)

        return slider

    def mostrar_valor(self, slider):
        slider.info_valor.configure(
            text=f"{formatar(slider.get())} {slider.info_unidade}"
        )

    def redefinir_slider(self, slider, minimo, maximo, inicial, titulo, unidade):
        """Muda faixa, valor, título e unidade de um slider já criado."""
        slider.configure(from_=minimo, to=maximo)
        slider.set(inicial)
        slider.info_rotulo.configure(text=titulo)
        slider.info_unidade = unidade
        self.mostrar_valor(slider)

    def criar_titulo_secao(self, pai, texto):
        ctk.CTkLabel(
            pai,
            text=texto,
            font=("Segoe UI", 11, "bold"),
            text_color="#777777"
        ).pack(padx=20, pady=(15, 8), anchor="w")

    def criar_resultado(self, pai, texto_inicial):
        rotulo = ctk.CTkLabel(
            pai,
            text=texto_inicial,
            font=("Segoe UI", 14),
            text_color="white",
            wraplength=290,
            justify="left"
        )
        rotulo.pack(padx=20, pady=(4, 6), anchor="w")
        return rotulo

    def estilizar_eixo(self, ax, xlabel, ylabel):
       # Aplica o tema escuro a um eixo do matplotlib.
        ax.set_facecolor("#181818")
        ax.set_xlabel(xlabel, color="#A8A8A8", fontsize=11)
        ax.set_ylabel(ylabel, color="#A8A8A8", fontsize=11)
        ax.tick_params(colors="#A8A8A8")
        ax.grid(True, color="#404040", linestyle="--", linewidth=0.8, alpha=0.6)
        for borda in ax.spines.values():
            borda.set_color("#404040")

    def estilizar_legenda(self, ax):
        ax.legend(
            facecolor="#282828",
            edgecolor="#404040",
            labelcolor="white",
            fontsize=9
        )


    # TROCA DE SISTEMA

    def trocar_sistema(self, escolha):
        self.parar_animacao()

        self.painel_plano.pack_forget()
        self.painel_centripeta.pack_forget()
        self.painel_arrasto.pack_forget()

        if escolha == "Plano inclinado":
            self.painel_plano.pack(fill="both", expand=True)
            self.titulo_grafico.configure(text="Plano Inclinado")
            self.subtitulo_grafico.configure(
                text="Posição e velocidade do bloco × tempo."
            )
            self.atualizar_plano()

        elif escolha == "Força centrípeta":
            self.painel_centripeta.pack(fill="both", expand=True)
            self.titulo_grafico.configure(text="Força Centrípeta")
            self.subtitulo_grafico.configure(
                text="Trajetória circular da massa presa ao fio (vista de cima)."
            )
            self.atualizar_centripeta()

        elif escolha == "Força de arrasto":
            self.painel_arrasto.pack(fill="both", expand=True)
            self.titulo_grafico.configure(text="Força de Arrasto")
            self.subtitulo_grafico.configure(
                text="Queda com arrasto × queda livre (sem arrasto)."
            )
            self.atualizar_arrasto()

    # JANELA

    def __init__(self):
        super().__init__()

        self.title("Leis de Newton — Física")
        self.geometry("1400x850")
        self.minsize(1150, 720)

        # Cores
        self.COR_SIDEBAR = "#161616"
        self.COR_FUNDO = "#202020"
        self.COR_PAINEL = "#282828"

        # Controle da animação da força centrípeta
        self.anim_id = None
        self.t_anim = 0.0
        self.dt_anim = 0.03
        self.periodo_anim = 1.0
        self.params_centripeta = (1.0, 1.0, 1.0)
        self.ponto_centripeta = None
        self.fio_centripeta = None

        # Colunas da janela: sidebar + conteúdo
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR

        self.sidebar = ctk.CTkFrame(
            self,
            width=240,
            corner_radius=0,
            fg_color=self.COR_SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="Leis de\nNewton",
            font=("Segoe UI", 24, "bold"),
            text_color="white",
            justify="left"
        ).pack(padx=20, pady=(30, 10), anchor="w")

        ctk.CTkLabel(
            self.sidebar,
            text="Simulação interativa",
            font=("Segoe UI", 12),
            text_color="#A8A8A8"
        ).pack(padx=20, pady=(0, 25), anchor="w")

        ctk.CTkLabel(
            self.sidebar,
            text="SISTEMA",
            font=("Segoe UI", 11, "bold"),
            text_color="#777777"
        ).pack(padx=20, pady=(5, 8), anchor="w")

        # Menu para escolher qual dos três sistemas simular
        self.sistema = ctk.StringVar(value=SISTEMAS[0])

        self.menu_sistemas = ctk.CTkOptionMenu(
            self.sidebar,
            variable=self.sistema,
            values=SISTEMAS,
            command=self.trocar_sistema,
            width=200,
            height=40
        )
        self.menu_sistemas.pack(padx=20, pady=(0, 20), anchor="w")

        ctk.CTkLabel(
            self.sidebar,
            text="Mecânica e Física Moderna",
            font=("Segoe UI", 11),
            text_color="#A8A8A8"
        ).pack(padx=20, side="bottom", anchor="w", pady=(0, 20))


        # ÁREA PRINCIPAL

        self.conteudo = ctk.CTkFrame(
            self,
            fg_color=self.COR_FUNDO,
            corner_radius=0
        )
        self.conteudo.grid(row=0, column=1, sticky="nsew")
        self.conteudo.grid_columnconfigure(0, weight=1)
        self.conteudo.grid_rowconfigure(1, weight=1)

        # Cabeçalho
        cabecalho = ctk.CTkFrame(self.conteudo, fg_color="transparent")
        cabecalho.grid(row=0, column=0, sticky="ew", padx=30, pady=(25, 15))

        ctk.CTkLabel(
            cabecalho,
            text="Simulação interativa",
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        ).pack(anchor="w")

        ctk.CTkLabel(
            cabecalho,
            text="Altere os parâmetros e acompanhe o comportamento do sistema em tempo real.",
            font=("Segoe UI", 13),
            text_color="#A8A8A8"
        ).pack(anchor="w", pady=(4, 0))

        # Duas colunas: esquerda = controles/resultados, direita = gráfico
        area = ctk.CTkFrame(self.conteudo, fg_color="transparent")
        area.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 25))
        area.grid_columnconfigure(0, weight=0, minsize=340)
        area.grid_columnconfigure(1, weight=1)
        area.grid_rowconfigure(0, weight=1)

        # Painel de controles (rolável, para sempre caber na tela)
        self.painel_controles = ctk.CTkScrollableFrame(
            area,
            fg_color=self.COR_PAINEL,
            corner_radius=14
        )
        self.painel_controles.grid(row=0, column=0, sticky="nsew", padx=(0, 15))


        # PAINEL DO GRÁFICO


        self.painel_grafico = ctk.CTkFrame(
            area,
            fg_color=self.COR_PAINEL,
            corner_radius=14
        )
        self.painel_grafico.grid(row=0, column=1, sticky="nsew")

        self.titulo_grafico = ctk.CTkLabel(
            self.painel_grafico,
            text="Simulação",
            font=("Segoe UI", 20, "bold"),
            text_color="white"
        )
        self.titulo_grafico.pack(padx=20, pady=(20, 0), anchor="w")

        self.subtitulo_grafico = ctk.CTkLabel(
            self.painel_grafico,
            text="Representação gráfica do sistema selecionado.",
            font=("Segoe UI", 12),
            text_color="#A8A8A8"
        )
        self.subtitulo_grafico.pack(padx=20, pady=(3, 10), anchor="w")


        self.figura = Figure(figsize=(7, 5), layout="constrained")
        self.figura.patch.set_facecolor(self.COR_PAINEL)

        self.canvas = FigureCanvasTkAgg(self.figura, master=self.painel_grafico)
        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )


        # PAINEL: PLANO INCLINADO


        self.painel_plano = ctk.CTkFrame(
            self.painel_controles,
            fg_color="transparent"
        )

        # Sliders sugeridos pelo enunciado: m1, m2, θ (0° a 80°), µk (0 a 1)
        self.slider_m1 = self.criar_slider(
            self.painel_plano, "Massa m₁", 0.1, 100, 5, "kg",
            self.atualizar_plano
        )
        self.slider_m2 = self.criar_slider(
            self.painel_plano, "Massa m₂", 0.1, 100, 5, "kg",
            self.atualizar_plano
        )
        self.slider_theta = self.criar_slider(
            self.painel_plano, "Ângulo θ", 0, 80, 30, "°",
            self.atualizar_plano
        )
        self.slider_mu = self.criar_slider(
            self.painel_plano, "Coeficiente de atrito µk", 0, 1, 0.1, "",
            self.atualizar_plano
        )

        self.criar_titulo_secao(self.painel_plano, "RESULTADOS")

        self.resultado_aceleracao = self.criar_resultado(
            self.painel_plano, "Aceleração: —"
        )
        self.resultado_tracao = self.criar_resultado(
            self.painel_plano, "Força de tração: —"
        )
        self.resultado_situacao = self.criar_resultado(
            self.painel_plano, "Situação: —"
        )


        # PAINEL: FORÇA CENTRÍPETA


        self.painel_centripeta = ctk.CTkFrame(
            self.painel_controles,
            fg_color="transparent"
        )

        # Sliders sugeridos pelo enunciado: R, v, m
        self.slider_raio = self.criar_slider(
            self.painel_centripeta, "Raio R", 0.5, 20, 5, "m",
            self.atualizar_centripeta
        )
        self.slider_velocidade = self.criar_slider(
            self.painel_centripeta, "Velocidade tangencial v", 0.5, 30, 10, "m/s",
            self.atualizar_centripeta
        )
        self.slider_massa_centripeta = self.criar_slider(
            self.painel_centripeta, "Massa m", 0.1, 50, 2, "kg",
            self.atualizar_centripeta
        )

        self.criar_titulo_secao(self.painel_centripeta, "RESULTADOS")

        self.resultado_forca_centripeta = self.criar_resultado(
            self.painel_centripeta, "Força centrípeta: —"
        )
        self.resultado_omega = self.criar_resultado(
            self.painel_centripeta, "Velocidade angular ω: —"
        )

        # PAINEL: FORÇA DE ARRASTO


        self.painel_arrasto = ctk.CTkFrame(
            self.painel_controles,
            fg_color="transparent"
        )

        # Seleção do modelo de arrasto (linear ou quadrático)
        self.criar_titulo_secao(self.painel_arrasto, "MODELO DE ARRASTO")

        self.modo_arrasto = ctk.CTkSegmentedButton(
            self.painel_arrasto,
            values=["Linear", "Quadrático"],
            command=self.trocar_modo_arrasto
        )
        self.modo_arrasto.set("Linear")
        self.modo_arrasto.pack(padx=20, pady=(0, 8), fill="x")

        # Sliders: m, coeficiente (b ou c) e g (terceiro parâmetro exigido)
        self.slider_massa_arrasto = self.criar_slider(
            self.painel_arrasto, "Massa m", 0.1, 100, 10, "kg",
            self.atualizar_arrasto
        )
        self.slider_coeficiente = self.criar_slider(
            self.painel_arrasto, "Coeficiente de arrasto b", 0.1, 50, 10, "kg/s",
            self.atualizar_arrasto
        )
        self.slider_gravidade = self.criar_slider(
            self.painel_arrasto, "Gravidade g", 1.6, 24.8, 9.81, "m/s²",
            self.atualizar_arrasto
        )

        self.criar_titulo_secao(self.painel_arrasto, "RESULTADOS")

        self.resultado_velocidade_terminal = self.criar_resultado(
            self.painel_arrasto, "Velocidade terminal (fórmula): —"
        )
        self.resultado_v_curva = self.criar_resultado(
            self.painel_arrasto, "Velocidade no fim da curva: —"
        )
        self.resultado_v_livre = self.criar_resultado(
            self.painel_arrasto, "Queda livre no mesmo instante: —"
        )

        # Começa no plano inclinado
        self.protocol("WM_DELETE_WINDOW", self.fechar)
        self.trocar_sistema(SISTEMAS[0])


    # PLANO INCLINADO


    def atualizar_plano(self):
        m1 = self.slider_m1.get()
        m2 = self.slider_m2.get()
        theta = self.slider_theta.get()
        mu = self.slider_mu.get()

        # Vetor de tempo que será entregue à função
        t = np.linspace(0, TEMPO_PLANO, 300)

        # CHAMADA: sistema 1 (plano inclinado)
        # Esperado: x(t), v(t), a, tração, situação
        x, v, a, tracao, situacao = funcao_plano(m1, m2, theta, mu, t)

        # Resultados na tela
        self.resultado_aceleracao.configure(
            text=f"Aceleração: {formatar(a)} m/s²"
        )
        self.resultado_tracao.configure(
            text=f"Força de tração: {formatar(tracao)} N"
        )
        self.resultado_situacao.configure(
            text=f"Situação: {situacao}"
        )

        # Gráficos: posição e velocidade × tempo
        self.figura.clear()

        ax_x = self.figura.add_subplot(2, 1, 1)
        ax_v = self.figura.add_subplot(2, 1, 2, sharex=ax_x)

        ax_x.plot(t, x, linewidth=2, color="#2FA572")
        self.estilizar_eixo(ax_x, "", "Posição x (m)")
        ax_x.tick_params(labelbottom=False)

        ax_v.plot(t, v, linewidth=2, color="#3B8ED0")
        self.estilizar_eixo(ax_v, "Tempo (s)", "Velocidade v (m/s)")

        self.canvas.draw_idle()


    # FORÇA CENTRÍPETA


    def atualizar_centripeta(self):
        m = self.slider_massa_centripeta.get()
        v = self.slider_velocidade.get()
        R = self.slider_raio.get()

        self.parar_animacao()

        # CHAMADA: sistema 2 (força centrípeta)
        # 1ª chamada com um único instante, só para obter ω e Fc
        # (a interface precisa de ω para saber o período da volta).
        # Esperado: x(t), y(t), ω, Fc
        _, _, omega, Fc = funcao_centripeta(m, v, R, np.array([0.0]))

        # Período de uma volta completa, a partir do ω devolvido
        periodo = 2 * np.pi / omega
        t = np.linspace(0, periodo, 300)

        # CHAMADA: mesma função, agora sobre uma volta inteira
        x, y, omega, Fc = funcao_centripeta(m, v, R, t)

        self.resultado_forca_centripeta.configure(
            text=f"Força centrípeta: {formatar(Fc)} N"
        )
        self.resultado_omega.configure(
            text=f"Velocidade angular ω: {formatar(omega)} rad/s"
        )

        # Gráfico: trajetória circular
        self.figura.clear()
        ax = self.figura.add_subplot(1, 1, 1)

        ax.plot(x, y, linewidth=1.5, linestyle="--", color="#777777")
        ax.plot([0], [0], "+", color="#A8A8A8", markersize=10)
        self.fio_centripeta, = ax.plot([0, x[0]], [0, y[0]],
                                       linewidth=1.5, color="#A8A8A8")
        self.ponto_centripeta, = ax.plot([x[0]], [y[0]], "o",
                                         markersize=12, color="#2FA572")

        self.estilizar_eixo(ax, "x (m)", "y (m)")
        ax.set_xlim(-1.25 * R, 1.25 * R)
        ax.set_ylim(-1.25 * R, 1.25 * R)
        ax.set_aspect("equal", adjustable="box")

        self.canvas.draw_idle()

        # Prepara e inicia a animação
        self.params_centripeta = (m, v, R)
        self.periodo_anim = periodo
        self.t_anim = 0.0
        # Limita o passo visual (≈0,3 rad por quadro) para rotações muito rápidas não virarem um borrão
        self.dt_anim = min(0.03, 0.3 / omega)
        self.animar_centripeta()

    def animar_centripeta(self):
        m, v, R = self.params_centripeta

        self.t_anim = (self.t_anim + self.dt_anim) % self.periodo_anim

        # CHAMADA: mesma função do sistema 2,
        # avaliada em um único instante (vetor com 1 elemento)
        x, y, _, _ = funcao_centripeta(m, v, R, np.array([self.t_anim]))

        self.ponto_centripeta.set_data([x[0]], [y[0]])
        self.fio_centripeta.set_data([0, x[0]], [0, y[0]])
        self.canvas.draw_idle()

        self.anim_id = self.after(30, self.animar_centripeta)

    def parar_animacao(self):
        if self.anim_id is not None:
            self.after_cancel(self.anim_id)
            self.anim_id = None

    # FORÇA DE ARRASTO


    def trocar_modo_arrasto(self, modo):
        # O coeficiente muda de significado e de escala conforme o modelo
        if modo == "Linear":
            # F = -b·v
            self.redefinir_slider(
                self.slider_coeficiente, 0.1, 50, 10,
                "Coeficiente de arrasto b", "kg/s"
            )
        else:
            # F = -c·v|v|
            self.redefinir_slider(
                self.slider_coeficiente, 0.01, 5, 1,
                "Coeficiente de arrasto c", "kg/m"
            )
        self.atualizar_arrasto()

    def atualizar_arrasto(self):
        m = self.slider_massa_arrasto.get()
        coef = self.slider_coeficiente.get()
        g = self.slider_gravidade.get()
        modo = self.modo_arrasto.get()

        # <<< CHAMADA: sistema 3 (força de arrasto)
        # 1ª chamada com um único instante, só para obter v_terminal
        # (a interface usa para escolher até que tempo desenhar).
        # Esperado: v(t), y(t) com arrasto, v_terminal,
        #           v(t) e y(t) da queda livre (sem arrasto)
        _, _, v_term, _, _ = funcao_arrasto(m, coef, modo, np.array([0.0]), g)

        # Tempo de simulação ≈ 5 × (v_terminal / g): a curva já saturou
        t_final = 5 * v_term / g
        t = np.linspace(0, t_final, 400)

        # <<< CHAMADA: mesma função, agora sobre o vetor t completo
        v, y, v_term, v_livre, y_livre = funcao_arrasto(m, coef, modo, t, g)

        self.resultado_velocidade_terminal.configure(
            text=f"Velocidade terminal (fórmula): {formatar(v_term)} m/s"
        )
        self.resultado_v_curva.configure(
            text=f"Velocidade da curva em t = {formatar(t_final, 1)} s: "
                 f"{formatar(v[-1])} m/s"
        )
        self.resultado_v_livre.configure(
            text=f"Queda livre em t = {formatar(t_final, 1)} s: "
                 f"{formatar(v_livre[-1])} m/s"
        )

        # Gráficos: v(t) e y(t), com arrasto × queda livre
        self.figura.clear()

        ax_v = self.figura.add_subplot(2, 1, 1)
        ax_y = self.figura.add_subplot(2, 1, 2, sharex=ax_v)

        ax_v.plot(t, v, linewidth=2, color="#2FA572", label="Com arrasto")
        ax_v.plot(t, v_livre, linewidth=1.5, linestyle="--",
                  color="#E5533D", label="Queda livre")
        ax_v.axhline(v_term, linewidth=1.2, linestyle=":",
                     color="#F2C94C", label="Velocidade terminal")
        self.estilizar_eixo(ax_v, "", "Velocidade v (m/s)")
        ax_v.set_ylim(0, 1.4 * v_term)   # mostra a saturação em v_terminal
        ax_v.tick_params(labelbottom=False)
        self.estilizar_legenda(ax_v)

        ax_y.plot(t, y, linewidth=2, color="#2FA572", label="Com arrasto")
        ax_y.plot(t, y_livre, linewidth=1.5, linestyle="--",
                  color="#E5533D", label="Queda livre")
        self.estilizar_eixo(ax_y, "Tempo (s)", "Distância percorrida (m)")
        self.estilizar_legenda(ax_y)

        self.canvas.draw_idle()

    # FECHAR JANELA

    def fechar(self):
        self.parar_animacao()
        self.destroy()


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    app = Aplicativo()
    app.mainloop()