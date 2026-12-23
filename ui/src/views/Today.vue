<template>
  <h1>Today</h1>
  <p class="sub">
    {{ data.today.date }} · Sun <span class="mono">{{ data.today.sun.pos.toFixed(2) }}°</span> {{ signName(data.today.sun.sign) }}
    · Moon <span class="mono">{{ data.today.moon.pos.toFixed(2) }}°</span> {{ signName(data.today.moon.sign) }}
  </p>
  <div v-for="group in groups" :key="group.id" class="group">
    <template v-if="data.today.groups[group.id].length">
      <div class="group-label">{{ group.label }} · {{ data.today.groups[group.id].length }}</div>
      <RouterLink v-for="c in data.today.groups[group.id]" :key="c.transit + c.aspect + c.natal"
        :to="factorLink(c.natal)" class="row">
        <div class="row-main">
          <div class="row-title">
            {{ cap(c.transit) }}{{ c.retrograde ? " R" : "" }}
            <span class="accent">{{ c.aspect }}</span> natal {{ pointName(c.natal) }}
          </div>
          <div class="row-note">
            <template v-if="c.exact">{{ c.exactOrb > 0.3 ? "closest" : "exact" }} {{ shortDate(c.exact) }}<template v-if="c.window"> · until {{ shortDate(c.window[1]) }}</template> — </template>{{ noteOf(c.natal) }}
          </div>
        </div>
        <div class="row-value">{{ c.orb.toFixed(2) }}°</div>
      </RouterLink>
    </template>
  </div>
  <p v-if="!total" class="empty">No contacts within orb today.</p>
  <Footer />
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { cap, load, meaningOf, pointName, shortDate, signName, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const data = computed(() => store.data);
const groups = [
  { id: "standing", label: "Standing · days to months" },
  { id: "passing", label: "Passing · a day or two" },
  { id: "lunar", label: "Lunar · hours" },
];
const total = computed(() => Object.values(data.value?.today.groups || {}).flat().length);
const byKey = computed(() => new Map((store.data?.factors || []).map((f) => [f.k, f])));
const noteOf = (natal) => {
  const f = byKey.value.get(`astro.${natal}.sign`);
  const m = meaningOf(f);
  return m ? m.t : "";
};
const factorLink = (natal) => `/factors#${encodeURIComponent(`astro.${natal}.sign`)}`;

watch(() => store.ready, () => { if (store.ready) setTitle("Today", route); }, { immediate: true });
load();
</script>
