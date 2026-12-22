# Datasheet — Focus: expectativas de mercado mensais para o IPCA (BCB)

## 1. Motivação
- Por que foi criado? Para qual tarefa? O Boletim Focus consolida as projeções de instituições financeiras e consultorias e é a referência de expectativas do BCB. Aqui é usado para medir o erro da **mediana** da projeção mensal do IPCA, por horizonte.
- Quem criou e quem financiou? Banco Central do Brasil (Departamento de Relacionamento com Investidores e Estudos Especiais). Uso neste projeto: portfólio individual, sem financiamento.

## 2. Composição
- O que cada instância representa? Uma estatística (mediana, média, desvio, mín., máx., nº de respondentes) das projeções para o IPCA de um **mês de referência**, em uma **data de pesquisa**.
- Número de instâncias e período coberto: 153.488 linhas no snapshot de 2026-10-17; pesquisas desde 2010-01-01.
- Campos, tipos e contrato: `src/transformation/validation.py` (`validate_focus_contract`); limpeza em `src/transformation/silver.py`.
- Rótulo: não há rótulo; o alvo da avaliação é o IPCA realizado (ver [series_sgs_bcb](series_sgs_bcb.md)).
- Dados ausentes (taxa por coluna): `TODO(owner)`: calcular a taxa de nulos por coluna no silver.
- Campos sensíveis / PII e tratamento: nenhum — estatísticas agregadas; participantes individuais não são divulgados.
- É amostra de uma população maior? Como amostrado? Sim: respondentes do Focus (instituições que optam por participar), não o mercado todo.

## 3. Processo de coleta
- Fonte(s) e sistema(s) de origem: API OData de Expectativas de Mercado do BCB (`ExpectativaMercadoMensais`), via [`python-bcb`](https://github.com/wilsonfreitas/python-bcb).
- Período e frequência de coleta: instantâneos datados sob demanda (cache de 1 dia, `ingestion.cache_ttl_days`); snapshot atual de 2026-10-17. As pesquisas do BCB são semanais/diárias.
- Consentimento / aviso aos titulares: não se aplica (sem titulares pessoais).

## 4. Pré-processamento
- Limpeza, filtragem e linhas removidas por regra: tipagem, deduplicação e validação de contrato no silver; seleção da base de cálculo (`calculation_base`) e da **última** pesquisa por (mês de pesquisa, mês projetado) na análise. `TODO(owner)`: registrar contagem de linhas removidas por regra.
- Anonimização / pseudonimização: não se aplica.
- Hash SHA-256 dos dados brutos: `6e3969d250d09a7975aa5aae96211e503214415e4f26bf207af2599d5af35e6a` (`focus_ipca_monthly_20261017.parquet`; manifesto em `data/bronze/manifest.json`).

## 5. Usos
- Usos pretendidos: análise descritiva do erro e do viés das expectativas de inflação; ensino.
- Usos desaconselhados: tratar a mediana como previsão calibrada com intervalo; inferir comportamento de instituições individuais.
- Riscos de viés conhecidos: seleção de respondentes; revisões e republicações do BCB; o último mês pode estar incompleto.

## 6. Distribuição
- Licença e restrições: dados abertos do Banco Central do Brasil. `TODO(owner)`: confirmar e citar a licença/termo de uso exato do portal de dados abertos do BCB.
- Onde está armazenado (DVC remote, bucket): somente local em `data/bronze/` (fora do Git). Não há DVC remote; recoletável pelo `make ingest`.

## 7. Manutenção
- Responsável: Luan Freitas (luan.mgf@gmail.com).
- Frequência de atualização: sob demanda (`make pipeline`); cada coleta gera novo snapshot datado e novo hash no manifesto.
- Como atender pedidos de exclusão de titulares: não se aplica (sem dados pessoais).

## 8. LGPD
- Base legal (art. 7 / art. 11): não se aplica — não há dados pessoais.
- Prazo de retenção: sem exigência legal; snapshots mantidos localmente enquanto úteis.
- Relatório de impacto (RIPD) necessário? Não.
