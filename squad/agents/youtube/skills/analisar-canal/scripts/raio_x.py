"""Raio-x de vídeos de referência do YouTube: metadados, transcrição com tempo, gancho e ritmo de cortes.

Uso:
    python raio_x.py <link ou id> [<link ou id> ...] --out PASTA [--cortes]

Para cada vídeo gera PASTA/raio-x/<id>.md (para o Claude ler) e <id>.json.
--cortes baixa uma cópia em 240p num temporário, conta os cortes de cena com o FFmpeg e apaga a cópia.
Vale para vídeo gringo: a legenda é pega na língua original do vídeo.
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

MIN_LIVRE_MB = 800  # PC trava com menos de ~0,5 GB livre; cópia em 240p de 1 h passa de 100 MB
FPS_CORTE, LIMIAR_CORTE = 2, 18


def ytdlp(args, **kw):
    return subprocess.run([sys.executable, '-m', 'yt_dlp', '--no-warnings', *args],
                          capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)


def url_do(entrada):
    return entrada if entrada.startswith('http') else f'https://www.youtube.com/watch?v={entrada}'


def escolher_legenda(info):
    lingua = (info.get('language') or '').split('-')[0]
    manuais = info.get('subtitles') or {}
    autos = info.get('automatic_captions') or {}
    # 1º legenda manual na língua do vídeo; 2º automática original (-orig); 3º qualquer da língua; 4º inglês
    candidatos = [(manuais, lingua), (autos, f'{lingua}-orig'), (autos, lingua), (manuais, 'en'), (autos, 'en-orig'), (autos, 'en')]
    for fonte, chave in candidatos:
        for formato in fonte.get(chave) or []:
            if formato.get('ext') == 'vtt':
                return chave, formato['url']
    for chave, formatos in list(manuais.items()) + list(autos.items()):
        for formato in formatos:
            if formato.get('ext') == 'vtt':
                return chave, formato['url']
    return None, None


def segundos(ts):
    h, m, s = ts.replace(',', '.').split(':') if ts.count(':') == 2 else ('0', *ts.split(':'))
    return int(h) * 3600 + int(m) * 60 + float(s)


def ler_vtt(texto):
    """Devolve [(segundo, frase)] sem as repetições da legenda automática (que rola linha a linha)."""
    falas, ultimo = [], ''
    for bloco in re.split(r'\n\s*\n', texto):
        m = re.search(r'(\d[\d:.,]+)\s*-->', bloco)
        if not m:
            continue
        linhas = [re.sub(r'<[^>]+>', '', l).strip() for l in bloco.split('\n')[1:] if '-->' not in l]
        for linha in filter(None, linhas):
            if linha == ultimo or ultimo.endswith(linha):
                continue
            falas.append((segundos(m.group(1)), linha))
            ultimo = linha
    return falas


def mmss(s):
    return f'{int(s // 60)}:{int(s % 60):02d}'


def contar_cortes(url, duracao):
    livre = shutil.disk_usage('C:/').free / 1e6
    if livre < MIN_LIVRE_MB:
        return {'erro': f'pulado: só {livre:.0f} MB livres no disco'}
    with tempfile.TemporaryDirectory(prefix='raiox-') as tmp:
        # só imagem, ~240p, em H.264: o AV1 que o YouTube manda por padrão o FFmpeg daqui abre com 0 quadros
        r = ytdlp(['-f', 'bv*/b', '-S', 'vcodec:h264,+res:240,+size', '-o', f'{tmp}/v.%(ext)s', url])
        arquivos = list(Path(tmp).glob('v.*'))
        if r.returncode != 0 or not arquivos:
            return {'erro': 'download falhou: ' + r.stderr.strip()[-200:]}
        # O select=scene do FFmpeg não vê transição suave (MagnatesMedia: 0 cortes num 1º minuto com ~16 trocas).
        # Compara quadros de 32x18 em cinza a cada 0,5 s; limiar 18 calibrado com folha de quadros em 19/10/2026.
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(arquivos[0]), '-an', '-vf',
                              f'fps={FPS_CORTE},scale=32:18,format=gray', '-f', 'rawvideo', '-'],
                             capture_output=True).stdout
    n = 32 * 18
    quadros = [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)]
    dif = [0.0] + [sum(abs(a - b) for a, b in zip(quadros[i], quadros[i - 1])) / n for i in range(1, len(quadros))]
    cortes = []
    for i in range(1, len(dif) - 1):
        t = i / FPS_CORTE
        if dif[i] > LIMIAR_CORTE and dif[i] >= dif[i - 1] and dif[i] >= dif[i + 1] and t >= 1 and (not cortes or t - cortes[-1] > 1):
            cortes.append(t)
    minutos = max(duracao / 60, 1 / 60)
    primeiro = [c for c in cortes if c < 60]
    planos = [b - a for a, b in zip([0] + cortes, cortes + [duracao]) if b > a]
    return {
        'total': len(cortes),
        'por_minuto': round(len(cortes) / minutos, 1),
        'no_primeiro_minuto': len(primeiro),
        'plano_medio_s': round(sum(planos) / len(planos), 1) if planos else None,
    }


def analisar(entrada, pasta, com_cortes):
    url = url_do(entrada)
    r = ytdlp(['-J', '--skip-download', url])
    if r.returncode != 0:
        print(f'[erro] {entrada}: {r.stderr.strip()[-200:]}')
        return None
    info = json.loads(r.stdout)
    vid, dur = info['id'], info.get('duration') or 0

    chave, url_leg = escolher_legenda(info)
    falas = []
    if url_leg:
        try:
            with urllib.request.urlopen(url_leg, timeout=30) as resp:
                falas = ler_vtt(resp.read().decode('utf-8', 'replace'))
        except OSError as e:  # legenda que falha não pode derrubar o lote inteiro
            print(f'[aviso] {vid}: legenda não baixou ({e})')

    palavras = sum(len(t.split()) for _, t in falas)
    gancho = ' '.join(t for s, t in falas if s < 30)
    primeiro_min = ' '.join(t for s, t in falas if 30 <= s < 60)
    dados = {
        'id': vid, 'url': info.get('webpage_url'), 'titulo': info.get('title'),
        'canal': info.get('channel'), 'inscritos': info.get('channel_follower_count'),
        'publicado': info.get('upload_date'), 'duracao_s': dur, 'views': info.get('view_count'),
        'likes': info.get('like_count'), 'comentarios': info.get('comment_count'),
        'lingua_legenda': chave, 'palavras_por_minuto': round(palavras / (dur / 60)) if dur and palavras else None,
        'capitulos': [{'inicio': mmss(c['start_time']), 'titulo': c['title']} for c in info.get('chapters') or []],
        'tags': (info.get('tags') or [])[:20], 'descricao': (info.get('description') or '')[:1200],
    }
    if com_cortes and dur:
        dados['cortes'] = contar_cortes(url, dur)

    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f'{vid}.json').write_text(json.dumps({**dados, 'transcricao': falas}, ensure_ascii=False, indent=1), encoding='utf-8')

    eng = f"{dados['likes'] or 0:,} likes · {dados['comentarios'] or 0:,} comentários"
    md = [f"# {dados['titulo']}", '', f"{dados['url']} · {dados['canal']} · {mmss(dur)} · {dados['views'] or 0:,} views · {eng}".replace(',', '.'),
          f"Publicado {dados['publicado']} · legenda: {chave or 'nenhuma'} · {dados['palavras_por_minuto']} palavras/min", '']
    if 'cortes' in dados:
        c = dados['cortes']
        md += ['## Ritmo de imagem', '', c.get('erro') or f"{c['total']} cortes · {c['por_minuto']}/min · {c['no_primeiro_minuto']} no 1º minuto · plano médio {c['plano_medio_s']} s", '']
    md += ['## Gancho (0 a 30 s)', '', gancho or '(sem legenda)', '', '## 30 s a 1 min', '', primeiro_min or '(sem legenda)', '']
    if dados['capitulos']:
        md += ['## Capítulos', ''] + [f"- {c['inicio']} {c['titulo']}" for c in dados['capitulos']] + ['']
    md += ['## Transcrição (blocos de ~30 s)', '']
    bloco, inicio = [], 0
    for s, t in falas:
        if s - inicio >= 30 and bloco:
            md.append(f"**[{mmss(inicio)}]** {' '.join(bloco)}")
            bloco, inicio = [], s
        bloco.append(t)
    if bloco:
        md.append(f"**[{mmss(inicio)}]** {' '.join(bloco)}")
    md += ['', '## Descrição', '', dados['descricao']]
    (pasta / f'{vid}.md').write_text('\n'.join(md), encoding='utf-8')
    print(f"[ok] {vid} · {dados['titulo'][:60]} · {len(falas)} falas" + (f" · cortes: {dados['cortes']}" if 'cortes' in dados else ''))
    return dados


def main():
    p = argparse.ArgumentParser()
    p.add_argument('videos', nargs='+')
    p.add_argument('--out', required=True, help='pasta da análise do canal (a mesma do ranking)')
    p.add_argument('--cortes', action='store_true')
    a = p.parse_args()
    pasta = Path(a.out) / 'raio-x'
    for v in a.videos:
        analisar(v, pasta, a.cortes)
    print(f'\nSalvo em: {pasta}')


if __name__ == '__main__':
    main()
