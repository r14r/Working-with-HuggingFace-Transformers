<template>
  <div class="semantic-search-view">

    <!-- Header -->
    <div class="view-header">
      <div class="view-header-tags">
        <Tag value="Advanced" severity="warning" />
        <Tag value="Port 8022" severity="secondary" icon="pi pi-server" />
      </div>
      <h1 class="view-title">🔍 Semantic Search</h1>
      <p class="view-desc">
        Encode a corpus of documents and a query into dense vector embeddings using a
        <strong>bi-encoder sentence-transformer</strong>, then retrieve the most semantically
        similar documents — regardless of exact keyword overlap.
      </p>
    </div>

    <Message v-if="apiStatus === 'offline'" severity="warn" :closable="false">
      Backend offline. Start with: <code>docker compose up advanced-02</code>
    </Message>

    <!-- Corpus input -->
    <Card class="corpus-card">
      <template #title>
        <div class="card-title-row">
          <i class="pi pi-database" /> Corpus
          <Tag :value="`${corpusLines.length} docs`" severity="secondary" class="ml-auto text-sm" />
        </div>
      </template>
      <template #content>
        <p class="field-hint">One document per line. Each line will be embedded independently.</p>
        <Textarea
          v-model="corpusText"
          :rows="8"
          class="w-full corpus-textarea"
          :disabled="loading"
          placeholder="Paste documents here — one per line…"
        />
        <div class="corpus-examples">
          <Button label="Load sample corpus" icon="pi pi-lightbulb" text size="small" @click="loadSampleCorpus" />
        </div>
      </template>
    </Card>

    <!-- Query input -->
    <Card class="query-card">
      <template #title>
        <div class="card-title-row"><i class="pi pi-search" /> Search Query</div>
      </template>
      <template #content>
        <div class="query-row">
          <InputText
            v-model="queryText"
            placeholder="What are you looking for?"
            class="w-full"
            :disabled="loading"
            @keydown.enter="search"
          />
          <div class="query-options">
            <label class="option-label">Top-K</label>
            <InputNumber v-model="topK" :min="1" :max="20" showButtons class="topk-input" :disabled="loading" />
          </div>
        </div>
        <div class="query-actions">
          <Button
            label="Search"
            icon="pi pi-search"
            :loading="loading"
            :disabled="!queryText.trim() || corpusLines.length === 0 || loading"
            @click="search"
            size="large"
          />
          <Button label="Clear Results" icon="pi pi-times" severity="secondary" text :disabled="loading" @click="clearResults" />
        </div>
      </template>
    </Card>

    <!-- Results -->
    <Transition name="slide-up">
      <Card v-if="results.length" class="results-card">
        <template #title>
          <div class="card-title-row">
            <i class="pi pi-list" /> Search Results
            <Tag :value="`${results.length} matches`" severity="success" class="ml-auto" />
            <span class="latency-tag">{{ latencyMs }}ms</span>
          </div>
        </template>
        <template #content>
          <DataTable
            :value="results"
            :rows="10"
            class="results-table"
            stripedRows
          >
            <Column field="rank" header="Rank" style="width: 60px; text-align: center">
              <template #body="{ data }">
                <span class="rank-badge" :class="`rank-${data.rank}`">#{{ data.rank }}</span>
              </template>
            </Column>
            <Column field="text" header="Document">
              <template #body="{ data }">
                <span class="doc-text">{{ data.text }}</span>
              </template>
            </Column>
            <Column field="score" header="Score" style="width: 110px">
              <template #body="{ data }">
                <div class="score-cell">
                  <ProgressBar :value="Math.round(data.score * 100)" class="score-progress" />
                  <span class="score-value">{{ data.score.toFixed(4) }}</span>
                </div>
              </template>
            </Column>
          </DataTable>
        </template>
      </Card>
    </Transition>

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
import InputText from 'primevue/inputtext'
import InputNumber from 'primevue/inputnumber'
import Tag from 'primevue/tag'
import Message from 'primevue/message'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import ProgressBar from 'primevue/progressbar'

const API_BASE = 'http://localhost:8022'

const corpusText = ref('')
const queryText  = ref('')
const topK       = ref(5)
const results    = ref([])
const errorMsg   = ref(null)
const loading    = ref(false)
const latencyMs  = ref(0)
const apiStatus  = ref('checking')

const corpusLines = computed(() =>
  corpusText.value
    .split('\n')
    .map(l => l.trim())
    .filter(l => l.length > 0)
)

const SAMPLE_CORPUS = `The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France.
Machine learning is a subset of artificial intelligence that enables systems to learn from data.
The Amazon rainforest is the world's largest tropical rainforest, covering over 5.5 million square kilometres.
Python is a high-level, general-purpose programming language emphasizing code readability.
The human brain contains approximately 86 billion neurons connected by trillions of synapses.
Transformer models revolutionized NLP by introducing the self-attention mechanism in 2017.
The Great Wall of China stretches over 21,000 kilometres across northern China.
Deep learning uses multilayer neural networks to learn hierarchical representations from raw data.
Climate change refers to long-term shifts in global temperatures and weather patterns.
Docker containers enable developers to package and deploy applications in isolated environments.
BERT (Bidirectional Encoder Representations from Transformers) pre-trains deep bidirectional representations.
The Pacific Ocean covers more than 165 million square kilometres, making it the largest ocean.`

function loadSampleCorpus() {
  corpusText.value = SAMPLE_CORPUS
}

async function checkHealth() {
  try {
    await axios.get(`${API_BASE}/health`, { timeout: 3000 })
    apiStatus.value = 'online'
  } catch {
    apiStatus.value = 'offline'
  }
}

async function search() {
  if (!queryText.value.trim() || corpusLines.value.length === 0) return
  loading.value  = true
  errorMsg.value = null
  results.value  = []
  const t0 = Date.now()
  try {
    const res = await axios.post(
      `${API_BASE}/search`,
      { query: queryText.value, corpus: corpusLines.value, top_k: topK.value },
      { timeout: 60000 }
    )
    latencyMs.value = Date.now() - t0
    apiStatus.value = 'online'

    // Normalise response — backend may return {results:[{text,score},...]} or raw array
    const raw = res.data?.results ?? res.data ?? []
    results.value = raw.map((item, idx) => ({
      rank: idx + 1,
      text: item.text ?? item.document ?? item.doc ?? String(item),
      score: typeof item.score === 'number' ? item.score : parseFloat(item.score ?? 0)
    }))
  } catch (err) {
    latencyMs.value = Date.now() - t0
    if (err.code === 'ECONNREFUSED' || err.code === 'ERR_NETWORK') {
      apiStatus.value = 'offline'
      errorMsg.value  = `Cannot reach ${API_BASE}. Run: docker compose up advanced-02`
    } else {
      errorMsg.value = err.response?.data?.detail ?? err.message
    }
  } finally {
    loading.value = false
  }
}

function clearResults() {
  results.value  = []
  errorMsg.value = null
}

onMounted(checkHealth)
</script>

<style scoped>
.semantic-search-view {
  max-width: 960px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

/* Header */
.view-header {
  background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
  border: 1px solid #fde68a;
  border-radius: 1rem;
  padding: 1.75rem;
}

.view-header-tags { display: flex; gap: 0.5rem; margin-bottom: 0.75rem; }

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

/* Card title row */
.card-title-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
}

.ml-auto { margin-left: auto; }

/* Corpus */
.field-hint {
  font-size: 0.83rem;
  color: var(--p-text-muted-color, #64748b);
  margin: 0 0 0.5rem;
}

.corpus-textarea { font-size: 0.88rem; resize: vertical; font-family: inherit; }
.corpus-examples { margin-top: 0.5rem; }

/* Query */
.query-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 0.75rem;
}

.query-options {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-shrink: 0;
}

.option-label { font-size: 0.85rem; white-space: nowrap; color: var(--p-text-muted-color); }
.topk-input { width: 100px; }

.query-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }

/* Results table */
.latency-tag {
  font-size: 0.78rem;
  font-family: monospace;
  color: var(--p-text-muted-color, #64748b);
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  font-size: 0.75rem;
  font-weight: 700;
  background: var(--p-surface-100, #f1f5f9);
}

.rank-badge.rank-1 { background: #fef3c7; color: #d97706; }
.rank-badge.rank-2 { background: #f1f5f9; color: #475569; }
.rank-badge.rank-3 { background: #fef0f0; color: #b45309; }

.doc-text { font-size: 0.88rem; line-height: 1.5; }

.score-cell {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.score-progress { height: 6px; }
.score-value { font-size: 0.78rem; font-family: monospace; color: var(--p-text-muted-color, #64748b); }

/* Transition */
.slide-up-enter-active { transition: all 0.3s ease; }
.slide-up-enter-from   { opacity: 0; transform: translateY(12px); }
</style>
