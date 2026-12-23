<template>
  <div class="wrap">
    <nav class="top">
      <RouterLink v-for="item in nav" :key="item.path" :to="item.path">{{ item.label }}</RouterLink>
    </nav>
    <Crumbs v-if="store.ready" />
    <RouterView v-if="store.ready" />
    <p v-else class="loading">loading…</p>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { RouterLink, RouterView } from "vue-router";
import Crumbs from "./components/Crumbs.vue";
import { load, store } from "./data.js";

const nav = [
  { path: "/reference", label: "Reference" },
  { path: "/read", label: "Read" },
  { path: "/today", label: "Today" },
  { path: "/calendar", label: "Calendar" },
  { path: "/chart", label: "Chart" },
  { path: "/profile", label: "Profile" },
];

onMounted(load);
</script>
