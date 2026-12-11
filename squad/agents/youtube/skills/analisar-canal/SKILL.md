---
name: analisar-canal
description: Analisa um canal do YouTube a partir de um link (inclusive gringo) para virar referência da Fábrica de vídeos da KD. Ranqueia os vídeos pelo múltiplo da mediana do próprio canal (Shorts e longos separados), faz o raio-x dos que bombaram (gancho, estrutura, palavras por minuto, cortes por minuto), compara as capas e entrega uma pauta de vídeos nossos com a virada. Usar quando o dono mandar link de canal ou vídeo do YouTube pedindo referência, "analisa esse canal", "o que bombou nesse canal", "pega as melhores referências", "outlier", "modelar canal" ou /analisar-canal.
---

# /analisar-canal

Link de canal → o que bombou e por quê → pauta nossa. Só leitura: **nunca publica nada no YouTube**.

Origem: ideia do analisador de referência do OpenMontage (AGPL, código NÃO copiado), estendida para canal inteiro.
Pesquisa: `docs/research/2026-10-19-open-montage/relatorio.md`.

## Antes de começar

1. Medir o disco: `[math]::Round((Get-PSDrive C).Free/1MB)`. Abaixo de 800 MB, não usar `--cortes`; abaixo de 500 MB, parar e liberar cache (`python -m pip cache purge`, `npm cache clean --force`, `%TEMP%\remotion-*`).
2. Declarar as etapas na Cidade KD (5): `python "/Users/macbookair/projects/cliente-exemplo/ganchos/evento.py" etapas analisar-canal <feitas> 5 "..."`.
3. Os scripts usam `python -m yt_dlp` (versão do pip). O `yt-dlp.exe` do winget ficou velho e não lê views da aba de vídeos longos. Se o ranking vier sem vídeos longos: `python -m pip install -U yt-dlp`.

## Etapa 1: ranking do canal

```powershell
python "/Users/macbookair/.claude/skills/analisar-canal/scripts/ranquear_canal.py" "<link do canal, @handle ou link de vídeo>" --n 50
```

- Saída em `projects/fabrica-videos/referencias/<handle>/`: `ranking.md`, `ranking.json`, `thumbs/`.
- `multiplo` = views ÷ mediana da aba. ⭐ = 3x ou mais (regra do `PADRAO-CANAL.md`). `(novo)` = um dos 3 mais recentes, ainda juntando view: não tratar como fracasso.
- Canal com poucos vídeos (menos de 15) dá mediana fraca: avisar o dono.

## Etapa 2: raio-x dos destaques

Escolher até 5 ⭐ por aba (priorizar os de maior múltiplo e tema próximo ao nosso) e rodar:

```powershell
python "/Users/macbookair/.claude/skills/analisar-canal/scripts/raio_x.py" <id1> <id2> ... --out "/Users/macbookair/projects/fabrica-videos/referencias/<handle>" --cortes
```

- Gera `raio-x/<id>.md` (gancho 0 a 30 s, 30 s a 1 min, capítulos, transcrição em blocos de 30 s) e `.json`.
- Legenda pega na língua original (vídeo gringo vem em inglês: ler e traduzir na análise, nunca pedir ao dono).
- `--cortes` baixa 240p num temporário e apaga em seguida. Contagem calibrada para transição suave; é estimativa, conferir com folha de quadros se o número parecer estranho.
- Rodar também 2 vídeos medianos (múltiplo perto de 1x) para ter contraste.

## Etapa 3: ler e comparar

Ler cada `raio-x/<id>.md` (offset/limit; a transcrição é longa: gancho, capítulos e blocos-chave bastam). Para cada destaque anotar:
- **Gancho**: tipo (número, cena, contradição, pergunta), quantos segundos até a pergunta central.
- **Estrutura**: capítulos/blocos, onde estão as viradas e reengajamentos, como fecha.
- **Ritmo**: palavras/min e cortes/min comparados aos medianos.
- **Título**: padrão de palavras (CRAZY, INSANE, "Truth About"), tamanho, promessa.

Abrir as capas de `thumbs/` com Read (são imagens): comparar destaques x medianos em rosto, texto na capa, cor, contraste, elemento central.

## Etapa 4: pauta

Escrever `projects/fabrica-videos/referencias/<handle>/PAUTA.md` seguindo `references/molde-pauta.md`. Toda ideia passa pelo `projects/fabrica-videos/PADRAO-CANAL.md`: tema do canal (histórias de empresas e golpes no Brasil), nada de copiar estrutura igual (risco de "conteúdo inautêntico") e sempre uma virada brasileira.

## Etapa 5: entregar

Resposta curta ao dono: top 5 do canal com múltiplo, 3 padrões que explicam o sucesso, 3 a 5 pautas nossas, e o caminho do `PAUTA.md`. Produção do vídeo em si segue a Fábrica (`video-noticias-mes`, `editar-video`) e **só com pedido dele**.
