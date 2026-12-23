<template>
  <h1>Themes</h1>
  <p class="sub">One life question, answered by every system at once</p>
  <div class="group">
    <RouterLink v-for="theme in data.themes" :key="theme.id" :to="`/themes/${theme.id}`" class="row">
      <div class="row-main">
        <div class="row-title">{{ theme.title }}</div>
        <div class="row-note">{{ theme.note }}</div>
      </div>
      <div class="row-value">{{ theme.keys.length }}</div>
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
watch(() => store.ready, () => { if (store.ready) setTitle("Themes", route); }, { immediate: true });
load();
</script>
