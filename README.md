# Vendas, Margem e Churn

Painel em Power BI para uma loja virtual fictícia que vende produtos e também tem um clube de assinatura.

> Todos os dados são **fictícios**, gerados pelo script `scripts/gerar_dados.py`. As conclusões mostram o tipo de análise possível e não representam uma empresa real.

## Painel

![Página Visão Geral, com receita, crescimento e vendas por mês, categoria e canal](imagens/visao-geral.png)

![Página Margem e Devoluções, com margem por canal e produtos mais devolvidos](imagens/margem-devolucoes.png)

![Página Assinaturas e Churn, com a retenção por coorte e os motivos de cancelamento](imagens/assinaturas-churn.png)

## Problema de negócio

O faturamento cresce, mas ele esconde três perguntas:

1. Quanto sobra depois dos descontos e das devoluções?
2. Quais canais e categorias dão mais retorno?
3. Em que momento os assinantes cancelam, e por quê?

## Principais resultados (2025)

- **Receita líquida de R$ 1,33 milhão**, 15,5% acima de 2024.
- **O Marketplace tem a menor margem real:** 36,3%, contra 43,8% no Site. É também o canal com os maiores descontos.
- **Moda tem 18,3% dos itens devolvidos**, contra 8,0% na média da loja.
- **O churn mensal médio é de 7,8%.** No plano Básico chega a 11,0%, e no Premium fica em 4,6%.
- **O começo é o momento crítico:** apenas 65% dos assinantes continuam ativos após o mês 3.
- **Preço é o motivo mais citado**, com 40% dos cancelamentos.

### O que eu recomendaria

- Rever a política de descontos do Marketplace.
- Melhorar o guia de medidas em Moda, já que "Tamanho errado" é o principal motivo de devolução.
- Concentrar as ações de retenção nos três primeiros meses da assinatura.

## Dados

| Arquivo | Conteúdo |
|---|---|
| `pedidos.csv` | Data, cliente, canal e status |
| `itens_pedido.csv` | Produtos, quantidade, preço e desconto |
| `devolucoes.csv` | Itens devolvidos e motivo |
| `produtos.csv` | Categoria e custo |
| `clientes.csv` | Estado e faixa etária |
| `assinaturas.csv` | Plano, valor, início e cancelamento |

## Limpeza no Power Query

- Remoção de linhas duplicadas em pedidos, itens e devoluções.
- Padronização de textos como `SITE`, `site` e ` Site `.
- Conversão de nomes de estados para siglas.
- Preenchimento de campos vazios com "Não informado".
- Exclusão dos pedidos cancelados.

As consultas `stgPedidos`, `stgItens` e `stgDevolucoes` fazem a limpeza e não são carregadas no modelo.

## Modelo estrela

```mermaid
erDiagram
    dCalendario ||--o{ fVendas : Data
    dProduto ||--o{ fVendas : "ID Produto"
    dCliente ||--o{ fVendas : "ID Cliente"
    dCanal ||--o{ fVendas : Canal
    dCalendario ||--o{ fDevolucoes : Data
    dProduto ||--o{ fDevolucoes : "ID Produto"
    dCliente ||--o{ fDevolucoes : "ID Cliente"
    dCanal ||--o{ fDevolucoes : Canal
    dCalendario ||--o{ fAssinaturas : "Data Início"
    dCliente ||--o{ fAssinaturas : "ID Cliente"
```

A tabela `fAssinaturas` tem uma segunda relação com o calendário, pela data de cancelamento. Ela fica inativa e é ligada na medida com `USERELATIONSHIP`.

## Decisões

- **Devolução entra no mês em que aconteceu**, e não no mês da venda. Assim, meses fechados não mudam depois.
- **Produto devolvido com defeito é prejuízo:** o custo dele não volta para o estoque. Nos outros motivos, volta.
- **A margem não inclui frete, impostos nem taxas**, porque esses dados não existem na base.
- **O churn do mês** é o número de cancelamentos dividido pelos assinantes ativos no início do mês. O painel mostra a média simples dos meses.
- **A retenção só considera coortes com tempo suficiente.** Quem entrou há dois meses não conta no cálculo do mês 6.

## Medidas DAX em destaque

```dax
Margem Real % = DIVIDE([Margem Real], [Receita Líquida])

Cancelamentos =
CALCULATE(
    COUNT(fAssinaturas[Data Cancelamento]),
    USERELATIONSHIP(fAssinaturas[Data Cancelamento], dCalendario[Data])
)

Churn Mensal % =
AVERAGEX(
    VALUES(dCalendario[Mês Início]),
    DIVIDE([Cancelamentos] + 0, [Assinantes no Início])
)
```

## Como abrir

1. Abra `vendas-margem-churn.pbip` no Power BI Desktop atualizado.
2. Vá em **Transformar dados > Editar parâmetros** e coloque em `PastaDados` o caminho da pasta `dados` no seu computador.
3. Clique em **Atualizar**.

## Valores para conferência

Calculados em Python, fora do Power BI, com o filtro de ano em 2025:

| Medida | Valor |
|---|---|
| Receita Líquida | R$ 1.332.240 |
| Crescimento % | 15,5% |
| Margem Real % | 41,6% |
| Taxa de Devolução % | 8,0% |
| Pedidos | 4.788 |
| Assinantes Ativos | 730 |
| Receita Recorrente Mensal | R$ 35.787 |
| Churn Mensal % | 7,8% |
| Cancelamentos | 521 |
