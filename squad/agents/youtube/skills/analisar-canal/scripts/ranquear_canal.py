"""Ranqueia os vídeos de um canal do YouTube pelo múltiplo da mediana do próprio canal.

Uso:
    python ranquear_canal.py <link do canal, @handle ou link de um vídeo> [--n 50] [--out PASTA] [--sem-thumbs]

Gera em PASTA: ranking.json, ranking.md e thumbs/ (capas dos destaques e de vídeos medianos, para comparar).
Shorts e vídeos longos são ranqueados separados (públicos e médias diferentes).
"""
import argparse
import io
import json
import re
import statistics
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

LIMIAR_DESTAQUE = 3.0  # PADRAO-CANAL.md: "vídeos com 3x ou mais a média do próprio canal"


def ytdlp_json(args):
    # Sem forçar lang=pt: em português o parser lê "334 mil" como 334 (ver memória yt-dlp-inscritos-em-portugues)
    # Módulo do pip, não o yt-dlp.exe do winget: o de 06/2026 já não lia as views da aba de vídeos longos
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '-J', '--no-warnings', *args],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0 or not r.stdout.strip():
        return None, r.stderr.strip()[-400:]
    return json.loads(r.stdout), ''


def normalizar_canal(entrada):
    entrada = entrada.strip()
    if entrada.startswith('@'):
        return f'https://www.youtube.com/{entrada}'
    if re.search(r'(watch\?v=|youtu\.be/|/shorts/[\w-]{6,})', entrada):
        info, erro = ytdlp_json(['--skip-download', entrada])
        if not info:
            sys.exit(f'Não consegui ler o vídeo: {erro}')
        # uploader_url traz o @handle, que vira o nome da pasta; channel_url é só o ID UC...
        return info.get('uploader_url') or info.get('channel_url')
    return re.sub(r'/(videos|shorts|streams|featured|playlists|about)/?$', '', entrada.rstrip('/'))


def ler_aba(canal, aba, n):
    info, _ = ytdlp_json(['--flat-playlist', '--playlist-end', str(n), f'{canal}/{aba}'])
    if not info:
        return [], {}
    videos = []
    for ordem, e in enumerate(info.get('entries') or []):
        if not e or e.get('view_count') is None:
            continue
        videos.append({
            'id': e['id'],
            # a aba vem do mais novo pro mais velho; os 3 primeiros ainda estão juntando view
            'recente': ordem < 3,
            'titulo': e.get('title') or '',
            'views': e['view_count'],
            'duracao_s': e.get('duration'),
            'url': f"https://www.youtube.com/{'shorts/' if aba == 'shorts' else 'watch?v='}{e['id']}",
        })
    return videos, info


def pontuar(videos):
    if not videos:
        return None
    mediana = statistics.median(v['views'] for v in videos) or 1
    for v in videos:
        v['multiplo'] = round(v['views'] / mediana, 2)
        v['destaque'] = v['multiplo'] >= LIMIAR_DESTAQUE
    videos.sort(key=lambda v: v['multiplo'], reverse=True)
    return mediana


def baixar_thumb(vid, destino):
    for nome in ('maxresdefault', 'hqdefault'):
        try:
            with urllib.request.urlopen(f'https://i.ytimg.com/vi/{vid}/{nome}.jpg', timeout=15) as r:
                destino.write_bytes(r.read())
                return True
        except Exception:
            continue
    return False


def fmt(n):
    return f'{n:,.0f}'.replace(',', '.')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('canal')
    p.add_argument('--n', type=int, default=50, help='quantos vídeos recentes por aba')
    p.add_argument('--out', default=None)
    p.add_argument('--sem-thumbs', action='store_true')
    a = p.parse_args()

    canal = normalizar_canal(a.canal)
    slug = re.sub(r'[^\w-]+', '-', canal.rsplit('/', 1)[-1].lstrip('@')).strip('-').lower() or 'canal'
    out = Path(a.out or f'/Users/macbookair/projects/fabrica-videos/referencias/{slug}')
    out.mkdir(parents=True, exist_ok=True)

    resultado = {'canal': canal, 'abas': {}}
    nome_canal = ''
    for aba in ('videos', 'shorts'):
        videos, info = ler_aba(canal, aba, a.n)
        nome_canal = nome_canal or info.get('channel') or info.get('uploader') or ''
        mediana = pontuar(videos)
        if mediana is None:
            continue
        resultado['abas'][aba] = {'mediana_views': mediana, 'total': len(videos), 'videos': videos}
    resultado['nome'] = nome_canal

    if not resultado['abas']:
        sys.exit('Nenhum vídeo com contagem de views. Conferir o link do canal.')

    if not a.sem_thumbs:
        pasta = out / 'thumbs'
        pasta.mkdir(exist_ok=True)
        for aba, d in resultado['abas'].items():
            vs = d['videos']
            # destaques + 3 vídeos do meio da lista, para comparar o que muda na capa
            meio = len(vs) // 2
            for v in [x for x in vs if x['destaque']][:8] + vs[max(meio - 1, 0):meio + 2]:
                arq = pasta / f"{aba}-{v['id']}.jpg"
                if arq.exists() or baixar_thumb(v['id'], arq):
                    v['thumb'] = str(arq)

    (out / 'ranking.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding='utf-8')

    linhas = [f"# Ranking: {nome_canal or canal}", '', f'Canal: {canal}', '']
    for aba, d in resultado['abas'].items():
        rotulo = 'Vídeos longos' if aba == 'videos' else 'Shorts'
        n_dest = sum(v['destaque'] for v in d['videos'])
        linhas += [f"## {rotulo} ({d['total']} analisados, mediana {fmt(d['mediana_views'])} views, {n_dest} com {LIMIAR_DESTAQUE:g}x ou mais)",
                   '', '| # | Múltiplo | Views | Duração | Título | Link |', '|---|---|---|---|---|---|']
        for i, v in enumerate(d['videos'][:20], 1):
            dur = f"{int(v['duracao_s'] // 60)}:{int(v['duracao_s'] % 60):02d}" if v.get('duracao_s') else ''
            marca = (' ⭐' if v['destaque'] else '') + (' (novo)' if v['recente'] else '')
            linhas.append(f"| {i} | {v['multiplo']}x{marca} | {fmt(v['views'])} | {dur} | {v['titulo'].replace('|', '/')} | {v['url']} |")
        linhas.append('')
    (out / 'ranking.md').write_text('\n'.join(linhas), encoding='utf-8')

    print('\n'.join(linhas))
    print(f'\nSalvo em: {out}')


if __name__ == '__main__':
    main()
