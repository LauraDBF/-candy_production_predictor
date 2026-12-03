# TODO — Mapa de Riscos e Resolução

> Objetivo: mapear na arquitetura os riscos envolvidos e resolvê-los de forma ordenada.
> Regra: nada de P1/P2 começa antes de P0 fechar. Dentro de cada prioridade, a ordem é por dependência.

## Legenda

- **Risco**: Alto / Médio / Baixo — impacto se não for tratado.
- **Pronto quando**: critério objetivo de conclusão.
- **Depende de**: item que precisa estar resolvido antes.

---

## Prioridade 0 — Estabilidade (bloqueante)

> Se o app crasha, nada abaixo importa.

### P0.1 — Fix bug das versões que começaram a crashar
- **Risco**: Alto — bloqueia todo o resto.
- **Causa provável**: pickle de modelo treinado com versão diferente de `sklearn`/`numpy`; dependências não pinadas; load sem validação de schema; paths absolutos.
- **Ação**:
  1. Reproduzir com a versão exata que crashou.
  2. Comparar `pip freeze` do ambiente que funcionava vs. o atual.
  3. Pinar dependências (`requirements.txt` com versões exatas).
  4. Envolver o load do modelo em try/except com fallback e log claro.
- **Pronto quando**: a versão que crashava sobe sem erro e o load de modelo incompatível falha de forma explícita (não silenciosa).

### P0.2 — Melhorar o versionamento dos modelos `.pkl`
- **Risco**: Alto — é a raiz do crash e a base da governança.
- **Ação**: cada modelo salvo com metadados: hash do dataset de treino, versão de libs, schema de features esperado, métricas de validação, timestamp, git commit. Nome com versão semântica (`model_v2.1.0_2026-12-03.pkl`). Validar schema no load.
- **Depende de**: P0.1 (para entender o que quebrou).
- **Pronto quando**: qualquer modelo carregado valida schema e metadados antes de ser usado; modelo incompatível é rejeitado com mensagem clara.

---

## Prioridade 1 — Fundação de dados e modelagem

> Dados limpos e modelos validados habilitam produto e UI.

### 1.1 — Análise de duplicatas e anomalias temporais (`card_id`)
- **Risco**: Alto — contamina treino e previsão.
- **Ação**: analisar delta de tempo entre transações do mesmo `card_id`. Regra inicial: mesmo `card_id` + mesmo valor + Δt < X segundos = suspeita de duplicata de ingestão. Separar duplicata real de erro/fraude.
- **Pronto quando**: regra documentada e aplicada; impacto no dataset quantificado.

### 1.2 — Análise profunda de outliers
- **Risco**: Médio — distorce modelos lineares e métricas.
- **Ação**: separar outliers por tipo (preço / quantidade / temporal). Usar IQR + MAD (z-score robusto). Decidir por item: remover, winsorizar ou manter com flag. Não remover cegamente — outlier de preço pode ser sinal real.
- **Depende de**: 1.1 (duplicatas podem ser confundidas com outliers).
- **Pronto quando**: cada tipo de outlier tem regra de tratamento documentada.

### 1.3 — Decisão sobre limpeza mais profunda dos dados
- **Risco**: Médio — limpar demais perde sinal.
- **Ação**: decidir **somente após** 1.1 e 1.2. Critério: a métrica de validação melhora com a limpeza? Comparar sempre com o mesmo split.
- **Depende de**: 1.1, 1.2.
- **Pronto quando**: decisão registrada (limpar / não limpar / limpar parcialmente) com justificativa baseada em métrica.

### 1.4 — Validação automatizada + escolha entre modelo atual e novo
- **Risco**: Alto — sem isso você troca modelo no escuro. **O arquivo de teste está vazio.**
- **Ação**:
  1. Preencher o arquivo de teste com casos reais (input → output esperado).
  2. Pipeline: treina novo → roda suíte de teste → compara métricas com o atual → promove só se passar em **todos** os critérios (métrica + regressão + schema).
- **Depende de**: P0.2 (schema/metadados), 1.1–1.3 (dataset estável).
- **Pronto quando**: promoção de modelo é automática e auditável; modelo reprovado não entra em produção.

### 1.5 — Novas features de predição + testar outros modelos (modularizados)
- **Risco**: Médio — sem modularização, cada teste vira retrabalho.
- **Ação**: `build_features` como função pura (`df -> df`); `train` separado de `validate`; modelos plugáveis.
- **Depende de**: 1.4 (para comparar de forma justa).
- **Pronto quando**: adicionar um modelo novo não exige tocar no pipeline existente.

### 1.6 — Feature de análise da variância de preço (elasticidade)
- **Risco**: Médio — feature de alto valor, mas **ainda não se sabe se há sinal**.
- **Ação**: **antes de virar feature**, fazer análise exploratória: correlação entre variação de preço e variação de demanda por item ao longo do tempo. Só criar a feature se houver sinal.
- **Depende de**: 1.1–1.3 (dados limpos).
- **Pronto quando**: análise exploratória concluída com veredito (há/não há elasticidade) documentado.

### 1.7 — Predição de horários e categorias
- **Risco**: Médio.
- **Ação**: features de sazonalidade (hora, dia da semana, categoria). Testar como feature no modelo principal vs. modelo separado; escolher pelo ganho de métrica.
- **Depende de**: 1.4, 1.5.
- **Pronto quando**: ganho de métrica medido e decisão registrada.

### 1.8 — Predição de estoque de acordo com a demanda
- **Risco**: Alto valor de produto.
- **Ação**: camada de decisão sobre o modelo de demanda: ponto de pedido + estoque de segurança.
- **Depende de**: modelo de demanda estável (1.5).
- **Pronto quando**: previsão de estoque alimenta a regra de reposição.

### 1.9 — Log de alerta de estoque entrando em XX%
- **Risco**: Baixo.
- **Ação**: regra simples sobre a previsão de estoque; threshold configurável; log estruturado.
- **Depende de**: 1.8.
- **Pronto quando**: alerta dispara no threshold e fica registrado em log.

---

## Prioridade 2 — Produto e UI

> Pode rodar em paralelo à P1, mas **depois** da estabilidade (P0).

### 2.1 — Garantir abas de cenários funcionais
- **Risco**: Médio — quebra de UX; provavelmente ligado ao crash.
- **Ação**: testar cada aba com dados reais e cenários de borda (modelo não carregado, dados vazios, cenário sem histórico).
- **Depende de**: P0.1, P0.2.
- **Pronto quando**: cada aba tem caso de teste cobrindo os cenários de borda.

### 2.2 — Melhorar visualização das previsões e impactos tributários
- **Risco**: Médio — depende de previsão estável.
- **Ação**: série temporal + faixa de confiança + tabela de impacto por cenário.
- **Depende de**: 1.4, 2.1.
- **Pronto quando**: impacto tributário visível por cenário sem quebrar com dados vazios.

### 2.3 — Repaginar o visual de todos os gráficos
- **Risco**: Baixo risco técnico, alto esforço.
- **Ação**: fazer **por último** e de forma incremental. Padronizar tema/cores/componentes **antes** de redesenhar. Não repaginar gráfico de feature que ainda vai mudar.
- **Depende de**: 2.2 (e demais features de dados estáveis).
- **Pronto quando**: tema/componentes padronizados aplicados; nenhum gráfico redesenha feature ainda em mudança.

---

## Riscos transversais (vigiar durante todo o processo)

1. **Acoplamento UI ↔ modelo**: se as abas leem `.pkl` direto, qualquer mudança de modelo quebra a UI. Introduzir camada de serviço (`predict_service`) que a UI consome.
2. **Schema de features sem contrato**: se `build_features` muda e o modelo antigo espera outro schema, quebra silenciosamente. Salvar schema esperado junto do modelo e validar no load.
3. **Limpeza profunda sem critério**: sempre comparar métrica antes/depois com o **mesmo split** de validação.
4. **Repaginar gráficos cedo demais**: esforço grande em cima de features que ainda vão mudar — deixar para o fim.

---

## Estrutura modular sugerida (para não virar bola de neve)
/data
raw/
processed/ # versionado, com hash
/features
build_features.py # função pura: df -> df
/models
registry/ # metadados de cada versão (json + pkl)
train.py
validate.py # roda suíte de teste
promote.py # compara atual vs novo, promove se passar
/tests
test_data.py # duplicatas, outliers, schema
test_model.py # <-- preencher o arquivo vazio aqui
test_api.py # abas de cenários

Isso resolve de uma vez: crash (load com validação + fallback), versionamento (registry), validação automatizada (`test_model.py` + `promote.py`) e modularização de features/modelos.