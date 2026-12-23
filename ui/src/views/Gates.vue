<template>
  <h1>Gates</h1>
  <p class="sub">64 hexagrams, King Wen order · {{ active }} carry an activation in this chart</p>
  <div class="group">
    <RouterLink v-for="gate in data.gates" :key="gate.n" :to="`/gates/${gate.n}`" class="row" :class="{ quiet: !gate.active.length }">
      <div class="row-main">
        <div class="row-title">
          <span class="gnum">{{ String(gate.n).padStart(2, "0") }}</span>{{ gate.classical }}
          <span v-if="gate.hd_name && gate.hd_name !== gate.classical" class="hint">{{ gate.hd_name }}</span>
        </div>
        <div v-if="gate.tags.length" class="row-note">{{ gate.tags.join(" · ") }}</div>
      </div>
      <div class="row-value" :class="{ dim: !gate.active.length }">{{ gate.active.length || "—" }}</div>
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
const active = computed(() => data.value.gates.filter((g) => g.active.length).length);
watch(() => store.ready, () => { if (store.ready) setTitle("Gates", route); }, { immediate: true });
load();
</script>
