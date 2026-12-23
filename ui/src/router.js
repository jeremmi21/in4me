import { createRouter, createWebHashHistory } from "vue-router";

import Reference from "./views/Reference.vue";
import Term from "./views/Term.vue";
import Read from "./views/Read.vue";
import Path from "./views/Path.vue";
import Today from "./views/Today.vue";
import Calendar from "./views/Calendar.vue";
import Chart from "./views/Chart.vue";
import Profile from "./views/Profile.vue";
import Gates from "./views/Gates.vue";
import Gate from "./views/Gate.vue";
import Factors from "./views/Factors.vue";
import Essay from "./views/Essay.vue";
import Themes from "./views/Themes.vue";
import Theme from "./views/Theme.vue";

export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: "/", redirect: "/reference" },
    { path: "/reference", component: Reference },
    { path: "/reference/:id", component: Term },
    { path: "/read", component: Read },
    { path: "/read/:id", component: Path },
    { path: "/today", component: Today },
    { path: "/calendar", component: Calendar },
    { path: "/chart", component: Chart },
    { path: "/profile", component: Profile },
    { path: "/gates", component: Gates },
    { path: "/gates/:id", component: Gate },
    { path: "/factors", component: Factors },
    { path: "/essay/:id", component: Essay },
    { path: "/themes", component: Themes },
    { path: "/themes/:id", component: Theme },
    { path: "/:pathMatch(.*)*", redirect: "/reference" },
  ],
  scrollBehavior: () => ({ top: 0 }),
});
