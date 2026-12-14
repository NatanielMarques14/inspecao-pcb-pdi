"""
Avaliação: compara as regiões encontradas com o gabarito do dataset (arquivos XML).
Responsável: Nataniel

Critério: uma região está certa se o seu centro cai dentro de uma caixa do gabarito.
- Precisão: regiões certas / regiões encontradas
- Revocação: caixas do gabarito com pelo menos uma região dentro / caixas do gabarito
- F1: média harmônica entre precisão e revocação
- Falsos positivos: regiões cujo centro não cai em nenhuma caixa

As caixas do XML estão nas coordenadas da placa sem rotação, que são as mesmas da
placa de referência. As regiões também estão nas coordenadas da referência (a testada
é alinhada sobre ela), então a comparação é direta, inclusive nas imagens giradas.
"""

import xml.etree.ElementTree as ET
from pathlib import Path


def caminho_anotacao(caminho_imagem):
    """Acha o XML do gabarito a partir do caminho da imagem do dataset:
    PCB_DATASET/images/Short/07_short_01.jpg            -> PCB_DATASET/Annotations/Short/07_short_01.xml
    PCB_DATASET/rotation/Short_rotation/07_short_01.jpg -> PCB_DATASET/Annotations/Short/07_short_01.xml
    Devolve None se a imagem não tiver gabarito."""
    if caminho_imagem is None:
        return None
    imagem = Path(caminho_imagem)
    if len(imagem.parents) < 3:
        return None
    tipo = imagem.parent.name.replace("_rotation", "")
    caminho_xml = imagem.parents[2] / "Annotations" / tipo / (imagem.stem + ".xml")
    if caminho_xml.exists():
        return caminho_xml
    return None


def ler_anotacoes(caminho_xml):
    """Devolve as caixas do gabarito: [(xmin, ymin, xmax, ymax), ...]."""
    caixas = []
    for objeto in ET.parse(caminho_xml).getroot().iter("object"):
        caixa = objeto.find("bndbox")
        caixas.append(tuple(int(caixa.find(nome).text) for nome in ("xmin", "ymin", "xmax", "ymax")))
    return caixas


def centro_dentro(regiao, caixa):
    x, y = regiao["centro"]
    xmin, ymin, xmax, ymax = caixa
    return xmin <= x <= xmax and ymin <= y <= ymax


def avaliar(regioes, caminho_xml):
    """Calcula as métricas. Devolve None se a imagem não tiver gabarito."""
    if caminho_xml is None:
        return None
    caixas = ler_anotacoes(caminho_xml)

    regioes_certas = [r for r in regioes if any(centro_dentro(r, c) for c in caixas)]
    caixas_achadas = [c for c in caixas if any(centro_dentro(r, c) for r in regioes)]

    precisao = len(regioes_certas) / len(regioes) if regioes else 0.0
    revocacao = len(caixas_achadas) / len(caixas) if caixas else 0.0
    f1 = 2 * precisao * revocacao / (precisao + revocacao) if precisao + revocacao > 0 else 0.0

    return {
        "precisao": precisao,
        "revocacao": revocacao,
        "f1": f1,
        "falsos_positivos": len(regioes) - len(regioes_certas),
        "defeitos_gabarito": len(caixas),
        "defeitos_achados": len(caixas_achadas),
    }