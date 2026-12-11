// Ilha da Cultura Builder — o squad da Cidade Viva servido na VPS.
// Sem dependências: node puro (mesma casa dos openclaw/ilha-* da VPS).
//
//   GET /             grade de bots estilo "Meus Bots" do Builders Bot
//   GET /api/agents   manifest completo dos agentes
//   GET /api/channels manifest dos canais (vertentes por vertical)
//   GET /health       estado rápido
//
// Redeploy: bash deploy.sh (rsync + pm2 restart).

import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const dir = dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT || 8796);

function manifest() {
  return JSON.parse(readFileSync(join(dir, "squad", "buildersbot-import.json"), "utf8"));
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"]/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function pagina(m) {
  const cards = (m.agents || []).map((a) => {
    const sk = (a.skills || []).length;
    const ro = (a.routines || []).length;
    return `<article class="bot">
      <h2>${esc(a.name)}</h2>
      <p class="title">${esc(a.title || "")}</p>
      <p class="desc">${esc((a.description || "").slice(0, 180))}…</p>
      <p class="meta"><code>${esc(a.key)}</code> · ${sk} skills · ${ro} rotinas</p>
    </article>`;
  }).join("\n");
  const canais = (m.channels || []).map((c) =>
    `<li><strong>${esc(c.name)}</strong> — ${esc(c.title || "")} · ${c.members.length} membros · lead ${esc(c.lead)}</li>`).join("\n");
  return `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ilha da Cultura Builder — Squad Cidade Viva</title>
<style>
  body{margin:0;background:#0e1116;color:#e8eaed;font:15px/1.5 system-ui,sans-serif}
  header{padding:28px 24px 8px}
  h1{font-size:22px;margin:0 0 4px;font-weight:650}
  header p{margin:0;color:#9aa0a6;font-size:13px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;padding:20px 24px}
  .bot{background:#171b21;border:1px solid #262b33;border-radius:12px;padding:14px}
  .bot h2{margin:0 0 2px;font-size:16px;font-weight:600}
  .bot .title{margin:0 0 8px;color:#8ab4f8;font-size:12px}
  .bot .desc{margin:0 0 10px;color:#bdc1c6;font-size:13px}
  .bot .meta{margin:0;color:#7a8089;font-size:11px}
  .bot .meta code{background:#22262d;padding:1px 5px;border-radius:4px}
  section{padding:8px 24px 32px}
  section h3{font-size:14px;color:#9aa0a6;font-weight:600}
  ul{color:#bdc1c6;font-size:13px}
</style></head>
<body>
<header>
  <h1>Ilha da Cultura Builder</h1>
  <p>Squad aberto da Cidade Viva (Kairós Digital) · ${m.agents.length} bots · ${m.channels.length} canais · ${esc(m.source?.exportedAt || "")}</p>
</header>
<div class="grid">${cards}</div>
<section>
  <h3>Canais (vertentes por vertical)</h3>
  <ul>${canais}</ul>
</section>
</body></html>`;
}

const server = createServer((req, res) => {
  const url = (req.url || "/").split("?")[0];
  try {
    const m = manifest();
    if (url === "/health") {
      res.writeHead(200, { "content-type": "application/json" });
      return res.end(JSON.stringify({ ok: true, agents: m.agents.length, channels: m.channels.length }));
    }
    if (url === "/api/agents") {
      res.writeHead(200, { "content-type": "application/json" });
      return res.end(JSON.stringify(m.agents));
    }
    if (url === "/api/channels") {
      res.writeHead(200, { "content-type": "application/json" });
      return res.end(JSON.stringify(m.channels));
    }
    if (url === "/" || url === "/index.html") {
      res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
      return res.end(pagina(m));
    }
    res.writeHead(404, { "content-type": "text/plain" });
    res.end("404");
  } catch (e) {
    res.writeHead(500, { "content-type": "text/plain" });
    res.end("500: " + e.message);
  }
});

server.listen(PORT, () => console.log(`ilha-cultura-builder na porta ${PORT}`));