---
name: remotion
description: Guia técnico de Remotion 4.x para vídeos React/TypeScript, animações, áudio e composições.
---

# Remotion Technical Guide — Manual Técnico

Versão: Remotion 4.0.x · React 18 · TypeScript

## Estrutura Obrigatória de Composição

```tsx
// src/index.tsx — registrar composições
import { Composition } from 'remotion'
import { MinhaComposicao } from './MinhaComposicao'

export const RemotionRoot = () => (
  <>
    <Composition
      id="MinhaComposicao"
      component={MinhaComposicao}
      durationInFrames={300}  // sempre calcular via: Math.ceil(duracaoSegundos * fps) + 20
      fps={30}
      width={1920}
      height={1080}
    />
  </>
)
```

## Hooks Essenciais

```tsx
import { useCurrentFrame, useVideoConfig, interpolate, spring } from 'remotion'

const frame = useCurrentFrame()
const { fps, durationInFrames } = useVideoConfig()
```

## Animações — Padrões Corretos

### Spring (entrada elástica natural)
```tsx
const scale = spring({ frame, fps, config: { damping: 12, stiffness: 200 } })
const slideUp = spring({ frame: frame - delay, fps, config: { damping: 15 } })
```

### Interpolate (linear/eased)
```tsx
// fade in nos primeiros 20 frames
const opacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: 'clamp' })

// slide da esquerda: -100px → 0px nos frames 10-40
const x = interpolate(frame, [10, 40], [-100, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })

// scale up
const scale = interpolate(frame, [0, 30], [0.8, 1], { extrapolateRight: 'clamp' })
```

### Stagger (entradas em cascata)
```tsx
const items = ['item1', 'item2', 'item3']
items.map((item, i) => {
  const delay = i * 8  // 8 frames entre cada item
  const opacity = interpolate(frame, [delay, delay + 20], [0, 1], { extrapolateRight: 'clamp' })
  return <div style={{ opacity }}>{item}</div>
})
```

## Sincronização de Áudio

```tsx
import { Audio, staticFile } from 'remotion'

// dentro de uma Sequence
<Audio src={staticFile('audio/cena1.mp3')} />

// cálculo de duração a partir do MP3 (usar gerar-narracoes.py):
// durationInFrames = Math.ceil(duracaoSegundosMP3 * 30) + 20
```

## Sequências Temporais

```tsx
import { Sequence } from 'remotion'

// Composição com múltiplas cenas
<>
  <Sequence from={0} durationInFrames={270}>
    <Scene1 />
  </Sequence>
  <Sequence from={270} durationInFrames={398}>
    <Scene2 />
  </Sequence>
</>
```

## Fundo Transparente — Exportação com Canal Alfa

### No código React (obrigatório para alpha funcionar)
```tsx
// Não definir background na composição raiz
// OU definir explicitamente como transparente
const style: React.CSSProperties = {
  width: '100%',
  height: '100%',
  // background: 'transparent' — padrão se não declarado
}
```

### Comando de exportação WebM (VP9 + Alpha)
```bash
npx remotion render MinhaComposicao output/overlay.webm --codec vp9
```

### Comando de exportação ProRes 4444 (melhor para DaVinci/Premiere)
```bash
npx remotion render MinhaComposicao output/overlay.mov --codec prores-with-alpha
```

### Comparação de formatos transparentes
| Formato | Codec | Compatibilidade | Qualidade |
|---------|-------|-----------------|-----------|
| WebM VP9 | `vp9` | CapCut, Chromium, FFmpeg | Alta |
| ProRes 4444 | `prores-with-alpha` | DaVinci, Premiere, FCP | Máxima |
| WebM VP8 | `vp8` | Mais ampla mas menor qualidade | Média |

**Para CapCut**: usar WebM VP9
**Para DaVinci/Premiere**: usar ProRes 4444 (.mov)

## Assets — Referenciando Imagens e Arquivos

```tsx
import { Img, staticFile } from 'remotion'

// PNG/JPG
<Img src={staticFile('assets/logos/logo.png')} style={{ width: 200 }} />

// SVG como src
<Img src={staticFile('assets/icons/icon.svg')} style={{ width: 48, height: 48 }} />

// import direto (typescript)
import logoUrl from '../assets/logos/logo.png'
<Img src={logoUrl} />
```

## Estrutura de Assets Padrão

```
video-projects/{projeto}/
├── assets/
│   ├── logos/        — PNG com fundo transparente (marca, logotipos)
│   ├── photos/       — JPG/PNG de produtos, pessoas, lugares
│   ├── icons/        — SVG para ícones e ilustrações
│   └── backgrounds/  — JPG/PNG para fundos de cena
├── public/
│   └── audio/        — MP3 gerados por edge-tts (narração)
└── src/
    └── {Composicao}.tsx
```

## Renderização Padrão (MP4 opaco)

```bash
# render único
npx remotion render UDDemo output/ud-demo.mp4

# render com qualidade customizada (CRF 18 = alta qualidade)
npx remotion render UDDemo output/ud-demo.mp4 --crf 18

# render cena específica por frame range
npx remotion render UDDemo output/cena1.mp4 --frames 0-270
```

## Padrão de Sync Áudio/Cena (validado)

```python
# gerar-narracoes.py — cálculo obrigatório
import subprocess, json

def get_duration(mp3_path):
    result = subprocess.run(
        ['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', mp3_path],
        capture_output=True, text=True
    )
    data = json.loads(result.stdout)
    return float(data['format']['duration'])

duracao_seg = get_duration('public/audio/cena1.mp3')
frames = int(duracao_seg * 30) + 20  # +20 = respiro entre cenas
```

## Easing Custom

```tsx
// easeOut suave (default para maioria das animações)
const easeOut = (t: number) => 1 - Math.pow(1 - t, 3)

const progress = interpolate(frame, [0, 30], [0, 1], {
  extrapolateRight: 'clamp',
  easing: easeOut,
})
```

## Resoluções Comuns

| Formato | Width | Height | Uso |
|---------|-------|--------|-----|
| Horizontal HD | 1920 | 1080 | YouTube, apresentação |
| Vertical Reel | 1080 | 1920 | Instagram Reels, TikTok |
| Quadrado | 1080 | 1080 | Instagram Feed |
| Wide | 2560 | 1440 | YouTube 2K |

## Armadilhas a Evitar

- **zoompan no FFmpeg** — quebra sync. Usar Ken Burns no Remotion: `scale: interpolate(frame, [0, dur], [1.0, 1.02])`
- **extrapolateRight/Left sempre 'clamp'** — sem 'clamp', valores vão além do intervalo e geram glitch
- **`spring()` com frame negativo** — sempre proteger: `spring({ frame: Math.max(0, frame - delay), fps })`
- **Audio fora de Sequence** — colocar `<Audio>` dentro da `<Sequence>` correspondente, não no root
- **aevalsrc no FFmpeg** — só funciona com `sin`/`exp`, não com funções compostas
- **staticFile vs import** — `staticFile()` para arquivos em `public/`, `import` para assets em `src/assets/`

## Template de Cena Completa

```tsx
import { useCurrentFrame, useVideoConfig, interpolate, spring, Sequence, Audio, staticFile } from 'remotion'

export const SceneTemplate: React.FC<{ audioDuration: number }> = ({ audioDuration }) => {
  const frame = useCurrentFrame()
  const { fps } = useVideoConfig()

  const titleOpacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: 'clamp' })
  const titleY = interpolate(frame, [0, 20], [30, 0], { extrapolateRight: 'clamp' })
  const subtitleOpacity = interpolate(frame, [15, 35], [0, 1], { extrapolateRight: 'clamp' })

  return (
    <div style={{ width: '100%', height: '100%', background: '#0a0a0a', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column' }}>
      <Audio src={staticFile('audio/cena.mp3')} />

      <h1 style={{
        color: 'white',
        fontSize: 72,
        fontWeight: 900,
        opacity: titleOpacity,
        transform: `translateY(${titleY}px)`,
        margin: 0,
      }}>
        Título da Cena
      </h1>

      <p style={{
        color: '#aaa',
        fontSize: 32,
        opacity: subtitleOpacity,
        marginTop: 24,
      }}>
        Subtítulo explicativo
      </p>
    </div>
  )
}
```
