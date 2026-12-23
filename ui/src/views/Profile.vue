<template>
  <h1>{{ person.name }}</h1>
  <p class="sub">Personal profile · birth record and calculated details across your libraries</p>

  <section class="group">
    <h2 class="group-label">Personal information</h2>
    <dl class="profile-list">
      <div v-for="[label, value] in personalDetails" :key="label" class="library-row">
        <dt>{{ label }}</dt><dd>{{ value }}</dd>
      </div>
    </dl>
  </section>

  <section v-for="system in systems" :key="system.id" class="group">
    <h2 class="group-label">{{ system.name }} · {{ system.rows.length }} details</h2>
    <dl class="profile-list">
      <template v-for="factor in system.rows" :key="factor.k">
        <div v-if="factor.v && typeof factor.v === 'object' && !Array.isArray(factor.v)" class="library-row profile-object">
          <dt>{{ factorLabel(factor) }}</dt>
          <dd>
            <div v-for="[label, value] in Object.entries(factor.v)" :key="label" class="profile-value-row">
              <span>{{ humanize(label) }}</span><span>{{ displayValue(value) }}</span>
            </div>
            <p v-if="meaning(factor)" class="profile-meaning">{{ meaning(factor) }}</p>
          </dd>
        </div>
        <div v-else class="library-row">
          <dt>{{ factorLabel(factor) }}</dt>
          <dd>{{ displayValue(factor.v) }}<p v-if="meaning(factor)" class="profile-meaning">{{ meaning(factor) }}</p></dd>
        </div>
      </template>
    </dl>
  </section>
  <Footer />
</template>

<script setup>
import { computed, watch } from "vue";
import { useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { ORDER, SYSTEM, formatValue, load, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const data = computed(() => store.data);
const person = computed(() => data.value.person);
const personalDetails = computed(() => [
  ["Name", person.value.name],
  ["Date of birth", person.value.date],
  ["Time of birth", `${person.value.time} (${person.value.time_precision} precision)`],
  ["Birth place", `${person.value.city}, ${person.value.nation}`],
  ["Time zone", person.value.tz],
  ["Coordinates", `${person.value.lat}, ${person.value.lng}`],
  ["Gender", person.value.gender],
]);
const systems = computed(() => ORDER.filter((id) => data.value.counts[id]).map((id) => ({
  id,
  name: SYSTEM[id],
  rows: data.value.factors.filter((factor) => factor.s === id && !/\.(abs_pos|julian_day|design_jd|personality_jd)$/.test(factor.k)),
})));

function humanize(value) {
  return value.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}
function factorLabel(factor) {
  return factor.k.split(".").slice(1).join(" · ").replaceAll("_", " ").replaceAll("|", " · ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}
function displayValue(value) {
  if (Array.isArray(value)) return value.join(", ");
  if (value && typeof value === "object") {
    return Object.entries(value).map(([key, item]) => `${key.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase())}: ${displayValue(item)}`).join(" · ");
  }
  return formatValue(value);
}
function meaning(factor) {
  return factor.m?.[0]?.t || "";
}

watch(() => store.ready, () => { if (store.ready) setTitle("Profile", route); }, { immediate: true });
load();
</script>
