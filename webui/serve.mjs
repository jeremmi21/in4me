#!/usr/bin/env node
/**
 * makeuicute :: serve.mjs
 *
 * Zero-dependency static file host for local UI builds. Runs on Node >= 18 and
 * on Bun. Binds loopback by default, so a build is never exposed on the LAN.
 *
 *   node serve.mjs --root . --port 8300 [--host 127.0.0.1] [--hide webui] [--no-spa]
 *
 * Why not file:// — a browser refuses cross-origin font, stylesheet and ES
 * module loads from the filesystem, so custom fonts, @import and <script
 * type="module"> silently fall back to defaults. Over http://localhost they
 * load exactly as authored. That is the entire point of this file.
 *
 * Why not `python -m http.server` — it reports no MIME type for .woff2, .woff,
 * .ttf or .otf (Python 3.13 mimetypes returns None for all four) and has no
 * SPA fallback, so a built React/Vite app 404s on every client-side route.
 */

import { createReadStream } from "node:fs";
import { stat } from "node:fs/promises";
import { createServer } from "node:http";
import path from "node:path";
import process from "node:process";

const MIME = new Map(
	Object.entries({
		".html": "text/html; charset=utf-8",
		".htm": "text/html; charset=utf-8",
		".js": "text/javascript; charset=utf-8",
		".mjs": "text/javascript; charset=utf-8",
		".cjs": "text/javascript; charset=utf-8",
		".jsx": "text/javascript; charset=utf-8",
		".ts": "text/javascript; charset=utf-8",
		".tsx": "text/javascript; charset=utf-8",
		".css": "text/css; charset=utf-8",
		".json": "application/json; charset=utf-8",
		".map": "application/json; charset=utf-8",
		".webmanifest": "application/manifest+json; charset=utf-8",
		".txt": "text/plain; charset=utf-8",
		".md": "text/markdown; charset=utf-8",
		".xml": "application/xml; charset=utf-8",
		".svg": "image/svg+xml",
		".png": "image/png",
		".jpg": "image/jpeg",
		".jpeg": "image/jpeg",
		".gif": "image/gif",
		".webp": "image/webp",
		".avif": "image/avif",
		".bmp": "image/bmp",
		".ico": "image/x-icon",
		".woff": "font/woff",
		".woff2": "font/woff2",
		".ttf": "font/ttf",
		".otf": "font/otf",
		".eot": "application/vnd.ms-fontobject",
		".wasm": "application/wasm",
		".mp4": "video/mp4",
		".m4v": "video/mp4",
		".webm": "video/webm",
		".ogv": "video/ogg",
		".mp3": "audio/mpeg",
		".m4a": "audio/mp4",
		".wav": "audio/wav",
		".ogg": "audio/ogg",
		".pdf": "application/pdf",
		".zip": "application/zip",
		".csv": "text/csv; charset=utf-8",
		".glb": "model/gltf-binary",
		".gltf": "model/gltf+json",
		".usdz": "model/vnd.usdz+zip",
		".stl": "model/stl",
		".obj": "text/plain; charset=utf-8",
		".hdr": "image/vnd.radiance",
		".exr": "image/x-exr",
	}),
);

const USAGE = `usage: node serve.mjs [options]

  --root <dir>     directory to serve           (default: .)
  --port <n>       TCP port                     (default: 8300)
  --host <addr>    bind address                 (default: 127.0.0.1)
  --hide <name>    top-level entry to hide      (repeatable)
  --no-spa         no index.html fallback for extensionless paths
  --help`;

function parseArgs(argv) {
	const out = { root: ".", port: 8300, host: "127.0.0.1", hide: [], spa: true };
	for (let i = 0; i < argv.length; i++) {
		const arg = argv[i];
		if (arg === "--help" || arg === "-h") {
			console.log(USAGE);
			process.exit(0);
		} else if (arg === "--root") out.root = argv[++i];
		else if (arg === "--port") out.port = Number(argv[++i]);
		else if (arg === "--host") out.host = argv[++i];
		else if (arg === "--hide") out.hide.push(argv[++i]);
		else if (arg === "--no-spa") out.spa = false;
		else throw new Error(`unknown option: ${arg}`);
	}
	if (!Number.isInteger(out.port) || out.port < 1 || out.port > 65535) {
		throw new Error(`invalid --port: ${out.port}`);
	}
	if (!out.root) throw new Error("--root needs a directory");
	return out;
}

let args;
try {
	args = parseArgs(process.argv.slice(2));
} catch (error) {
	console.error(`makeuicute: ${error.message}\n${USAGE}`);
	process.exit(1);
}

const ROOT = path.resolve(args.root);
const HIDE = new Set(args.hide.filter(Boolean).map((s) => s.toLowerCase()));
const SPA = args.spa;
const LOOPBACK = args.host === "127.0.0.1" || args.host === "::1" || args.host === "localhost";

const rootStat = await stat(ROOT).catch(() => null);
if (!rootStat?.isDirectory()) {
	console.error(`makeuicute: --root is not a directory: ${ROOT}`);
	process.exit(1);
}

function plain(res, status, text) {
	const body = Buffer.from(text, "utf8");
	res.writeHead(status, {
		"content-type": "text/plain; charset=utf-8",
		"content-length": body.length,
		"cache-control": "no-store",
	});
	res.end(body);
}

async function isFile(candidate) {
	const info = await stat(candidate).catch(() => null);
	return info?.isFile() ? candidate : null;
}

/**
 * Map a resolved request path onto a real file: the file itself, the
 * directory's index.html, or — for extensionless paths only — the root
 * index.html so client-side routes survive a refresh. An extensionless miss
 * never masks a missing asset, because assets have extensions.
 */
async function resolveFile(target) {
	const info = await stat(target).catch(() => null);
	if (info?.isFile()) return target;
	if (info?.isDirectory()) {
		const index = await isFile(path.join(target, "index.html"));
		if (index) return index;
	}
	if (!SPA || path.extname(target) !== "") return null;
	return isFile(path.join(ROOT, "index.html"));
}

async function sendFile(req, res, file) {
	const info = await stat(file);
	const headers = {
		"content-type": MIME.get(path.extname(file).toLowerCase()) ?? "application/octet-stream",
		"cache-control": "no-store",
		"accept-ranges": "bytes",
		"last-modified": info.mtime.toUTCString(),
	};

	const match = /^bytes=(\d*)-(\d*)$/.exec((req.headers.range ?? "").trim());
	if (match) {
		const [, from, to] = match;
		const start = from === "" ? Math.max(0, info.size - Number(to)) : Number(from);
		const end = from === "" || to === "" ? info.size - 1 : Math.min(Number(to), info.size - 1);
		if (start <= end && start < info.size) {
			res.writeHead(206, {
				...headers,
				"content-range": `bytes ${start}-${end}/${info.size}`,
				"content-length": end - start + 1,
			});
			if (req.method === "HEAD") res.end();
			else createReadStream(file, { start, end }).pipe(res);
			return;
		}
	}

	res.writeHead(200, { ...headers, "content-length": info.size });
	if (req.method === "HEAD") res.end();
	else createReadStream(file).pipe(res);
}

const server = createServer(async (req, res) => {
	if (req.method !== "GET" && req.method !== "HEAD") {
		res.writeHead(405, { allow: "GET, HEAD", "content-length": 0 });
		res.end();
		return;
	}

	let rel;
	try {
		rel = decodeURIComponent(new URL(req.url ?? "/", "http://localhost").pathname);
	} catch {
		res.writeHead(400, { "content-length": 0 });
		res.end();
		return;
	}

	const first = rel.split("/").find(Boolean);
	if (first && HIDE.has(first.toLowerCase())) {
		plain(res, 404, "404 — not found\n");
		return;
	}

	const target = path.resolve(ROOT, `.${rel}`);
	if (target !== ROOT && !target.startsWith(ROOT + path.sep)) {
		plain(res, 404, "404 — not found\n");
		return;
	}

	try {
		const file = await resolveFile(target);
		if (!file) {
			plain(res, 404, "404 — not found\n");
			return;
		}
		await sendFile(req, res, file);
	} catch (error) {
		plain(res, 500, `500 — ${error.message}\n`);
	}
});

server.on("error", (error) => {
	if (error.code === "EADDRINUSE") {
		console.error(
			`makeuicute: port ${args.port} is already in use. ` +
				`Close whatever holds it, or re-run with --port <other>.`,
		);
	} else {
		console.error(`makeuicute: ${error.message}`);
	}
	process.exit(1);
});

server.listen(args.port, args.host, () => {
	const shown = LOOPBACK ? "localhost" : args.host;
	console.log(`makeuicute: serving http://${shown}:${args.port}/  (root: ${ROOT})`);
});
