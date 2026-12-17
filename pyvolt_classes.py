"""Camada de lógica e física do PyVolt, escrita com Orientação a Objetos."""

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from typing import List, Optional

import numpy as np


class Componente(ABC):
    """Classe abstrata base para todos os componentes elétricos."""

    def __init__(self, nome: str, valor: float):
        if not nome:
            raise ValueError("O componente precisa ter um nome.")
        if valor < 0:
            raise ValueError(
                f"O valor do componente '{nome}' não pode ser negativo."
            )
        self.nome = nome
        self._valor = valor

    @property
    def valor(self) -> float:
        """Valor numérico do componente na unidade do SI."""
        return self._valor

    @abstractmethod
    def obter_info(self) -> str:
        """Retorna uma string formatada com os detalhes do componente."""


class Resistor(Componente):
    """Representa um resistor no circuito."""

    @property
    def resistencia(self) -> float:
        return self.valor

    def calcular_potencia(self, corrente: float) -> float:
        """Potência dissipada: P = R * I^2."""
        return self.resistencia * corrente**2

    def obter_info(self) -> str:
        return f"Resistor '{self.nome}': {self.resistencia:g} Ω"


class Capacitor(Componente):
    """Representa um capacitor no circuito."""

    @property
    def capacitancia(self) -> float:
        return self.valor

    def calcular_constante_tempo(self, r_eq: float) -> float:
        """Constante de tempo: τ = R_eq * C."""
        return r_eq * self.capacitancia

    def tensao_carga(self, t, v_fonte: float, r_eq: float):
        """Tensão de carga: V(t) = V_fonte * (1 - exp(-t / τ)).

        Aceita um instante isolado ou um vetor numpy de instantes.
        """
        tau = self.calcular_constante_tempo(r_eq)
        t = np.asarray(t, dtype=float)
        if tau == 0:
            return np.full_like(t, v_fonte)
        return v_fonte * (1 - np.exp(-t / tau))

    def obter_info(self) -> str:
        return f"Capacitor '{self.nome}': {self.capacitancia * 1e6:g} µF"


class FonteTensao(Componente):
    """Representa a fonte de tensão contínua (CC) do circuito."""

    @property
    def voltagem(self) -> float:
        return self.valor

    def obter_info(self) -> str:
        return f"Fonte de Tensão '{self.nome}': {self.voltagem:g} V"


class Circuito:
    """Gerencia os componentes (composição) e realiza a simulação."""

    TIPOS_VALIDOS = ("serie", "paralelo")

    def __init__(self, tipo_conexao: str = "serie"):
        tipo = tipo_conexao.lower()
        if tipo not in self.TIPOS_VALIDOS:
            raise ValueError("Tipo de conexão inválido. Use 'serie' ou 'paralelo'.")
        self.tipo_conexao = tipo
        self.componentes: List[Componente] = []

    def adicionar_componente(self, comp: Componente) -> None:
        """Adiciona um componente à lista do circuito."""
        self.componentes.append(comp)

    def _resistores(self) -> List[Resistor]:
        return [c for c in self.componentes if isinstance(c, Resistor)]

    def tensao_fonte(self) -> float:
        """Tensão total aplicada pela(s) fonte(s)."""
        fontes = [c for c in self.componentes if isinstance(c, FonteTensao)]
        if not fontes:
            raise ValueError("Nenhuma fonte de tensão foi encontrada no circuito.")
        return sum(f.voltagem for f in fontes)

    def calcular_req(self) -> float:
        """Resistência equivalente dos resistores (série ou paralelo)."""
        resistores = self._resistores()
        if not resistores:
            return 0.0
        if self.tipo_conexao == "serie":
            return sum(r.resistencia for r in resistores)
        # Em paralelo, um resistor de 0 Ω forma um curto: Req = 0.
        if any(r.resistencia == 0 for r in resistores):
            return 0.0
        return 1 / sum(1 / r.resistencia for r in resistores)

    def calcular_corrente_total(self) -> float:
        """Corrente fornecida pela fonte: I = V / R_eq (valor em t = 0)."""
        v_total = self.tensao_fonte()
        r_eq = self.calcular_req()
        if r_eq == 0:
            raise ZeroDivisionError(
                "Resistência equivalente nula! Curto-circuito detectado."
            )
        return v_total / r_eq

    def calcular_corrente_resistor(self, resistor: Resistor) -> float:
        """Corrente que passa por um resistor específico.

        Em série é a corrente total; em paralelo, cada ramo recebe V / R.
        """
        if self.tipo_conexao == "serie":
            return self.calcular_corrente_total()
        if resistor.resistencia == 0:
            raise ZeroDivisionError(
                f"Resistor '{resistor.nome}' com 0 Ω: curto-circuito detectado."
            )
        return self.tensao_fonte() / resistor.resistencia

    def calcular_potencia_total(self) -> float:
        """Soma das potências dissipadas em todos os resistores."""
        return sum(
            r.calcular_potencia(self.calcular_corrente_resistor(r))
            for r in self._resistores()
        )

    def obter_capacitor(self) -> Optional[Capacitor]:
        """Primeiro capacitor do circuito (ou None, se não houver)."""
        for comp in self.componentes:
            if isinstance(comp, Capacitor):
                return comp
        return None

    def simular(self) -> dict:
        """Executa a simulação completa e devolve os resultados em um dicionário."""
        req = self.calcular_req()
        capacitor = self.obter_capacitor()
        return {
            "tensao": self.tensao_fonte(),
            "req": req,
            "corrente": self.calcular_corrente_total(),
            "tau": capacitor.calcular_constante_tempo(req) if capacitor else 0.0,
            "potencia": self.calcular_potencia_total(),
            "capacitor": capacitor,
        }


@dataclass(frozen=True)
class ConfiguracaoCircuito:
    """Descreve um circuito (fonte + R1 + R2 + C1) e sabe montá-lo.

    Usada tanto para o circuito do usuário quanto para os exemplos
    pré-moldados do dia a dia.
    """

    nome: str
    descricao: str
    tipo_conexao: str  # "serie" ou "paralelo"
    tensao: float  # V
    r1: float  # Ω
    r2: float  # Ω
    c_uf: float  # µF

    def montar(self) -> Circuito:
        circuito = Circuito(self.tipo_conexao)
        for comp in (
            FonteTensao("V1", self.tensao),
            Resistor("R1", self.r1),
            Resistor("R2", self.r2),
            Capacitor("C1", self.c_uf * 1e-6),  # µF -> F
        ):
            circuito.adicionar_componente(comp)
        return circuito

    # ----- Projeto inverso: o usuário define o resultado e o PyVolt acha o componente -----
    def _req_atual(self) -> float:
        return self.montar().calcular_req()

    def com_req(self, req: float) -> "ConfiguracaoCircuito":
        """Ajusta R2 para obter a resistência equivalente desejada (R1 fica fixo)."""
        if req <= 0:
            raise ValueError("A resistência equivalente precisa ser maior que zero.")
        if self.tipo_conexao == "serie":
            r2 = req - self.r1
            if r2 <= 0:
                raise ValueError(
                    f"Em série, Req precisa ser maior que R1 ({self.r1:g} Ω)."
                )
        else:
            if req >= self.r1:
                raise ValueError(
                    f"Em paralelo, Req precisa ser menor que R1 ({self.r1:g} Ω)."
                )
            r2 = req * self.r1 / (self.r1 - req)
        return replace(self, r2=r2)

    def com_corrente(self, corrente: float) -> "ConfiguracaoCircuito":
        """Ajusta a tensão da fonte para obter a corrente inicial desejada (V = I · Req)."""
        if corrente <= 0:
            raise ValueError("A corrente precisa ser maior que zero.")
        return replace(self, tensao=corrente * self._req_atual())

    def com_tau(self, tau: float) -> "ConfiguracaoCircuito":
        """Ajusta C1 para obter a constante de tempo desejada (C = τ / Req)."""
        if tau <= 0:
            raise ValueError("A constante de tempo precisa ser maior que zero.")
        return replace(self, c_uf=tau / self._req_atual() * 1e6)

    def com_potencia(self, potencia: float) -> "ConfiguracaoCircuito":
        """Ajusta a tensão da fonte para obter a potência total desejada (P = V² / Req)."""
        if potencia <= 0:
            raise ValueError("A potência precisa ser maior que zero.")
        return replace(self, tensao=math.sqrt(potencia * self._req_atual()))


# Circuitos de referência do dia a dia (valores didáticos e aproximados).
PRESETS_COTIDIANOS: List[ConfiguracaoCircuito] = [
    ConfiguracaoCircuito(
        nome="🔌 LED em placa USB (5 V)",
        descricao=(
            "LED indicador alimentado pela porta USB: resistor limitador de"
            " 330 Ω em série com uma resistência de 10 Ω e um capacitor de"
            " filtro de 10 µF."
        ),
        tipo_conexao="serie",
        tensao=5.0,
        r1=330.0,
        r2=10.0,
        c_uf=10.0,
    ),
    ConfiguracaoCircuito(
        nome="🔦 Lanterna de 2 pilhas (3 V)",
        descricao=(
            "Duas lâmpadas de 15 Ω ligadas em paralelo a duas pilhas AA"
            " (3 V), com um capacitor de 470 µF para estabilizar a tensão."
        ),
        tipo_conexao="paralelo",
        tensao=3.0,
        r1=15.0,
        r2=15.0,
        c_uf=470.0,
    ),
    ConfiguracaoCircuito(
        nome="🚗 Luzes do painel do carro (12 V)",
        descricao=(
            "Duas lâmpadas do painel (3 W e 6 W, equivalentes a 48 Ω e 24 Ω)"
            " em paralelo na bateria de 12 V, com capacitor de 1000 µF."
        ),
        tipo_conexao="paralelo",
        tensao=12.0,
        r1=48.0,
        r2=24.0,
        c_uf=1000.0,
    ),
    ConfiguracaoCircuito(
        nome="🔋 Bateria de 9 V (pedal de guitarra)",
        descricao=(
            "Pedal de efeitos com bateria de 9 V: dois resistores de polarização"
            " (1 kΩ e 2,2 kΩ) em série e capacitor de filtro de 100 µF."
        ),
        tipo_conexao="serie",
        tensao=9.0,
        r1=1000.0,
        r2=2200.0,
        c_uf=100.0,
    ),
]
