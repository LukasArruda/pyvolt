import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from pyvolt_classes import PRESETS_COTIDIANOS, ConfiguracaoCircuito

st.set_page_config(
    page_title="PyVolt - Simulador de Circuitos CC",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

NENHUM = "— Nenhum (só o meu circuito) —"
PRESETS = {p.nome: p for p in PRESETS_COTIDIANOS}

# (rótulo, mínimo, máximo, passo, valor inicial, ajuda)
CAMPOS = {
    "v": ("Tensão da fonte (V)", 1.0, 100.0, 0.5, 12.0,
          "Tensão contínua entregue pela fonte (bateria, pilhas, USB...)."),
    "r1": ("Resistência R1 (Ω)", 1.0, 10000.0, 1.0, 100.0,
           "Primeiro resistor do circuito."),
    "r2": ("Resistência R2 (Ω)", 1.0, 10000.0, 1.0, 200.0,
           "Segundo resistor do circuito."),
    "c": ("Capacitância C1 (µF)", 1.0, 10000.0, 1.0, 100.0,
          "Capacitor que será carregado através da resistência equivalente."),
}

AZUL, LARANJA, VERMELHO, VERDE = "#4DA3FF", "#FFA94D", "#FF6B6B", "#51CF66"


# ---------------- Formatação em português ----------------
def br(valor: float, casas: int = 2) -> str:
    """Formata número no padrão brasileiro (1.234,56)."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_tensao(v: float) -> str:
    return f"{br(v, 1)} V"


def fmt_ohm(r: float) -> str:
    return f"{br(r / 1000)} kΩ" if r >= 1000 else f"{br(r)} Ω"


def fmt_corrente(i: float) -> str:
    return f"{br(i)} A" if i >= 1 else f"{br(i * 1000)} mA"


def fmt_tempo(t: float) -> str:
    return f"{br(t)} s" if t >= 1 else f"{br(t * 1000)} ms"


def fmt_potencia(p: float) -> str:
    return f"{br(p)} W" if p >= 1 else f"{br(p * 1000)} mW"


def tema_escuro() -> bool:
    """Descobre se o app está no tema escuro (padrão: escuro)."""
    try:
        return st.context.theme.type != "light"
    except Exception:
        return st.get_option("theme.base") != "light"


# ---------------- Entradas (digitar + slider sincronizados) ----------------
def entrada(chave: str) -> float:
    rotulo, minimo, maximo, passo, padrao, ajuda = CAMPOS[chave]
    k_num, k_sld = f"{chave}_num", f"{chave}_sld"
    st.session_state.setdefault(k_num, padrao)
    st.session_state.setdefault(k_sld, padrao)

    def do_num():
        st.session_state[k_sld] = st.session_state[k_num]

    def do_sld():
        st.session_state[k_num] = st.session_state[k_sld]

    st.number_input(
        rotulo, min_value=minimo, max_value=maximo, step=passo,
        format="%.2f", key=k_num, on_change=do_num, help=ajuda,
    )
    st.slider(
        rotulo, minimo, maximo, step=passo, key=k_sld, on_change=do_sld,
        label_visibility="collapsed",
    )
    return float(st.session_state[k_num])


def carregar_preset() -> None:
    cfg = PRESETS.get(st.session_state.get("cmp"))
    if cfg is None:
        return
    st.session_state["tipo"] = "Série" if cfg.tipo_conexao == "serie" else "Paralelo"
    for chave, valor in (("v", cfg.tensao), ("r1", cfg.r1),
                         ("r2", cfg.r2), ("c", cfg.c_uf)):
        st.session_state[f"{chave}_num"] = valor
        st.session_state[f"{chave}_sld"] = valor
    st.toast("Valores copiados para a aba “Meu circuito”.", icon="✅")


# ---------------- Gráfico ----------------
def desenhar_grafico(res, res_cmp, nome_cmp, escuro):
    texto = "#FAFAFA" if escuro else "#262730"
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    fig.patch.set_alpha(0)  # fundo transparente: usa a cor do próprio app
    ax.set_facecolor("none")

    t_max = 5 * max(res["tau"], res_cmp["tau"] if res_cmp else 0.0)
    escala, unidade = (1000, "ms") if t_max < 1 else (1, "s")
    t = np.linspace(0, t_max, 500)

    if res_cmp is None:
        v, tau = res["tensao"], res["tau"]
        v_t = res["capacitor"].tensao_carga(t, v, res["req"])
        ax.plot(t * escala, v_t, color=AZUL, lw=2.4, label="Tensão no capacitor")
        ax.axhline(0.632 * v, color=VERMELHO, ls="--", lw=1.2,
                   label=f"63,2% de {br(v, 1)} V ({br(0.632 * v)} V)")
        ax.axvline(tau * escala, color=VERDE, ls="--", lw=1.2,
                   label=f"1τ = {fmt_tempo(tau)}")
        ax.plot(tau * escala, 0.632 * v, "o", color=texto, zorder=5)
        ax.set_ylabel("Tensão (V)", color=texto)
        ax.set_ylim(0, v * 1.08)
    else:
        for r, cor, rotulo in ((res, AZUL, "Seu circuito"),
                               (res_cmp, LARANJA, nome_cmp)):
            pct = r["capacitor"].tensao_carga(t, 100.0, r["req"])
            ax.plot(t * escala, pct, color=cor, lw=2.4,
                    label=f"{rotulo} (τ = {fmt_tempo(r['tau'])})")
            ax.axvline(r["tau"] * escala, color=cor, ls=":", lw=1.1, alpha=0.8)
            ax.plot(r["tau"] * escala, 63.2, "o", color=cor, zorder=5)
        ax.axhline(63.2, color=texto, ls="--", lw=0.9, alpha=0.5)
        ax.set_ylabel("Carga (% da tensão da fonte)", color=texto)
        ax.set_ylim(0, 105)

    ax.set_xlabel(f"Tempo ({unidade})", color=texto)
    ax.tick_params(colors=texto, labelsize=8)
    ax.xaxis.label.set_size(9)
    ax.yaxis.label.set_size(9)
    for borda in ax.spines.values():
        borda.set_color(texto)
        borda.set_alpha(0.4)
    ax.grid(True, ls=":", color=texto, alpha=0.15)
    ax.legend(loc="lower right", frameon=False, labelcolor=texto, fontsize=7.5)
    fig.tight_layout()
    return fig


def frase_comparacao(res, rc, nome):
    linhas = []
    rt = res["tau"] / rc["tau"]
    if abs(rt - 1) < 0.03:
        linhas.append(f"⏱️ Seu circuito carrega **no mesmo ritmo** que {nome}.")
    elif rt > 1:
        linhas.append(f"⏱️ Seu circuito carrega **{br(rt, 1)}× mais devagar** que {nome} (τ maior).")
    else:
        linhas.append(f"⏱️ Seu circuito carrega **{br(1 / rt, 1)}× mais rápido** que {nome} (τ menor).")
    rp = res["potencia"] / rc["potencia"]
    if abs(rp - 1) < 0.03:
        linhas.append("⚡ A potência dissipada é **praticamente a mesma**.")
    elif rp > 1:
        linhas.append(f"⚡ Ele dissipa **{br(rp, 1)}× mais potência** que {nome}.")
    else:
        linhas.append(f"⚡ Ele dissipa **{br(1 / rp, 1)}× menos potência** que {nome}.")
    return "\n\n".join(linhas)


# ---------------- Estilo e cabeçalho ----------------
ESTILO = """
<style>
.block-container {padding-top: 2.2rem; max-width: 1500px;}
.pv-hero {display:flex; align-items:center; gap:1.2rem; padding:1.4rem 1.8rem; margin-bottom:1.4rem;
  border-radius:18px; border:1px solid rgba(128,128,128,.28);
  background:linear-gradient(135deg, rgba(77,163,255,.20), rgba(255,169,77,.14));}
.pv-logo {flex:none; width:64px; height:64px; border-radius:16px; display:flex; align-items:center;
  justify-content:center; font-size:2rem; background:linear-gradient(135deg,#4DA3FF,#FFA94D);
  box-shadow:0 6px 18px rgba(77,163,255,.35);}
.pv-title {font-size:2.5rem; font-weight:800; line-height:1.1; letter-spacing:-.5px; margin:0;}
.pv-title span {background:linear-gradient(90deg,#4DA3FF,#FFA94D); -webkit-background-clip:text;
  background-clip:text; -webkit-text-fill-color:transparent;}
.pv-sub {margin:.35rem 0 .7rem 0; font-size:1.05rem; opacity:.85;}
.pv-chips span {display:inline-block; margin:0 .4rem .3rem 0; padding:.18rem .75rem; border-radius:999px;
  font-size:.78rem; font-weight:600; background:rgba(128,128,128,.18); border:1px solid rgba(128,128,128,.25);}
div[data-testid="stMetric"] {padding:.85rem 1rem; border-radius:12px; border:1px solid rgba(128,128,128,.25);
  background:rgba(128,128,128,.07);}
div[data-testid="stMetricValue"] {font-size:1.6rem; font-weight:700;}
div[data-testid="stMetricLabel"] {opacity:.8;}
</style>
"""

HERO = (
    '<div class="pv-hero"><div class="pv-logo">⚡</div><div>'
    '<div class="pv-title">Py<span>Volt</span></div>'
    '<div class="pv-sub">Simulador interativo de circuitos de corrente contínua e carga de capacitores</div>'
    '<div class="pv-chips"><span>Série e paralelo</span><span>Circuito RC</span>'
    '<span>Curva de carga em tempo real</span><span>Comparação com o dia a dia</span></div>'
    '</div></div>'
)

st.markdown(ESTILO, unsafe_allow_html=True)
st.markdown(HERO, unsafe_allow_html=True)

col_main, col_ctrl = st.columns([2.7, 1], gap="large")

# ---------------- Painel de controle (direita) ----------------
with col_ctrl:
    with st.container(border=True):
        st.markdown("#### 🎛️ Painel de controle")
        aba_manual, aba_dia = st.tabs(["✏️ Meu circuito", "🏠 Dia a dia"])

        with aba_manual:
            st.caption("Digite o valor na caixinha ou arraste o controle abaixo dela.")
            st.session_state.setdefault("tipo", "Série")
            st.selectbox(
                "Associação dos resistores",
                options=["Série", "Paralelo"],
                key="tipo",
                help="Série: a mesma corrente passa por R1 e R2. "
                     "Paralelo: a corrente se divide entre os dois.",
            )
            v_fonte = entrada("v")
            r1_val = entrada("r1")
            r2_val = entrada("r2")
            c1_uf = entrada("c")

        with aba_dia:
            st.caption(
                "Escolha um circuito comum para colocar lado a lado com o seu. "
                "A comparação aparece nos resultados ao lado."
            )
            st.session_state.setdefault("cmp", NENHUM)
            st.radio("Circuito de referência", [NENHUM] + list(PRESETS), key="cmp")
            cfg_sel = PRESETS.get(st.session_state["cmp"])
            if cfg_sel is not None:
                st.info(cfg_sel.descricao)
                st.button(
                    "↩️ Usar como ponto de partida",
                    on_click=carregar_preset,
                    help="Copia os valores deste exemplo para a aba “Meu circuito”, "
                         "para você ajustar a partir deles.",
                )

# ---------------- Resultados (esquerda) ----------------
with col_main:
    try:
        tipo_conexao = "serie" if st.session_state["tipo"] == "Série" else "paralelo"
        config = ConfiguracaoCircuito(
            "Seu circuito", "", tipo_conexao, v_fonte, r1_val, r2_val, c1_uf
        )
        circuito = config.montar()
        res = circuito.simular()

        cfg_cmp = PRESETS.get(st.session_state["cmp"])
        circ_cmp = cfg_cmp.montar() if cfg_cmp else None
        res_cmp = circ_cmp.simular() if circ_cmp else None

        st.subheader("📊 Resultados do seu circuito")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Resistência eq. (Req)", fmt_ohm(res["req"]),
                  help="Resistência única que substitui R1 e R2.")
        c2.metric("Corrente inicial I(0)", fmt_corrente(res["corrente"]),
                  help="Corrente que sai da fonte quando o capacitor ainda "
                       "está descarregado (I = V / Req).")
        c3.metric("Constante de tempo (τ)", fmt_tempo(res["tau"]),
                  help="τ = Req · C. Em 1τ o capacitor atinge 63,2% da tensão.")
        c4.metric("Potência dissipada", fmt_potencia(res["potencia"]),
                  help="Soma da potência (P = R · I²) nos dois resistores.")

        col_graf, col_cmp = st.columns([3, 2], gap="large")

        with col_graf:
            st.subheader("📈 Curva de carga do capacitor")
            # O Matplotlib não desenha emojis: tira o emoji do nome na legenda.
            nome_legenda = cfg_cmp.nome.split(" ", 1)[-1] if cfg_cmp else ""
            fig = desenhar_grafico(res, res_cmp, nome_legenda, tema_escuro())
            st.pyplot(fig, transparent=True)
            plt.close(fig)
            if res_cmp is None:
                st.caption(
                    f"Em 1τ ({fmt_tempo(res['tau'])}) o capacitor chega a "
                    f"{br(0.632 * res['tensao'])} V (63,2%). Em 5τ "
                    f"({fmt_tempo(5 * res['tau'])}) já passa de 99% da carga."
                )
            else:
                st.caption(
                    "Com a comparação ligada, o eixo vertical mostra a carga em "
                    "% da tensão de cada fonte. Assim dá para comparar só a "
                    "velocidade de carga (τ)."
                )

        with col_cmp:
            st.subheader("🏠 Comparação")
            if cfg_cmp is None:
                st.info(
                    "Nenhum circuito de referência escolhido. Abra a aba "
                    "**Dia a dia** no painel de controle e escolha um exemplo, "
                    "como uma lanterna ou as luzes do painel do carro."
                )
            else:
                st.markdown(f"**{cfg_cmp.nome}**")
                tabela = pd.DataFrame(
                    [
                        ("Tensão da fonte", fmt_tensao(res["tensao"]), fmt_tensao(res_cmp["tensao"])),
                        ("Resistência eq.", fmt_ohm(res["req"]), fmt_ohm(res_cmp["req"])),
                        ("Corrente inicial", fmt_corrente(res["corrente"]), fmt_corrente(res_cmp["corrente"])),
                        ("Constante de tempo", fmt_tempo(res["tau"]), fmt_tempo(res_cmp["tau"])),
                        ("Potência", fmt_potencia(res["potencia"]), fmt_potencia(res_cmp["potencia"])),
                    ],
                    columns=["Grandeza", "Seu circuito", "Referência"],
                ).set_index("Grandeza")
                st.table(tabela)
                st.markdown(frase_comparacao(res, res_cmp, "o circuito de referência"))

        with st.expander("📋 Detalhes do seu circuito"):
            for comp in circuito.componentes:
                st.write(f"- {comp.obter_info()}")
            st.write("**Corrente e potência em cada resistor**")
            for comp in circuito.componentes:
                if hasattr(comp, "calcular_potencia"):
                    i_r = circuito.calcular_corrente_resistor(comp)
                    st.write(
                        f"- {comp.nome}: {fmt_corrente(i_r)} e "
                        f"{fmt_potencia(comp.calcular_potencia(i_r))}"
                    )

        with st.expander("💡 Como ler estes resultados"):
            st.markdown(
                """
- **Req**: a resistência única que se comporta como R1 e R2 juntos. Em série, soma-se (R1 + R2). Em paralelo, usa-se 1 / (1/R1 + 1/R2).
- **I(0)**: a corrente da fonte no primeiro instante, com o capacitor vazio. Conforme ele carrega, a corrente cai até zero.
- **τ (tau)**: o "tempo de reação" do circuito, calculado por Req · C. Quanto maior, mais devagar o capacitor carrega.
- **Potência**: a energia por segundo que vira calor nos resistores. Em paralelo, cada resistor recebe a corrente do seu próprio ramo (V / R).
- **Curva V(t)**: V · (1 − e^(−t/τ)). Em 1τ são 63,2% da carga e, em 5τ, mais de 99%.

*Os circuitos de referência são exemplos didáticos: lâmpadas e LEDs foram representados por resistências equivalentes, e os valores são aproximados.*
"""
            )

    except ZeroDivisionError as e:
        st.error(f"⚠️ Curto-circuito detectado: {e}")
    except Exception as e:
        st.error(f"Não foi possível simular o circuito: {e}")

st.divider()
st.caption("PyVolt · Projeto de Computação II · Feito com Python, Streamlit, Matplotlib e NumPy")
