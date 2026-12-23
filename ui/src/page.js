import { ref } from "vue";

export const title = ref("");
export const labels = {};

export function setTitle(text, route) {
  title.value = text;
  if (route) labels[route.fullPath] = text;
}
