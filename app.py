import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from pyvolt_classes import Capacitor, Circuito, FonteTensao, Resistor

# Configuração inicial da página web
st.set_page_config(
    page_title="PyVolt - Simulador de Circuitos CC",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ PyVolt: Simulador Interativo de Circuitos CC")
st.markdown(
    "Aplicação em Python para análise e simulação de circuitos de corrente"
    " contínua (RC)."
)

# Painel lateral de configurações
st.sidebar.header("⚙️ Parâmetros do Circuito")

tipo_conexao = st.sidebar.selectbox(
    "Associação dos Resistores",
    options=["Série", "Paralelo"],
    help="Selecione o tipo de ligação entre os resistores R1 e R2.",
)

v_fonte_val = st.sidebar.slider(
    "Tensão da Fonte (V)", min_value=1.0, max_value=50.0, value=12.0, step=0.5
)
r1_val = st.sidebar.slider(
    "Resistência R1 (Ω)",
    min_value=10.0,
    max_value=5000.0,
    value=100.0,
    step=10.0,
)
r2_val = st.sidebar.slider(
    "Resistência R2 (Ω)",
    min_value=10.0,
    max_value=5000.0,
    value=200.0,
    step=10.0,
)
c1_uf = st.sidebar.slider(
    "Capacitância C1 (µF)",
    min_value=1.0,
    max_value=1000.0,
    value=100.0,
    step=5.0,
)
c1_val = c1_uf * 1e-6  # Converte µF para Farads

try:
  conexao_str = "serie" if tipo_conexao == "Série" else "paralelo"
  circuito = Circuito(tipo_conexao=conexao_str)

  fonte = FonteTensao("V1", v_fonte_val)
  resistor1 = Resistor("R1", r1_val)
  resistor2 = Resistor("R2", r2_val)
  capacitor1 = Capacitor("C1", c1_val)

  circuito.adicionar_componente(fonte)
  circuito.adicionar_componente(resistor1)
  circuito.adicionar_componente(resistor2)
  circuito.adicionar_componente(capacitor1)

  # Cálculos dos resultados
  req = circuito.calcular_req()
  corrente = circuito.calcular_corrente_total()
  pot_r1 = resistor1.calcular_potencia(corrente)
  pot_r2 = resistor2.calcular_potencia(corrente)
  tau = capacitor1.calcular_constante_tempo(req)

  # Exibição dos indicadores na tela
  col1, col2, col3, col4 = st.columns(4)
  col1.metric("Resistência Eq. (Req)", f"{req:.2f} Ω")
  col2.metric("Corrente Total (I)", f"{corrente * 1000:.2f} mA")
  col3.metric("Constante de Tempo (τ)", f"{tau * 1000:.2f} ms")
  col4.metric("Potência Total Dissipada", f"{(pot_r1 + pot_r2):.4f} W")

  st.write("---")
  st.subheader("📈 Curva de Carga do Capacitor V(t)")

  # Geração do gráfico Matplotlib
  t_max = 5 * tau if tau > 0 else 0.01
  t_vetor = np.linspace(0, t_max, 500)
  v_t = [capacitor1.tensao_carga(t_i, v_fonte_val, req) for t_i in t_vetor]

  fig, ax = plt.subplots(figsize=(8, 4))
  ax.plot(
      t_vetor * 1000,
      v_t,
      color="#0066CC",
      linewidth=2.5,
      label="$V_{C}(t)$ (Tensão no Capacitor)",
  )
  ax.axhline(
      y=v_fonte_val * 0.632,
      color="red",
      linestyle="--",
      alpha=0.7,
      label=f"63.2% de V (1τ = {tau*1000:.2f} ms)",
  )
  ax.set_title("Curva de Carga do Circuito RC", fontsize=13, fontweight="bold")
  ax.set_xlabel("Tempo (ms)", fontsize=10)
  ax.set_ylabel("Tensão no Capacitor (V)", fontsize=10)
  ax.grid(True, linestyle=":", alpha=0.6)
  ax.legend(loc="lower right")

  st.pyplot(fig)

  with st.expander("📋 Ver Lista de Componentes Instanciados"):
    for comp in circuito.componentes:
      st.write(f"- {comp.obter_info()}")

except Exception as e:
  st.error(f"Erro no processamento do circuito: {e}")
