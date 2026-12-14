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
| Francisco Vinicius Castro Silveira | 553889 | Tela de etapas: acompanhamento das etapas do processamento e dos parâmetros ajustáveis (limiar, tamanho do kernel, área mínima), e o processamento (diferença entre imagens, limiarização e operações morfológicas) |
| Nataniel Marques Viana Neto | 554664 | Tela de resultados: destaque visual dos defeitos, resumo da análise, tabela das regiões detectadas, exportação em CSV, métricas contra as anotações do dataset (`avaliacao.py`) e classificação por tipo de defeito (`classificacao.py`). Versão em C++/CUDA (pasta `cuda/`): alinhamento, diferença e limiarização na CPU e na GPU, mapa de defeitos, medição de tempo e teste em lote |

## Motivação

Placas de circuito impresso estão em praticamente todo equipamento eletrônico, e defeitos de fabricação como curtos, trilhas interrompidas e cobre em excesso comprometem o funcionamento do produto. Quanto mais cedo o defeito é encontrado, menor o custo de correção. A inspeção humana é lenta e sujeita a erros. Sistemas de inspeção automática são especialmente necessários em fábricas pequenas e produtores locais, que querem entregar qualidade semelhante à das grandes empresas sem pagar por sistemas caros e sem repassar um preço alto aos consumidores.

## Objetivo

Desenvolver um sistema de inspeção visual capaz de localizar alterações entre uma placa eletrônica de referência e outra sob teste, com interface gráfica para acompanhar cada etapa do processamento e ajustar seus parâmetros. A comparação de pixels deve ser acelerada em GPU.

**Estado atual:** sistema funcional em Python (OpenCV e NumPy), com interface completa e as sete funcionalidades (F1 a F7) implementadas. A comparação de pixels (diferença absoluta e limiarização) também foi implementada em C++/CUDA, na pasta [`cuda/`](cuda/README.md), com conferência entre CPU e GPU e medição de tempo.

## Como funciona

O usuário carrega a foto de uma placa recém-fabricada. O sistema identifica sozinho qual placa de referência usar, alinha as duas imagens (a placa pode chegar girada), compara pixel a pixel, limpa o resultado e mostra as regiões candidatas a defeito, cada uma com o seu tipo (os seis tipos do dataset). Se o resultado não convence, o usuário consulta as etapas intermediárias, ajusta os parâmetros e reprocessa sem precisar alinhar de novo. Por fim, exporta a tabela de regiões em CSV.

Fluxo completo, com exemplos de cada etapa: [`docs/fluxograma.svg`](docs/fluxograma.svg)

![Casos de uso e fluxo de utilização](docs/fluxograma.svg)

### Funcionalidades

| Código | Funcionalidade | Onde está | Situação |
|---|---|---|---|
| F1 | Identificação automática da referência | aba Inspeção, `registro.py` | implementada |
| F2 | Comparação com a placa de referência (pré-processamento e registro/alinhamento) | `pipeline.py`, `registro.py` | implementada |
| F3 | Localização e destaque dos defeitos | `pipeline.py`, aba Resultados | implementada |
| F4 | Classificação por tipo de defeito | `classificacao.py` | implementada |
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

### Windows (inicialização simplificada)

Baixe ou clone o repositório e execute `executar_windows.bat` na raiz do projeto (dois cliques ou pelo CMD). É necessário ter Python com pip ou uv instalado e acesso à internet na primeira configuração. O iniciador prepara o ambiente virtual Python 3.11 com as versões do `uv.lock` e abre a interface. O PySide6 está fixado em 6.8.3 por compatibilidade observada no Windows.

### Execução manual (Windows ou Linux)

Requisitos: [uv](https://docs.astral.sh/uv/) instalado.

```bash
git clone https://github.com/NatanielMarques14/inspecao-pcb-pdi.git
cd inspecao-pcb-pdi
uv sync --locked --python 3.11
uv run --locked python main.py
```

Rode sempre a partir da raiz do projeto. Para a análise do dataset (gera a pasta `resultados/analise_dataset/`):

```bash
uv run --locked python scripts/analise_dataset.py dados/PCB_DATASET
```

### Teste rápido sem baixar o dataset completo

1. Na aba Referências, cadastre a imagem `dados/amostras/07.JPG` com o nome Placa 07.
2. Na aba Inspeção, abra `dados/amostras/normal/07_short_01.jpg` ou `dados/amostras/girada/07_short_01.jpg` e inspecione a placa.
3. Na aba Etapas, consulte as sobreposições antes e após o registro e as imagens suavizadas. Na aba Resultados, selecione uma região para comparar os recortes.

As referências cadastradas e o ambiente `.venv` são locais e não devem ser enviados ao Git. As amostras incluídas não possuem anotações XML, portanto não permitem calcular as métricas contra o gabarito.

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
            ├── classificacao.py # tipo de defeito de cada região
            ├── pipeline.py      # comparação, limiarização, morfologia, regiões e classificação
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

A coluna "Classificação correta" conta, entre as regiões que caem num defeito do gabarito, quantas receberam o tipo certo.

Avaliação com 60 imagens (a primeira de cada tipo de defeito em cada uma das 10 placas), com os parâmetros padrão (limiar 20, kernel 3, área mínima 20):

| Tipo de defeito | Defeitos no gabarito | Defeitos encontrados | Falsos positivos | Precisão | Revocação | F1 | Classificação correta |
|---|---|---|---|---|---|---|---|
| Missing_hole | 44 | 44 | 0 | 100,0% | 100,0% | 1,00 | 97,7% |
| Mouse_bite | 46 | 45 | 2 | 95,7% | 97,8% | 0,97 | 95,6% |
| Open_circuit | 44 | 41 | 1 | 97,7% | 93,2% | 0,95 | 100,0% |
| Short | 44 | 44 | 1 | 98,0% | 100,0% | 0,99 | 91,8% |
| Spur | 46 | 42 | 1 | 97,7% | 91,3% | 0,94 | 100,0% |
| Spurious_copper | 46 | 43 | 2 | 96,0% | 93,5% | 0,95 | 100,0% |
| **Total** | **270** | **259** | **7** | **97,5%** | **95,9%** | **0,97** | **97,4%** |

As mesmas 60 imagens na versão girada do dataset (pasta `rotation/`, rotações de −10° a +10°):

| | Defeitos no gabarito | Defeitos encontrados | Falsos positivos | Precisão | Revocação | F1 | Classificação correta |
|---|---|---|---|---|---|---|---|
| **Total (giradas)** | **270** | **259** | **16** | **94,4%** | **95,9%** | **0,95** | **97,1%** |

A identificação automática da referência acertou a placa nas 120 imagens (60 normais e 60 giradas).

### Classificação por tipo de defeito

Cada região é classificada em `classificacao.py` olhando o cobre (a parte clara da placa) numa vizinhança de 20 px, na referência e na testada alinhada:

| O cobre diminuiu? | O que mudou na vizinhança | Tipo |
|---|---|---|
| sim | apareceu um furo fechado | `missing_hole` |
| sim | a trilha se partiu em dois pedaços | `open_circuit` |
| sim | nenhum dos dois (só uma "mordida" na borda) | `mouse_bite` |
| não | dois pedaços de cobre viraram um | `short` |
| não | apareceu um pedaço de cobre solto | `spurious_copper` |
| não | nenhum dos dois (cobre grudado numa trilha) | `spur` |

O limiar que separa o cobre do fundo é calculado com dois Otsu: o primeiro, na imagem inteira, separa os pads (bem claros) do resto; o segundo, só nos pixels abaixo desse valor, separa o cobre do fundo. A confusão mais frequente é `short` classificado como `spur`.

### Versão em CUDA

A pasta [`cuda/`](cuda/README.md), feita por Nataniel, é a versão em C++/CUDA da parte central do sistema. O alinhamento corresponde ao `registro.py`, e a diferença, o limiar e o mapa de defeitos correspondem ao `pipeline.py`. A diferença absoluta e a limiarização rodam num kernel CUDA e também na CPU, para conferir o resultado e comparar os tempos. A lógica da comparação e o limiar padrão (20) são os mesmos do Python. Mudam a suavização (gaussiana 3 × 3; 5 × 5 no Python) e o modelo do alinhamento (homografia; similaridade no Python). A classificação por tipo de defeito existe só no Python.

Resultados no servidor da disciplina (NVIDIA RTX 5070 e Intel i7-14700KF), com 60 imagens do dataset (a primeira de cada tipo de defeito em cada uma das 10 placas):

| Medição | Resultado |
|---|---|
| Máscaras da CPU e da GPU iguais | 60 de 60 imagens |
| Tempo médio na CPU | 3,19 ms |
| Tempo médio do kernel na GPU | 0,039 ms (cerca de 82 vezes mais rápido) |
| Tempo médio total na GPU, com as cópias de memória | 1,99 ms (cerca de 1,6 vez mais rápido) |
| Imagens em que a quantidade de defeitos encontrados é igual à do gabarito | 46 de 60 |

Cerca de 98% do tempo total da GPU é gasto copiando as imagens entre a RAM e a GPU. Por isso a aceleração total é bem menor que a do kernel. Como compilar, como executar e os resultados completos estão em [`cuda/README.md`](cuda/README.md).
