import math
from abc import ABC, abstractmethod
from typing import List

class Componente(ABC):
  """Classe abstrata base para todos os componentes elétricos."""

  def __init__(self, nome: str, valor: float):
    if valor < 0:
      raise ValueError(
          f"O valor do componente '{nome}' não pode ser negativo."
      )
    self.nome = nome
    self.valor = valor

  @abstractmethod
  def obter_info(self) -> str:
    """Retorna uma string formatada com os detalhes do componente."""
    pass

class Resistor(Componente):
  """Representa um resistor no circuito."""

  def __init__(self, nome: str, resistencia: float):
    super().__init__(nome, resistencia)
    self.resistencia = resistencia

  def calcular_potencia(self, corrente: float) -> float:
    """Calcula a potência dissipada pelo resistor (P = R * I^2)."""
    return self.resistencia * (corrente**2)

  def obter_info(self) -> str:
    return f"Resistor '{self.nome}': {self.resistencia} Ω"

class Capacitor(Componente):
  """Representa um capacitor no circuito."""

  def __init__(self, nome: str, capacitancia: float):
    super().__init__(nome, capacitancia)
    self.capacitancia = capacitancia

  def calcular_constante_tempo(self, r_eq: float) -> float:
    """Calcula a constante de tempo tau (τ = R_eq * C)."""
    return r_eq * self.capacitancia

  def tensao_carga(self, t: float, v_fonte: float, r_eq: float) -> float:
    """Calcula a tensão de carga do capacitor no instante t: V(t) = V_fonte * (1 - exp(-t / τ))."""
    tau = self.calcular_constante_tempo(r_eq)
    if tau == 0:
      return v_fonte
    return v_fonte * (1 - math.exp(-t / tau))

  def obter_info(self) -> str:
    return f"Capacitor '{self.nome}': {self.capacitancia} F"

class FonteTensao(Componente):
  """Representa a fonte de tensão contínua (CC) do circuito."""

  def __init__(self, nome: str, voltagem: float):
    super().__init__(nome, voltagem)
    self.voltagem = voltagem

  def obter_info(self) -> str:
    return f"Fonte de Tensão '{self.nome}': {self.voltagem} V"

class Circuito:
  """Classe gerenciadora que agrupa os componentes e realiza a simulação."""

  def __init__(self, tipo_conexao: str = "serie"):
    self.componentes: List[Componente] = []
    self.tipo_conexao = tipo_conexao.lower()

  def adicionar_componente(self, comp: Componente) -> None:
    """Adiciona um componente à lista do circuito."""
    self.componentes.append(comp)

  def calcular_req(self) -> float:
    """Calcula a resistência equivalente (R_eq) do circuito."""
    resistores = [c for c in self.componentes if isinstance(c, Resistor)]
    if not resistores:
      return 0.0

    if self.tipo_conexao == "serie":
      return sum(r.resistencia for r in resistores)
    elif self.tipo_conexao == "paralelo":
      soma_inversos = sum(
          1 / r.resistencia for r in resistores if r.resistencia > 0
      )
      return 1 / soma_inversos if soma_inversos > 0 else 0.0
    else:
      raise ValueError("Tipo de conexão inválido. Use 'serie' ou 'paralelo'.")

  def calcular_corrente_total(self) -> float:
    """Calcula a corrente total fornecida pela fonte (I = V / R_eq)."""
    fontes = [c for c in self.componentes if isinstance(c, FonteTensao)]
    if not fontes:
      raise ValueError("Nenhuma fonte de tensão foi encontrada no circuito.")

    v_total = sum(f.voltagem for f in fontes)
    r_eq = self.calcular_req()

    if r_eq == 0:
      raise ZeroDivisionError(
          "Resistência equivalente nula! Curto-circuito detectado."
      )

    return v_total / r_eq