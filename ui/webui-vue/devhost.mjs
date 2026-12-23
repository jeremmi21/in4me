#!/usr/bin/env node
/**
 * makeuicute :: devhost.mjs
 *
 * Run a project's own dev server and open the browser once it is actually
 * answering.
 *
 * A dev-server project cannot be served by a static file host. `index.html`
 * points at `/src/main.tsx`, which is TypeScript: `import.meta.env.DEV`, a
 * non-null assertion, and bare specifiers like `import("mesurer")`. A browser
 * fetches it happily — 200, `text/javascript` — then fails to parse it. The
 * document loads, `<div id="root">` stays empty, and nothing looks wrong in the
 * network tab. That is the failure this file exists to prevent.
 *
 *   node devhost.mjs --root . [--script dev] [--url <fallback>] [--browser <exe>]
 *
 * The port is not guessed. The dev server is run with its output piped, the
 * first localhost URL it prints is captured, and the browser is opened there.
 * `--url` is only the fallback when no URL is printed within the timeout.
 */

import { spawn } from "node:child_process";
import path from "node:path";
import process from "node:process";

const USAGE = `usage: node devhost.mjs [options]

  --root <dir>      project containing package.json   (default: .)
  --script <name>   npm script to run                 (default: dev)
  --url <url>       fallback to open if no URL prints
  --browser <exe>   browser to launch                 (default: the default browser)
  --timeout <s>     seconds to wait for a URL         (default: 60)
  --help`;

function parseArgs(argv) {
	const out = { root: ".", script: "dev", timeout: 60 };
	for (let i = 0; i < argv.length; i++) {
		const arg = argv[i];
		if (arg === "--help" || arg === "-h") {
			console.log(USAGE);
			process.exit(0);
		} else if (arg === "--root") out.root = argv[++i];
		else if (arg === "--script") out.script = argv[++i];
		else if (arg === "--url") out.url = argv[++i];
		else if (arg === "--browser") out.browser = argv[++i];
		else if (arg === "--timeout") out.timeout = Number(argv[++i]);
		else throw new Error(`unknown option: ${arg}`);
	}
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
const shell = process.env.ComSpec ?? "cmd.exe";

/** Open a URL with the chosen browser, or the default one. */
function open(url) {
	const command = args.browser ? `start "" "${args.browser}" "${url}"` : `start "" "${url}"`;
	spawn(shell, ["/d", "/s", "/c", command], { detached: true, stdio: "ignore", windowsHide: true }).unref();
}

const child = spawn(shell, ["/d", "/s", "/c", `npm run ${args.script}`], {
	cwd: ROOT,
	stdio: ["inherit", "pipe", "pipe"],
	windowsHide: false,
});

let opened = false;
let settled = false;

function settle(url, how) {
	if (settled) return;
	settled = true;
	opened = true;
	console.log(`\nmakeuicute: ${how} ${url}`);
	open(url);
}

/**
 * Vite prints `Local: http://localhost:8080/`; Next prints `- Local: …`. The
 * line arrives in whatever chunks the pipe feels like, so match against a
 * rolling buffer rather than one chunk, and strip colour first — under a real
 * console the URL can carry escapes.
 */
let buffer = "";

function scan(chunk) {
	const text = chunk.toString();
	process.stdout.write(text);
	if (settled) return;

	buffer = (buffer + text).slice(-4096);
	const plain = buffer.replace(/\x1b\[[0-9;?]*[ -/]*[@-~]/g, "");
	const match = /https?:\/\/(?:localhost|127\.0\.0\.1|\[::1\]):(\d+)\/?/.exec(plain);
	if (match) settle(match[0], "opened");
}

child.stdout.on("data", scan);
child.stderr.on("data", (chunk) => {
	if (!settled) process.stderr.write(chunk.toString());
	scan(chunk);
});

child.on("error", (error) => {
	console.error(`makeuicute: could not run npm — ${error.message}`);
	process.exit(1);
});

child.on("exit", (code, signal) => {
	if (!opened && args.url) settle(args.url, "opened (fallback; no URL was printed)");
	process.exit(signal ? 1 : (code ?? 0));
});

// A dev server that never prints a URL (or a silent one) still gets a browser,
// but only at the address batmode resolved up front.
setTimeout(() => {
	if (!settled) {
		if (args.url) settle(args.url, "opened (timeout; no URL was printed)");
		else {
			settled = true;
			console.error(`makeuicute: no localhost URL appeared within ${args.timeout}s.`);
		}
	}
}, args.timeout * 1000).unref();

for (const signal of ["SIGINT", "SIGTERM"]) {
	process.on(signal, () => child.kill(signal));
}
