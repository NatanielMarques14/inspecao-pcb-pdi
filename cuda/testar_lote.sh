#!/bin/bash
# Teste em lote: roda a primeira imagem de cada tipo de defeito de cada placa (60 imagens)
# e guarda uma linha por imagem em ../resultados/cuda/lote.csv
# Uso (dentro da pasta cuda):  bash testar_lote.sh

saida=../resultados/cuda/lote.csv
echo "imagem,tipo,gabarito,encontrados,pixels_cpu,pixels_gpu,diferentes,cpu_ms,kernel_ms,gpu_total_ms" > $saida

for imagem in ../dados/PCB_DATASET/images/*/*_01.jpg; do
    nome=$(basename "$imagem" .jpg)
    placa=${nome:0:2}                               # os 2 primeiros caracteres: número da placa
    tipo=$(basename "$(dirname "$imagem")")         # nome da pasta: tipo de defeito
    gabarito=$(grep -c "<object>" "../dados/PCB_DATASET/Annotations/$tipo/$nome.xml")

    texto=$(./inspecao "../dados/PCB_DATASET/PCB_USED/$placa.JPG" "$imagem" 20)

    # pega o último número da linha que contém o trecho procurado
    valor() { echo "$texto" | grep -F "$1" | grep -oE '[0-9][0-9.e+-]*' | tail -1; }

    linha="$nome,$tipo,$gabarito,$(valor 'Defeitos encontrados'),$(valor 'Pixels marcados (CPU)'),$(valor 'Pixels marcados (GPU)'),$(valor 'diferentes entre'),$(valor '  CPU:'),$(valor 'so o kernel'),$(valor 'total (com')"
    echo "$linha" >> $saida
    echo "$linha"
done

# resumo geral
echo
echo "Resumo geral:"
LC_NUMERIC=C awk -F, 'NR > 1 {
    n++; cpu += $8; kernel += $9; total += $10
    if ($7 == 0) iguais++
    if ($4 == $3) acertos++
}
END {
    printf "  Imagens testadas:                 %d\n", n
    printf "  Mascaras CPU e GPU iguais:        %d de %d\n", iguais, n
    printf "  Defeitos encontrados = gabarito:  %d de %d\n", acertos, n
    printf "  Media CPU:                        %.3f ms\n", cpu / n
    printf "  Media GPU, so o kernel:           %.4f ms\n", kernel / n
    printf "  Media GPU, total:                 %.3f ms\n", total / n
    printf "  Aceleracao media do kernel:       %.1fx\n", cpu / kernel
    printf "  Aceleracao media total:           %.2fx\n", cpu / total
}' $saida

echo
echo "Por tipo de defeito (soma das 10 placas):"
LC_NUMERIC=C awk -F, 'NR > 1 { g[$2] += $3; e[$2] += $4; if ($4 == $3) a[$2]++; n[$2]++ }
END {
    printf "  %-16s %9s %12s %18s\n", "tipo", "gabarito", "encontrados", "imagens certas"
    for (t in g) printf "  %-16s %9d %12d %15d de %d\n", t, g[t], e[t], a[t], n[t]
}' $saida
