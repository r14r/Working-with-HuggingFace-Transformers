<template>
  <div class="app-view">
    <!-- Header -->
    <div class="app-view-header">
      <div class="app-view-title-row">
        <h1 class="app-view-title">{{ title }}</h1>
        <div class="app-view-status">
          <span
            class="status-dot"
            :class="apiStatus === 'online' ? 'status-dot--online' : apiStatus === 'offline' ? 'status-dot--offline' : 'status-dot--checking'"
          />
          <span class="status-label">{{ statusLabel }}</span>
          <span class="status-port">localhost:{{ apiPort }}</span>
        </div>
      </div>
      <p class="app-view-description">{{ description }}</p>
    </div>

    <!-- Input panel -->
    <Panel header="Input" class="input-panel" toggleable>
      <div class="input-area">
        <Textarea
          v-model="inputText"
          :placeholder="inputPlaceholder"
          rows="6"
          class="w-full input-textarea"
          :disabled="loading"
        />
        <div class="input-actions">
          <Button
            label="Run Inference"
            icon="pi pi-play"
            :loading="loading"
            :disabled="!inputText.trim()"
            @click="runInference"
            class="run-btn"
          />
          <Button
            label="Clear"
            icon="pi pi-times"
            severity="secondary"
            text
            :disabled="loading"
            @click="clearAll"
          />
          <Button
            v-if="examples.length"
            label="Load Example"
            icon="pi pi-lightbulb"
            severity="secondary"
            outlined
            :disabled="loading"
            @click="loadExample"
          />
        </div>
      </div>
    </Panel>

    <!-- Results panel -->
    <Panel header="Results" class="results-panel" v-if="result !== null || error">
      <div v-if="error" class="result-error">
        <i class="pi pi-exclamation-triangle" />
        <span>{{ error }}</span>
      </div>
      <div v-else-if="result !== null" class="result-content">
        <div class="result-meta">
          <Tag value="Success" severity="success" icon="pi pi-check" />
          <span class="result-latency" v-if="latencyMs">{{ latencyMs }}ms</span>
        </div>
        <pre class="result-json">{{ JSON.stringify(result, null, 2) }}</pre>
      </div>
    </Panel>

    <!-- Loading skeleton -->
    <div v-if="loading" class="loading-skeleton">
      <Skeleton height="1.5rem" class="mb-2" />
      <Skeleton height="1.5rem" width="80%" class="mb-2" />
      <Skeleton height="1.5rem" width="60%" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import Panel from 'primevue/panel'
import Button from 'primevue/button'
import Textarea from 'primevue/textarea'
import Tag from 'primevue/tag'
import Skeleton from 'primevue/skeleton'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  apiPort: {
    type: Number,
    required: true
  },
  inputPlaceholder: {
    type: String,
    default: 'Enter your input text here...'
  },
  examples: {
    type: Array,
    default: () => [
      'The quick brown fox jumps over the lazy dog.',
      'Transformers are a type of neural network architecture introduced in 2017.',
      'Paris is the capital of France and a major European city.'
    ]
  }
})

const inputText  = ref('')
const result     = ref(null)
const error      = ref(null)
const loading    = ref(false)
const latencyMs  = ref(null)
const apiStatus  = ref('checking')

const apiBase = computed(() => `http://localhost:${props.apiPort}`)

const statusLabel = computed(() => {
  if (apiStatus.value === 'online')   return 'Online'
  if (apiStatus.value === 'offline')  return 'Offline'
  return 'Checking…'
})

async function checkHealth() {
  try {
    await axios.get(`${apiBase.value}/health`, { timeout: 3000 })
    apiStatus.value = 'online'
  } catch {
    apiStatus.value = 'offline'
  }
}

async function runInference() {
  if (!inputText.value.trim()) return
  loading.value  = true
  error.value    = null
  result.value   = null
  latencyMs.value = null

  const t0 = Date.now()
  try {
    const response = await axios.post(
      `${apiBase.value}/predict`,
      { text: inputText.value },
      { timeout: 30000 }
    )
    latencyMs.value = Date.now() - t0
    result.value = response.data
    apiStatus.value = 'online'
  } catch (err) {
    latencyMs.value = Date.now() - t0
    if (err.code === 'ECONNREFUSED' || err.code === 'ERR_NETWORK') {
      apiStatus.value = 'offline'
      error.value = `Cannot reach backend at ${apiBase.value}. Make sure the Docker service is running (docker compose up ${props.title.toLowerCase().replace(/\s+/g, '-')}).`
    } else if (err.response) {
      error.value = `Server error ${err.response.status}: ${JSON.stringify(err.response.data)}`
    } else {
      error.value = err.message
    }
  } finally {
    loading.value = false
  }
}

function clearAll() {
  inputText.value  = ''
  result.value     = null
  error.value      = null
  latencyMs.value  = null
}

function loadExample() {
  const pool = props.examples
  inputText.value = pool[Math.floor(Math.random() * pool.length)]
}

onMounted(checkHealth)
</script>

<style scoped>
.app-view {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

/* ── Header ──────────────────────────────────────────────────────────────── */
.app-view-header {
  background: var(--p-surface-0, #fff);
  border: 1px solid var(--p-surface-200, #e2e8f0);
  border-radius: 0.75rem;
  padding: 1.5rem;
}

.app-view-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 0.5rem;
}

.app-view-title {
  font-size: 1.6rem;
  font-weight: 700;
  margin: 0;
}

.app-view-description {
  color: var(--p-text-muted-color, #64748b);
  margin: 0;
  line-height: 1.6;
}

/* ── Status indicator ─────────────────────────────────────────────────────── */
.app-view-status {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.8rem;
  flex-shrink: 0;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-dot--online   { background: #22c55e; box-shadow: 0 0 0 3px rgba(34,197,94,.2); }
.status-dot--offline  { background: #ef4444; box-shadow: 0 0 0 3px rgba(239,68,68,.2); }
.status-dot--checking { background: #f59e0b; animation: pulse 1s infinite; }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0.4; }
}

.status-label { color: var(--p-text-muted-color, #64748b); }
.status-port  { font-family: monospace; color: var(--p-text-color, #1e293b); font-weight: 600; }

/* ── Input ────────────────────────────────────────────────────────────────── */
.input-area {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.input-textarea {
  font-family: inherit;
  font-size: 0.95rem;
  resize: vertical;
}

.input-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.run-btn {
  min-width: 140px;
}

/* ── Results ──────────────────────────────────────────────────────────────── */
.result-error {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  color: #dc2626;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  font-size: 0.9rem;
}

.result-error .pi {
  flex-shrink: 0;
  margin-top: 0.1rem;
}

.result-content {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.result-meta {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.result-latency {
  font-size: 0.8rem;
  color: var(--p-text-muted-color, #64748b);
  font-family: monospace;
}

.result-json {
  background: var(--p-surface-50, #f8fafc);
  border: 1px solid var(--p-surface-200, #e2e8f0);
  border-radius: 0.5rem;
  padding: 1rem;
  font-family: 'Fira Code', 'Cascadia Code', monospace;
  font-size: 0.85rem;
  line-height: 1.6;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 0;
}

/* ── Skeleton ─────────────────────────────────────────────────────────────── */
.loading-skeleton {
  padding: 1rem;
}

.mb-2 { margin-bottom: 0.5rem; }
</style>
