<template>
  <div v-if="term">
    <h1>{{ term.title }}</h1>
    <p class="sub">
      {{ term.kind }} · {{ term.appearances.length }} appearance{{ term.appearances.length === 1 ? "" : "s" }}
      <span class="badge" :class="{ approved: term.provenance === 'sourced' }">{{ term.provenance }}</span>
    </p>
    <div class="prose"><p>{{ term.definition }}</p></div>
    <div class="group">
      <div class="group-label">Where it comes from</div>
      <div class="prose"><p>{{ term.lineage }}</p></div>
    </div>
    <div class="group">
      <div class="group-label">Not this</div>
      <p class="aside">{{ term.not }}</p>
    </div>
    <div class="group">
      <div class="group-label">In this chart · {{ term.appearances.length }}</div>
      <RouterLink v-for="key in term.appearances" :key="key" :to="`/factors#${encodeURIComponent(key)}`" class="row">
        <div class="row-main">
          <div class="row-title">{{ titleOf(key) }}</div>
          <div class="row-note">{{ noteOf(key) }}</div>
        </div>
        <div class="row-value">{{ valueOf(key) }}</div>
      </RouterLink>
      <p v-if="!term.appearances.length" class="empty">This term does not appear in the chart.</p>
    </div>
    <p class="source-note">{{ term.source_note }}</p>
    <Footer />
  </div>
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { formatValue, human, load, meaningOf, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const term = computed(() => store.data?.terms.find((t) => t.id === route.params.id));
const byKey = computed(() => new Map((store.data?.factors || []).map((f) => [f.k, f])));

const factor = (key) => byKey.value.get(key);
const titleOf = (key) => (factor(key) ? human(key) : key);
const valueOf = (key) => (factor(key) ? formatValue(factor(key).v) : "");
const noteOf = (key) => {
  const m = meaningOf(factor(key));
  return m ? m.t : "";
};

watch(term, (value) => { if (value) setTitle(value.title, route); }, { immediate: true });
load();
</script>
