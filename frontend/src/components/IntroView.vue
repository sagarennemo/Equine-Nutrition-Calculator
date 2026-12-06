<script setup>
import { ArrowRight } from 'lucide-vue-next'
import CoverageBar from './CoverageBar.vue'
import { goTo, startManualEntry } from '../state'

// A real result from the API: test_images/hay_analysis.pdf,
// 500 kg normal keeper in light work, 2 meals a day
const example = {
  feeds: [
    { name: 'Hay', amount: '10.5 kg' },
    { name: 'Wheat bran', amount: '650 g' },
    { name: 'Limestone', amount: '40 g' },
    { name: 'Salt', amount: '30 g' },
  ],
  coverage: [
    { name: 'Energy', required: 70, covered: 70, fromHay: 64.5 },
    { name: 'Calcium', required: 30, covered: 30, fromHay: 14.7 },
    { name: 'Copper', required: 110, covered: 35.9, fromHay: 28 },
  ],
}

function startWithReport() {
  goTo('hay')
}
</script>

<template>
  <section class="hero">
    <div class="hero-text">
      <h1>
        A complete ration,<br />
        <em>from your own hay</em>
      </h1>
      <p class="lead">
        Upload the lab analysis of your hay. EquiNutr reads the values, asks you to check
        anything that looks off, and works out how much hay and which feeds your horse needs
        each day, following the Swedish feeding recommendations from SLU.
      </p>
      <div class="actions">
        <button class="btn btn-primary" type="button" @click="startWithReport">
          Start with your hay analysis
          <ArrowRight :size="18" aria-hidden="true" />
        </button>
        <button class="btn btn-secondary" type="button" @click="startManualEntry">
          Enter values by hand
        </button>
      </div>
    </div>

    <aside class="example" aria-labelledby="example-title">
      <div class="example-inner">
        <h2 id="example-title" class="example-title">Example ration</h2>
        <p class="example-horse">500 kg horse, light work, from a real hay analysis</p>

        <dl class="feeds">
          <div v-for="feed in example.feeds" :key="feed.name" class="feed-row">
            <dt>{{ feed.name }}</dt>
            <dd class="data">{{ feed.amount }}</dd>
          </div>
        </dl>
        <p class="per-day">per day</p>

        <ul class="coverage">
          <li v-for="item in example.coverage" :key="item.name">
            <div class="coverage-head">
              <span>{{ item.name }}</span>
              <span class="data">{{ Math.round((item.covered / item.required) * 100) }} %</span>
            </div>
            <CoverageBar
              :required="item.required"
              :covered="item.covered"
              :from-hay="item.fromHay"
              on-dark
            />
          </li>
        </ul>
        <p class="legend">
          <span class="legend-item"><span class="key key-hay"></span>from hay</span>
          <span class="legend-item"><span class="key key-feeds"></span>from added feeds</span>
          <span class="legend-item"><span class="key key-gap"></span>missing: add a mineral feed</span>
        </p>
      </div>
    </aside>
  </section>

  <section class="how" aria-labelledby="how-title">
    <h2 id="how-title">How it works</h2>
    <ol class="how-steps">
      <li>
        <h3>Read your hay analysis</h3>
        <p>
          Upload the PDF from the lab, or photograph the paper report, up to five pages. The
          values are read automatically.
        </p>
      </li>
      <li>
        <h3>Check the values</h3>
        <p>
          Anything missing or out of the ordinary is marked for you to compare with the
          report. Nothing is used until it looks right.
        </p>
      </li>
      <li>
        <h3>Get the ration</h3>
        <p>
          Describe your horse and get kilos of hay and grams of each feed per day and per meal,
          with what every nutrient's coverage comes from.
        </p>
      </li>
    </ol>
    <p class="source">
      Requirements follow SLU's <i lang="sv">Utfodringsrekommendationer för häst</i>; feed
      values come from SLU's feed tables. The ration is optimised with linear programming.
    </p>
  </section>
</template>

<style scoped>
.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  min-height: calc(100vh - 4.5rem);
}

.hero-text {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 4rem 4rem 4rem var(--page-pad);
}

h1 {
  font-size: clamp(2.6rem, 4.6vw, 4.4rem);
  line-height: 1.08;
  letter-spacing: -0.01em;
  margin-bottom: 1.75rem;
}

h1 em {
  font-style: italic;
  color: var(--sage);
}

.lead {
  max-width: 34rem;
  font-size: 1.25rem;
  font-weight: 300;
  line-height: 1.65;
  color: var(--ink-soft);
  margin-bottom: 2.5rem;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

/* The sage panel with a real example */
.example {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 3rem var(--page-pad) 3rem 3rem;
  background: var(--sage);
  color: var(--white);
}

.example-inner {
  width: 100%;
  max-width: 26rem;
  animation: settle 0.9s var(--ease-out) both;
}

@keyframes settle {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
}

.example-title {
  font-size: 1.6rem;
  color: var(--white);
}

.example-horse {
  margin-top: 0.25rem;
  font-size: 1rem;
  color: var(--sage-mist);
}

.feeds {
  margin-top: 1.75rem;
  border-top: 1px solid rgb(253 250 245 / 0.2);
}

.feed-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 0.6rem 0;
  border-bottom: 1px solid rgb(253 250 245 / 0.12);
}

.feed-row:first-child dt,
.feed-row:first-child dd {
  font-size: 1.35rem;
}

.feed-row:first-child dd {
  font-size: 1.15rem;
}

.per-day {
  margin-top: 0.4rem;
  font-size: 0.95rem;
  text-align: right;
  color: var(--sage-mist);
}

.coverage {
  list-style: none;
  margin-top: 1.75rem;
  display: grid;
  gap: 1rem;
}

.coverage-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.4rem;
  font-size: 1rem;
}

.legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem 0.5rem;
  margin-top: 1.25rem;
  font-size: 0.9rem;
  color: var(--sage-mist);
}

.key {
  display: inline-block;
  width: 0.75rem;
  height: 0.5rem;
  margin-right: 0.4rem;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  margin-right: 0.75rem;
}

.key-hay {
  background: var(--sage-pale);
}

.key-feeds {
  background: var(--straw);
}

.key-gap {
  background: repeating-linear-gradient(-45deg, var(--straw-light) 0 2px, transparent 2px 5px);
  outline: 1px solid rgb(237 217 192 / 0.5);
}

/* How it works */
.how {
  padding: 5rem var(--page-pad) 4rem;
  background: var(--white);
  border-top: 1px solid var(--cream-dark);
}

.how h2 {
  font-size: 2rem;
  margin-bottom: 2.5rem;
}

.how-steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 3rem;
  list-style: none;
  counter-reset: step;
}

.how-steps li {
  counter-increment: step;
  padding-top: 1.25rem;
  border-top: 1px solid var(--cream-dark);
}

.how-steps h3 {
  font-size: 1.3rem;
  margin-bottom: 0.6rem;
}

.how-steps h3::before {
  content: counter(step) '. ';
  color: var(--sage);
}

.how-steps p {
  font-size: 1.05rem;
  line-height: 1.65;
  color: var(--ink-soft);
  max-width: 32rem;
}

.source {
  margin-top: 3.5rem;
  max-width: 46rem;
  font-size: 0.95rem;
  color: var(--ink-muted);
}

@media (max-width: 900px) {
  .hero {
    grid-template-columns: 1fr;
    min-height: 0;
  }

  .hero-text {
    padding: 3rem var(--page-pad);
  }

  .example {
    padding: 3rem var(--page-pad);
  }

  .how-steps {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
}
</style>
