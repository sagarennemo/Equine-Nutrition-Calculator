<script setup>
import { computed } from 'vue'
import { Info, TriangleAlert } from 'lucide-vue-next'
import CoverageBar from './CoverageBar.vue'
import { COVERAGE_LABELS, HAY_NUTRIENTS, feedInfo, formatAmount } from '../nutrients'
import { goTo, parseNumber, state } from '../state'

const result = computed(() => state.result)
const horse = state.horse

const KEEPER_NAMES = {
  easy_keeper: 'Easy keeper',
  normal_keeper: 'Normal keeper',
  hard_keeper: 'Hard keeper',
}

const WORK_NAMES = {
  maintenance: 'No work',
  light: 'Light work',
  moderate: 'Moderate work',
  hard: 'Hard work',
  very_hard: 'Very hard work',
  advanced: 'Own work schedule',
}

// Under 1 kg, grams are easier to measure out: 0.65 kg → "650 g"
function weight(kg) {
  if (kg < 1) {
    return `${Math.round(kg * 1000)} g`
  }
  return `${formatAmount(kg)} kg`
}

const feeds = computed(() =>
  result.value.concentrates.map((item) => ({
    ...feedInfo(item.feed),
    perDay: weight(item.amount_kg),
    perMeal: weight(item.amount_kg / horse.meals),
  })),
)

const coverage = computed(() => {
  const rows = []
  for (const [key, values] of Object.entries(result.value.nutrient_coverage)) {
    const info = COVERAGE_LABELS[key] ?? { label: key, unit: '' }
    const percent = values.required > 0 ? Math.round((values.covered / values.required) * 100) : 100
    rows.push({
      key,
      ...info,
      ...values,
      percent,
      short: percent < 99, // the optimiser can land a hair under 100 % on a met requirement
    })
  }
  return rows
})

// The meal-splitting note is advice, not a problem; everything else is a shortfall
const notes = computed(() => {
  if (result.value.concentrates.length === 0) {
    return []
  }
  if (horse.meals === 1) {
    return [
      'The added feeds are given in one meal a day. Splitting them over more meals lowers the risk of colic and hindgut problems.',
    ]
  }
  return [
    `Split the added feeds over ${horse.meals} meals a day, as in the table. Giving them all at once increases the risk of colic and hindgut problems.`,
  ]
})
// The backend sends one shortfall warning per nutrient with the same advice;
// show them as one message, and any other warning as it is
const SHORTFALL = /does not meet the requirement for (\w+)\./

function listNames(names) {
  if (names.length === 1) {
    return names[0]
  }
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1].toLowerCase()}`
}

const problems = computed(() => {
  const shortfalls = []
  const others = []
  for (const text of result.value.warnings) {
    if (text.startsWith('This ration assumes')) {
      continue
    }
    const match = text.match(SHORTFALL)
    if (match) {
      shortfalls.push(shortfalls.length === 0 ? match[1] : match[1].toLowerCase())
    } else {
      others.push(text)
    }
  }
  if (shortfalls.length > 0) {
    const verb = shortfalls.length === 1 ? 'is' : 'are'
    others.unshift(
      `${listNames(shortfalls)} ${verb} not covered by the hay and these feeds. ` +
        'Add a complete mineral feed to cover this. A mineral feed also adds other ' +
        'nutrients, so review the whole ration once you have chosen one.',
    )
  }
  return others
})

const hayValues = computed(() =>
  HAY_NUTRIENTS.map((nutrient) => ({
    ...nutrient,
    value: parseNumber(state.hay[nutrient.key].text),
    typical: state.hay[nutrient.key].source === 'typical',
  })),
)
</script>

<template>
  <div v-if="result" class="result">
    <header class="result-head">
      <div>
        <h1>Daily ration</h1>
        <p class="horse-line">
          <span class="data">{{ horse.current_weight }} kg</span>
          <template v-if="horse.ideal_weight !== horse.current_weight">
            (ideal <span class="data">{{ horse.ideal_weight }} kg</span>)
          </template>
          · {{ KEEPER_NAMES[horse.keeper_type] }}
          <template v-if="horse.is_stallion">· Stallion</template>
          · {{ WORK_NAMES[horse.workload_level] }}
          · {{ horse.meals }} {{ horse.meals === 1 ? 'meal' : 'meals' }} a day
          <template v-if="horse.no_grain">· No grain</template>
        </p>
      </div>
      <div class="head-actions">
        <button class="btn btn-secondary" type="button" @click="goTo('horse')">Edit horse</button>
        <button class="btn btn-secondary" type="button" @click="goTo('hay')">Edit hay values</button>
      </div>
    </header>

    <div class="layout">
      <div class="main">
        <section aria-labelledby="feeds-title">
          <h2 id="feeds-title">What to feed</h2>
          <table class="table feeds">
            <thead>
              <tr>
                <th scope="col">Feed</th>
                <th scope="col" class="num">Per day</th>
                <th scope="col" class="num">Per meal</th>
              </tr>
            </thead>
            <tbody>
              <tr class="hay-row">
                <th scope="row">
                  <span class="feed-name">Hay</span>
                  <span class="feed-category">Your analysed hay, as fed</span>
                </th>
                <td class="num data">{{ formatAmount(result.hay_kg) }} kg</td>
                <td class="num spread">Spread over the day</td>
              </tr>
              <tr v-for="feed in feeds" :key="feed.label">
                <th scope="row">
                  <span class="feed-name">{{ feed.label }}</span>
                  <span class="feed-category">{{ feed.category }}</span>
                </th>
                <td class="num data">{{ feed.perDay }}</td>
                <td class="num data">{{ feed.perMeal }}</td>
              </tr>
            </tbody>
          </table>
          <p v-for="note in notes" :key="note" class="note">
            <Info :size="18" aria-hidden="true" />
            <span>{{ note }}</span>
          </p>
        </section>

        <section aria-labelledby="coverage-title">
          <h2 id="coverage-title">How the needs are covered</h2>
          <p class="legend">
            <span class="legend-item"><span class="key key-hay"></span>from hay</span>
            <span class="legend-item"><span class="key key-feeds"></span>from added feeds</span>
            <span class="legend-item"><span class="key key-gap"></span>not covered</span>
            <span class="legend-item"><span class="key key-tick"></span>requirement</span>
          </p>

          <ul v-if="problems.length" class="problems">
            <li v-for="problem in problems" :key="problem" class="notice">
              <TriangleAlert :size="18" aria-hidden="true" />
              <span>{{ problem }}</span>
            </li>
          </ul>

          <table class="table coverage">
            <thead>
              <tr>
                <th scope="col">Nutrient</th>
                <th scope="col" class="num">Needed</th>
                <th scope="col" class="num">In ration</th>
                <th scope="col" class="bar-col">Coverage</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in coverage" :key="row.key" :class="{ short: row.short }">
                <th scope="row">{{ row.label }}</th>
                <td class="num data" data-label="Needed">{{ formatAmount(row.required) }} {{ row.unit }}</td>
                <td class="num data" data-label="In ration">{{ formatAmount(row.covered) }} {{ row.unit }}</td>
                <td class="bar-col">
                  <div class="bar-cell">
                    <CoverageBar :required="row.required" :covered="row.covered" :from-hay="row.from_hay" />
                    <span class="data percent">{{ row.percent }} %</span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <p class="source">
            Amounts per day. Requirements from SLU's feeding recommendations for horses.
          </p>
        </section>
      </div>

      <aside class="hay-panel" aria-labelledby="hay-title">
        <h2 id="hay-title">Your hay</h2>
        <p class="hay-sub">Per kg dry matter</p>
        <dl>
          <div v-for="item in hayValues" :key="item.key" class="hay-row-item">
            <dt>
              {{ item.label }}
              <span v-if="item.typical" class="typical">typical value</span>
            </dt>
            <dd class="data">
              <template v-if="item.value !== null">{{ item.value }} {{ item.unit }}</template>
              <template v-else>not given</template>
            </dd>
          </div>
        </dl>
      </aside>
    </div>
  </div>

  <div v-else class="empty">
    <h1>No ration yet</h1>
    <p>Start with your hay analysis to calculate a ration.</p>
    <button class="btn btn-primary" type="button" @click="goTo('hay')">Go to hay analysis</button>
  </div>
</template>

<style scoped>
.result-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1.5rem;
  padding: 2.75rem var(--page-pad) 2rem;
  background: var(--white);
  border-bottom: 1px solid var(--cream-dark);
}

h1 {
  font-size: clamp(2rem, 3.5vw, 2.75rem);
  margin-bottom: 0.4rem;
}

.horse-line {
  color: var(--ink-soft);
}

.head-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 21rem;
  align-items: start;
}

.main {
  display: grid;
  gap: 3.5rem;
  padding: 2.75rem 3rem 5rem var(--page-pad);
}

h2 {
  font-size: 1.6rem;
  margin-bottom: 1.25rem;
}

.table {
  width: 100%;
  border-collapse: collapse;
  background: var(--white);
  border: 1px solid var(--cream-dark);
}

.table thead th {
  padding: 0.75rem 1rem;
  font-weight: 400;
  font-size: 0.95rem;
  text-align: left;
  color: var(--ink-muted);
  background: var(--cream);
  border-bottom: 1px solid var(--cream-dark);
}

.table tbody th,
.table td {
  padding: 0.85rem 1rem;
  font-weight: 400;
  text-align: left;
  vertical-align: middle;
  border-bottom: 1px solid var(--cream-dark);
}

.table tbody tr:last-child th,
.table tbody tr:last-child td {
  border-bottom: none;
}

.table .num {
  text-align: right;
  white-space: nowrap;
}

.feed-name {
  display: block;
  font-size: 1.1rem;
  font-weight: 500;
}

.feed-category {
  font-size: 0.95rem;
  color: var(--ink-muted);
}

.feeds td.data {
  color: var(--soil);
  font-size: 1rem;
}

.hay-row th .feed-name,
.hay-row td.data {
  font-size: 1.25rem;
}

.spread {
  font-size: 0.95rem;
  color: var(--ink-muted);
}

.note {
  display: flex;
  gap: 0.6rem;
  margin-top: 1rem;
  font-size: 1rem;
  color: var(--ink-soft);
}

.note svg {
  flex-shrink: 0;
  margin-top: 0.25rem;
  color: var(--sage);
}

.legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem 0.5rem;
  margin: -0.5rem 0 1.25rem;
  font-size: 0.95rem;
  color: var(--ink-muted);
}

.key {
  display: inline-block;
  width: 0.8rem;
  height: 0.55rem;
  margin-right: 0.4rem;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  margin-right: 0.75rem;
}

.key-hay {
  background: var(--sage);
}

.key-feeds {
  background: var(--soil-light);
}

.key-gap {
  background: repeating-linear-gradient(-45deg, var(--straw) 0 2px, transparent 2px 5px);
  outline: 1px solid var(--straw);
}

.key-tick {
  width: 2px;
  height: 0.9rem;
  background: var(--ink);
}

.problems {
  list-style: none;
  display: grid;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}

.coverage .bar-col {
  width: 38%;
}

.bar-cell {
  display: flex;
  align-items: center;
  gap: 0.85rem;
}

.bar-cell .bar {
  flex: 1;
}

.percent {
  width: 3.5rem;
  text-align: right;
  color: var(--ink-soft);
}

.coverage tr.short th,
.coverage tr.short .percent {
  color: var(--alert);
}

.coverage tr.short {
  background: rgb(212 184 150 / 0.12);
}

.source {
  margin-top: 1rem;
  font-size: 0.95rem;
  color: var(--ink-muted);
}

/* Sage side panel with the hay values used */
.hay-panel {
  position: sticky;
  top: 4.5rem;
  min-height: calc(100vh - 4.5rem);
  padding: 2.75rem 2rem;
  background: var(--sage);
  color: var(--white);
}

.hay-panel h2 {
  color: var(--white);
  margin-bottom: 0.2rem;
}

.hay-sub {
  margin-bottom: 1.25rem;
  font-size: 0.95rem;
  color: var(--sage-mist);
}

.hay-row-item {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
  padding: 0.5rem 0;
  border-bottom: 1px solid rgb(253 250 245 / 0.14);
}

.hay-row-item dt {
  font-size: 1rem;
}

.hay-row-item dd {
  font-size: 0.9rem;
  white-space: nowrap;
}

.typical {
  display: block;
  font-size: 0.9rem;
  font-style: italic;
  color: var(--sage-mist);
}

.empty {
  max-width: 40rem;
  margin: 0 auto;
  padding: 5rem var(--page-pad);
}

.empty p {
  margin: 0.5rem 0 2rem;
  color: var(--ink-soft);
}

@media (max-width: 1000px) {
  .layout {
    grid-template-columns: 1fr;
  }

  .main {
    padding: 2.5rem var(--page-pad) 3rem;
  }

  .hay-panel {
    position: static;
    min-height: 0;
    padding: 2.5rem var(--page-pad) 3.5rem;
  }
}

@media (max-width: 640px) {
  .head-actions,
  .head-actions .btn {
    width: 100%;
  }

  .coverage thead {
    display: none;
  }

  .coverage,
  .coverage tbody,
  .coverage tr {
    display: block;
    width: 100%;
  }

  .coverage tr {
    display: grid;
    grid-template-columns: 1fr auto auto;
    gap: 0.25rem 1rem;
    padding: 0.85rem 1rem;
    border-bottom: 1px solid var(--cream-dark);
  }

  .coverage tbody th,
  .coverage td {
    padding: 0;
    border-bottom: none;
  }

  .coverage td.bar-col {
    grid-column: 1 / -1;
    width: 100%;
    padding-top: 0.35rem;
  }

  .feeds .feed-category {
    display: none;
  }

  .table .spread {
    white-space: normal;
    font-size: 0.9rem;
  }

  .feeds thead th,
  .feeds tbody th,
  .feeds td {
    padding-left: 0.75rem;
    padding-right: 0.75rem;
  }

  .coverage tr {
    grid-template-columns: 1fr 1fr;
  }

  .coverage tbody th {
    grid-column: 1 / -1;
  }

  .coverage td.num {
    text-align: left;
  }

  .coverage td[data-label]::before {
    content: attr(data-label) ' ';
    font-family: var(--font-body);
    font-size: 0.95rem;
    color: var(--ink-muted);
  }
}
</style>
