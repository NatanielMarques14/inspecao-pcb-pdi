# Inspeção de PCB por Processamento Digital de Imagens

**Detecção e Caracterização Automática de Defeitos em Placas de Circuito Impresso por Processamento Digital de Imagens**

Trabalho final da disciplina de **Processamento Digital de Imagens** (turma QUA-SEX 10:00-12:00), UFC, 2026.2.

**Professor:** [Paulo Cesar Cortez](http://www.si3.ufc.br/site/cortez.paulo.cesar)

## Equipe

| Nome | Matrícula | Responsabilidade |
|---|---|---|
| Breno Fernandes Barbosa de Sousa | 520394 | Funcionalidades e integração: definição das funcionalidades e do fluxo de utilização, janela principal que integra as abas, organização do repositório e README |
| Bruno Nascimento Brasilino de Freitas | 511399 | Dataset e referências: escolha do dataset, análise inicial (estrutura, quantidade de imagens por tipo de defeito, formato das anotações) e tela de cadastro de placas de referência |
| Danilo Bezerra Vieira | 554767 | Tela de inspeção: carregamento da placa de referência e da testada lado a lado, componentes de visualização compartilhados e ponto de integração do registro (alinhamento) |
| Francisco Vinicius Castro Silveira | 553889 | Tela de etapas: acompanhamento das etapas do processamento e dos parâmetros ajustáveis (limiar, tamanho do kernel, área mínima), com a versão inicial do processamento (diferença entre imagens, limiarização e operações morfológicas) |
| Nataniel Marques Viana Neto | 554664 | Tela de resultados: destaque visual dos defeitos, resumo da análise, tabela das regiões detectadas, exportação em CSV e métricas contra as anotações do dataset (`avaliacao.py`). Versão em C++/CUDA (pasta `cuda/`): alinhamento, diferença e limiarização na CPU e na GPU, mapa de defeitos, medição de tempo e teste em lote |

## Motivação

Placas de circuito impresso estão em praticamente todo equipamento eletrônico, e defeitos de fabricação como curtos, trilhas interrompidas e cobre em excesso comprometem o funcionamento do produto. Quanto mais cedo o defeito é encontrado, menor o custo de correção. A inspeção humana é lenta e sujeita a erros. Sistemas de inspeção automática são especialmente necessários em fábricas pequenas e produtores locais, que querem entregar qualidade semelhante à das grandes empresas sem pagar por sistemas caros e sem repassar um preço alto aos consumidores.

## Objetivo

Desenvolver um sistema de inspeção visual capaz de localizar alterações entre uma placa eletrônica de referência e outra sob teste, com interface gráfica para acompanhar cada etapa do processamento e ajustar seus parâmetros. A comparação de pixels deve ser acelerada em GPU.

**Estado atual:** protótipo funcional em Python (OpenCV e NumPy), com interface completa. A comparação de pixels (diferença absoluta e limiarização) também foi implementada em C++/CUDA, na pasta [`cuda/`](cuda/README.md), com conferência entre CPU e GPU e medição de tempo.

## Como funciona

O usuário carrega a foto de uma placa recém-fabricada. O sistema identifica sozinho qual placa de referência usar, alinha as duas imagens (a placa pode chegar girada), compara pixel a pixel, limpa o resultado e mostra as regiões candidatas a defeito. Se o resultado não convence, o usuário consulta as etapas intermediárias, ajusta os parâmetros e reprocessa sem precisar alinhar de novo. Por fim, exporta a tabela de regiões em CSV.

Fluxo completo, com exemplos de cada etapa: [`docs/fluxograma.svg`](docs/fluxograma.svg)

![Casos de uso e fluxo de utilização](docs/fluxograma.svg)

### Funcionalidades

| Código | Funcionalidade | Onde está | Situação |
|---|---|---|---|
| F1 | Identificação automática da referência | aba Inspeção, `registro.py` | implementada |
| F2 | Comparação com a placa de referência (pré-processamento e registro/alinhamento) | `pipeline.py`, `registro.py` | implementada |
| F3 | Localização e destaque dos defeitos | `pipeline.py`, aba Resultados | implementada |
| F4 | Classificação por tipo de defeito | `pipeline.py` | **pendente** (as regiões saem como "não classificado") |
| F5 | Etapas intermediárias e ajuste de parâmetros | aba Etapas | implementada |
| F6 | Cadastro de placas de referência | aba Referências | implementada |
| F7 | Exportação dos resultados em CSV | aba Resultados | implementada |

Quando a placa testada é uma imagem do dataset, a aba Resultados mostra também as métricas contra as anotações (precisão, revocação, F1 e falsos positivos), calculadas em `avaliacao.py`.

### Casos de uso

| Código | Caso de uso | Ator |
|---|---|---|
| UC1 | Inspecionar uma placa | Operador de qualidade |
| UC2 | Cadastrar um modelo novo (quando a referência não é encontrada) | Operador de qualidade |
| UC3 | Investigar um alarme (consultar as etapas intermediárias) | Engenheiro de processo |
| UC4 | Calibrar a inspeção (ajustar parâmetros e reprocessar) | Engenheiro de processo |
| UC5 | Registrar o lote (exportar os resultados) | Operador de qualidade |

## Interface

A janela principal (`scripts/src/interface/janela_principal.py`) reúne quatro abas e faz a comunicação entre elas:

| Aba | Para que serve |
|---|---|
| **Inspeção** | Carrega a placa testada, identifica a referência e mostra as duas lado a lado. Dispara a inspeção. |
| **Etapas** | Mostra cada etapa do processamento e os parâmetros ajustáveis (limiar, kernel, área mínima). |
| **Resultados** | Mostra os defeitos destacados, o resumo da análise, as métricas contra o gabarito (quando a imagem é do dataset), a tabela de regiões e exporta o CSV. |
| **Referências** | Lista, importa (do `PCB_USED` do dataset), cadastra e remove placas de referência. |

Comunicação entre as telas:

```text
Referências --(lista de placas)--> Inspeção
Inspeção --(referência, testada)--> janela principal --> pipeline --> Etapas e Resultados
Inspeção --("referência não encontrada")--> abre a aba Referências
Etapas --(parâmetros mudaram)--> janela principal --> reprocessa sem alinhar de novo
```

O alinhamento é calculado uma vez por par de imagens e reaproveitado quando só os parâmetros mudam, o que deixa o ajuste fino rápido.

## Como executar

Requisitos: [uv](https://docs.astral.sh/uv/) instalado.

```bash
git clone https://github.com/NatanielMarques14/inspecao-pcb-pdi.git
cd inspecao-pcb-pdi
uv sync
uv run python main.py
```

Rode sempre a partir da raiz do projeto. Para a análise do dataset (gera a pasta `resultados/analise_dataset/`):

```bash
uv run python scripts/analise_dataset.py dados/PCB_DATASET
```

## Estrutura do repositório

```text
inspecao-pcb-pdi/
├── main.py                      # ponto de entrada da aplicação
├── pyproject.toml               # dependências (gerenciadas com uv)
├── uv.lock
├── .python-version
├── cuda/                        # versão em C++/CUDA (PI IV), ver cuda/README.md
│   ├── Makefile
│   ├── README.md
│   ├── testar_lote.sh           # teste em lote com 60 imagens do dataset
│   ├── include/                 # alinhamento.h, diferenca_cpu.h, diferenca_gpu.h, mapa_defeitos.h
│   └── src/                     # main.cpp, alinhamento.cpp, diferenca_cpu.cpp, diferenca_gpu.cu, mapa_defeitos.cpp
├── dados/
│   ├── README.md                # estrutura e observações sobre o dataset
│   ├── amostras/                # amostra da placa 07 para testar o programa CUDA
│   ├── referencias/             # placas cadastradas pela aba Referências (local, ignorada pelo git)
│   └── PCB_DATASET/             # dataset completo (baixado à parte, ignorado pelo git)
├── docs/
│   ├── fluxograma.svg           # casos de uso e fluxo de utilização
│   ├── fluxograma.png           # o mesmo fluxograma em PNG
│   ├── PENDENCIAS.md            # itens em aberto do repositório
│   └── RELATORIO_ATIVIDADES.md  # relatório das atividades da equipe (27/11/2026)
├── resultados/
│   ├── analise_dataset/         # gerada pelo analise_dataset.py
│   └── cuda/                    # gerada pelo programa CUDA (só o lote.csv é versionado)
└── scripts/
    ├── analise_dataset.py       # análise inicial do dataset
    └── src/
        ├── interface/           # telas (PySide6)
        │   ├── janela_principal.py
        │   ├── aba_inspecao.py
        │   ├── aba_etapas.py
        │   ├── aba_resultados.py
        │   ├── aba_referencias.py
        │   └── componentes.py   # componentes de visualização compartilhados
        └── processamento/
            ├── avaliacao.py     # métricas contra as anotações XML do dataset
            ├── pipeline.py      # comparação, limiarização, morfologia e análise de regiões
            └── registro.py      # identificação da referência e registro (alinhamento)
```

## Dados

O sistema utiliza o dataset **PKU-Market-PCB**, da Universidade de Pequim, disponível em [robotics.pkusz.edu.cn/resources/dataset](https://robotics.pkusz.edu.cn/resources/dataset/). São 693 imagens de placas com defeitos inseridos digitalmente, em seis tipos (Missing hole, Mouse bite, Open circuit, Short, Spur e Spurious copper), e 10 imagens de placas de referência (`PCB_USED`). Foi feita uma análise inicial dos dados, com estrutura, quantidade de imagens por tipo de defeito e formato das anotações.

O dataset não é versionado por causa do tamanho. Estrutura, quantidades e observações estão em [`dados/README.md`](dados/README.md).

## Tecnologias

Python, OpenCV, NumPy, Matplotlib e PySide6 (interface). C++, OpenCV e CUDA na versão acelerada em GPU (pasta `cuda/`).

## Resultados

Com a imagem `01_missing_hole_01.jpg`, o sistema identifica a placa de referência 01 automaticamente e encontra 3 regiões, as 3 dentro das caixas do gabarito (precisão e revocação de 100%).

### Métricas contra as anotações

Uma região conta como certa quando o seu centro cai dentro de uma caixa do gabarito (arquivos XML do dataset). Precisão é a fração das regiões encontradas que estão certas; revocação é a fração dos defeitos do gabarito que foram encontrados.

Avaliação com 60 imagens (a primeira de cada tipo de defeito em cada uma das 10 placas), com os parâmetros padrão (limiar 20, kernel 3, área mínima 20):

| Tipo de defeito | Defeitos no gabarito | Defeitos encontrados | Falsos positivos | Precisão | Revocação | F1 |
|---|---|---|---|---|---|---|
| Missing_hole | 44 | 44 | 0 | 100,0% | 100,0% | 1,00 |
| Mouse_bite | 46 | 45 | 2 | 95,7% | 97,8% | 0,97 |
| Open_circuit | 44 | 41 | 1 | 97,7% | 93,2% | 0,95 |
| Short | 44 | 44 | 1 | 98,0% | 100,0% | 0,99 |
| Spur | 46 | 42 | 1 | 97,7% | 91,3% | 0,94 |
| Spurious_copper | 46 | 43 | 2 | 96,0% | 93,5% | 0,95 |
| **Total** | **270** | **259** | **7** | **97,5%** | **95,9%** | **0,97** |

A classificação por tipo de defeito (F4) ainda está em desenvolvimento.

### Versão em CUDA

A pasta [`cuda/`](cuda/README.md), feita por Nataniel, é a versão em C++/CUDA da parte central do sistema. O alinhamento corresponde ao `registro.py`, e a diferença, o limiar e o mapa de defeitos correspondem ao `pipeline.py`. A diferença absoluta e a limiarização rodam num kernel CUDA e também na CPU, para conferir o resultado e comparar os tempos. A lógica e o limiar padrão (20) são os mesmos do Python. A suavização é gaussiana 3 × 3 (5 × 5 no Python).

Resultados no servidor da disciplina (NVIDIA RTX 5070 e Intel i7-14700KF), com 60 imagens do dataset (a primeira de cada tipo de defeito em cada uma das 10 placas):

| Medição | Resultado |
|---|---|
| Máscaras da CPU e da GPU iguais | 60 de 60 imagens |
| Tempo médio na CPU | 3,19 ms |
| Tempo médio do kernel na GPU | 0,039 ms (cerca de 82 vezes mais rápido) |
| Tempo médio total na GPU, com as cópias de memória | 1,99 ms (cerca de 1,6 vez mais rápido) |
| Imagens em que a quantidade de defeitos encontrados é igual à do gabarito | 46 de 60 |

Cerca de 98% do tempo total da GPU é gasto copiando as imagens entre a RAM e a GPU. Por isso a aceleração total é bem menor que a do kernel. Como compilar, como executar e os resultados completos estão em [`cuda/README.md`](cuda/README.md).
