# Pendências do repositório

Itens em aberto. Remover cada item quando resolvido.

## Funcionalidades

- [ ] **Classificação por tipo de defeito (F4):** as regiões saem como "não classificado".
- [ ] **Avaliação contra as anotações:** calcular precisão, revocação, F1 e falsos
      positivos comparando as regiões detectadas com os XML do dataset.
- [ ] **Métricas na aba Resultados:** preencher o painel que já existe na aba
      depois que a avaliação estiver pronta.

## Decisões a confirmar com a equipe

- [ ] **Local das referências cadastradas:** a aba Referências salva as placas em
      `scripts/dados/referencias/` (caminho definido por `RAIZ_PROJETO` em
      `aba_referencias.py`). O `.gitignore` também mantém a pasta `dados/referencias/`
      com um `.gitkeep`. Decidir qual das duas pastas fica como a oficial.
- [ ] **`resultados/`:** não está ignorada, para versionar as saídas da análise do
      dataset. As imagens geradas pelo programa CUDA ficam fora (só o `lote.csv` é versionado).

## Conteúdo do README a validar

- [ ] **Status das funcionalidades (F1 a F7):** cada dono deve conferir a sua linha da tabela.
- [ ] **Resultados/métricas:** a seção está preparada, mas as métricas contra as
      anotações só entram quando a avaliação for implementada.
