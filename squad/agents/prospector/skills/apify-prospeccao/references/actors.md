# Apify Actors — Referência Completa

Documentação dos principais actors para prospecção, inteligência competitiva e pesquisa de mercado.

---

## 1. Google Maps Scraper

**Actor ID:** `compass/crawler-google-places`
**Custo:** $0.007 por run + $0.004 por lugar ($4/1000 lugares)
**Plano gratuito:** ~1.250 lugares por mês

### Input

```json
{
  "searchStringsArray": ["auto pecas Goiania", "clinica odontologica Brasilia"],
  "maxCrawledPlacesPerSearch": 100,
  "language": "pt",
  "countryCode": "br",
  "includeReviews": false,
  "maxReviews": 20,
  "reviewsSort": "newest"
}
```

Parâmetros principais:
- `searchStringsArray`: array de buscas (nicho + cidade)
- `maxCrawledPlacesPerSearch`: máximo de resultados por busca (padrão 20, max 500+)
- `language`: "pt" para português
- `countryCode`: "br" para Brasil
- `includeReviews`: true para coletar avaliações
- `maxReviews`: quantas avaliações por lugar

### Output

```json
{
  "title": "Auto Peças Silva",
  "totalScore": 4.5,
  "reviewsCount": 87,
  "phone": "55DDDNUMERO",
  "website": "https://autopecassilva.com.br",
  "address": "Rua das Flores, 123, Goiânia, GO",
  "city": "Goiânia",
  "state": "GO",
  "businessStatus": "OPERATIONAL",
  "categoryName": "Auto Parts Store",
  "permanentlyClosed": false,
  "claimThisBusiness": false,
  "url": "https://maps.google.com/...",
  "reviews": [
    {
      "name": "João Silva",
      "stars": 5,
      "text": "Ótimo atendimento!",
      "publishAt": "2026-01-15"
    }
  ]
}
```

### Estratégia de qualificação de leads

```python
def qualificar_lead(lugar):
    score = 0
    razoes = []

    # Sem site = não investe em digital
    if not lugar.get("website"):
        score += 3
        razoes.append("sem site")

    # Rating baixo = precisa de gestão de reputação
    if lugar.get("totalScore", 5) < 4.0:
        score += 2
        razoes.append(f"rating {lugar['totalScore']:.1f}")

    # Poucos reviews = pouca presença
    if lugar.get("reviewsCount", 0) < 20:
        score += 1
        razoes.append(f"apenas {lugar['reviewsCount']} reviews")

    return {"score": score, "razoes": razoes, **lugar}
```

---

## 2. Facebook Ads Library Scraper

**Actor ID:** `apify/facebook-ads-scraper`
**Custo:** variável (~$1-3 por 100 anúncios)

### Input

```json
{
  "startUrls": [
    {"url": "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&q=nicho+keyword"}
  ],
  "resultsLimit": 50
}
```

Alternativa por página do anunciante:
```json
{
  "startUrls": [
    {"url": "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=123456789"}
  ]
}
```

### Output

```json
{
  "id": "ad_id_123",
  "pageName": "Empresa Concorrente",
  "pageId": "123456789",
  "adCreativeBody": "Texto do anúncio aqui...",
  "adCreativeLinkCaption": "www.concorrente.com.br",
  "adCreativeLinkTitle": "Título do anúncio",
  "adDeliveryStartTime": "2026-01-01",
  "adDeliveryStopTime": null,
  "adSnapshotUrl": "https://...",
  "platforms": ["facebook", "instagram"],
  "impressionsLowerBound": 10000,
  "impressionsUpperBound": 50000,
  "currency": "BRL",
  "spendLowerBound": 500,
  "spendUpperBound": 999
}
```

### Análise de padrões de copy

Após coletar anúncios, extrair:
1. Palavras mais repetidas nas headlines
2. CTAs mais usados (Saiba mais, Fale conosco, Garanta já...)
3. Promessas recorrentes (resultado rápido, garantia, desconto)
4. Formatos (vídeo, carrossel, imagem)
5. Ângulos por categoria (medo, desejo, solução, prova social)

---

## 3. Website Content Crawler

**Actor ID:** `apify/website-content-crawler`
**Custo:** ~$1-3 por site completo

### Input

```json
{
  "startUrls": [{"url": "https://concorrente.com.br/landing-page"}],
  "maxCrawlingDepth": 0,
  "maxPages": 3,
  "saveHtml": false
}
```

Parâmetros:
- `maxCrawlingDepth: 0` = apenas a URL inicial (LP específica)
- `maxCrawlingDepth: 1` = URL + links diretos
- `maxPages`: total de páginas a processar

### Output

```json
{
  "url": "https://concorrente.com.br/landing-page",
  "title": "Título da página",
  "markdown": "# Headline Principal\n\n## Subheadline\n\n**Proposta de valor**\n\n..."
}
```

O campo `markdown` contém o conteúdo completo convertido, incluindo:
- Toda a hierarquia de headings (H1-H6)
- Parágrafos de copy
- Listas de benefícios/features
- Texto de CTAs
- Depoimentos e provas sociais

### Como extrair estrutura da LP do markdown

```python
import re

def extrair_estrutura_lp(markdown):
    secoes = []
    headlines = re.findall(r'^#{1,3} (.+)$', markdown, re.MULTILINE)
    ctas = re.findall(r'\[([^\]]+)\]\(', markdown)  # links como CTAs

    # Identificar seções por palavras-chave
    padroes = {
        "hero": ["transforme", "conquiste", "descubra", "aprenda"],
        "problema": ["você sofre", "você enfrenta", "dificuldade"],
        "solucao": ["apresentamos", "conheça", "nossa solução"],
        "beneficios": ["benefícios", "vantagens", "você vai"],
        "prova_social": ["clientes", "depoimentos", "resultado", "cases"],
        "oferta": ["oferta", "preço", "valor", "inclui"],
        "garantia": ["garantia", "risco zero", "satisfação"],
        "cta_final": ["comece agora", "quero", "garante", "inscreva"]
    }

    return {
        "headlines": headlines,
        "ctas": list(set(ctas)),
        "total_secoes": len(secoes)
    }
```

---

## 4. Instagram Scraper

**Actor ID:** `apify/instagram-scraper`
**Custo:** ~$2.30 por 1000 resultados

### Input por perfil

```json
{
  "directUrls": [
    "https://www.instagram.com/concorrente/",
    "https://www.instagram.com/outro_concorrente/"
  ],
  "resultsLimit": 50,
  "resultsType": "posts"
}
```

### Input por hashtag

```json
{
  "directUrls": ["https://www.instagram.com/explore/tags/autopecas/"],
  "resultsLimit": 100,
  "resultsType": "posts",
  "onlyPostsNewerThan": "2026-01-01"
}
```

### Output

```json
{
  "id": "post_id",
  "shortCode": "ABC123",
  "url": "https://www.instagram.com/p/EXEMPLO/",
  "caption": "Texto da legenda...",
  "likesCount": 1250,
  "commentsCount": 43,
  "videoViewCount": 15000,
  "timestamp": "2026-02-15T14:30:00.000Z",
  "type": "Video",
  "ownerUsername": "concorrente",
  "ownerFullName": "Nome Completo"
}
```

### Métricas de engajamento

```python
def calcular_eng(post, seguidores):
    total_int = post.get("likesCount", 0) + post.get("commentsCount", 0)
    eng_rate = (total_int / seguidores * 100) if seguidores else 0
    return round(eng_rate, 2)
```

---

## 5. Google Search Scraper

**Actor ID:** `apify/google-search-scraper`
**Custo:** ~$3 por 1000 resultados

### Input

```json
{
  "queries": "melhor clínica odontológica Goiânia\nauto peças baratas Goiânia",
  "maxPagesPerQuery": 1,
  "resultsPerPage": 10,
  "countryCode": "br",
  "languageCode": "pt-BR"
}
```

### Output

```json
{
  "searchQuery": "melhor clínica odontológica Goiânia",
  "organicResults": [
    {
      "title": "Clínica Silva — Odontologia Goiânia",
      "url": "https://clinicasilva.com.br",
      "description": "Descrição do resultado..."
    }
  ],
  "paidResults": [
    {
      "title": "Clínica ABC — Consulta R$80",
      "url": "https://clinicaabc.com.br",
      "description": "Anúncio Google..."
    }
  ]
}
```

**Uso:** identificar quem já está anunciando no Google (paidResults) e quem não está (apenas orgânico = oportunidade).

---

## 6. Actors adicionais úteis

| Actor | ID | Uso |
|-------|-----|-----|
| LinkedIn Company | `bebity/linkedin-profile-scraper` | Dados de empresas B2B |
| YouTube | `bernardo/youtube-scraper` | Conteúdo de vídeo por nicho |
| Amazon | `apify/amazon-scraper` | Preços e reviews e-commerce |
| Web Scraper genérico | `apify/web-scraper` | Qualquer site com CSS selectors |

---

## Custos de referência (Apify)

| Volume | Google Maps | Instagram | Website Crawler |
|--------|-------------|-----------|-----------------|
| 100 resultados | ~$0.40 | ~$0.23 | ~$0.50 |
| 500 resultados | ~$2.00 | ~$1.15 | ~$2.00 |
| 1000 resultados | ~$4.00 | ~$2.30 | ~$3.00 |

**Plano gratuito:** $5/mês → aproximadamente 1.000 lugares no Google Maps OU 2.000 posts no Instagram.
