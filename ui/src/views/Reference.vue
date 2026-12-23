<template>
  <h1>Reference</h1>
  <p class="sub">{{ data.terms.length }} terms · one encyclopedia across every library</p>
  <div class="group library-index">
    <div class="group-label">Libraries · {{ libraries.length }}</div>
    <div v-for="library in libraries" :key="library.id" class="library-row">
      <span>{{ library.name }}</span>
      <span class="row-value">{{ data.counts[library.id] }} entries</span>
    </div>
  </div>
  <input class="search" v-model="query" type="search" placeholder="search terms" aria-label="Search terms" />
  <div v-for="[kind, label] in groups" :key="kind" class="group">
    <div class="group-label">{{ label }} · {{ byKind(kind).length }}</div>
    <RouterLink v-if="kind === 'gate'" to="/gates" class="row">
      <div class="row-main">
        <div class="row-title">All 64 gates</div>
        <div class="row-note">King Wen order, classical names, behavioural readings</div>
      </div>
      <div class="row-value">64</div>
    </RouterLink>
    <RouterLink v-for="term in filtered(kind)" :key="term.id" :to="`/reference/${term.id}`" class="row">
      <div class="row-main">
        <div class="row-title">{{ term.title }}</div>
        <div class="row-note">{{ shorten(term.definition, 96) }}</div>
      </div>
      <div class="row-value" :class="{ dim: !term.appearances.length }">
        {{ term.appearances.length || "—" }}
      </div>
    </RouterLink>
  </div>
  <Footer />
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { KINDS, load, shorten, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const data = computed(() => store.data);
const query = ref("");
const groups = KINDS;
const libraries = [
  { id: "astro", name: "Astrology" },
  { id: "hd", name: "Human Design" },
  { id: "asteroid", name: "Asteroids" },
  { id: "bazi", name: "BaZi" },
  { id: "matrix", name: "Destiny Matrix" },
  { id: "numerology", name: "Numerology" },
];

watch(() => store.ready, () => { if (store.ready) setTitle("Reference", route); }, { immediate: true });
load();

const byKind = (kind) => data.value.terms.filter((t) => t.kind === kind);
const filtered = (kind) => {
  const q = query.value.trim().toLowerCase();
  if (!q) return byKind(kind);
  return byKind(kind).filter((t) =>
    t.title.toLowerCase().includes(q) || t.definition.toLowerCase().includes(q));
};
</script>
