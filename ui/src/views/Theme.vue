<template>
  <div v-if="theme">
    <h1>{{ theme.title }}</h1>
    <p class="sub">{{ theme.note }}</p>
    <div class="group">
      <RouterLink v-for="key in theme.keys" :key="key" :to="`/factors#${encodeURIComponent(key)}`" class="row">
        <div class="row-main">
          <div class="row-title">{{ titleOf(key) }} <span class="badge">{{ systemOf(key) }}</span></div>
          <div class="row-note">{{ noteOf(key) }}</div>
        </div>
        <div class="row-value">{{ valueOf(key) }}</div>
      </RouterLink>
    </div>
    <Footer />
  </div>
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { SYSTEM, formatValue, human, load, meaningOf, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const theme = computed(() => store.data?.themes.find((t) => t.id === route.params.id));
const byKey = computed(() => new Map((store.data?.factors || []).map((f) => [f.k, f])));
const titleOf = (key) => (byKey.value.get(key) ? human(key) : key);
const valueOf = (key) => (byKey.value.get(key) ? formatValue(byKey.value.get(key).v) : "");
const noteOf = (key) => meaningOf(byKey.value.get(key))?.t || "";
const systemOf = (key) => SYSTEM[key.split(".")[0]] || "";

watch(theme, (value) => { if (value) setTitle(value.title, route); }, { immediate: true });
load();
</script>
