<template>
  <h1>Chart</h1>
  <p class="sub">Natal wheel, Placidus houses, {{ data.counts.astro }} factors</p>
  <figure><img :src="wheel" :alt="`Natal chart wheel for ${data.person.name}`" /></figure>
  <figcaption>{{ data.person.date }} · {{ data.person.time }} · {{ data.person.city }}</figcaption>
  <figure><img :src="map" alt="Radial map of the knowledge base by system" /></figure>
  <figcaption>Every factor by system; dots mark factors with a meaning.</figcaption>
  <Footer />
</template>

<script setup>
import { computed, watch } from "vue";
import { useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { load, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const data = computed(() => store.data);
const wheel = "wheel.svg";
const map = "map.svg";
watch(() => store.ready, () => { if (store.ready) setTitle("Chart", route); }, { immediate: true });
load();
</script>
