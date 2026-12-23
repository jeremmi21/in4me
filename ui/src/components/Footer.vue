<template>
  <footer class="page">
    <span>{{ factors }} factors · {{ meanings }} meanings · <RouterLink to="/factors">audit</RouterLink></span>
    <span>generated {{ generated }}</span>
  </footer>
</template>

<script setup>
import { computed } from "vue";
import { RouterLink } from "vue-router";
import { store } from "../data.js";

const factors = computed(() => store.data?.factors.length || 0);
const meanings = computed(() => (store.data?.factors || []).reduce((n, f) => n + f.m.length, 0));
const generated = computed(() => store.data?.generated || "");
</script>
