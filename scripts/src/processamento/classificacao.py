"""
Classificação de cada região nos seis tipos de defeito do dataset PKU-Market-PCB.
Responsável: Nataniel

A ideia é olhar o cobre (a parte clara da placa) em volta da região, na referência
e na testada, e ver o que mudou:

  O cobre diminuiu?
    sim -> apareceu um furo fechado (fundo isolado novo)?   -> missing_hole
           a trilha se partiu (mais pedaços de cobre)?      -> open_circuit
           senão (só uma "mordida" na borda)                -> mouse_bite
    não -> dois pedaços de cobre viraram um?                -> short
           apareceu um pedaço de cobre solto?               -> spurious_copper
           senão (cobre grudado numa trilha)                -> spur
"""

import cv2
import numpy as np

MARGEM = 20                  # pixels de vizinhança em volta da região
AREA_MINIMA_PEDACO = 30      # pedaços menores que isso são ruído e não contam


def limiar_do_cobre(cinza_referencia):
    """Valor de cinza que separa o cobre do fundo da placa.

    Um Otsu na imagem inteira separa os pads (bem claros) do resto. Um segundo Otsu,
    só nos pixels abaixo desse valor, separa o cobre (verde claro) do fundo (verde escuro).
    """
    limiar_pads, _ = cv2.threshold(cinza_referencia, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    escuros = cinza_referencia[cinza_referencia < limiar_pads].reshape(1, -1)
    limiar, _ = cv2.threshold(escuros, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return limiar


def contar_pedacos(binaria):
    """Quantos pedaços brancos (com pelo menos AREA_MINIMA_PEDACO pixels) há na imagem."""
    _, _, estatisticas, _ = cv2.connectedComponentsWithStats(binaria)
    return int(np.sum(estatisticas[1:, cv2.CC_STAT_AREA] >= AREA_MINIMA_PEDACO))


def classificar(cinza_referencia, cinza_teste, limiar_cobre, x, y, largura, altura):
    """Devolve o tipo de defeito da região (x, y, largura, altura)."""
    # recorte da região com uma margem em volta, sem sair da imagem
    altura_imagem, largura_imagem = cinza_referencia.shape
    x1, y1 = max(x - MARGEM, 0), max(y - MARGEM, 0)
    x2, y2 = min(x + largura + MARGEM, largura_imagem), min(y + altura + MARGEM, altura_imagem)

    cobre_referencia = (cinza_referencia[y1:y2, x1:x2] > limiar_cobre).astype(np.uint8) * 255
    cobre_teste = (cinza_teste[y1:y2, x1:x2] > limiar_cobre).astype(np.uint8) * 255

    perdeu_cobre = np.count_nonzero(cobre_teste) < np.count_nonzero(cobre_referencia)
    mudanca_cobre = contar_pedacos(cobre_teste) - contar_pedacos(cobre_referencia)
    mudanca_fundo = contar_pedacos(255 - cobre_teste) - contar_pedacos(255 - cobre_referencia)

    if perdeu_cobre:
        if mudanca_fundo > 0:
            return "missing_hole"
        if mudanca_cobre > 0:
            return "open_circuit"
        return "mouse_bite"
    if mudanca_cobre < 0:
        return "short"
    if mudanca_cobre > 0:
        return "spurious_copper"
    return "spur"