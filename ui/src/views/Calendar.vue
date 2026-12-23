<template>
  <h1>Calendar</h1>
  <p class="sub">{{ events.length }} exact contacts in the next twelve months · Jupiter to Pluto, Mars included</p>
  <div v-for="[key, list] in months" :key="key" class="group">
    <div class="group-label">{{ label(key) }} · {{ list.length }}</div>
    <div v-for="event in list" :key="event.exact + event.transit + event.natal" class="row">
      <div class="row-main">
        <div class="row-title">{{ cap(event.transit) }} <span class="accent">{{ event.aspect }}</span> natal {{ pointName(event.natal) }}</div>
        <div class="row-note">
          {{ shortDate(event.start) }} → {{ shortDate(event.end) }} · orb {{ event.exact_orb.toFixed(2) }}°
          <template v-if="event.ongoing"> · open now</template>
        </div>
      </div>
      <div class="row-value">{{ shortDate(event.exact).split(" ").slice(0, 2).join(" ") }}</div>
    </div>
  </div>
  <Footer />
</template>

<script setup>
import { computed, watch } from "vue";
import { useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { cap, load, pointName, shortDate, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const today = computed(() => store.data?.today.date || "");
const events = computed(() => (store.data?.calendar.events || []).filter((e) => e.exact >= today.value));
const months = computed(() => {
  const map = new Map();
  for (const event of events.value) {
    const key = event.exact.slice(0, 7);
    if (!map.has(key)) map.set(key, []);
    map.get(key).push(event);
  }
  return [...map.entries()];
});
const label = (key) => `${MONTHS[+key.slice(5, 7) - 1]} ${key.slice(0, 4)}`;

watch(() => store.ready, () => { if (store.ready) setTitle("Calendar", route); }, { immediate: true });
load();
</script>
