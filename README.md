# ⚡ PyVolt: Simulador Interativo de Circuitos CC

O **PyVolt** é um simulador interativo de circuitos elétricos de corrente contínua (CC) focado em análise de circuitos RC. O projeto une conceitos de **Engenharia Elétrica**, **Orientação a Objetos (POO)** e **Interface Web Interativa** utilizando Streamlit e Matplotlib.



## 📌 Problema de Engenharia & Objetivos

No estudo de circuitos elétricos, calcular a **resistência equivalente (\\(R_{eq}\\))**, a **corrente total (\\(I\\))**, a **potência dissipada** e a **constante de tempo (\\(\tau\\))** de carga de um capacitor envolve etapas manuais repetitivas e propensas a erros.

O **PyVolt** resolve essa limitação ao oferecer:
- Simulação dinâmica de associações de resistores em **Série** e **Paralelo**.
- Cálculo automático da **corrente total** e da **potência dissipada**.
- Plotagem em tempo real da **curva transitória de carga do capacitor \\(V(t)\\)**.
- Ajuste simplificado dos parâmetros via sliders na interface web.



## 🛠️ Arquitetura de Orientação a Objetos (POO)

A estrutura do software segue os conceitos fundamentais da programação orientada a objetos:

- **`Componente` (Classe Abstrata Base)**: Define os atributos fundamentais (`nome` e `valor`) herdados por todos os elementos.
- **`Resistor` (Classe Filha)**: Herda de `Componente` e calcula a potência dissipada (\\(P = R \cdot I^2\\)).
- **`Capacitor` (Classe Filha)**: Herda de `Componente`, calcula a constante de tempo (\\(\tau = R_{eq} \cdot C\\)) e a função de carga \\(V(t) = V_{fonte} \cdot (1 - e^{-t/\tau})\\).
- **`FonteTensao` (Classe Filha)**: Herda de `Componente` e representa a fonte de tensão contínua.
- **`Circuito` (Classe Gerenciadora)**: Armazena os componentes, gerencia a topologia (série ou paralelo) e calcula a \\(R_{eq}\\) e a corrente total com tratamento defensivo de exceções.



## 📁 Estrutura do Repositório

├── pyvolt_classes.py             # Módulo de lógica física e POO
├── app.py                        # Interface gráfica web interativa (Streamlit)
├── diagrama-classes-pyvolt.png   # Diagrama UML de classes
└── README.md                     # Documentação completa do projeto
