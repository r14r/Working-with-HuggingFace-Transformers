<template>
  <div class="sentiment-view">
    <!-- Header -->
    <div class="view-header">
      <div class="view-header-left">
        <Tag value="Beginner" severity="success" />
        <Tag value="Port 8001" severity="secondary" icon="pi pi-server" />
      </div>
      <h1 class="view-title">💬 Sentiment Analysis</h1>
      <p class="view-desc">
        Classify the emotional tone of any text as <strong>positive</strong>,
        <strong>negative</strong>, or <strong>neutral</strong> using a fine-tuned
        DistilBERT model — one of the most fundamental NLP tasks.
      </p>
    </div>

    <!-- API status banner -->
    <Message
      v-if="apiStatus === 'offline'"
      severity="warn"
      :closable="false"
    >
      Backend is offline. Start it with:
      <code>docker compose up beginner-01</code>
    </Message>

    <!-- Example chips -->
    <div class="examples-row">
      <span class="examples-label">Try an example:</span>
      <Chip
        v-for="ex in examples"
        :key="ex.label"
        :label="ex.label"
        class="example-chip"
        @click="loadExample(ex.text)"
      />
    </div>

    <!-- Input card -->
    <Card class="input-card">
      <template #content>
        <div class="input-section">
          <label class="field-label">Text to Analyse</label>
          <Textarea
            v-model="inputText"
            placeholder="Type or paste any text — a review, tweet, news headline, etc."
            :rows="5"
            class="w-full"
            :disabled="loading"
            @keydown.ctrl.enter="analyze"
          />
          <small class="hint">Tip: press <kbd>Ctrl+Enter</kbd> to submit</small>
        </div>
        <div class="input-actions">
          <Button
            label="Analyse Sentiment"
            icon="pi pi-play"
            :loading="loading"
            :disabled="!inputText.trim() || loading"
            @click="analyze"
            size="large"
          />
          <Button
            label="Clear"
            icon="pi pi-times"
            severity="secondary"
            text
            :disabled="loading"
            @click="clearAll"
          />
        </div>
      </template>
    </Card>

    <!-- Results -->
    <Transition name="fade">
      <Card v-if="result" class="result-card">
        <template #header>
          <div class="result-card-header">
            <span class="result-header-title">
              <i class="pi pi-chart-bar" /> Analysis Result
            </span>
            <span class="result-latency">{{ latencyMs }}ms</span>
          </div>
        </template>
        <template #content>
          <!-- Primary prediction -->
          <div class="primary-result">
            <div
              class="sentiment-badge"
              :class="`sentiment-badge--${topLabel.toLowerCase()}`"
            >
              <span class="sentiment-emoji">{{ labelEmoji(topLabel) }}</span>
              <span class="sentiment-label">{{ topLabel }}</span>
            </div>
            <div class="confidence-bar-wrap">
              <span class="confidence-text">Confidence</span>
              <ProgressBar :value="Math.round(topScore * 100)" class="confidence-bar" />
              <span class="confidence-pct">{{ (topScore * 100).toFixed(1) }}%</span>
            </div>
          </div>

          <!-- All scores (if multiple labels returned) -->
          <div v-if="allScores.length > 1" class="all-scores">
            <div
              v-for="item in allScores"
              :key="item.label"
              class="score-row"
            >
              <span class="score-label">{{ labelEmoji(item.label) }} {{ item.label }}</span>
              <ProgressBar :value="Math.round(item.score * 100)" class="score-bar" />
              <span class="score-pct">{{ (item.score * 100).toFixed(2) }}%</span>
            </div>
          </div>

          <!-- Raw JSON toggle -->
          <div class="raw-json-section">
            <Button
              :label="showRaw ? 'Hide Raw JSON' : 'Show Raw JSON'"
              icon="pi pi-code"
              text
              size="small"
              severity="secondary"
              @click="showRaw = !showRaw"
            />
            <pre v-if="showRaw" class="raw-json">{{ JSON.stringify(result, null, 2) }}</pre>
          </div>
        </template>
      </Card>
    </Transition>

    <!-- Error -->
    <Message v-if="errorMsg" severity="error" :closable="true" @close="errorMsg = null">
      {{ errorMsg }}
    </Message>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import Card from 'primevue/card'
import Button from 'primevue/button'
import Textarea from 'primevue/textarea'
import Tag from 'primevue/tag'
import Chip from 'primevue/chip'
import ProgressBar from 'primevue/progressbar'
import Message from 'primevue/message'
import Transition from 'vue'

const API_BASE = 'http://localhost:8001'

const inputText = ref('')
const result    = ref(null)
const errorMsg  = ref(null)
const loading   = ref(false)
const latencyMs = ref(0)
const showRaw   = ref(false)
const apiStatus = ref('checking')

const examples = [
  { label: '😊 Positive',  text: 'I absolutely loved this product! The quality is outstanding and delivery was super fast. Highly recommended!' },
  { label: '😞 Negative',  text: 'Terrible experience. The item broke after one day, customer support never responded, and the packaging was damaged.' },
  { label: '😐 Neutral',   text: 'The package arrived on Tuesday. It contained the items listed in the order confirmation email.' },
  { label: '🎬 Review',    text: "An impressive cinematic achievement. The director's vision is bold, though the pacing in the second act drags considerably." },
]

const topLabel = computed(() => {
  if (!result.value) return ''
  if (Array.isArray(result.value)) {
    const first = result.value[0]
    return Array.isArray(first) ? first[0]?.label : first?.label
  }
  return result.value.label ?? result.value.sentiment ?? ''
})

const topScore = computed(() => {
  if (!result.value) return 0
  if (Array.isArray(result.value)) {
    const first = result.value[0]
    return Array.isArray(first) ? first[0]?.score : first?.score
  }
  return result.value.score ?? result.value.confidence ?? 0
})

const allScores = computed(() => {
  if (!result.value) return []
  if (Array.isArray(result.value)) {
    const first = result.value[0]
    return Array.isArray(first) ? first : result.value
  }
  return []
})

function labelEmoji(label = '') {
  const l = label.toLowerCase()
  if (l.includes('pos'))    return '😊'
  if (l.includes('neg'))    return '😞'
  if (l.includes('neutral'))return '😐'
  if (l.includes('5') || l.includes('4')) return '⭐'
  return '🏷️'
}

async function checkHealth() {
  try {
    await axios.get(`${API_BASE}/health`, { timeout: 3000 })
    apiStatus.value = 'online'
  } catch {
    apiStatus.value = 'offline'
  }
}

async function analyze() {
  if (!inputText.value.trim()) return
  loading.value  = true
  errorMsg.value = null
  result.value   = null
  const t0 = Date.now()
  try {
    const res = await axios.post(`${API_BASE}/predict`, { text: inputText.value }, { timeout: 30000 })
    latencyMs.value = Date.now() - t0
    result.value    = res.data
    apiStatus.value = 'online'
  } catch (err) {
    latencyMs.value = Date.now() - t0
    if (err.code === 'ECONNREFUSED' || err.code === 'ERR_NETWORK') {
      apiStatus.value = 'offline'
      errorMsg.value  = `Cannot connect to backend at ${API_BASE}. Make sure the service is running: docker compose up beginner-01`
    } else {
      errorMsg.value = err.response?.data?.detail ?? err.message
    }
  } finally {
    loading.value = false
  }
}

function clearAll() {
  inputText.value = ''
  result.value    = null
  errorMsg.value  = null
  showRaw.value   = false
}

function loadExample(text) {
  inputText.value = text
  result.value    = null
  errorMsg.value  = null
}

onMounted(checkHealth)
</script>

<style scoped>
.sentiment-view {
  max-width: 860px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

/* Header */
.view-header {
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border: 1px solid #bbf7d0;
  border-radius: 1rem;
  padding: 1.75rem;
}

.view-header-left {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.view-title {
  font-size: 1.75rem;
  font-weight: 800;
  margin: 0 0 0.6rem;
}

.view-desc {
  color: #374151;
  margin: 0;
  line-height: 1.65;
}

/* Examples row */
.examples-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.examples-label {
  font-size: 0.85rem;
  color: var(--p-text-muted-color, #64748b);
  white-space: nowrap;
}

.example-chip {
  cursor: pointer;
  font-size: 0.8rem;
}

.example-chip:hover {
  opacity: 0.8;
}

/* Input card */
.input-section {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.field-label {
  font-weight: 600;
  font-size: 0.9rem;
}

.hint {
  color: var(--p-text-muted-color, #64748b);
  font-size: 0.78rem;
}

kbd {
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 3px;
  padding: 1px 5px;
  font-size: 0.75rem;
  font-family: monospace;
}

.input-actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

/* Result card header */
.result-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 1.25rem;
  background: var(--p-surface-50, #f8fafc);
  border-bottom: 1px solid var(--p-surface-200, #e2e8f0);
}

.result-header-title {
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.result-latency {
  font-size: 0.78rem;
  color: var(--p-text-muted-color, #64748b);
  font-family: monospace;
}

/* Sentiment badge */
.primary-result {
  display: flex;
  align-items: center;
  gap: 2rem;
  padding: 1rem 0;
  flex-wrap: wrap;
}

.sentiment-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.3rem;
  padding: 1rem 1.5rem;
  border-radius: 0.75rem;
  min-width: 120px;
  text-align: center;
}

.sentiment-badge--positive  { background: #f0fdf4; border: 2px solid #86efac; }
.sentiment-badge--negative  { background: #fef2f2; border: 2px solid #fca5a5; }
.sentiment-badge--neutral   { background: #f8fafc; border: 2px solid #cbd5e1; }
.sentiment-badge--label_1,
.sentiment-badge--1-star    { background: #fef2f2; border: 2px solid #fca5a5; }
.sentiment-badge--label_5,
.sentiment-badge--5-star    { background: #f0fdf4; border: 2px solid #86efac; }

.sentiment-emoji {
  font-size: 2rem;
  line-height: 1;
}

.sentiment-label {
  font-weight: 700;
  font-size: 1rem;
  text-transform: capitalize;
}

.confidence-bar-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  min-width: 200px;
}

.confidence-text {
  font-size: 0.85rem;
  color: var(--p-text-muted-color, #64748b);
}

.confidence-bar { height: 14px; border-radius: 7px; }

.confidence-pct {
  font-size: 0.85rem;
  font-weight: 600;
  font-family: monospace;
}

/* All scores */
.all-scores {
  margin-top: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.score-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.score-label {
  width: 120px;
  font-size: 0.85rem;
  text-transform: capitalize;
  flex-shrink: 0;
}

.score-bar {
  flex: 1;
  height: 10px;
  border-radius: 5px;
}

.score-pct {
  width: 55px;
  text-align: right;
  font-size: 0.8rem;
  font-family: monospace;
  color: var(--p-text-muted-color, #64748b);
}

/* Raw JSON */
.raw-json-section {
  margin-top: 1rem;
  border-top: 1px solid var(--p-surface-200, #e2e8f0);
  padding-top: 0.75rem;
}

.raw-json {
  background: var(--p-surface-50, #f8fafc);
  border: 1px solid var(--p-surface-200, #e2e8f0);
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  font-family: monospace;
  font-size: 0.82rem;
  overflow-x: auto;
  white-space: pre-wrap;
  margin: 0.5rem 0 0;
}

/* Fade transition */
.fade-enter-active, .fade-leave-active { transition: opacity 0.25s ease; }
.fade-enter-from, .fade-leave-to       { opacity: 0; }
</style>
