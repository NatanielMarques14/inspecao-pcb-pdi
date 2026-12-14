# Detector de Defeitos em Placas Eletrônicas com CUDA

Projeto final da disciplina Projeto Integrador 4.

Nome: Nataniel Marques Viana Neto

Matrícula: 554664

Professor: Alexandre Coelho


Observação: além da parte em CUDA, foi implementada uma interface gráfica para o projeto final da disciplina de PDI, com a participação de outros 4 alunos. As contribuições e atividades de cada um estão no `README.md` da raiz do repositório.

## O que o programa faz

O programa compara uma placa de circuito impresso de **referência** (sem defeitos) com uma placa **testada** e mostra onde elas são diferentes. A comparação de pixels (diferença absoluta + limiar) é feita na **GPU**, com um kernel CUDA, e também na **CPU**, para conferir o resultado e comparar os tempos.

Esta pasta é a versão em C++/CUDA da parte central do sistema de PDI do grupo, feito em Python, que tem uma interface gráfica para o usuário carregar as imagens e investigar os defeitos nas placas (pasta `scripts/`).

A lógica da comparação é a mesma nas duas versões. Algumas escolhas são diferentes:

| Parâmetro | Python (`pipeline.py`) | C++/CUDA (esta pasta) |
|---|---|---|
| Suavização | gaussiana 5 × 5 | gaussiana 3 × 3 |
| Limiar | 20 (ajustável na aba Etapas) | 20 (ajustável pela linha de comando) |
| Abertura (morfologia) | 3 × 3 | 3 × 3 |
| Área mínima | 20 px | 20 px |
| Alinhamento | ORB 5000 pontos, Lowe 0,75, RANSAC 3 px, transformação de similaridade (rotação, translação e escala) | ORB 5000 pontos, Lowe 0,75, RANSAC 3 px, homografia |
| Classificação do tipo de defeito | sim (`classificacao.py`) | não (só localiza) |


### Etapas

| # | Etapa | Onde roda | Arquivo |
|---|---|---|---|
| 1 | Lê as duas imagens e converte para tons de cinza | CPU (OpenCV) | `main.cpp` |
| 2 | Alinha a testada sobre a referência: ORB (5000 pontos), casamento por força bruta (Hamming), teste de Lowe (0,75), homografia com RANSAC (3 px) e `warpPerspective`. Também gera a **área válida** (onde existe foto depois do alinhamento) | CPU (OpenCV) | `alinhamento.cpp` |
| 3 | Suaviza as duas imagens com filtro gaussiano 3 × 3 | CPU (OpenCV) | `main.cpp` |
| 4 | Diferença absoluta + limiar, pixel a pixel, com dois laços | CPU | `diferenca_cpu.cpp` |
| 5 | A mesma conta na GPU: um pixel por thread, blocos de 16 × 16 threads | **GPU (CUDA)** | `diferenca_gpu.cu` |
| 6 | Aplica a área válida nas duas máscaras e conta quantos pixels a CPU e a GPU calcularam diferente (deve ser 0) | CPU | `main.cpp` |
| 7 | Mapa de defeitos: abertura 3 × 3, componentes conexos, descarta regiões com menos de 20 px e desenha um retângulo vermelho em cada defeito | CPU (OpenCV) | `mapa_defeitos.cpp` |
| 8 | Mostra os tempos da CPU e da GPU e as acelerações | CPU | `main.cpp` |

### Como a GPU é usada (`diferenca_gpu.cu`)

1. `cudaMalloc` reserva memória na GPU para a referência, a testada e a máscara.
2. `cudaMemcpy` copia as duas imagens da RAM para a GPU.
3. O kernel `kernel_diferenca_limiar` é lançado com blocos de 16 × 16 threads, em quantidade suficiente para cobrir a imagem toda. Cada thread calcula a posição do seu pixel, faz `|referência − testada|` e escreve 255 na máscara se o valor for maior que o limiar, ou 0 se não for.
4. O tempo só do kernel é medido com eventos CUDA (`cudaEventRecord`).
5. `cudaMemcpy` traz a máscara de volta para a RAM, e `cudaFree` libera a memória da GPU.

Antes da medição, a função é chamada uma vez sem medir (aquecimento), porque a primeira chamada inicializa a GPU e é mais lenta. O tempo total da GPU (com as cópias) é medido com `chrono`.

## Estrutura da pasta

```
cuda/
├── Makefile
├── README.md
├── testar_lote.sh          teste em lote com 60 imagens do dataset
├── include/                alinhamento.h  diferenca_cpu.h  diferenca_gpu.h  mapa_defeitos.h
└── src/                    main.cpp  alinhamento.cpp  diferenca_cpu.cpp  diferenca_gpu.cu  mapa_defeitos.cpp
```

## Requisitos

Ambiente em que o programa foi compilado e testado (servidor da disciplina):

| Item | Versão |
|---|---|
| GPU | NVIDIA GeForce RTX 5070, 12 GB (arquitetura Blackwell, `sm_120`) |
| Driver | 595.99.02 |
| CUDA (`nvcc`) | 13.1 (V13.1.115) |
| OpenCV para C++ | 4.14.0 (encontrado pelo `pkg-config` como `opencv4`) |
| Compilador C++ | g++ 15.2.0 |
| CPU | Intel Core i7-14700KF |

## Imagens de exemplo incluídas

O projeto já traz uma amostra pequena do dataset (placa 07), para testar sem baixar nada:

```
dados/amostras/
├── 07.JPG                 placa de referência (sem defeitos)
├── normal/07_short_01.jpg a mesma placa com 5 defeitos do tipo curto-circuito
└── girada/07_short_01.jpg a mesma placa com defeitos, girada em −4 graus
```

Com ela dá para rodar os dois primeiros exemplos da seção "Como executar". Para os outros exemplos e o teste em lote, é preciso o dataset completo (próxima seção).

## Como preparar o dataset completo

O dataset completo **não vem junto com o projeto**, por causa do tamanho (cerca de 1,9 GB). É o dataset público **PKU-Market-PCB**, da Universidade de Pequim.

1. Baixe o dataset pela página oficial: https://robotics.pkusz.edu.cn/resources/dataset/
2. Extraia o arquivo baixado dentro da pasta `dados/` do projeto.
3. Confira se ficou com este caminho: `dados/PCB_DATASET/PCB_USED/07.JPG`. Se a pasta extraída tiver outro nome, renomeie para `PCB_DATASET`.
4. Crie a pasta onde o programa salva as imagens de saída:

```bash
mkdir -p resultados/cuda
```

A estrutura do projeto deve ficar assim (só as partes usadas pelo programa CUDA):

```
inspecao-pcb-pdi/
├── cuda/                         esta pasta (rode os comandos daqui)
├── dados/
│   ├── amostras/                 amostra incluída no projeto (placa 07)
│   └── PCB_DATASET/              dataset completo (baixado à parte)
│       ├── PCB_USED/             placas de referência: 01.JPG, 04.JPG, ..., 12.JPG
│       ├── images/               placas com defeito, uma pasta por tipo
│       │   ├── Missing_hole/     ex.: 07_missing_hole_01.jpg
│       │   ├── Mouse_bite/
│       │   ├── Open_circuit/
│       │   ├── Short/            ex.: 07_short_01.jpg
│       │   ├── Spur/
│       │   └── Spurious_copper/
│       ├── Annotations/          gabarito de cada imagem (.xml), mesmas pastas de images/
│       └── rotation/             as mesmas placas giradas
│           └── Short_rotation/   ex.: 07_short_01.jpg
└── resultados/
    └── cuda/                     imagens geradas pelo programa
```

Os dois primeiros números do nome da imagem são o número da placa. A referência de `07_short_01.jpg` é `PCB_USED/07.JPG`. Mais detalhes do dataset estão em `../dados/README.md`.

## Como compilar

Dentro da pasta `cuda`:

```bash
make
```

O `make` executa:

```bash
nvcc -arch=sm_120 -O2 -Iinclude src/main.cpp src/alinhamento.cpp src/diferenca_cpu.cpp src/diferenca_gpu.cu src/mapa_defeitos.cpp -o inspecao $(pkg-config --cflags --libs opencv4)
```

e gera o executável `inspecao`. Para apagar o executável: `make clean`.

**Outra GPU:** o `-arch=sm_120` é o código da RTX 5070. Em outra placa, troque pelo código dela na hora de compilar, sem editar o Makefile. Exemplo para uma Tesla T4 (Google Colab):

```bash
make ARCH=-arch=sm_75
```

Se o código estiver errado, o kernel não roda e a linha `Pixels diferentes entre CPU e GPU` mostra um número maior que 0.

## Como executar

```bash
./inspecao <placa_referencia> <placa_testada> [limiar]
```

| Argumento | O que é |
|---|---|
| `placa_referencia` | foto da placa sem defeitos |
| `placa_testada` | foto da placa a ser inspecionada |
| `limiar` | opcional. Diferença mínima (0 a 255) para um pixel ser marcado. Padrão: **20** |

O limiar padrão é 20. Com a suavização 3 × 3, a maior diferença na imagem `07_short_01` é 35 (linha `Maior diferenca na imagem` da saída). Por isso, um limiar de 35 ou mais não marca nenhum pixel nessa imagem.

O programa precisa ser executado **de dentro da pasta `cuda`**, e a pasta de saída precisa existir:

```bash
mkdir -p ../resultados/cuda
```

### Exemplo 1: placa 07 com curto-circuito

Com a amostra incluída no projeto:

```bash
./inspecao ../dados/amostras/07.JPG ../dados/amostras/normal/07_short_01.jpg 20
```

Ou, com o dataset completo (mesmas imagens, mesmo resultado):

```bash
./inspecao ../dados/PCB_DATASET/PCB_USED/07.JPG ../dados/PCB_DATASET/images/Short/07_short_01.jpg 20
```

Saída obtida no servidor:

```
Referencia: 2904 x 1921
Testada:    2904 x 1921
Pares aprovados no teste de Lowe: 3375
Pares consistentes (RANSAC):      3342
Rotacao corrigida: 1.93814e-05 graus
Pixels marcados (CPU): 1990
Pixels marcados (GPU): 1990
Pixels diferentes entre CPU e GPU: 0

Mapa de defeitos:
  Defeito 1: x=940 y=380 (21 x 18, area 357 px)
  Defeito 2: x=445 y=651 (61 x 32, area 913 px)
  Defeito 3: x=1934 y=750 (16 x 18, area 272 px)
  Defeito 4: x=1264 y=907 (15 x 12, area 138 px)
  Defeito 5: x=1907 y=962 (18 x 19, area 300 px)
Defeitos encontrados: 5
Maior diferenca na imagem: 35 (limiar usado: 20)

Tempos (diferenca + limiar):
  CPU:                          3.001 ms
  GPU, so o kernel:             0.040992 ms
  GPU, total (com as copias):   1.90069 ms
  Aceleracao do kernel:         73.2094x
  Aceleracao total:             1.5789x
```

O gabarito do dataset (`Annotations/Short/07_short_01.xml`) também tem 5 defeitos.

### Exemplo 2: a mesma placa girada

O dataset traz versões giradas das imagens. Esta é a mesma placa, girada em −4 graus (`Short_angles.txt`).

Com a amostra incluída no projeto:

```bash
./inspecao ../dados/amostras/07.JPG ../dados/amostras/girada/07_short_01.jpg 20
```

Ou, com o dataset completo:

```bash
./inspecao ../dados/PCB_DATASET/PCB_USED/07.JPG ../dados/PCB_DATASET/rotation/Short_rotation/07_short_01.jpg 20
```

Resultado: testada com 3030 × 2118 pixels, rotação corrigida de **4,01 graus**, 2046 pixels marcados na CPU e na GPU, **0 diferentes**, e os **mesmos 5 defeitos** nas mesmas posições. Isso mostra que o alinhamento funciona também com a placa girada.

### Exemplo 3: outra placa e outro tipo de defeito (precisa do dataset completo)

Placa 01 com furos faltando (Missing_hole):

```bash
./inspecao ../dados/PCB_DATASET/PCB_USED/01.JPG ../dados/PCB_DATASET/images/Missing_hole/01_missing_hole_01.jpg 20
```

Resultado obtido no servidor (do teste em lote):

| Linha da saída | Valor |
|---|---|
| `Pixels marcados (CPU)` | 1939 |
| `Pixels marcados (GPU)` | 1939 |
| `Pixels diferentes entre CPU e GPU` | 0 |
| `Defeitos encontrados` | 3 (o gabarito `Annotations/Missing_hole/01_missing_hole_01.xml` também tem 3) |
| `CPU` | 2,63 ms |
| `GPU, so o kernel` | 0,035 ms |
| `GPU, total (com as copias)` | 1,77 ms |

Os tempos mudam um pouco a cada execução e dependem da GPU e da CPU usadas.

## Arquivos gerados em `../resultados/cuda/`

| Arquivo | Conteúdo |
|---|---|
| `1_cinza_referencia.png` | referência em tons de cinza |
| `2_alinhada.png` | testada depois do alinhamento |
| `2_area_valida.png` | área válida (branco onde existe foto, preto nas bordas vazias) |
| `2_sobreposicao_antes.png` | referência em vermelho e testada em ciano, **antes** de alinhar |
| `2_sobreposicao_depois.png` | o mesmo, **depois** de alinhar (onde as duas coincidem, fica cinza) |
| `3_diferenca.png` | diferença absoluta, esticada de 0 a 255 só para visualizar |
| `3_mascara_cpu.png` | máscara calculada na CPU |
| `4_mascara_gpu.png` | máscara calculada na GPU |
| `5_mapa_defeitos.png` | placa alinhada com um retângulo vermelho em cada defeito |
| `lote.csv` | resultados do teste em lote (gerado pelo `testar_lote.sh`) |

A cada execução, os arquivos são sobrescritos.

As imagens `.png` **não vão junto com o projeto**, por causa do tamanho (cerca de 33 MB). Para obtê-las, prepare o dataset, compile e rode o exemplo da placa 07 acima. Elas aparecem em `resultados/cuda/`. O `lote.csv`, que é pequeno, vai junto com o projeto.

## Teste em lote

```bash
bash testar_lote.sh
```

O script roda a primeira imagem de cada tipo de defeito em cada uma das 10 placas (**60 imagens**). A referência é escolhida pelo número da placa no nome da imagem. O número de defeitos do gabarito é contado nos arquivos XML do dataset. Cada imagem vira uma linha em `../resultados/cuda/lote.csv`, e no final aparecem dois resumos.

## Resultados

Todos os testes foram feitos no servidor da disciplina (RTX 5070 e i7-14700KF), com limiar 20.

### CPU × GPU: as máscaras são iguais?

| Teste | Máscaras CPU e GPU iguais |
|---|---|
| Lote com 60 imagens | **60 de 60** (0 pixels diferentes em todas) |
| Placa 07 girada | sim (0 pixels diferentes) |

O kernel CUDA dá exatamente o mesmo resultado da versão da CPU.

### Tempos da diferença + limiar

Média das 60 imagens:

| Medição | Tempo médio | Faixa (menor a maior) |
|---|---|---|
| CPU | 3,193 ms | 2,44 a 4,23 ms |
| GPU, só o kernel | 0,039 ms | 0,029 a 0,048 ms |
| GPU, total (com as cópias) | 1,993 ms | 1,54 a 2,79 ms |

| Aceleração | Média |
|---|---|
| Só o kernel (CPU ÷ kernel) | **81,8x** |
| Total (CPU ÷ GPU com cópias) | **1,60x** |

Três execuções seguidas da placa 07 (`07_short_01`): CPU de 3,00 a 3,07 ms; kernel de 0,034 a 0,041 ms; GPU total de 1,86 a 1,97 ms; aceleração do kernel de 74x a 89x; aceleração total de 1,55x a 1,63x.

**O que esses números mostram:** o kernel é cerca de 80 vezes mais rápido que a CPU, mas cerca de **98% do tempo total da GPU é gasto copiando as imagens entre a RAM e a GPU** (0,039 ms de kernel em 1,993 ms no total). A conta feita em cada pixel é muito simples, então a cópia pesa mais que o cálculo. Por isso a aceleração total fica em apenas 1,6x.

### Defeitos encontrados × gabarito

| Tipo de defeito | Defeitos no gabarito | Defeitos encontrados | Imagens com a contagem certa |
|---|---|---|---|
| Missing_hole (furo faltando) | 44 | 44 | 10 de 10 |
| Mouse_bite (mordida) | 46 | 47 | 7 de 10 |
| Open_circuit (circuito aberto) | 44 | 43 | 7 de 10 |
| Short (curto-circuito) | 44 | 50 | 6 de 10 |
| Spur (espora) | 46 | 44 | 8 de 10 |
| Spurious_copper (cobre a mais) | 46 | 53 | 8 de 10 |
| **Total** | **270** | **281** | **46 de 60** |

Nas 14 imagens em que a contagem não bateu:
- Em 9, o programa achou **mais** regiões que o gabarito. São diferenças que não são defeitos, por exemplo pequenas sobras de alinhamento ou de iluminação. O caso mais forte é `07_spurious_copper_01`, com 13 regiões contra 5 no gabarito.
- Em 5, achou **menos**. Alguns defeitos ficaram abaixo do limiar ou da área mínima de 20 px. O caso mais forte é `12_open_circuit_01`, com 2 regiões contra 5.

Esta comparação conta apenas a **quantidade** de defeitos por imagem. Ela não confere se cada retângulo está na mesma posição do gabarito.

Essas diferenças vêm do método (limiar e área mínima fixos para todas as placas), não da GPU: as máscaras da CPU e da GPU são iguais em todas as imagens.
