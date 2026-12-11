---
name: agencia-24h
description: Opera a Agência 24h da Cidade Viva - cadastrar cliente de Instagram, montar pauta, criar criativos, aprovar posts, ligar a publicação, gerar relatório para o cliente e mandar demanda que roda sozinha. Use quando o dono falar de "agência", "cliente de social media", "postar no Instagram do cliente", "pauta", "rodar sozinho", "24 horas", "sem eu estar presente" ou "relatório do cliente".
---

# Agência 24h

Motor: `ecossistema-vivo/agencia.py`. Tela: http://localhost:8790/agencia.html. Ilha na cidade: "Agência 24h".

## O que roda sozinho (com a cidade ligada pelo manter_vivo.py)

| Rotina | Quando | O que faz |
|---|---|---|
| pauta-semanal | domingo 7h | posts da semana de cada cliente ativo na fila, status pendente |
| criativos-diarios | todo dia 8h | arte dos posts pendentes sem imagem (só abre sessão se houver) |
| vitrine-produtos | segunda 9h | posts de venda dos produtos no ar, conta Kairós |
| laboratorio-skills | quarta 6h | agente pesquisador-skills propõe as 5 melhores novidades |
| evolucao-cidade | sexta 6h | proposta da próxima melhoria de ilha |
| relatorio-mensal | dia 1, 7h30 | relatório HTML de cada cliente em agencia/relatorios |

Liga e desliga na aba Rotinas, ou em `agencia/rotinas.json`.

## Demanda nova sem estar presente
- Tela "Nova demanda", ou soltar um `.txt` em `ecossistema-vivo/agencia/entrada/`. Em até 1 minuto vira tarefa no Escritório. O arquivo vai para `entrada/_lidas/`.

## Ligar a publicação de um cliente
1. Conta do Instagram profissional ligada a uma página do Facebook; app do Meta com `instagram_content_publish`.
2. Token num arquivo em `~/Segredos-Claude/meta/<cliente>.txt` (seguir CHAVES.md; login e aprovação são do dono).
3. Na aba Clientes: `ig_user_id` e o caminho do token.
4. Cada post precisa de um link https público da arte (`imagem_url`).
5. Só sai o que foi aprovado, na hora marcada. Erro aparece no cartão do post; nada tenta de novo em silêncio.

## Agentes da Agência
- `gestor-instagram-cliente`: pauta, legenda, roteiro.
- `vendedor-autonomo`: oferta e posts de venda de qualquer tipo de produto.
- `pesquisador-skills`: estuda e propõe; nunca instala.

## Regras
Nada publica, envia ou gasta sem o dono. Token nunca em arquivo do projeto. Método e números do cliente: só o que ele contou.
