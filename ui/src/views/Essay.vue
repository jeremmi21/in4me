<template>
  <div v-if="essay">
    <h1>{{ essay.title }}</h1>
    <p class="kicker">{{ essay.kicker }}</p>
    <article class="prose"><p v-for="(para, i) in essay.body" :key="i">{{ para }}</p></article>
    <div class="group">
      <div class="group-label">Built from</div>
      <div class="chips">
        <RouterLink v-for="key in essay.sources" :key="key" class="chip" :to="`/factors#${encodeURIComponent(key)}`">
          {{ key }}<span class="chip-v">{{ chipValue(key) }}</span>
        </RouterLink>
      </div>
    </div>
    <Footer />
  </div>
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { formatValue, load, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const essay = computed(() => store.data?.readings.find((r) => r.id === route.params.id));
const byKey = computed(() => new Map((store.data?.factors || []).map((f) => [f.k, f])));
const chipValue = (key) => {
  const f = byKey.value.get(key);
  return f ? ` ${formatValue(f.v)}` : "";
};

watch(essay, (value) => { if (value) setTitle(value.title, route); }, { immediate: true });
load();
</script>
