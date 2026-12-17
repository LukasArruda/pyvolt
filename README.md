# PyVolt: Simulador Interativo de Circuitos CC

O **PyVolt** é um simulador interativo de circuitos elétricos de corrente contínua (CC) focado em análise de circuitos RC. O projeto une conceitos de **Engenharia Elétrica**, **Orientação a Objetos (POO)** e **Interface Web Interativa** utilizando Streamlit e Matplotlib.



## Problema de Engenharia & Objetivos

No estudo de circuitos elétricos, calcular a **Resistência Equivalente**, a **Corrente Total**, a **Potência Dissipada** e a **Constante de Tempo** de carga de um capacitor envolve etapas manuais repetitivas e propensas a erros.

O **PyVolt** resolve essa limitação ao oferecer:
- Simulação dinâmica de associações de resistores em **Série** e **Paralelo**.
- Cálculo automático da **Corrente Total** e da **Potência Dissipada**.
- Plotagem em tempo real da **Curva Transitória de Carga do Capacitor**.
- Ajuste simplificado dos parâmetros via sliders na interface web.



## Arquitetura de Orientação a Objetos (POO)

A estrutura do software segue os conceitos fundamentais da programação orientada a objetos:

- **`Componente` (Classe Abstrata Base)**: Define os atributos fundamentais (`nome` e `valor`) herdados por todos os elementos.
- **`Resistor` (Classe Filha)**: Herda de `Componente` e calcula a Potência Dissipada 
- **`Capacitor` (Classe Filha)**: Herda de `Componente`, calcula a Constante de Tempo 
- **`FonteTensao` (Classe Filha)**: Herda de `Componente` e representa a Fonte de Tensão Contínua.
- **`Circuito` (Classe Gerenciadora)**: Armazena os componentes, gerencia a topologia (série ou paralelo) e calcula a Resistência Equivalente e a Corrente Total