<script setup>
import { computed, ref } from 'vue'
import { ArrowRight, FileText, LoaderCircle, TriangleAlert, Upload, X } from 'lucide-vue-next'
import { ApiError, readHayAnalysis } from '../api/client'
import { HAY_NUTRIENTS } from '../nutrients'
import { applyHayAnalysis, goTo, hayProblem, startManualEntry, state } from '../state'

// Same rules as the /hay-analysis endpoint, checked here so the user hears at once
const ALLOWED = ['.pdf', '.jpg', '.jpeg', '.png']
const MAX_FILES = 5

const files = ref([])
const reading = ref(false)
const error = ref('')
const dragging = ref(false)
const showUpload = ref(!state.hayLoaded)

function extension(name) {
  const dot = name.lastIndexOf('.')
  return dot === -1 ? '' : name.slice(dot).toLowerCase()
}

function addFiles(list) {
  error.value = ''
  for (const file of list) {
    if (!ALLOWED.includes(extension(file.name))) {
      error.value = `${file.name} is not a PDF, JPG or PNG.`
      continue
    }
    if (files.value.length >= MAX_FILES) {
      error.value = `A report can have at most ${MAX_FILES} pages.`
      break
    }
    files.value.push(file)
  }
}

function onPick(event) {
  addFiles(event.target.files)
  event.target.value = '' // so the same file can be picked again after removing it
}

function onDrop(event) {
  dragging.value = false
  addFiles(event.dataTransfer.files)
}

function removeFile(index) {
  files.value.splice(index, 1)
}

async function readReport() {
  reading.value = true
  error.value = ''
  try {
    const response = await readHayAnalysis(files.value)
    applyHayAnalysis(response)
    showUpload.value = false
    files.value = []
  } catch (problem) {
    error.value = problem instanceof ApiError ? problem.message : 'The report could not be read.'
  } finally {
    reading.value = false
  }
}

function enterByHand() {
  startManualEntry()
  showUpload.value = false
}

// ── Review ──

const STATUS_TEXT = {
  read: 'Read from report',
  check: 'Unusual value',
  missing: 'Not on report',
  typical: 'Typical Swedish hay value',
  entered: 'Entered by you',
}

function statusText(nutrient) {
  const entry = state.hay[nutrient.key]
  if (entry.source === 'missing' && !nutrient.required) {
    return entry.text.trim() === '' ? 'Not on report, counted as 0' : STATUS_TEXT.entered
  }
  return STATUS_TEXT[entry.source]
}

function onEdit(nutrient) {
  state.hay[nutrient.key].source = 'entered'
}

function confirmValue(nutrient) {
  state.hay[nutrient.key].source = 'entered'
}

const problemCount = computed(() => {
  let count = 0
  for (const nutrient of HAY_NUTRIENTS) {
    if (hayProblem(nutrient) !== null) {
      count += 1
    }
  }
  return count
})
</script>

<template>
  <div class="page">
    <!-- ── Upload ── -->
    <section v-if="showUpload" class="upload" aria-labelledby="upload-title">
      <h1 id="upload-title">Your hay analysis</h1>
      <p class="intro">
        Upload the report from the lab. A PDF works best; photos work too if the text is sharp
        and the page is flat. A report on several pages can be uploaded as several files.
      </p>

      <label
        class="dropzone"
        :class="{ dragging }"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="onDrop"
      >
        <Upload :size="28" aria-hidden="true" />
        <span class="dropzone-main">Choose files or drop them here</span>
        <span class="dropzone-hint">PDF, JPG or PNG, up to {{ MAX_FILES }} pages</span>
        <input
          class="visually-hidden"
          type="file"
          multiple
          accept=".pdf,.jpg,.jpeg,.png"
          :disabled="reading"
          @change="onPick"
        />
      </label>

      <ul v-if="files.length" class="file-list" aria-label="Selected pages">
        <li v-for="(file, index) in files" :key="file.name + index">
          <FileText :size="18" aria-hidden="true" />
          <span class="file-name">{{ file.name }}</span>
          <button
            class="remove"
            type="button"
            :disabled="reading"
            :aria-label="`Remove ${file.name}`"
            @click="removeFile(index)"
          >
            <X :size="18" aria-hidden="true" />
          </button>
        </li>
      </ul>

      <p v-if="error" class="notice notice-error" role="alert">
        <TriangleAlert :size="18" aria-hidden="true" />
        <span>{{ error }}</span>
      </p>

      <div class="actions">
        <button
          class="btn btn-primary"
          type="button"
          :disabled="files.length === 0 || reading"
          @click="readReport"
        >
          <LoaderCircle v-if="reading" class="spin" :size="18" aria-hidden="true" />
          {{ reading ? 'Reading report…' : 'Read report' }}
        </button>
        <button class="btn-text btn" type="button" :disabled="reading" @click="enterByHand">
          Enter values by hand instead
        </button>
      </div>
      <p class="reading-note" aria-live="polite">
        <template v-if="reading">This takes a few seconds per page.</template>
      </p>
    </section>

    <!-- ── Review ── -->
    <section v-else class="review" aria-labelledby="review-title">
      <div class="review-head">
        <div>
          <h1 id="review-title">Check the values</h1>
          <p class="intro">
            Compare each value with your report and correct anything that differs. Values are
            per kg dry matter, except dry matter itself. Reading a report is never perfect, so
            this check matters.
          </p>
        </div>
        <button class="btn btn-secondary" type="button" @click="showUpload = true">
          <Upload :size="18" aria-hidden="true" />
          Read another report
        </button>
      </div>

      <table class="values">
        <thead>
          <tr>
            <th scope="col">Nutrient</th>
            <th scope="col">Value</th>
            <th scope="col">Status</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="nutrient in HAY_NUTRIENTS"
            :key="nutrient.key"
            :class="{ attention: hayProblem(nutrient) !== null }"
          >
            <th scope="row">
              <label :for="`hay-${nutrient.key}`" class="nutrient-name">
                {{ nutrient.label }}
                <span v-if="nutrient.required" class="required">required</span>
              </label>
              <span class="swedish" lang="sv">{{ nutrient.swedish }}</span>
            </th>
            <td>
              <div class="value-cell">
                <input
                  :id="`hay-${nutrient.key}`"
                  v-model="state.hay[nutrient.key].text"
                  class="input"
                  inputmode="decimal"
                  autocomplete="off"
                  :aria-invalid="hayProblem(nutrient) !== null && state.hay[nutrient.key].source !== 'check'"
                  :aria-describedby="`status-${nutrient.key}`"
                  @input="onEdit(nutrient)"
                />
                <span class="unit data">{{ nutrient.unit }}</span>
              </div>
            </td>
            <td :id="`status-${nutrient.key}`" class="status">
              <span :class="['status-text', state.hay[nutrient.key].source]">
                {{ statusText(nutrient) }}
              </span>
              <span v-if="hayProblem(nutrient) && state.hay[nutrient.key].source !== 'check'" class="problem">
                {{ hayProblem(nutrient) }}
              </span>
              <span v-if="state.hay[nutrient.key].source === 'check'" class="check">
                Outside the usual range for hay.
                <button class="btn-text btn confirm" type="button" @click="confirmValue(nutrient)">
                  It matches the report
                </button>
              </span>
            </td>
          </tr>
        </tbody>
      </table>

      <div class="review-foot">
        <p class="remaining" aria-live="polite">
          <template v-if="problemCount === 1">1 value needs your attention.</template>
          <template v-else-if="problemCount > 1">{{ problemCount }} values need your attention.</template>
          <template v-else>All values are ready.</template>
        </p>
        <button
          class="btn btn-primary"
          type="button"
          :disabled="problemCount > 0"
          @click="goTo('horse')"
        >
          Continue to your horse
          <ArrowRight :size="18" aria-hidden="true" />
        </button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.page {
  max-width: 64rem;
  margin: 0 auto;
  padding: 3.5rem var(--page-pad) 5rem;
}

h1 {
  font-size: clamp(2rem, 3.5vw, 2.75rem);
  margin-bottom: 0.75rem;
}

.intro {
  max-width: 40rem;
  color: var(--ink-soft);
  margin-bottom: 2rem;
}

/* Upload */
.dropzone {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.4rem;
  padding: 3rem 1.5rem;
  text-align: center;
  color: var(--sage);
  background: var(--white);
  border: 1px dashed var(--sage-light);
  border-radius: var(--radius);
  cursor: pointer;
  transition: background-color 0.2s var(--ease-out), border-color 0.2s var(--ease-out);
}

.dropzone:hover,
.dropzone.dragging {
  background: rgb(200 213 188 / 0.25);
  border-color: var(--sage);
}

.dropzone:focus-within {
  outline: 2px solid var(--sage);
  outline-offset: 3px;
}

.dropzone-main {
  font-size: 1.2rem;
  color: var(--ink);
}

.dropzone-hint {
  font-size: 0.95rem;
  color: var(--ink-muted);
}

.file-list {
  list-style: none;
  margin-top: 1rem;
  border-top: 1px solid var(--cream-dark);
}

.file-list li {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.3rem 0;
  border-bottom: 1px solid var(--cream-dark);
  color: var(--sage);
}

.file-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--ink);
}

.remove {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.75rem;
  height: 2.75rem;
  color: var(--ink-muted);
  background: none;
  border: none;
  cursor: pointer;
}

.remove:hover:not(:disabled) {
  color: var(--alert);
}

.notice {
  margin-top: 1.25rem;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 1.5rem;
  margin-top: 2rem;
}

.reading-note {
  min-height: 1.6em;
  margin-top: 0.75rem;
  color: var(--ink-muted);
}

.spin {
  animation: spin 0.9s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Review */
.review-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 2rem;
}

.review-head .btn {
  flex-shrink: 0;
}

.values {
  width: 100%;
  border-collapse: collapse;
  background: var(--white);
  border: 1px solid var(--cream-dark);
}

.values thead th {
  padding: 0.75rem 1rem;
  font-weight: 400;
  font-size: 0.95rem;
  text-align: left;
  color: var(--ink-muted);
  background: var(--cream);
  border-bottom: 1px solid var(--cream-dark);
}

.values tbody th,
.values td {
  padding: 0.75rem 1rem;
  text-align: left;
  vertical-align: middle;
  border-bottom: 1px solid var(--cream-dark);
}

.values tbody tr:last-child th,
.values tbody tr:last-child td {
  border-bottom: none;
}

.values tbody tr.attention {
  background: rgb(212 184 150 / 0.16);
}

.values tbody th {
  font-weight: 400;
  width: 36%;
}

.nutrient-name {
  display: block;
  font-size: 1.1rem;
  color: var(--ink);
}

.required {
  margin-left: 0.4rem;
  font-size: 0.9rem;
  color: var(--ink-muted);
}

.swedish {
  font-size: 0.95rem;
  font-style: italic;
  color: var(--ink-muted);
}

.value-cell {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.value-cell .input {
  width: 7rem;
  text-align: right;
}

.unit {
  color: var(--ink-muted);
  white-space: nowrap;
}

.status {
  width: 32%;
  font-size: 1rem;
}

.status-text {
  display: block;
  color: var(--ink-soft);
}

.status-text.read,
.status-text.entered {
  color: var(--good);
}

.status-text.typical {
  color: var(--soil);
}

.status-text.check,
.status-text.missing {
  color: var(--alert);
}

.problem {
  display: block;
  font-size: 0.95rem;
  color: var(--alert);
}

.check {
  display: block;
  font-size: 0.95rem;
  color: var(--ink-soft);
}

.confirm {
  min-height: 2.75rem;
  font-size: 1rem;
}

.review-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 1.5rem;
  margin-top: 2rem;
}

.remaining {
  color: var(--ink-soft);
}

@media (max-width: 640px) {
  .review-head {
    flex-direction: column;
    gap: 0;
    margin-bottom: 1.5rem;
  }

  .values thead {
    display: none;
  }

  .values,
  .values tbody,
  .values tr,
  .values tbody th,
  .values td {
    display: block;
    width: 100%;
  }

  .values tr {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center;
    gap: 0.35rem 0.75rem;
    padding: 0.85rem 1rem;
    border-bottom: 1px solid var(--cream-dark);
  }

  .values tbody th,
  .values td {
    width: auto;
    padding: 0;
    border-bottom: none;
  }

  .values td.status {
    grid-column: 1 / -1;
  }

  .required {
    display: block;
    margin-left: 0;
  }

  .value-cell .input {
    width: 5.5rem;
  }

  .unit {
    width: 4.75rem;
  }

  .review-foot {
    justify-content: stretch;
  }

  .review-foot .btn {
    width: 100%;
  }
}
</style>
