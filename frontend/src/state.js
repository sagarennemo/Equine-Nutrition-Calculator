// The app's shared state: one object that every step reads and writes.
// reactive() makes Vue re-draw whatever uses a value when it changes.
import { reactive } from 'vue'
import { HAY_NUTRIENTS } from './nutrients'

// Where a hay value came from, shown next to it in the review table:
// 'read'    read from the report and looks normal
// 'check'   read from the report but outside the plausible range
// 'missing' not found on the report
// 'typical' not on the report; a typical Swedish forage value was filled in
// 'entered' typed or confirmed by the owner
//
// Values are kept as text while editing, so "2," or "" don't become NaN mid-typing.
function emptyHay() {
  const hay = {}
  for (const nutrient of HAY_NUTRIENTS) {
    hay[nutrient.key] = { text: '', source: 'missing' }
  }
  return hay
}

export const state = reactive({
  view: 'intro', // 'intro' | 'hay' | 'horse' | 'result' | 'about'
  hayLoaded: false, // true once a report was read or manual entry started
  hay: emptyHay(),
  horse: {
    current_weight: 500,
    ideal_weight: 500,
    keeper_type: 'normal_keeper',
    is_stallion: false,
    workload_level: 'light',
    walk_minutes: 30,
    trot_canter_minutes: 20,
    days_per_week: 5,
    no_grain: false,
    meals: 2,
  },
  result: null, // the /ration answer
})

export function goTo(view) {
  state.view = view
  window.scrollTo({ top: 0 })
}

export function startManualEntry() {
  state.hay = emptyHay()
  state.hayLoaded = true
  goTo('hay')
}

// Turn the /hay-analysis answer into editable entries
export function applyHayAnalysis(response) {
  const hay = emptyHay()
  for (const nutrient of HAY_NUTRIENTS) {
    const checked = response[nutrient.key]
    if (!checked || checked.value === null) {
      continue // stays 'missing'
    }
    let source = 'read'
    if (checked.defaulted) {
      source = 'typical'
    } else if (!checked.is_normal) {
      source = 'check'
    }
    hay[nutrient.key] = { text: String(checked.value), source }
  }
  state.hay = hay
  state.hayLoaded = true
}

// "2,1" (Swedish decimal comma) and "2.1" both mean 2.1; "" means no value
export function parseNumber(text) {
  const cleaned = text.trim().replace(',', '.')
  if (cleaned === '') {
    return null
  }
  const value = Number(cleaned)
  return Number.isFinite(value) ? value : null
}

// Why a hay value can't be used yet, or null when it's fine
export function hayProblem(nutrient) {
  const entry = state.hay[nutrient.key]
  const value = parseNumber(entry.text)
  if (entry.text.trim() !== '' && value === null) {
    return 'Not a number'
  }
  if (value !== null && value < 0) {
    return 'Cannot be negative'
  }
  if (nutrient.required && value === null) {
    return 'Required'
  }
  if (entry.source === 'check') {
    return 'Check against the report'
  }
  return null
}

export function buildRationRequest() {
  const hay = {}
  for (const nutrient of HAY_NUTRIENTS) {
    hay[nutrient.key] = parseNumber(state.hay[nutrient.key].text)
  }

  const horse = state.horse
  const body = {
    current_weight: horse.current_weight,
    ideal_weight: horse.ideal_weight,
    keeper_type: horse.keeper_type,
    is_stallion: horse.is_stallion,
    workload_level: horse.workload_level,
    no_grain: horse.no_grain,
    meals: horse.meals,
    hay,
  }
  if (horse.workload_level === 'advanced') {
    body.advanced_workload = {
      walk_minutes: horse.walk_minutes,
      trot_canter_minutes: horse.trot_canter_minutes,
      days_per_week: horse.days_per_week,
    }
  }
  return body
}
