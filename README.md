# ⚡ PyVolt: Simulador Interativo de Circuitos CC

O **PyVolt** é um simulador de circuitos elétricos de corrente contínua (CC) com foco em circuitos RC. O projeto une **Engenharia Elétrica**, **Orientação a Objetos (POO)** e uma **interface web interativa** feita com Streamlit e Matplotlib.

🔗 **App online:** https://pyvolt-arruda.streamlit.app/

## Problema de engenharia

Calcular a resistência equivalente, a corrente, a potência dissipada e a constante de tempo de um circuito RC envolve contas repetitivas e fáceis de errar. O PyVolt faz isso em tempo real:

- associação de resistores em **série** ou **paralelo**;
- cálculo de **Req**, **corrente inicial I(0)** e **potência total dissipada**;
- **curva de carga do capacitor** com marcação de 1τ (63,2% da tensão da fonte);
- ajuste dos parâmetros por sliders.

## Fórmulas

| Grandeza | Fórmula |
|---|---|
| Req em série | R1 + R2 |
| Req em paralelo | 1 / (1/R1 + 1/R2) |
| Corrente inicial | I(0) = V / Req |
| Potência no resistor | P = R · I² (em paralelo, I = V / R do ramo) |
| Constante de tempo | τ = Req · C |
| Tensão no capacitor | V(t) = V · (1 − e^(−t/τ)) |

## Arquitetura de POO

- **`Componente`** (classe abstrata): atributos `nome` e `valor` (com validação) e método abstrato `obter_info()`.
- **`Resistor`**: herda de `Componente`; implementa `calcular_potencia(corrente)`.
- **`Capacitor`**: herda de `Componente`; implementa `calcular_constante_tempo(r_eq)` e `tensao_carga(t, v_fonte, r_eq)`.
- **`FonteTensao`**: herda de `Componente`; representa a fonte CC.
- **`Circuito`**: usa **composição** (lista de `Componente`), calcula Req, corrente total, corrente por resistor e potência total, com tratamento de curto-circuito (`ZeroDivisionError`).

### Diagrama UML

```mermaid
classDiagram
    class Componente {
        <<abstract>>
        +str nome
        +float valor
        +obter_info() str*
    }
    class Resistor {
        +float resistencia
        +calcular_potencia(corrente) float
        +obter_info() str
    }
    class Capacitor {
        +float capacitancia
        +calcular_constante_tempo(r_eq) float
        +tensao_carga(t, v_fonte, r_eq) float
        +obter_info() str
    }
    class FonteTensao {
        +float voltagem
        +obter_info() str
    }
    class Circuito {
        +str tipo_conexao
        +List~Componente~ componentes
        +adicionar_componente(comp)
        +calcular_req() float
        +calcular_corrente_total() float
        +calcular_corrente_resistor(resistor) float
        +calcular_potencia_total() float
    }
    Componente <|-- Resistor
    Componente <|-- Capacitor
    Componente <|-- FonteTensao
    Circuito "1" o-- "*" Componente : contém
```

## Como executar localmente

```bash
git clone https://github.com/LukasArruda/pyvolt.git
cd pyvolt
pip install -r requirements.txt
streamlit run app.py
```

## Estrutura do repositório

```
pyvolt/
├── app.py               # interface Streamlit + gráfico
├── pyvolt_classes.py    # classes POO (lógica e física)
├── requirements.txt
└── README.md
```

## Tecnologias

Python · Streamlit · Matplotlib · NumPy
