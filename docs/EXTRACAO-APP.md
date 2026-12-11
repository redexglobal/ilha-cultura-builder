# Extração: o que foi encontrado no app, na comunidade e na VPS (11/12/2026)

Engenharia reversa completa do ecossistema Cultura Builder para virar a Ilha da
Cultura Builder na VPS. Fontes: app Electron local, pasta de dados do app,
repositório público da comunidade, VPS `kairos-maestro` e docs da Cidade Viva.

## 1. O app "Builders Bot" na máquina do Vilson

Pasta de dados: `~/Library/Application Support/Builders Bot` (Electron).

| Artefato | O que é |
|---|---|
| `buildersbot-provider-credentials-v1.json` | credenciais dos provedores LLM (valor não sai daqui: segredo) |
| `buildersbot-notification-preference-v1.json` | preferência de notificação |
| `buildersbot-sound-preference-v1.json` | preferência de som |
| `buildersbot-whatsapp-webhook-v1.json` | webhook do WhatsApp (canal de entrada) |
| `IndexedDB/buildersbot-app_app_0.indexeddb.leveldb` | estado local do app (bots, sessões) |
| `chrome-extension/` | popup.js, sidepanel.js, welcome.js — o app tem extensão de navegador |

Estado visto na tela (11/12/2026): "Meus Bots" com **8 bots Líder** (Caio Vicentino,
Bruno, Agentes IA ×3, Vilson, Suporte) todos *Aguardando*; **Palco vazio** ("Chame um
agente"); runtime rodando "**Builders Bot × Claude Fable 5.1**".

## 2. A comunidade Cultura Builder (o que os usuários criaram)

- **9.211 builders** na comunidade; Builder Month com **R$ 1,5 mi em prêmios**.
- **Solana Superteam Brasil**: R$ 10 mil em bounties (parceria CB–Solana).
- **hub.culturabuilder.com/hub/aulas**: aulas e arena (login do Vilson ativo,
  assinatura inativa desde 11/12; MCP vence 12/01/2027).
- **Formação Builder Local**: programa de formadores locais.
- **Repo MIT** `BrunoPessoa22/culturabuilder-community-scripts`:
  `install-openclaw-secure.sh`, `backup-openclaw.sh`, `GUIA-SEGURANCA-AGENTES-IA.md`
  — é daqui que vem o runtime aberto (OpenClaw, Node 22+) que o app usa por baixo.
- Canal do YouTube Cultura Builder: 15 vídeos no RSS, mediana 539 views, top
  "Alerta Quântico" 858 (1,6× a mediana); Panorama IA toda quinta-feira.

## 3. A VPS (srv1588387 / kairos-maestro)

- Node v22.22.2; ~50 processos pm2 + ilhas em `/root/ilha/agents/*.js`
  (ilha-caixa online; ilha-academy, ilha-bi, ilha-governanca, ilha-painel,
  ilha-study-room paradas) — registro completo em
  `Documents/ecossistema-vivo/docs/crescimento-20261206/ISLANDS_REGISTER.md`.
- Caddy com `voz.`, `omni.`, `ecossistema.kairosdigital.space`; gancho git:
  remote `cidade` e `vps` apontando para `kairos-maestro:/root/...`.
- Padrão de ilha adotado aqui: pasta própria `/root/ilha-cultura-builder`,
  processo pm2 `ilha-cultura-builder`, porta 8796, domínio
  `builders.kairosdigital.space`.

## 4. O que o clone trouxe para dentro da ilha

- **Estrutura** (20 bots): os 9 bots do squad Cidade Viva (Líder, Pesquisa,
  Conteúdo, Dev, Financeiro, Design, Suporte, Vendas, Cyber) + 11 agentes do
  organograma kairos-os e da fábrica (Hunter, Ads, Site-maker, YouTube, WhatsApp AI,
  Caixa Fábrica, Atendente Fábrica, Criador, Melhoria, Prospector, Vendedor).
- **Vertentes** (75 bots + 12 canais): os 75 produtos de
  `Documents/vertentes-kairos/src/data.mjs` viraram bots com SKILL.md próprio
  (o que faz, por que agora, demo, como construir, encaixe, faixa). As 12 verticais
  (base, açougue, supermercado, restaurantes, academias, oficinas, imobiliária,
  saúde, educação, agro, cidade, serviços) viraram canais com o Líder como lead.
- **Rotinas**: Panorama IA (quinta), ROAS da semana (quinta), leads do dia (07h),
  follow-up do dia (09h), retro de sexta (16h), loop da fábrica (08h), auditoria
  mensal; vertentes de Onda 1 ganharam prospecção semanal de sexta.

## 5. O que ficou de fora (e por quê)

- Segredos e tokens (só o caminho, nunca o valor).
- Dados de treino/treasury das torres de trading (mesa-robos é unidade separada).
- Assinatura do hub (inativa) e contas de e-mail de terceiro.