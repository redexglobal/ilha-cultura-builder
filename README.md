# Ilha da Cultura Builder

Clone aberto do squad da Cidade Viva (Kairós Digital) rodando na VPS `kairos-maestro`,
no padrão das ilhas existentes (`/root/ilha/agents/*.js` + pm2).

## O que tem dentro

- `squad/` — o import completo do Builders Bot (`buildersbot-agent-import` v1):
  **95 bots** (20 da estrutura da empresa + 75 vertentes Kairos) e **13 canais**
  (12 verticais + Fábrica). Cada vertente carrega o próprio SKILL.md com
  o que faz, por que agora, demo, como construir, encaixe e faixa de preço.
- `server.mjs` — servidor node puro (sem dependência) que serve a grade de bots,
  `/api/agents`, `/api/channels` e `/health`. Mesma casa do runtime aberto
  (OpenClaw) da Cultura Builder.
- `deploy.sh` — rsync para a VPS + pm2 restart + reload do Caddy.

## Links

- Ilha: https://builders.2-24-199-205.sslip.io (VPS `kairos-maestro`, porta 8798)
- Domínio próprio (quando o DNS registrar o subdomínio): https://builders.kairosdigital.space
- Repo: https://github.com/redexglobal/ilha-cultura-builder
- Zip para importar no app: `~/Downloads/cidade-viva-squad-v2.zip`
  (Builders Bot → Server settings → Import → escolher o zip)

## Como redeployar

```bash
bash deploy.sh
```

## Regras que valem aqui (CLAUDE.md da Cidade Viva)

- Ninguém envia, publica ou paga sem aprovação do Vilson.
- Custo é real, nunca fictício (API avulso + plano Claude Pro).
- Dado não se apaga: arquiva ou move.
- Chaves moram em `/Users/macbookair/Segredos-Claude`, fora do git.