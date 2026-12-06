<script setup>
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, LoaderCircle, TriangleAlert } from 'lucide-vue-next'
import { ApiError, calculateRation, getWorkloadLevels } from '../api/client'
import { buildRationRequest, goTo, state } from '../state'

const horse = state.horse

const KEEPER_TYPES = [
  { value: 'easy_keeper', label: 'Easy keeper', hint: 'Keeps weight easily' },
  { value: 'normal_keeper', label: 'Normal keeper', hint: 'Average' },
  { value: 'hard_keeper', label: 'Hard keeper', hint: 'Loses weight easily' },
]

const LEVEL_NAMES = {
  maintenance: 'Maintenance (no work)',
  light: 'Light work',
  moderate: 'Moderate work',
  hard: 'Hard work',
  very_hard: 'Very hard work',
}

// Filled from GET /workload-levels, so the percentages always match the backend
const levels = ref([])
const levelsError = ref('')

onMounted(async () => {
  try {
    const percentages = await getWorkloadLevels()
    levels.value = Object.keys(percentages).map((level) => ({
      value: level,
      label: `${LEVEL_NAMES[level] ?? level}, +${percentages[level]} % energy`,
    }))
  } catch (problem) {
    levelsError.value = problem instanceof ApiError ? problem.message : 'Could not load workload levels.'
    levels.value = Object.keys(LEVEL_NAMES).map((level) => ({ value: level, label: LEVEL_NAMES[level] }))
  }
})

// The same rules as RationRequest and AdvancedWorkload in src/api.py
function isWhole(value, min, max = Infinity) {
  return Number.isInteger(value) && value >= min && value <= max
}

const errors = computed(() => {
  const found = {}
  if (!isWhole(horse.current_weight, 1)) found.current_weight = 'Enter the weight in whole kg.'
  if (!isWhole(horse.ideal_weight, 1)) found.ideal_weight = 'Enter the weight in whole kg.'
  if (!isWhole(horse.meals, 1)) found.meals = 'At least 1 meal a day.'
  if (horse.workload_level === 'advanced') {
    if (!isWhole(horse.walk_minutes, 0)) found.walk_minutes = 'Minutes, 0 or more.'
    if (!isWhole(horse.trot_canter_minutes, 0)) found.trot_canter_minutes = 'Minutes, 0 or more.'
    if (!isWhole(horse.days_per_week, 0, 7)) found.days_per_week = 'Between 0 and 7 days.'
  }
  return found
})

const hasErrors = computed(() => Object.keys(errors.value).length > 0)
const submitted = ref(false)
const calculating = ref(false)
const error = ref('')

async function calculate() {
  submitted.value = true
  if (hasErrors.value) {
    return
  }
  calculating.value = true
  error.value = ''
  try {
    state.result = await calculateRation(buildRationRequest())
    goTo('result')
  } catch (problem) {
    error.value = problem instanceof ApiError ? problem.message : 'The ration could not be calculated.'
  } finally {
    calculating.value = false
  }
}

function showError(field) {
  return submitted.value ? errors.value[field] : undefined
}
</script>

<template>
  <div class="page">
    <h1>Your horse</h1>
    <p class="intro">The requirements depend on the horse's weight, build and work.</p>

    <form novalidate @submit.prevent="calculate">
      <fieldset class="group">
        <legend>Weight</legend>
        <div class="row">
          <div class="field">
            <label class="field-label" for="current-weight">Current weight</label>
            <div class="with-unit">
              <input
                id="current-weight"
                v-model.number="horse.current_weight"
                class="input"
                type="number"
                inputmode="numeric"
                min="1"
                :aria-invalid="!!showError('current_weight')"
                aria-describedby="current-weight-error"
              />
              <span class="data unit">kg</span>
            </div>
            <span id="current-weight-error" class="field-error">{{ showError('current_weight') }}</span>
          </div>
          <div class="field">
            <label class="field-label" for="ideal-weight">Ideal weight</label>
            <div class="with-unit">
              <input
                id="ideal-weight"
                v-model.number="horse.ideal_weight"
                class="input"
                type="number"
                inputmode="numeric"
                min="1"
                :aria-invalid="!!showError('ideal_weight')"
                aria-describedby="ideal-weight-hint ideal-weight-error"
              />
              <span class="data unit">kg</span>
            </div>
            <span id="ideal-weight-hint" class="field-hint">Energy is calculated for this weight.</span>
            <span id="ideal-weight-error" class="field-error">{{ showError('ideal_weight') }}</span>
          </div>
        </div>
      </fieldset>

      <fieldset class="group">
        <legend>Build</legend>
        <div class="choices" role="radiogroup">
          <label
            v-for="keeper in KEEPER_TYPES"
            :key="keeper.value"
            class="choice"
            :class="{ selected: horse.keeper_type === keeper.value }"
          >
            <input v-model="horse.keeper_type" class="visually-hidden" type="radio" :value="keeper.value" />
            <span class="choice-label">{{ keeper.label }}</span>
            <span class="choice-hint">{{ keeper.hint }}</span>
          </label>
        </div>
        <label class="checkbox">
          <input v-model="horse.is_stallion" type="checkbox" />
          Stallion
        </label>
      </fieldset>

      <fieldset class="group">
        <legend>Work</legend>
        <div class="field">
          <label class="field-label" for="workload">Workload</label>
          <select id="workload" v-model="horse.workload_level" class="input">
            <option v-for="level in levels" :key="level.value" :value="level.value">{{ level.label }}</option>
            <option value="advanced">My own schedule (walk, trot and canter minutes)</option>
          </select>
          <span v-if="levelsError" class="field-hint">{{ levelsError }}</span>
        </div>

        <div v-if="horse.workload_level === 'advanced'" class="row advanced">
          <div class="field">
            <label class="field-label" for="walk">Walk per session</label>
            <div class="with-unit">
              <input id="walk" v-model.number="horse.walk_minutes" class="input" type="number" inputmode="numeric" min="0" :aria-invalid="!!showError('walk_minutes')" />
              <span class="data unit">min</span>
            </div>
            <span class="field-error">{{ showError('walk_minutes') }}</span>
          </div>
          <div class="field">
            <label class="field-label" for="trot">Trot and canter per session</label>
            <div class="with-unit">
              <input id="trot" v-model.number="horse.trot_canter_minutes" class="input" type="number" inputmode="numeric" min="0" :aria-invalid="!!showError('trot_canter_minutes')" />
              <span class="data unit">min</span>
            </div>
            <span class="field-error">{{ showError('trot_canter_minutes') }}</span>
          </div>
          <div class="field">
            <label class="field-label" for="days">Sessions per week</label>
            <div class="with-unit">
              <input id="days" v-model.number="horse.days_per_week" class="input" type="number" inputmode="numeric" min="0" max="7" :aria-invalid="!!showError('days_per_week')" />
              <span class="data unit">days</span>
            </div>
            <span class="field-error">{{ showError('days_per_week') }}</span>
          </div>
        </div>
      </fieldset>

      <fieldset class="group">
        <legend>Feeding</legend>
        <div class="row">
          <div class="field">
            <label class="field-label" for="meals">Concentrate meals per day</label>
            <input
              id="meals"
              v-model.number="horse.meals"
              class="input short"
              type="number"
              inputmode="numeric"
              min="1"
              :aria-invalid="!!showError('meals')"
            />
            <span class="field-error">{{ showError('meals') }}</span>
          </div>
        </div>
        <label class="checkbox">
          <input v-model="horse.no_grain" type="checkbox" />
          No grain (oats, barley, maize, wheat)
        </label>
      </fieldset>

      <p v-if="error" class="notice notice-error" role="alert">
        <TriangleAlert :size="18" aria-hidden="true" />
        <span>
          {{ error }}
          <button
            v-if="error.includes('nutrient')"
            class="btn-text btn"
            type="button"
            @click="goTo('hay')"
          >
            Check the hay values
          </button>
        </span>
      </p>
      <p v-else-if="submitted && hasErrors" class="notice notice-error" role="alert">
        <TriangleAlert :size="18" aria-hidden="true" />
        <span>Some fields need correcting before the ration can be calculated.</span>
      </p>

      <div class="foot">
        <button class="btn btn-secondary" type="button" @click="goTo('hay')">Back to hay values</button>
        <button class="btn btn-primary" type="submit" :disabled="calculating">
          <LoaderCircle v-if="calculating" class="spin" :size="18" aria-hidden="true" />
          {{ calculating ? 'Calculating…' : 'Calculate ration' }}
          <ArrowRight v-if="!calculating" :size="18" aria-hidden="true" />
        </button>
      </div>
    </form>
  </div>
</template>

<style scoped>
.page {
  max-width: 52rem;
  margin: 0 auto;
  padding: 3.5rem var(--page-pad) 5rem;
}

h1 {
  font-size: clamp(2rem, 3.5vw, 2.75rem);
  margin-bottom: 0.75rem;
}

.intro {
  color: var(--ink-soft);
  margin-bottom: 2.5rem;
}

.group {
  border: none;
  padding: 1.75rem 0 2rem;
  border-top: 1px solid var(--cream-dark);
}

legend {
  float: left;
  width: 100%;
  margin-bottom: 1.25rem;
  font-family: var(--font-display);
  font-size: 1.4rem;
  color: var(--ink);
}

.row {
  clear: both;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr));
  gap: 1.25rem 2rem;
}

.with-unit {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.with-unit .input {
  max-width: 9rem;
}

.input.short {
  max-width: 6rem;
}

.unit {
  color: var(--ink-muted);
}

.field-error {
  min-height: 1.4em;
  font-size: 0.95rem;
  color: var(--alert);
}

select.input {
  width: 100%;
  max-width: 32rem;
}

/* The legend floats (to sit inside the fieldset), so everything after it clears it */
.group > .field,
.group > .checkbox {
  clear: both;
}

.advanced {
  margin-top: 1.5rem;
}

.choices {
  clear: both;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border: 1px solid var(--cream-dark);
  border-radius: var(--radius);
  background: var(--white);
}

.choice {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  padding: 0.8rem 1rem;
  cursor: pointer;
  border-left: 1px solid var(--cream-dark);
  transition: background-color 0.2s var(--ease-out);
}

.choice:first-child {
  border-left: none;
}

.choice:hover {
  background: rgb(200 213 188 / 0.2);
}

.choice.selected {
  background: var(--sage);
  color: var(--white);
}

.choice:focus-within {
  outline: 2px solid var(--sage);
  outline-offset: 2px;
}

.choice-label {
  font-size: 1.1rem;
}

.choice-hint {
  font-size: 0.95rem;
  color: var(--ink-muted);
}

.choice.selected .choice-hint {
  color: var(--sage-mist);
}

.checkbox {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  min-height: 2.75rem;
  margin-top: 1rem;
  cursor: pointer;
}

.checkbox input {
  width: 1.15rem;
  height: 1.15rem;
  accent-color: var(--sage);
}

.notice {
  margin-top: 1rem;
}

.foot {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 1rem;
  margin-top: 2rem;
}

.spin {
  animation: spin 0.9s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 640px) {
  .choices {
    grid-template-columns: 1fr;
  }

  .choice {
    border-left: none;
    border-top: 1px solid var(--cream-dark);
  }

  .choice:first-child {
    border-top: none;
  }

  .foot .btn {
    width: 100%;
  }

  .foot {
    flex-direction: column-reverse;
  }
}
</style>
