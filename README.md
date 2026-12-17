# ⚡ PyVolt: Simulador Interativo de Circuitos CC

O **PyVolt** é um simulador de circuitos elétricos de corrente contínua (CC) com foco em circuitos RC. O projeto une **Engenharia Elétrica**, **Orientação a Objetos (POO)** e uma **interface web interativa** feita com Streamlit e Matplotlib.

🔗 **App online:** https://pyvolt-arruda.streamlit.app/

## Problema de engenharia

Calcular a resistência equivalente, a corrente, a potência dissipada e a constante de tempo de um circuito RC envolve contas repetitivas e fáceis de errar. O PyVolt faz isso em tempo real e ainda permite comparar o resultado com circuitos do dia a dia.

## Funcionalidades

- Associação de resistores em **série** ou **paralelo**.
- Entrada dos valores por **caixa de digitação** ou por **slider** (os dois ficam sincronizados).
- Cálculo de **Req**, **corrente inicial I(0)**, **constante de tempo τ** e **potência total dissipada**.
- **Curva de carga do capacitor** com marcação de 1τ (63,2% da tensão da fonte).
- **Comparação com circuitos contínuos do dia a dia** (LED em placa USB, lanterna de 2 pilhas, luzes do painel do carro e pedal de guitarra com bateria de 9 V), com tabela lado a lado e curvas sobrepostas.
- **Cards de resultado editáveis (projeto inverso)**: digite o Req, a corrente inicial, τ ou a potência que você quer e o PyVolt calcula o componente necessário (R2, tensão da fonte ou C1).
- Barra lateral com abas (**Meu circuito** e **Circuitos Contínuos do dia a dia**), que pode ser recolhida, inclusive no celular.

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
- **`Circuito`**: usa **composição** (lista de `Componente`), calcula Req, corrente, potência e devolve o resultado completo em `simular()`, com tratamento de curto-circuito (`ZeroDivisionError`).
- **`ConfiguracaoCircuito`** (dataclass imutável): descreve um circuito e o monta com `montar()`. Serve para o circuito do usuário e para os exemplos pré-moldados em `PRESETS_COTIDIANOS`. Também faz o projeto inverso (`com_req`, `com_corrente`, `com_tau`, `com_potencia`), devolvendo uma nova configuração com o componente ajustado.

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
        +simular() dict
    }
    class ConfiguracaoCircuito {
        <<dataclass>>
        +str nome
        +str tipo_conexao
        +float tensao
        +float r1
        +float r2
        +float c_uf
        +montar() Circuito
        +com_req(req) ConfiguracaoCircuito
        +com_corrente(i) ConfiguracaoCircuito
        +com_tau(tau) ConfiguracaoCircuito
        +com_potencia(p) ConfiguracaoCircuito
    }
    Componente <|-- Resistor
    Componente <|-- Capacitor
    Componente <|-- FonteTensao
    Circuito "1" o-- "*" Componente : contém
    ConfiguracaoCircuito ..> Circuito : cria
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
├── pyvolt_classes.py    # classes POO, presets e física
├── requirements.txt
└── README.md
```

## Tecnologias

Python · Streamlit · Matplotlib · NumPy · pandas
