import { createServer } from "node:http";
import { readFileSync } from "node:fs";

const members = JSON.parse(readFileSync(new URL("./members.json", import.meta.url)));
const editable = ["active", "phone", "notes", "role", "roleOther", "fee", "discount"];

// Real servers don't answer in order.
const delay = () => new Promise((resolve) => setTimeout(resolve, 200 + Math.random() * 1300));

function send(res, status, body) {
  res.writeHead(status, { "content-type": "application/json" });
  res.end(JSON.stringify(body));
}

async function readJson(req) {
  let body = "";
  for await (const chunk of req) body += chunk;
  return JSON.parse(body || "{}");
}

createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  const match = url.pathname.match(/^\/api\/members\/(\d+)$/);

  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "content-type": "text/html" });
    return res.end(readFileSync(new URL("./index.html", import.meta.url)));
  }
  if (req.method === "GET" && url.pathname === "/api/members") return send(res, 200, members);

  if (match) {
    const index = members.findIndex((m) => m.id === Number(match[1]));
    if (index === -1) return send(res, 404, { error: "Not found" });

    if (req.method === "PATCH") {
      const changes = await readJson(req);
      for (const key of editable) if (key in changes) members[index][key] = changes[key];
      const snapshot = structuredClone(members);
      await delay();
      return send(res, 200, snapshot);
    }
    if (req.method === "DELETE") {
      members.splice(index, 1);
      const snapshot = structuredClone(members);
      await delay();
      return send(res, 200, snapshot);
    }
  }
  send(res, 404, { error: "Not found" });
}).listen(Number(process.env.PORT ?? 4173), () => console.log(`http://localhost:${process.env.PORT ?? 4173}`));
