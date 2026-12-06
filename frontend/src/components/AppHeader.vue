<script setup>
import { computed } from 'vue'
import { Check } from 'lucide-vue-next'
import { goTo, hayProblem, state } from '../state'
import { HAY_NUTRIENTS } from '../nutrients'

const steps = [
  { view: 'hay', label: 'Hay analysis' },
  { view: 'horse', label: 'Horse' },
  { view: 'result', label: 'Ration' },
]

const hayReady = computed(() => {
  if (!state.hayLoaded) {
    return false
  }
  return HAY_NUTRIENTS.every((nutrient) => hayProblem(nutrient) === null)
})

// The step indicator belongs to the three steps of the tool, not the intro or About page
const isToolView = computed(() => steps.some((step) => step.view === state.view))

// A step can be opened once everything before it is done
function isReachable(view) {
  if (view === 'hay') {
    return true
  }
  if (view === 'horse') {
    return hayReady.value
  }
  return state.result !== null
}

function isDone(view) {
  if (view === 'hay') {
    return hayReady.value && state.view !== 'hay'
  }
  if (view === 'horse') {
    return state.result !== null && state.view !== 'horse'
  }
  return false
}
</script>

<template>
  <header class="header">
    <button class="logo" type="button" @click="goTo('intro')">
      Equi<span>Nutr</span>
      <span class="visually-hidden">, back to start</span>
    </button>

    <nav v-if="isToolView" class="steps" aria-label="Steps">
      <ol>
        <li v-for="step in steps" :key="step.view">
          <button
            type="button"
            class="step"
            :class="{ current: state.view === step.view, done: isDone(step.view) }"
            :disabled="!isReachable(step.view)"
            :aria-current="state.view === step.view ? 'step' : undefined"
            @click="goTo(step.view)"
          >
            <Check v-if="isDone(step.view)" :size="16" aria-hidden="true" />
            {{ step.label }}
          </button>
        </li>
      </ol>
    </nav>

    <button
      type="button"
      class="about-link"
      :class="{ current: state.view === 'about' }"
      :aria-current="state.view === 'about' ? 'page' : undefined"
      @click="goTo('about')"
    >
      About
    </button>
  </header>
</template>

<style scoped>
.header {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.5rem;
  min-height: 4.5rem;
  padding: 0.75rem var(--page-pad);
  background: rgb(244 239 230 / 0.94);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--cream-dark);
}

.logo {
  font-family: var(--font-display);
  font-size: 1.5rem;
  letter-spacing: 0.04em;
  color: var(--sage);
  background: none;
  border: none;
  cursor: pointer;
  padding: 0.25rem 0;
}

.logo span:first-child {
  color: var(--soil);
  font-style: italic;
}

.steps {
  margin-left: auto;
}

.about-link {
  min-height: 2.75rem;
  padding: 0.25rem 0.85rem;
  font-family: var(--font-body);
  font-size: 1rem;
  color: var(--ink-soft);
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: color 0.2s var(--ease-out), border-color 0.2s var(--ease-out);
}

.about-link:hover {
  color: var(--sage);
}

.about-link.current {
  color: var(--ink);
  border-bottom-color: var(--sage);
}

.steps ol {
  display: flex;
  gap: 0.25rem;
  list-style: none;
}

.step {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  min-height: 2.75rem;
  padding: 0.25rem 0.85rem;
  font-family: var(--font-body);
  font-size: 1rem;
  color: var(--ink-soft);
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: color 0.2s var(--ease-out), border-color 0.2s var(--ease-out);
}

.step:hover:not(:disabled) {
  color: var(--sage);
}

.step.current {
  color: var(--ink);
  border-bottom-color: var(--sage);
}

.step.done {
  color: var(--sage);
}

.step:disabled {
  color: var(--ink-muted);
  opacity: 0.6;
  cursor: default;
}

@media (max-width: 640px) {
  .header {
    flex-wrap: wrap;
    gap: 0.25rem;
  }

  .steps {
    order: 3;
    width: 100%;
    margin-left: 0;
  }

  .steps ol {
    justify-content: space-between;
  }

  .step {
    padding: 0.25rem 0.4rem;
    font-size: 0.95rem;
  }
}
</style>
