<template>
  <h1>Factors</h1>
  <p class="sub">{{ data.factors.length }} factors · the audit surface, every computed row</p>
  <input class="search" v-model="query" type="search" placeholder="search factors" aria-label="Search factors" />
  <div v-for="system in systems" :key="system" class="group">
    <div class="group-label">{{ SYSTEM[system] }} · {{ rows(system).length }}</div>
    <div v-for="factor in rows(system)" :key="factor.k" class="row" :id="factor.k">
      <div class="row-main">
        <div class="row-title mono">{{ factor.k }}</div>
        <div class="row-note">{{ meaningOf(factor)?.t || "" }}</div>
      </div>
      <div class="row-value">{{ formatValue(factor.v) }}</div>
    </div>
  </div>
  <Footer />
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { ORDER, SYSTEM, formatValue, load, meaningOf, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const data = computed(() => store.data);
const query = ref(route.hash ? decodeURIComponent(route.hash.slice(1)) : "");
const systems = computed(() => ORDER.filter((s) => data.value.counts[s]));
const rows = (system) => {
  const q = query.value.trim().toLowerCase();
  return data.value.factors.filter((f) => f.s === system &&
    (!q || f.k.toLowerCase().includes(q) || formatValue(f.v).toLowerCase().includes(q)));
};

watch(() => store.ready, () => { if (store.ready) setTitle("Factors", route); }, { immediate: true });
load();
</script>
