<template>
  <div v-if="path">
    <h1>{{ path.title }}</h1>
    <p class="sub">{{ path.subtitle }} · {{ path.steps.length }} steps</p>
    <div class="group">
      <RouterLink v-for="(step, i) in path.steps" :key="step.id + i" :to="href(step)" class="row">
        <div class="row-main">
          <div class="row-title"><span class="stepnum">{{ String(i + 1).padStart(2, "0") }}</span>{{ step.title }}</div>
          <div class="row-note">{{ step.note }}</div>
        </div>
        <div class="row-value dim">{{ step.sub }}</div>
      </RouterLink>
    </div>
    <Footer />
  </div>
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { load, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const path = computed(() => store.data?.paths.find((p) => p.id === route.params.id));
const href = (step) => (step.type === "term" ? `/reference/${step.id}`
  : step.type === "gate" ? `/gates/${step.id}` : `/essay/${step.id}`);

watch(path, (value) => { if (value) setTitle(value.title, route); }, { immediate: true });
load();
</script>
