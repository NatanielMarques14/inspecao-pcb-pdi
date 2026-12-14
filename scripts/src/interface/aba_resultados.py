"""
Tela "Resultados": placa com os defeitos destacados, resumo, tabela das regiões,
exportação em CSV e métricas contra as anotações do dataset.
"""

import csv

import cv2
from PySide6.QtWidgets import (
    QAbstractItemView, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout,
    QHeaderView, QLabel, QMessageBox, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from .componentes import VisualizadorImagem

COLUNAS = ["ID", "Tipo", "X", "Y", "Largura", "Altura", "Área (px²)"]
CHAVES = ["id", "tipo", "x", "y", "largura", "altura", "area"]

# cores em BGR (padrão do OpenCV)
COR_REGIAO = (0, 0, 230)          # vermelho
COR_SELECIONADA = (0, 200, 255)   # amarelo


def desenhar_regioes(imagem, regioes, id_selecionado=None):
    """Desenha um retângulo e o número de cada região numa cópia da imagem."""
    desenho = cv2.cvtColor(imagem, cv2.COLOR_GRAY2BGR) if imagem.ndim == 2 else imagem.copy()

    # espessura proporcional ao tamanho, senão some nas fotos grandes do dataset
    espessura = max(2, desenho.shape[1] // 500)
    margem = 3 * espessura
    for regiao in regioes:
        cor = COR_SELECIONADA if regiao["id"] == id_selecionado else COR_REGIAO
        x, y = regiao["x"], regiao["y"]
        x2, y2 = x + regiao["largura"], y + regiao["altura"]
        cv2.rectangle(desenho, (x - margem, y - margem), (x2 + margem, y2 + margem), cor, espessura)
        cv2.putText(desenho, str(regiao["id"]), (x, max(y - 2 * margem, 15)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4 * espessura, cor, espessura)
    return desenho


def recortar_regiao(imagem_referencia, imagem_teste, regiao):
    """Recorta a mesma vizinhança nas duas imagens já registradas.

    A margem dá contexto às trilhas ao redor do defeito. As coordenadas
    são limitadas aos limites das imagens; os pixels originais não mudam.
    """
    x, y = regiao["x"], regiao["y"]
    largura, altura = regiao["largura"], regiao["altura"]
    margem = max(20, max(largura, altura) // 2)
    h, w = imagem_referencia.shape[:2]
    x1, y1 = max(0, x - margem), max(0, y - margem)
    x2, y2 = min(w, x + largura + margem), min(h, y + altura + margem)
    return (imagem_referencia[y1:y2, x1:x2].copy(),
            imagem_teste[y1:y2, x1:x2].copy())


class AbaResultados(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.resultado = None

        # --- Placa com os defeitos ---
        self.visualizador = VisualizadorImagem("Defeitos destacados")
        self.visualizador.limpar("Rode uma inspeção para ver os resultados")

        # --- Detalhe da região selecionada (oculto até a seleção) ---
        self.grupo_detalhe = QGroupBox("Comparação ampliada do defeito")
        self.rotulo_detalhe = QLabel()
        self.visualizador_referencia = VisualizadorImagem("Referência")
        self.visualizador_teste = VisualizadorImagem("Testada alinhada")
        recortes = QHBoxLayout()
        for visualizador in (self.visualizador_referencia, self.visualizador_teste):
            visualizador.rotulo_imagem.setMinimumSize(120, 120)
            recortes.addWidget(visualizador, 1)
        detalhe = QVBoxLayout(self.grupo_detalhe)
        detalhe.addWidget(self.rotulo_detalhe)
        detalhe.addLayout(recortes, 1)
        self.grupo_detalhe.hide()

        # --- Resumo ---
        self.rotulo_quantidade = QLabel("—")
        self.rotulo_area_total = QLabel("—")
        self.rotulo_angulo = QLabel("—")
        self.rotulo_tempo = QLabel("—")
        grupo_resumo = QGroupBox("Resumo")
        resumo = QFormLayout(grupo_resumo)
        resumo.addRow("Regiões encontradas:", self.rotulo_quantidade)
        resumo.addRow("Área total:", self.rotulo_area_total)
        resumo.addRow("Rotação corrigida:", self.rotulo_angulo)
        resumo.addRow("Tempo de processamento:", self.rotulo_tempo)

        # --- Métricas contra as anotações XML do dataset (avaliacao.py) ---
        grupo_metricas = QGroupBox("Métricas contra as anotações")
        metricas = QFormLayout(grupo_metricas)
        self.rotulos_metricas = {}
        for nome in ["Precisão", "Revocação", "F1", "Falsos positivos"]:
            self.rotulos_metricas[nome] = QLabel("—")
            metricas.addRow(f"{nome}:", self.rotulos_metricas[nome])
        self.aviso_metricas = QLabel("Rode uma inspeção com uma imagem do dataset.")
        self.aviso_metricas.setObjectName("textoSecundario")
        metricas.addRow(self.aviso_metricas)

        # --- Tabela de regiões ---
        self.tabela = QTableWidget(0, len(COLUNAS))
        self.tabela.setHorizontalHeaderLabels(COLUNAS)
        self.tabela.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.itemSelectionChanged.connect(self.destacar_selecionada)

        self.botao_exportar = QPushButton("Exportar tabela em CSV...")
        self.botao_exportar.setEnabled(False)
        self.botao_exportar.clicked.connect(self.exportar_csv)

        coluna = QVBoxLayout()
        coluna.addWidget(grupo_resumo)
        coluna.addWidget(grupo_metricas)
        coluna.addWidget(QLabel("Regiões candidatas a defeito (clique para ampliar)"))
        coluna.addWidget(self.tabela, 1)
        coluna.addWidget(self.botao_exportar)
        painel_direito = QWidget()
        painel_direito.setLayout(coluna)
        painel_direito.setMaximumWidth(580)

        painel_esquerdo = QWidget()
        imagens = QVBoxLayout(painel_esquerdo)
        imagens.setContentsMargins(0, 0, 0, 0)
        imagens.addWidget(self.visualizador, 2)
        imagens.addWidget(self.grupo_detalhe, 1)

        layout = QHBoxLayout(self)
        layout.addWidget(painel_esquerdo, 1)
        layout.addWidget(painel_direito)

    def mostrar_resultados(self, resultado):
        """Recebe o resultado do pipeline e atualiza imagem, resumo e tabela."""
        self.resultado = resultado
        regioes = resultado["regioes"]

        self.rotulo_quantidade.setText(str(len(regioes)))
        self.rotulo_area_total.setText(f"{sum(r['area'] for r in regioes)} px²")
        angulo = resultado.get("angulo_estimado")
        self.rotulo_angulo.setText("—" if angulo is None else f"{angulo:.1f}°")
        self.rotulo_tempo.setText(f"{resultado['tempo_segundos'] * 1000:.0f} ms")

        # IDs e recortes de uma inspeção anterior não devem ficar selecionados.
        sinais_bloqueados = self.tabela.blockSignals(True)
        try:
            self.tabela.clearSelection()
            self.tabela.setRowCount(len(regioes))
            for linha, regiao in enumerate(regioes):
                for coluna, chave in enumerate(CHAVES):
                    self.tabela.setItem(linha, coluna, QTableWidgetItem(str(regiao[chave])))
        finally:
            self.tabela.blockSignals(sinais_bloqueados)
        self.limpar_detalhe()

        # métricas contra o gabarito (só quando a imagem é do dataset e tem XML)
        metricas = resultado.get("metricas")
        if metricas is None:
            for rotulo in self.rotulos_metricas.values():
                rotulo.setText("—")
            self.aviso_metricas.setText("Sem gabarito: abra uma imagem da pasta PCB_DATASET.")
        else:
            self.rotulos_metricas["Precisão"].setText(f"{metricas['precisao']:.0%}")
            self.rotulos_metricas["Revocação"].setText(f"{metricas['revocacao']:.0%}")
            self.rotulos_metricas["F1"].setText(f"{metricas['f1']:.2f}")
            self.rotulos_metricas["Falsos positivos"].setText(str(metricas["falsos_positivos"]))
            self.aviso_metricas.setText(
                f"{metricas['defeitos_achados']} de {metricas['defeitos_gabarito']} defeitos do gabarito encontrados.")
        
        self.botao_exportar.setEnabled(bool(regioes))
        self.visualizador.mostrar(desenhar_regioes(resultado["imagem_teste"], regioes))

    def limpar_resultados(self):
        """Descarta resultados antigos e impede a exportação de uma inspeção inválida."""
        self.resultado = None
        self.limpar_detalhe()
        self.tabela.setRowCount(0)
        self.botao_exportar.setEnabled(False)
        for rotulo in (self.rotulo_quantidade, self.rotulo_area_total,
                       self.rotulo_angulo, self.rotulo_tempo,
                       *self.rotulos_metricas.values()):
            rotulo.setText("—")
        self.aviso_metricas.setText("Rode uma inspeção com uma imagem do dataset.")
        self.visualizador.limpar("Rode uma inspeção para ver os resultados")

    def limpar_detalhe(self):
        self.grupo_detalhe.hide()
        self.rotulo_detalhe.clear()
        self.visualizador_referencia.limpar()
        self.visualizador_teste.limpar()

    def destacar_selecionada(self):
        # Pinta de amarelo a região clicada e compara os mesmos pixels nas placas.
        if self.resultado is None:
            return
        linhas = self.tabela.selectionModel().selectedRows()
        item = self.tabela.item(linhas[0].row(), 0) if linhas else None
        id_selecionado = int(item.text()) if item is not None else None
        regioes = self.resultado["regioes"]
        regiao = next((r for r in regioes if r["id"] == id_selecionado), None)
        self.visualizador.mostrar(
            desenhar_regioes(self.resultado["imagem_teste"], regioes, id_selecionado))
        if regiao is None:
            self.limpar_detalhe()
            return
        referencia, testada = recortar_regiao(
            self.resultado["imagem_referencia"], self.resultado["imagem_teste"], regiao)
        self.rotulo_detalhe.setText(f"Região {regiao['id']} — {regiao['tipo']}")
        self.grupo_detalhe.show()
        self.visualizador_referencia.mostrar(referencia)
        self.visualizador_teste.mostrar(testada)

    def exportar_csv(self):
        caminho, _ = QFileDialog.getSaveFileName(self, "Exportar regiões", "regioes.csv", "CSV (*.csv)")
        if not caminho:
            return
        with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.writer(arquivo)
            escritor.writerow(COLUNAS)
            for regiao in self.resultado["regioes"]:
                escritor.writerow([regiao[chave] for chave in CHAVES])
        QMessageBox.information(self, "Exportar", f"Tabela salva em:\n{caminho}")
