"""
Script base reutilizável para executar qualquer Apify actor.
Uso: importar e chamar run_actor() com actor_id e run_input.

Requer: credentials/apify.env com APIFY_API_KEY=apify_api_...
"""

import io
import sys
import os
import json
import time
import requests
from pathlib import Path
from datetime import date

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Carregar credenciais
def load_api_key():
    env_path = Path("credentials/apify.env")
    if not env_path.exists():
        raise FileNotFoundError(
            "credentials/apify.env não encontrado.\n"
            "Crie o arquivo com: APIFY_API_KEY=apify_api_sua_chave\n"
            "Obtenha em: https://console.apify.com/account/integrations"
        )
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("APIFY_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise ValueError("APIFY_API_KEY não encontrado em credentials/apify.env")


def run_actor(actor_id: str, run_input: dict, timeout: int = 600, verbose: bool = True) -> list:
    """
    Executa um actor Apify e retorna os resultados.

    Args:
        actor_id: ID do actor (ex: "compass/crawler-google-places")
        run_input: dict com os parâmetros do actor
        timeout: timeout em segundos (padrão 600 = 10 min)
        verbose: mostrar progresso

    Returns:
        list de dicts com os resultados
    """
    api_key = load_api_key()
    headers = {"Authorization": f"Bearer {api_key}"}
    base_url = "https://api.apify.com/v2"

    # Iniciar run
    if verbose:
        print(f"Iniciando actor: {actor_id}")

    resp = requests.post(
        f"{base_url}/acts/{actor_id}/runs",
        headers=headers,
        json=run_input,
        timeout=30
    )

    if resp.status_code not in (200, 201):
        raise Exception(f"Erro ao iniciar actor: {resp.status_code} — {resp.text}")

    data = resp.json()["data"]
    run_id = data["id"]
    dataset_id = data["defaultDatasetId"]

    if verbose:
        print(f"Run iniciado: {run_id}")

    # Polling de status
    start_time = time.time()
    poll_interval = 5

    while True:
        elapsed = time.time() - start_time
        if elapsed > timeout:
            raise TimeoutError(f"Timeout após {timeout}s. Run ID: {run_id}")

        status_resp = requests.get(
            f"{base_url}/actor-runs/{run_id}",
            headers=headers,
            timeout=15
        )
        status_data = status_resp.json()["data"]
        status = status_data["status"]

        if verbose:
            print(f"Status: {status} ({elapsed:.0f}s)")

        if status == "SUCCEEDED":
            break
        elif status in ("FAILED", "ABORTED", "TIMED-OUT"):
            msg = status_data.get("statusMessage", "sem detalhes")
            raise Exception(f"Run {status}: {msg}")

        time.sleep(poll_interval)

    # Baixar resultados
    results_resp = requests.get(
        f"{base_url}/datasets/{dataset_id}/items",
        headers=headers,
        params={"format": "json", "limit": 5000},
        timeout=30
    )

    results = results_resp.json()

    if verbose:
        print(f"Concluído: {len(results)} resultados coletados")

    return results


def salvar_resultados(results: list, slug: str, tipo: str) -> tuple[str, str]:
    """
    Salva resultados em JSON e retorna os caminhos.

    Args:
        results: lista de resultados
        slug: identificador do cliente ou "prospeccao-geral"
        tipo: tipo de coleta (prospeccao | concorrente | site | mercado | reputacao)

    Returns:
        (path_json, path_dir)
    """
    hoje = date.today().strftime("%Y-%m-%d")
    path_dir = Path(f"clients/{slug}/prospeccao")
    path_dir.mkdir(parents=True, exist_ok=True)

    path_json = path_dir / f"{hoje}-{tipo}.json"
    path_json.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Salvo: {path_json} ({len(results)} registros)")
    return str(path_json), str(path_dir)


# ── Exemplo de uso direto ──────────────────────────────────────────────────────
if __name__ == "__main__":
    # Exemplo: prospectar clínicas odontológicas em Goiânia
    results = run_actor(
        actor_id="compass/crawler-google-places",
        run_input={
            "searchStringsArray": ["clinica odontologica Goiania"],
            "maxCrawledPlacesPerSearch": 50,
            "language": "pt",
            "countryCode": "br"
        }
    )

    path_json, _ = salvar_resultados(results, "prospeccao-geral", "prospeccao")
    print(f"\nResultados em: {path_json}")
    print(f"Primeiro resultado: {json.dumps(results[0], ensure_ascii=False, indent=2)[:500]}")
