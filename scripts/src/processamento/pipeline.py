"""
Processamento: compara a placa testada com a referência.
Responsável: Francisco (diferença, limiarização e morfologia)

Etapas:
1. Registro: alinha a testada sobre a referência (registro.py, do Danilo)
2. Pré-processamento: tons de cinza + suavização
3. Comparação: diferença absoluta + limiarização
4. Análise: abertura morfológica + componentes conexos
5. Classificação: tipo de defeito de cada região (classificacao.py)

Devolve um dicionário com: imagem_referencia, imagem_teste (alinhada), etapas (lista de (nome, imagem)),
regioes (cada uma com id, x, y, largura, altura, area, centro e tipo), parametros,
angulo_estimado e tempo_segundos.
"""

import time

import cv2
import numpy as np

from . import classificacao, registro

# valores iniciais dos parâmetros (a tela Etapas permite mudar)
LIMIAR_PADRAO = 20
TAMANHO_KERNEL_PADRAO = 3
AREA_MINIMA_PADRAO = 20


def para_cinza(imagem):
    if imagem.ndim == 2:
        return imagem
    return cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)


def sobreposicoes_registro(imagem_referencia, imagem_teste, alinhada):
    """Visualização diagnóstica: referência em vermelho e testada em ciano.

    Usa o mesmo quadro para antes e depois, sem redimensionar as placas.
    Regiões fora das imagens são preenchidas com zero (preto). Não participa
    da detecção de defeitos nem modifica as imagens de entrada.
    """
    referencia = para_cinza(imagem_referencia)
    testada = para_cinza(imagem_teste)
    registrada = para_cinza(alinhada)
    altura = max(referencia.shape[0], testada.shape[0], registrada.shape[0])
    largura = max(referencia.shape[1], testada.shape[1], registrada.shape[1])

    def preencher(imagem):
        quadro = np.zeros((altura, largura), dtype=np.uint8)
        h, w = imagem.shape
        quadro[:h, :w] = imagem
        return quadro

    vermelho = preencher(referencia)
    antes = preencher(testada)
    depois = preencher(registrada)
    # OpenCV armazena canais na ordem BGR: B e G formam o ciano.
    return (cv2.merge((antes, antes, vermelho)),
            cv2.merge((depois, depois, vermelho)))


def alinhar_placas(imagem_referencia, imagem_teste):
    """Parte cara e que não depende dos parâmetros: dá para guardar e reaproveitar
    quando o usuário só muda o limiar, o kernel ou a área mínima."""
    inicio = time.perf_counter()
    alinhada, area_valida, homografia = registro.alinhar(imagem_referencia, imagem_teste)
    return {
        "alinhada": alinhada,
        "area_valida": area_valida,
        "angulo": registro.angulo_estimado(homografia),
        "tempo_segundos": time.perf_counter() - inicio,
    }


def executar(imagem_referencia, imagem_teste, alinhamento=None,
             limiar=LIMIAR_PADRAO,
             tamanho_kernel=TAMANHO_KERNEL_PADRAO,
             area_minima=AREA_MINIMA_PADRAO):
    inicio = time.perf_counter()

    # 1. Registro (se já veio pronto, reaproveita)
    if alinhamento is None:
        alinhamento = alinhar_placas(imagem_referencia, imagem_teste)
    alinhada = alinhamento["alinhada"]

    # 2. Pré-processamento
    cinza_referencia = para_cinza(imagem_referencia)
    cinza_teste = para_cinza(alinhada)
    suave_referencia = cv2.GaussianBlur(cinza_referencia, (5, 5), 0)
    suave_teste = cv2.GaussianBlur(cinza_teste, (5, 5), 0)
    limiar_cobre = classificacao.limiar_do_cobre(suave_referencia)  # usado na classificação

    # 3. Comparação
    diferenca = cv2.absdiff(suave_referencia, suave_teste)
    _, mascara = cv2.threshold(diferenca, limiar, 255, cv2.THRESH_BINARY)

    # ignora as bordas que ficaram vazias depois do alinhamento
    # (a erosão afasta um pouco da borda, onde a interpolação deixa resíduos)
    area_valida = cv2.erode(alinhamento["area_valida"], np.ones((15, 15), np.uint8))
    mascara = cv2.bitwise_and(mascara, area_valida)

    # 4. Análise: abertura remove pontinhos soltos de ruído
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (tamanho_kernel, tamanho_kernel))
    mascara_limpa = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, kernel)

    quantidade, _, estatisticas, centroides = cv2.connectedComponentsWithStats(mascara_limpa)
    regioes = []
    for indice in range(1, quantidade):  # o índice 0 é o fundo
        x, y, largura, altura, area = estatisticas[indice]
        if area < area_minima:
            continue
        regioes.append({
            "id": len(regioes) + 1,
            "x": int(x), "y": int(y),
            "largura": int(largura), "altura": int(altura),
            "area": int(area),
            "centro": (float(centroides[indice][0]), float(centroides[indice][1])),
            "tipo": classificacao.classificar(suave_referencia, suave_teste, limiar_cobre,
                                              int(x), int(y), int(largura), int(altura)),
        })

    # Registra o tempo antes de gerar as imagens exclusivamente diagnósticas.
    tempo_segundos = time.perf_counter() - inicio + alinhamento["tempo_segundos"]
    sobreposicao_antes, sobreposicao_depois = sobreposicoes_registro(
        imagem_referencia, imagem_teste, alinhada)

    return {
        "imagem_referencia": imagem_referencia,
        "imagem_teste": alinhada,
        "etapas": [
            ("Referência em cinza", cinza_referencia),
            ("Sobreposição antes do registro", sobreposicao_antes),
            ("Sobreposição após o registro", sobreposicao_depois),
            ("Placa testada alinhada", alinhada),
            ("Placa testada alinhada em cinza", cinza_teste),
            ("Referência suavizada (Gaussiano 5 x 5)", suave_referencia),
            ("Testada suavizada (Gaussiano 5 x 5)", suave_teste),
            ("Diferença absoluta", diferenca),
            ("Máscara após limiar", mascara),
            ("Máscara após abertura", mascara_limpa),
        ],
        "regioes": regioes,
        "parametros": {"limiar": limiar, "tamanho_kernel": tamanho_kernel, "area_minima": area_minima},
        "angulo_estimado": alinhamento["angulo"],
        # tempo total da inspeção, contando o alinhamento (mesmo se foi reaproveitado)
        "tempo_segundos": tempo_segundos,
    }
