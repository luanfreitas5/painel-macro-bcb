# Datasheet — Séries do SGS/BCB: Meta Selic (432), IPCA mensal (433) e Dólar comercial (1)

## 1. Motivação
- Por que foi criado? Para qual tarefa? O Sistema Gerenciador de Séries Temporais (SGS) publica séries oficiais do BCB. Aqui alimentam o painel macro mensal e fornecem o **IPCA realizado** contra o qual o Focus é avaliado.
- Quem criou e quem financiou? Banco Central do Brasil (SGS); o IPCA é calculado pelo IBGE e publicado no SGS. Uso neste projeto: portfólio individual, sem financiamento.

## 2. Composição
- O que cada instância representa? Um valor por data: Meta Selic (% a.a., diária), IPCA variação mensal (% a.m., mensal) e dólar comercial de venda (R$, diária).
- Número de instâncias e período coberto (snapshot de 2026-10-17, desde 2010-01-01): SGS 432 = 6.134 linhas; SGS 433 = 201 linhas; SGS 1 = 4.217 linhas.
- Campos, tipos e contrato: `src/transformation/validation.py` (`validate_series_contract`); limites de plausibilidade em `src/constants/series.py` (Selic 0–50, IPCA −5–10, dólar 0,1–20).
- Rótulo: não há rótulo. O IPCA (SGS 433) é a variável realizada usada para medir o erro do Focus.
- Dados ausentes (taxa por coluna): `TODO(owner)`: calcular no silver. Séries diárias têm lacunas em fins de semana/feriados; o painel usa calendário mensal contínuo (Selic = último dia do mês; dólar = média e fechamento).
- Campos sensíveis / PII e tratamento: nenhum.
- É amostra de uma população maior? Como amostrado? Não; são séries oficiais completas no período.

## 3. Processo de coleta
- Fonte(s) e sistema(s) de origem: API do SGS via [`python-bcb`](https://github.com/wilsonfreitas/python-bcb); séries diárias consultadas em janelas de 5 anos (a API limita a 10 anos por consulta).
- Período e frequência de coleta: instantâneos datados sob demanda (cache de 1 dia); snapshot atual de 2026-10-17.
- Consentimento / aviso aos titulares: não se aplica.

## 4. Pré-processamento
- Limpeza, filtragem e linhas removidas por regra: tipagem, deduplicação e validação de contrato no silver (`src/transformation/silver.py`). `TODO(owner)`: registrar linhas removidas por regra.
- Anonimização / pseudonimização: não se aplica.
- Hash SHA-256 dos dados brutos (snapshots de 2026-10-17):
  - `sgs_432`: `3ab17536d0e810f941e405a28733f3e0edfc34ed3785adc55d33b72dd8ea2545`
  - `sgs_433`: `9c1618ca720319efa29419a35d768b185752de7d3195065566823e02191b0b9c`
  - `sgs_1`: `dce843a79ee4ccd6983b65d7652ae72edd4590d5549de6d5cd7aea080a0ed355`

## 5. Usos
- Usos pretendidos: painel de indicadores e análise descritiva do erro do Focus.
- Usos desaconselhados: tratar o IPCA atual como o valor divulgado na época; usar a média mensal do dólar do mês corrente quando incompleto.
- Riscos de viés conhecidos: o IPCA pode ser revisado; o último mês das séries diárias pode estar parcial.

## 6. Distribuição
- Licença e restrições: dados abertos do Banco Central do Brasil. `TODO(owner)`: confirmar e citar a licença/termo de uso exato do portal de dados abertos do BCB.
- Onde está armazenado (DVC remote, bucket): somente local em `data/bronze/` (fora do Git); recoletável pelo `make ingest`.

## 7. Manutenção
- Responsável: Luan Freitas (luan.mgf@gmail.com).
- Frequência de atualização: sob demanda; cada coleta gera novo snapshot datado e novo hash no manifesto.
- Como atender pedidos de exclusão de titulares: não se aplica.

## 8. LGPD
- Base legal (art. 7 / art. 11): não se aplica — não há dados pessoais.
- Prazo de retenção: sem exigência legal.
- Relatório de impacto (RIPD) necessário? Não.
