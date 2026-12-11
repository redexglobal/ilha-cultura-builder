# Apify API — Referência Técnica

## Autenticação

```python
# Sempre usar Bearer Token no header
headers = {"Authorization": f"Bearer {API_KEY}"}

# API Key em: credentials/apify.env
# APIFY_API_KEY=<SUA_CHAVE>
# Obter em: https://console.apify.com/account/integrations
```

## Endpoints principais

### Iniciar run de actor

```
POST https://api.apify.com/v2/acts/{actor_id}/runs
```

`actor_id` = `username/actor-name` (ex: `compass/crawler-google-places`)

```python
response = requests.post(
    f"https://api.apify.com/v2/acts/{actor_id}/runs",
    headers=headers,
    json=run_input  # dict com os parâmetros do actor
)
data = response.json()["data"]
run_id = data["id"]
dataset_id = data["defaultDatasetId"]
```

### Verificar status do run

```
GET https://api.apify.com/v2/actor-runs/{run_id}
```

Status possíveis: `READY`, `RUNNING`, `SUCCEEDED`, `FAILED`, `ABORTING`, `ABORTED`, `TIMING-OUT`, `TIMED-OUT`

```python
status = requests.get(
    f"https://api.apify.com/v2/actor-runs/{run_id}",
    headers=headers
).json()["data"]["status"]
```

### Baixar resultados do dataset

```
GET https://api.apify.com/v2/datasets/{dataset_id}/items
```

```python
# JSON (padrão)
results = requests.get(
    f"https://api.apify.com/v2/datasets/{dataset_id}/items",
    headers=headers,
    params={"format": "json", "limit": 1000}
).json()

# CSV
csv_data = requests.get(
    f"https://api.apify.com/v2/datasets/{dataset_id}/items",
    headers=headers,
    params={"format": "csv"}
).text
```

### Versão síncrona (espera conclusão automática)

```
POST https://api.apify.com/v2/acts/{actor_id}/run-sync-get-dataset-items
```

Retorna os resultados diretamente, sem precisar fazer polling. Bom para runs curtos (<5 min).

```python
results = requests.post(
    f"https://api.apify.com/v2/acts/{actor_id}/run-sync-get-dataset-items",
    headers=headers,
    json=run_input,
    timeout=300  # 5 minutos
).json()
```

## Limites e timeouts

| Actor | Tempo médio | Timeout recomendado |
|-------|-------------|---------------------|
| Google Maps (100 lugares) | 2-5 min | 600s |
| Facebook Ads (50 anúncios) | 1-3 min | 300s |
| Website Crawler (1 LP) | 1-2 min | 180s |
| Instagram (50 posts) | 2-4 min | 300s |

## Tratamento de erros

```python
def verificar_resposta(response, context=""):
    if response.status_code != 200:
        raise Exception(f"Apify API error {response.status_code}: {response.text}")

    data = response.json()
    if "error" in data:
        raise Exception(f"Apify error: {data['error']['message']}")

    return data
```

Erros comuns:
- `401 Unauthorized`: API key inválida ou expirada
- `404 Not Found`: actor_id incorreto
- `429 Too Many Requests`: limite de rate atingido (esperar e retry)
- `FAILED` no status: ver `data.exitCode` e `data.statusMessage`

## Usar SDK Python (alternativa ao requests)

```bash
pip install apify-client
```

```python
from apify_client import ApifyClient

client = ApifyClient(API_KEY)

# Run e aguardar
run = client.actor("compass/crawler-google-places").call(
    run_input={
        "searchStringsArray": ["auto pecas Goiania"],
        "maxCrawledPlacesPerSearch": 50
    }
)

# Resultados
items = client.dataset(run["defaultDatasetId"]).list_items().items
```

## Schedules (agendamento)

Para monitoramento contínuo de concorrentes, criar schedule via API:

```python
schedule = requests.post(
    "https://api.apify.com/v2/schedules",
    headers=headers,
    json={
        "name": "monitor-concorrente-diario",
        "cronExpression": "0 8 * * *",  # Todo dia às 8h
        "isEnabled": True,
        "actions": [{
            "type": "RUN_ACTOR",
            "actorId": "apify/facebook-ads-scraper",
            "input": run_input
        }]
    }
)
```
