<template>
  <h1>Read</h1>
  <p class="sub">{{ data.paths.length }} paths · {{ data.readings.length }} essays</p>
  <div class="group">
    <div class="group-label">Paths</div>
    <RouterLink v-for="path in data.paths" :key="path.id" :to="`/read/${path.id}`" class="row">
      <div class="row-main">
        <div class="row-title">{{ path.title }}</div>
        <div class="row-note">{{ path.subtitle }}</div>
      </div>
      <div class="row-value">{{ path.steps.length }}</div>
    </RouterLink>
  </div>
  <div class="group">
    <div class="group-label">Essays</div>
    <RouterLink v-for="essay in data.readings" :key="essay.id" :to="`/essay/${essay.id}`" class="row">
      <div class="row-main">
        <div class="row-title">{{ essay.title }}</div>
        <div class="row-note">{{ essay.kicker }}</div>
      </div>
    </RouterLink>
  </div>
  <Footer />
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { load, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const data = computed(() => store.data);
watch(() => store.ready, () => { if (store.ready) setTitle("Read", route); }, { immediate: true });
load();
</script>
