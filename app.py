import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from pyvolt_classes import Capacitor, Circuito, FonteTensao, Resistor

st.set_page_config(
    page_title="PyVolt - Simulador de Circuitos CC",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ PyVolt: Simulador Interativo de Circuitos CC")
st.markdown(
    "Simulação de circuitos de corrente contínua com resistores em série ou"
    " paralelo e carga de um capacitor (circuito RC)."
)

# ---------------- Painel lateral ----------------
st.sidebar.header("⚙️ Parâmetros do Circuito")

tipo_conexao = st.sidebar.selectbox(
    "Associação dos Resistores",
    options=["Série", "Paralelo"],
    help="Tipo de ligação entre os resistores R1 e R2.",
)
v_fonte_val = st.sidebar.slider(
    "Tensão da Fonte (V)", min_value=1.0, max_value=50.0, value=12.0, step=0.5
)
r1_val = st.sidebar.slider(
    "Resistência R1 (Ω)", min_value=10.0, max_value=5000.0, value=100.0, step=10.0
)
r2_val = st.sidebar.slider(
    "Resistência R2 (Ω)", min_value=10.0, max_value=5000.0, value=200.0, step=10.0
)
c1_uf = st.sidebar.slider(
    "Capacitância C1 (µF)", min_value=1.0, max_value=1000.0, value=100.0, step=5.0
)

try:
    # ---------------- Camada POO ----------------
    circuito = Circuito(tipo_conexao="serie" if tipo_conexao == "Série" else "paralelo")
    resistor1 = Resistor("R1", r1_val)
    resistor2 = Resistor("R2", r2_val)
    capacitor1 = Capacitor("C1", c1_uf * 1e-6)  # µF -> F

    for comp in (FonteTensao("V1", v_fonte_val), resistor1, resistor2, capacitor1):
        circuito.adicionar_componente(comp)

    req = circuito.calcular_req()
    corrente = circuito.calcular_corrente_total()
    pot_total = circuito.calcular_potencia_total()
    tau = capacitor1.calcular_constante_tempo(req)

    # ---------------- Indicadores ----------------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Resistência Eq. (Req)", f"{req:.2f} Ω")
    col2.metric("Corrente Inicial I(0)", f"{corrente * 1000:.2f} mA")
    col3.metric("Constante de Tempo (τ)", f"{tau * 1000:.2f} ms")
    col4.metric("Potência Total Dissipada", f"{pot_total:.4f} W")

    st.subheader("📈 Curva de Carga do Capacitor V(t)")

    # ---------------- Gráfico ----------------
    t_vetor = np.linspace(0, 5 * tau, 500)
    v_t = capacitor1.tensao_carga(t_vetor, v_fonte_val, req)
    v_tau = v_fonte_val * 0.632

    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot(t_vetor * 1000, v_t, color="#0066CC", linewidth=2.5,
            label="$V_C(t)$ (tensão no capacitor)")
    ax.axhline(v_tau, color="red", linestyle="--", alpha=0.7,
               label=f"63,2% de V ({v_tau:.2f} V)")
    ax.axvline(tau * 1000, color="green", linestyle="--", alpha=0.7,
               label=f"1τ = {tau * 1000:.2f} ms")
    ax.plot(tau * 1000, v_tau, "ko", zorder=5)
    ax.set_xlabel("Tempo (ms)")
    ax.set_ylabel("Tensão (V)")
    ax.set_ylim(0, v_fonte_val * 1.05)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="lower right")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    # ---------------- Detalhes ----------------
    with st.expander("📋 Componentes e potência por resistor"):
        for comp in circuito.componentes:
            st.write(f"- {comp.obter_info()}")
        for r in (resistor1, resistor2):
            i_r = circuito.calcular_corrente_resistor(r)
            st.write(
                f"- {r.nome}: I = {i_r * 1000:.2f} mA, "
                f"P = {r.calcular_potencia(i_r):.4f} W"
            )

except ZeroDivisionError as e:
    st.error(f"⚠️ Curto-circuito: {e}")
except Exception as e:
    st.error(f"Erro no processamento do circuito: {e}")
