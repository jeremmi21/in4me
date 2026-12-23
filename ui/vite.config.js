import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// Built to /app/ so the existing static library keeps working at the root.
export default defineConfig({
  plugins: [vue()],
  base: process.env.NODE_ENV === "production" ? "/app/" : "/",
  build: { outDir: "../out/web/app", emptyOutDir: true },
  server: { port: 5180, proxy: { "/data.json": "http://localhost:8571", "/wheel.svg": "http://localhost:8571", "/map.svg": "http://localhost:8571" } },
});
