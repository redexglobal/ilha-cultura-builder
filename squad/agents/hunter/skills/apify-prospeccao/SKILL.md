---
name: apify-prospeccao
description: >
  Prospecção de clientes, inteligência competitiva e coleta de dados de mercado via Apify.
  Use este skill sempre que o usuário quiser: encontrar clientes potenciais por nicho e cidade,
  espiar concorrentes (anúncios, copies, landing pages, preços), modelar sites para benchmarking,
  enriquecer leads com dados públicos, monitorar menções ou campanhas de concorrentes,
  pesquisar tendências de conteúdo por nicho, ou coletar avaliações Google/reputação.
  Acionar também quando mencionar: "achar clientes", "prospectar", "buscar empresas",
  "espiar concorrente", "modelar site do concorrente", "coleta de leads", "pesquisa de mercado",
  "trending topics", "avaliações Google", /apify-prospeccao.
---

# Apify Prospecção

Pipeline completo para prospecção de clientes, inteligência competitiva e pesquisa de mercado via Apify.

## Credenciais

```python
# credentials/apify.env
APIFY_API_KEY=<SUA_CHAVE>
```

Se não existir: "Configure sua API key do Apify em `credentials/apify.env` com `APIFY_API_KEY=sua_chave`. Plano gratuito tem $5/mês de créditos."

## Passo 1 — Entender o objetivo

Pergunte numa mensagem só (seja direto, sem lista longa):

> "Qual o objetivo? (1) Prospectar clientes por nicho/cidade, (2) Espiar concorrente, (3) Modelar site, (4) Pesquisa de mercado/tendências, (5) Monitorar reputação (avaliações Google)"

Depois de escolher:
- **Opção 1** (Prospecção): nicho, cidade(s), quantos leads?
- **Opção 2** (Espionagem): URL ou nome do concorrente, o que quer saber (anúncios, copy, preços)?
- **Opção 3** (Modelar site): URL(s) da landing page, foco (estrutura, headlines, CTAs, provas sociais)?
- **Opção 4** (Mercado): nicho/produto, dúvida específica do público?
- **Opção 5** (Reputação): empresa ou concorrente, Google Maps ou redes sociais?

## Passo 2 — Executar o pipeline

Consulte `references/actors.md` para escolher o actor certo e os parâmetros exatos.

Use sempre o script em `scripts/run_actor.py` como base — ele já tem retry, polling e download de resultados.

### Modos de execução por objetivo

**Prospecção de clientes (Google Maps)**
- Actor: `compass/crawler-google-places`
- Input: `searchStringsArray: ["nicho cidade"]`, `maxCrawledPlacesPerSearch: 100`, `language: "pt"`, `countryCode: "br"`
- Output: nome, telefone, site, rating, endereço, reviews
- Pós-processamento: filtrar os sem website (provável sem presença digital = cliente potencial), os com rating baixo (precisam de reputação), ordenar por rating

**Inteligência competitiva — anúncios**
- Actor: `apify/facebook-ads-scraper`
- Input: URL da página do concorrente no Facebook ou palavra-chave
- Output: copies, CTAs, criativos ativos, data de início, plataformas

**Modelagem de site / LP**
- Actor: `apify/website-content-crawler`
- Input: `startUrls: [url]`, `maxCrawlingDepth: 1`, `maxPages: 5`
- Output: markdown completo da página (estrutura, headlines, CTAs, provas sociais)

**Pesquisa de mercado — Instagram**
- Actor: `apify/instagram-scraper`
- Input: handles de concorrentes ou hashtags do nicho
- Output: posts com mais engajamento, captions, formatos vencedores

**Avaliações e reputação**
- Actor: `compass/crawler-google-places`
- Input: nome exato do negócio, `includeReviews: true`
- Output: todas as avaliações com texto, nota, data

## Passo 3 — Processar e enriquecer os dados

Após coletar os dados brutos, sempre enriqueça:

**Para leads de prospecção:**
1. Filtrar por critérios de qualificação (sem site, rating < 4.0, sem anúncios ativos)
2. Cruzar com `/spy-ads` para verificar se já roda anúncio (se não roda = oportunidade)
3. Classificar por prioridade: sem site > com site mas sem anúncio > com anúncio mas resultados fracos

**Para inteligência competitiva:**
1. Extrair padrões dos copies (promessas, gatilhos, CTAs mais usados)
2. Identificar ângulos que o concorrente NÃO usa (oportunidade)
3. Mapear estrutura da LP: sequência de seções, tipo de prova social, oferta

**Para modelagem de site:**
1. Mapear seções em ordem
2. Extrair todas as headlines (H1, H2, H3)
3. Listar CTAs e suas posições
4. Identificar provas sociais (depoimentos, números, logos)
5. Analisar oferta principal e garantias

## Passo 4 — Salvar resultados

```python
import json
from datetime import date

slug = "nome-cliente"  # ou "prospeccao-geral"
tipo = "prospeccao"    # prospeccao | concorrente | site | mercado | reputacao
hoje = date.today().strftime("%Y-%m-%d")

# Dados brutos
path_json = f"clients/{slug}/prospeccao/{hoje}-{tipo}.json"

# Relatório HTML
path_html = f"clients/{slug}/prospeccao/{hoje}-{tipo}.html"
```

Crie o diretório se não existir.

## Passo 5 — Gerar relatório HTML

Siga **obrigatoriamente** o style guide em `reports/STYLE-GUIDE.md`.

Estrutura do relatório de prospecção:

1. **Header** — gradient accent→green, título "Prospecção — [Nicho] — [Cidade]", data
2. **KPIs** — Total coletados | Qualificados | Sem anúncio | Sem site | Oportunidades top
3. **Tabela ranqueada** — por prioridade, com colunas: Nome, Telefone, Site, Rating, Reviews, Status
4. **Cards de oportunidades top 10** — border-left verde=sem anúncio, amber=com anúncio fraco, azul=reputação
5. **Insights** — padrões identificados no nicho
6. **Próximos passos** — roteiro de abordagem sugerido
7. **Footer**

Para relatório de inteligência competitiva:

1. **Header** — gradient accent→pink, "Inteligência Competitiva — [Concorrente]"
2. **KPIs** — Anúncios ativos | Plataformas | Copy patterns | Ângulos identificados
3. **Tabela de anúncios** — copy, CTA, plataforma, data início, status
4. **Análise de padrões** — promessas mais usadas, gatilhos, estrutura de copy
5. **Mapa da LP** — seções em ordem, headlines, CTAs
6. **Oportunidades** — o que o concorrente NÃO faz (seus diferenciais)
7. **Footer**

## Integração com outras skills

Após coletar dados, ofereça:
- `/estrategista-meta` — usar dados dos concorrentes para construir estratégia
- `/lp-optimizer` — usar estrutura da LP coletada como benchmark
- `/gerar-copy` — usar copies dos concorrentes como referência e superá-los
- `/spy-ads` — complementar com dados da Ad Library oficial do Facebook

## Referências

- `references/actors.md` — Documentação completa de todos os actors disponíveis
- `references/api.md` — Endpoints da Apify API, autenticação, polling
- `scripts/run_actor.py` — Script base reutilizável para qualquer actor
