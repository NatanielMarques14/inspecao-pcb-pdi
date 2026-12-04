# Relatório das Atividades do Projeto - Parte de PDI

**Projeto:** Detecção e Caracterização Automática de Defeitos em Placas de Circuito Impresso por Processamento Digital de Imagens
**Disciplina:** Processamento Digital de Imagens (QUA-SEX 10:00-12:00), UFC, 2026.2
**Professor:** Paulo Cesar Cortez
**Data do relatório:** 27/11/2026
**Entrega final:** 04/12/2026 (sexta-feira)

---

## 1. Equipe

| Nome | Matrícula | Área principal |
|---|---|---|
| Breno Fernandes Barbosa de Sousa | 520394 | Funcionalidades, integração e documentação |
| Bruno Nascimento Brasilino de Freitas | 511399 | Dataset e cadastro de referências |
| Danilo Bezerra Vieira | 554767 | Tela de inspeção e registro (alinhamento) |
| Francisco Vinicius Castro Silveira | 553889 | Pipeline de processamento e tela de etapas |
| Nataniel Marques Viana Neto | 554664 | Tela de resultados, aceleração em GPU (CUDA) e ambiente |

---

## 2. Atividades, responsáveis e percentual implementado

### 2.1 Atividades concluídas ou em andamento

| # | Atividade | Responsável | Entregáveis | Implementado |
|---|---|---|---|---|
| A1 | Definição das funcionalidades (F1 a F7), casos de uso e fluxo de utilização | Breno | README, tabelas de funcionalidades e casos de uso | 100% |
| A2 | Organização do repositório e ponto de entrada | Breno | `.gitignore`, pacotes `scripts/src`, `main.py` | 100% |
| A3 | Janela principal que integra as abas | Breno | `janela_principal.py` | 100% |
| A4 | Documentação (README, `dados/README.md`, pendências) | Breno | `README.md`, `dados/README.md`, `docs/PENDENCIAS.md` | 85% |
| A5 | Escolha e análise inicial do dataset PKU-Market-PCB | Bruno | `analise_dataset.py` (estrutura, imagens por tipo de defeito, anotações XML) | 100% |
| A6 | Aba Referências (listar, importar, cadastrar e remover placas) | Bruno | `aba_referencias.py` | 100% |
| A7 | Aba Inspeção (referência e testada lado a lado, disparo da inspeção) | Danilo | `aba_inspecao.py` | 100% |
| A8 | Componentes de visualização compartilhados | Danilo | `componentes.py` | 100% |
| A9 | Identificação automática da referência e registro (alinhamento) | Danilo | `registro.py` | 100% |
| A10 | Pipeline de processamento (diferença, limiarização, morfologia, regiões) | Vinicius | `pipeline.py` | 90% |
| A11 | Aba Etapas (etapas intermediárias e parâmetros ajustáveis) | Vinicius | `aba_etapas.py` | 100% |
| A12 | Aba Resultados (destaque dos defeitos, resumo, tabela, exportação CSV) | Nataniel | `aba_resultados.py` | 85% |
| A13 | Ambiente e dependências | Nataniel | `pyproject.toml`, `uv.lock`, `.python-version` | 100% |
| A14 | Fluxograma de casos de uso e fluxo de utilização | Nataniel | `docs/fluxograma.svg`, `docs/fluxograma.png` | 100% |
| A15 | Aceleração em GPU com CUDA (alinhamento, diferença e limiar na CPU e na GPU, conferência entre as duas) | Nataniel | `cuda/` (`diferenca_gpu.cu`, `alinhamento.cpp`, `main.cpp`, `Makefile`) | 60% |

### 2.2 Atividades pendentes

| # | Atividade | Responsável | O que falta | Implementado |
|---|---|---|---|---|
| A16 | Classificação por tipo de defeito (F4) | Vinicius | Classificar as regiões nos seis tipos do dataset. Hoje todas saem como "não classificado" | 0% |
| A17 | Avaliação quantitativa contra as anotações XML | Bruno | Casar regiões detectadas com as anotadas e calcular precisão, revocação, F1 e falsos positivos | 0% |
| A18 | Exibição das métricas na aba Resultados | Nataniel | Preencher o painel de métricas que já existe na aba | 0% |
| A19 | CUDA: medição de tempo CPU x GPU e etapas restantes | Nataniel | Medir o tempo da CPU e da GPU, levar mais etapas para a GPU (suavização e morfologia) e validar o programa com mais imagens | 0% |
| A20 | Testes com o dataset completo e correção de erros | Danilo | Rodar o sistema nas 693 imagens, incluindo as giradas, e corrigir falhas | 0% |
| A21 | Relatório final | Breno (coordena), todos escrevem | Documento final com metodologia, resultados e conclusão | 0% |
| A22 | Apresentação e demonstração | Todos | Slides e roteiro da demonstração ao vivo | 0% |

### 2.3 Situação das funcionalidades

| Código | Funcionalidade | Situação |
|---|---|---|
| F1 | Identificação automática da referência | implementada |
| F2 | Comparação com a referência (pré-processamento e registro) | implementada |
| F3 | Localização e destaque dos defeitos | implementada |
| F4 | Classificação por tipo de defeito | pendente |
| F5 | Etapas intermediárias e ajuste de parâmetros | implementada |
| F6 | Cadastro de placas de referência | implementada |
| F7 | Exportação dos resultados em CSV | implementada |

**Progresso geral do projeto: cerca de 70%.** Todas as funcionalidades, exceto F4, estão implementadas. Faltam a classificação, a avaliação quantitativa, a conclusão da parte em CUDA e o relatório final.

---

## 3. Participação de cada membro no trabalho feito até agora

| Membro | Contribuição | Participação |
|---|---|---|
| Breno | Definição das funcionalidades, estrutura do repositório, `main.py`, janela principal, README e documentação do dataset | 20% |
| Bruno | Escolha e análise do dataset, aba Referências | 20% |
| Danilo | Aba Inspeção, componentes de visualização, identificação da referência e registro | 20% |
| Vinicius | Pipeline de processamento e aba Etapas | 18% |
| Nataniel | Aba Resultados, ambiente (`uv`), fluxograma e implementação em CUDA | 22% |

---

## 4. Relatório parcial (estado atual)

O sistema é um protótipo funcional em Python (OpenCV, NumPy e PySide6) com interface de quatro abas: Inspeção, Etapas, Resultados e Referências.

O usuário carrega a foto de uma placa testada. O sistema identifica sozinho a placa de referência, alinha as duas imagens (corrigindo rotação), compara pixel a pixel, limpa o resultado com operações morfológicas e mostra as regiões candidatas a defeito. Os parâmetros (limiar, tamanho do kernel e área mínima) podem ser ajustados e a imagem reprocessada sem alinhar de novo. Os resultados são exportados em CSV.

Em uma execução de demonstração com a imagem `01_missing_hole_01.jpg`, o sistema identificou a referência 01 e encontrou 3 regiões candidatas em cerca de 257 ms.

A versão em CUDA (pasta `cuda/`) reproduz o alinhamento e faz a diferença com limiarização na CPU e na GPU, conferindo se as duas máscaras são iguais. Ainda falta medir o ganho de tempo e levar as demais etapas para a GPU.

---

## 5. Cronograma

### 5.1 Cronograma geral

| Período | Etapa | Situação |
|---|---|---|
| 13/11 | Estrutura inicial do repositório | concluída |
| 18/11 | Funcionalidades, organização, janela principal e documentação | concluída |
| 26/11 | Pipeline, aba Etapas, análise do dataset, aba Referências, aba Inspeção e registro | concluída |
| 27/11 | Aba Resultados, ambiente (`uv`), fluxograma e primeira versão em CUDA | concluída |
| 28/11 a 02/12 | Classificação, avaliação, CUDA, testes | a fazer |
| 02/12 a 03/12 | Relatório final, slides e ensaio | a fazer |
| 04/12 | Entrega e apresentação | a fazer |

### 5.2 Cronograma detalhado até a entrega (28/11 a 04/12)

| Data | Breno | Bruno | Danilo | Vinicius | Nataniel |
|---|---|---|---|---|---|
| **Sáb 28/11** | Montar o esqueleto do relatório final (seções e responsáveis) | Ler as anotações XML e definir o critério de acerto (IoU entre caixas) | Rodar o sistema em um tipo de defeito por vez e anotar falhas | Estudar características das regiões (área, forma, intensidade) por tipo de defeito | Medir o tempo da diferença e do limiar na CPU e na GPU |
| **Dom 29/11** | Atualizar README e `PENDENCIAS.md` (status do CUDA e das funcionalidades) | Implementar o casamento entre regiões detectadas e anotadas | Testar as imagens giradas (`rotation/`) | Implementar a primeira versão da classificação (F4) | Levar a suavização e a morfologia para a GPU |
| **Seg 30/11** | Escrever introdução, motivação e objetivo do relatório | Calcular precisão, revocação, F1 e falsos positivos no dataset | Corrigir os erros encontrados nos testes | Ajustar a classificação com as anotações | Exibir as métricas na aba Resultados (com o Bruno) |
| **Ter 01/12** | Escrever a descrição da interface e do fluxo de uso | Gerar tabelas e gráficos das métricas por tipo de defeito | Tirar capturas de tela e exemplos de cada etapa para o relatório | Integrar a classificação na aba Resultados e no CSV | Validar o CUDA com várias imagens e montar a tabela de tempos CPU x GPU |
| **Qua 02/12** | **Congelar o código.** Juntar os textos de todos no relatório | Escrever a seção do dataset e da avaliação | Escrever a seção de registro e alinhamento | Escrever a seção do pipeline e da classificação | Escrever a seção do CUDA e da aba Resultados |
| **Qui 03/12** | Revisão final do relatório e dos slides | Slides: dataset e métricas | Slides: inspeção e demonstração ao vivo | Slides: pipeline e classificação | Slides: CUDA e resultados |
| | **Todos:** ensaio da apresentação e teste da demonstração em uma máquina limpa (`uv sync`) | | | | |
| **Sex 04/12** | **Entrega do relatório final e apresentação (10:00)** | | | | |

### 5.3 Critério de pronto para cada pendência

| Atividade | Considerada pronta quando |
|---|---|
| A16 Classificação | Cada região aparece com um dos seis tipos na tabela e no CSV |
| A17 Avaliação | Precisão, revocação e F1 calculados no dataset inteiro e por tipo de defeito |
| A18 Métricas na interface | O painel da aba Resultados mostra os valores da imagem inspecionada |
| A19 CUDA | Tabela de tempos CPU x GPU com pelo menos 10 imagens e máscaras iguais nas duas |
| A20 Testes | O sistema roda em todas as imagens sem erro |
| A21 Relatório | Documento revisado por todos e entregue |
| A22 Apresentação | Slides prontos e demonstração testada no ensaio |
