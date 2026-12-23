<template>
  <div v-if="gate">
    <h1>{{ gate.classical }}</h1>
    <p class="sub">
      Gate {{ gate.n }} · I Ching hexagram {{ gate.n }}<template v-if="gate.hd_name && gate.hd_name !== gate.classical"> · Human Design calls it <em>{{ gate.hd_name }}</em></template>
      · {{ gate.active.length }} activation{{ gate.active.length === 1 ? "" : "s" }}
    </p>
    <p v-if="gate.behaviour" class="kicker"><span class="said">Behavioural reading, unsourced.</span> {{ cap(gate.behaviour) }}.</p>
    <p v-else class="kicker">No behavioural reading authored for this gate yet.</p>
    <p v-if="gate.tags.length" class="sub">tags · {{ gate.tags.join(" · ") }}</p>
    <div class="group">
      <div class="group-label">Activations</div>
      <RouterLink v-for="a in gate.active" :key="a.key" :to="`/factors#${encodeURIComponent(a.key)}`" class="row">
        <div class="row-main">
          <div class="row-title">{{ cap(a.layer) }} {{ BODY[a.body] || cap(a.body) }} <span class="hint">line {{ a.line }}</span></div>
          <div class="row-note">{{ noteOf(a.key) }}</div>
        </div>
        <div class="row-value">{{ valueOf(a.key) }}</div>
      </RouterLink>
      <p v-if="!gate.active.length" class="empty">This gate is not activated in the chart.</p>
    </div>
    <Footer />
  </div>
</template>

<script setup>
import { computed, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import Footer from "../components/Footer.vue";
import { BODY, cap, formatValue, load, meaningOf, store } from "../data.js";
import { setTitle } from "../page.js";

const route = useRoute();
const gate = computed(() => store.data?.gates.find((g) => g.n === Number(route.params.id)));
const byKey = computed(() => new Map((store.data?.factors || []).map((f) => [f.k, f])));
const valueOf = (key) => (byKey.value.get(key) ? formatValue(byKey.value.get(key).v) : "");
const noteOf = (key) => meaningOf(byKey.value.get(key))?.t || "";

watch(gate, (value) => { if (value) setTitle(value.classical, route); }, { immediate: true });
load();
</script>
