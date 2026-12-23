<template>
  <div class="crumbs">
    <RouterLink to="/today">in4me</RouterLink>
    <template v-for="(step, i) in trail" :key="step.to + i">
      <span class="sep">/</span>
      <RouterLink :to="step.to" class="crumb-step" :title="step.label">
        {{ i === trail.length - 1 ? "← " : "" }}{{ shorten(step.label, 26) }}
      </RouterLink>
    </template>
    <template v-if="title">
      <span class="sep">/</span>
      <span :title="title">{{ shorten(title, 34) }}</span>
    </template>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import { labels, title } from "../page.js";
import { shorten } from "../data.js";

const route = useRoute();
const trail = ref([]);
let last = route.fullPath;

const labelFor = (path) => labels[path] || path.replace(/^\//, "");

watch(
  () => route.fullPath,
  (to) => {
    if (to === last) return;
    const known = trail.value.findIndex((s) => s.to === to);
    if (known >= 0) trail.value = trail.value.slice(0, known);
    else trail.value.push({ to: last, label: labelFor(last) });
    trail.value = trail.value.slice(-2);
    last = to;
  }
);
</script>
