"""Camada de lógica e física do PyVolt, escrita com Orientação a Objetos."""

from abc import ABC, abstractmethod
from typing import List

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
