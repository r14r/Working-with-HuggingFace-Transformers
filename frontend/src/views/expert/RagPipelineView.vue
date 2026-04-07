<template>
  <div class="rag-view">

    <!-- Header -->
    <div class="view-header">
      <div class="view-header-tags">
        <Tag value="Expert" severity="danger" />
        <Tag value="Port 8041" severity="secondary" icon="pi pi-server" />
      </div>
      <h1 class="view-title">🧠 RAG Pipeline</h1>
      <p class="view-desc">
        <strong>Retrieval-Augmented Generation</strong> grounds an LLM's answers in a custom
        knowledge base. Documents are chunked, embedded with a sentence-transformer, and stored in
        a vector store. At query time the top-K chunks are retrieved and injected into the LLM
        prompt — eliminating hallucinations and enabling domain-specific Q&A.
      </p>
      <div class="pipeline-steps">
        <div v-for="(step, i) in pipelineSteps" :key="i" class="pipeline-step">
          <span class="step-icon">{{ step.icon }}</span>
          <span class="step-label">{{ step.label }}</span>
          <i v-if="i < pipelineSteps.length - 1" class="pi pi-arrow-right step-arrow" />
        </div>
      </div>
    </div>

    <Message v-if="apiStatus === 'offline'" severity="warn" :closable="false">
      Backend offline. Run: <code>docker compose up expert-01</code>
    </Message>

    <!-- Tabs: Build KB / Query -->
    <TabView v-model:activeIndex="activeTab">

      <!-- Tab 1: Knowledge Base -->
      <TabPanel header="📚 Knowledge Base">
        <div class="tab-content">
          <p class="tab-intro">
            Add documents to build your knowledge base. Each document will be chunked and
            embedded. Existing documents persist until you clear the store.
          </p>

          <div class="kb-add-row">
            <Textarea
              v-model="newDocument"
              placeholder="Paste a document, article, or any text to add to the knowledge base…"
              :rows="6"
              class="w-full"
              :disabled="indexing"
            />
          </div>

          <div class="kb-actions">
            <Button
              label="Add to Knowledge Base"
              icon="pi pi-plus"
              :loading="indexing"
              :disabled="!newDocument.trim() || indexing"
              @click="addDocument"
            />
            <Button label="Load Sample Docs" icon="pi pi-lightbulb" severity="secondary" outlined @click="loadSampleDocs" :disabled="indexing" />
            <Button label="Clear KB" icon="pi pi-trash" severity="danger" text @click="clearKB" :disabled="indexing" />
          </div>

          <!-- Indexed docs list -->
          <div v-if="indexedDocs.length" class="indexed-docs">
            <h3 class="indexed-title">Indexed Documents ({{ indexedDocs.length }})</h3>
            <div
              v-for="(doc, i) in indexedDocs"
              :key="i"
              class="indexed-doc-item"
            >
              <span class="doc-index">#{{ i + 1 }}</span>
              <span class="doc-preview">{{ truncate(doc, 120) }}</span>
              <Button icon="pi pi-times" text rounded size="small" severity="danger" @click="removeDoc(i)" />
            </div>
          </div>

          <Message v-else severity="info" :closable="false">
            No documents indexed yet. Add some documents above or load the sample set.
          </Message>
        </div>
      </TabPanel>

      <!-- Tab 2: Query -->
      <TabPanel header="❓ Ask a Question">
        <div class="tab-content">
          <p class="tab-intro">
            Ask any question. The pipeline will retrieve the most relevant context chunks and
            feed them to the language model to generate a grounded answer.
          </p>

          <div class="query-config">
            <div class="query-config-item">
              <label>Top-K Chunks</label>
              <InputNumber v-model="retrieveK" :min="1" :max="10" showButtons class="config-input" />
            </div>
            <div class="query-config-item">
              <label>Chunk Overlap</label>
              <InputNumber v-model="chunkOverlap" :min="0" :max="200" :step="25" showButtons class="config-input" />
            </div>
          </div>

          <div class="query-input-row">
            <InputText
              v-model="questionText"
              placeholder="Ask a question about your knowledge base…"
              class="w-full"
              :disabled="querying"
              @keydown.enter="askQuestion"
            />
          </div>

          <div class="query-example-row">
            <span class="example-label">Examples:</span>
            <Chip
              v-for="q in exampleQuestions"
              :key="q"
              :label="q"
              class="example-chip"
              @click="questionText = q"
            />
          </div>

          <div class="query-actions">
            <Button
              label="Ask"
              icon="pi pi-send"
              :loading="querying"
              :disabled="!questionText.trim() || indexedDocs.length === 0 || querying"
              @click="askQuestion"
              size="large"
            />
            <Button label="Clear" icon="pi pi-times" severity="secondary" text :disabled="querying" @click="clearAnswer" />
          </div>

          <div v-if="indexedDocs.length === 0" class="no-kb-warning">
            <i class="pi pi-info-circle" /> Go to the <strong>Knowledge Base</strong> tab first and add some documents.
          </div>
        </div>

        <!-- Answer -->
        <Transition name="fade">
          <div v-if="answer" class="answer-section">
            <Card class="answer-card">
              <template #header>
                <div class="answer-header">
                  <span class="answer-header-title"><i class="pi pi-comment" /> Generated Answer</span>
                  <Tag value="RAG" severity="danger" />
                  <span class="latency">{{ latencyMs }}ms</span>
                </div>
              </template>
              <template #content>
                <div class="answer-text">{{ answer.answer ?? answer.response ?? answer }}</div>
              </template>
            </Card>

            <!-- Retrieved context -->
            <Card v-if="retrievedChunks.length" class="context-card">
              <template #title>
                <div class="card-title-row">
                  <i class="pi pi-search" /> Retrieved Context Chunks
                  <Tag :value="`${retrievedChunks.length} chunks`" severity="secondary" class="ml-auto" />
                </div>
              </template>
              <template #content>
                <div
                  v-for="(chunk, i) in retrievedChunks"
                  :key="i"
                  class="context-chunk"
                >
                  <div class="chunk-header">
                    <Tag :value="`Chunk ${i + 1}`" severity="secondary" class="text-xs" />
                    <span v-if="chunk.score != null" class="chunk-score">
                      similarity: {{ typeof chunk.score === 'number' ? chunk.score.toFixed(4) : chunk.score }}
                    </span>
                  </div>
                  <p class="chunk-text">{{ chunk.text ?? chunk.content ?? chunk }}</p>
                </div>
              </template>
            </Card>
          </div>
        </Transition>
      </TabPanel>

    </TabView>

    <Message v-if="errorMsg" severity="error" :closable="true" @close="errorMsg = null">
      {{ errorMsg }}
    </Message>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import Card from 'primevue/card'
import Button from 'primevue/button'
import Textarea from 'primevue/textarea'
import InputText from 'primevue/inputtext'
import InputNumber from 'primevue/inputnumber'
import Tag from 'primevue/tag'
import Chip from 'primevue/chip'
import Message from 'primevue/message'
import TabView from 'primevue/tabview'
import TabPanel from 'primevue/tabpanel'

const API_BASE = 'http://localhost:8041'

const activeTab    = ref(0)
const newDocument  = ref('')
const indexedDocs  = ref([])
const questionText = ref('')
const answer       = ref(null)
const retrievedChunks = ref([])
const errorMsg     = ref(null)
const indexing     = ref(false)
const querying     = ref(false)
const latencyMs    = ref(0)
const apiStatus    = ref('checking')
const retrieveK    = ref(3)
const chunkOverlap = ref(50)

const pipelineSteps = [
  { icon: '📄', label: 'Documents' },
  { icon: '✂️', label: 'Chunking' },
  { icon: '🔢', label: 'Embedding' },
  { icon: '🗄️', label: 'Vector Store' },
  { icon: '🔍', label: 'Retrieval' },
  { icon: '🤖', label: 'LLM Generation' },
]

const exampleQuestions = [
  'What is machine learning?',
  'How do transformer models work?',
  'What is the capital of France?',
]

const SAMPLE_DOCS = [
  `Transformer models are a type of neural network architecture introduced in the 2017 paper "Attention Is All You Need" by Vaswani et al. They use self-attention mechanisms to process sequential data in parallel, enabling training on much larger datasets than previous RNN-based models. BERT, GPT, and T5 are prominent examples.`,
  `Machine learning is a branch of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves. Key techniques include supervised learning, unsupervised learning, and reinforcement learning.`,
  `The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France. It was constructed from 1887 to 1889 as the centerpiece of the 1889 World's Fair. Named after engineer Gustave Eiffel, whose company designed and built the tower, it stands 330 metres tall and is one of the most visited monuments in the world.`,
  `Retrieval-Augmented Generation (RAG) is a technique that combines information retrieval with text generation. A retrieval component fetches relevant documents from a knowledge base, and a generative model uses those documents as context to produce accurate, grounded responses. RAG reduces hallucination and enables models to answer questions about proprietary or up-to-date information.`,
  `Python is a high-level, general-purpose programming language. Its design philosophy emphasizes code readability through the use of significant indentation. Python is dynamically typed and garbage-collected. It supports multiple programming paradigms, including structured, object-oriented, and functional programming. It is widely used in data science, ML, and web development.`,
]

function loadSampleDocs() {
  SAMPLE_DOCS.forEach(doc => {
    if (!indexedDocs.value.includes(doc)) {
      indexedDocs.value.push(doc)
    }
  })
}

function removeDoc(i) {
  indexedDocs.value.splice(i, 1)
}

function clearKB() {
  indexedDocs.value = []
}

function clearAnswer() {
  answer.value = null
  retrievedChunks.value = []
  errorMsg.value = null
}

function truncate(str, n) {
  return str.length > n ? str.slice(0, n) + '…' : str
}

async function checkHealth() {
  try {
    await axios.get(`${API_BASE}/health`, { timeout: 3000 })
    apiStatus.value = 'online'
  } catch {
    apiStatus.value = 'offline'
  }
}

async function addDocument() {
  if (!newDocument.value.trim()) return
  indexing.value = true
  errorMsg.value = null
  try {
    // Try to POST to backend; if offline, store locally
    await axios.post(
      `${API_BASE}/index`,
      { document: newDocument.value },
      { timeout: 30000 }
    )
    apiStatus.value = 'online'
  } catch (err) {
    if (err.code !== 'ECONNREFUSED' && err.code !== 'ERR_NETWORK') {
      errorMsg.value = err.response?.data?.detail ?? err.message
      indexing.value = false
      return
    }
    apiStatus.value = 'offline'
  } finally {
    indexedDocs.value.push(newDocument.value.trim())
    newDocument.value = ''
    indexing.value = false
  }
}

async function askQuestion() {
  if (!questionText.value.trim() || indexedDocs.value.length === 0) return
  querying.value = true
  errorMsg.value = null
  answer.value   = null
  retrievedChunks.value = []
  const t0 = Date.now()
  try {
    const res = await axios.post(
      `${API_BASE}/query`,
      {
        question: questionText.value,
        documents: indexedDocs.value,
        top_k: retrieveK.value,
        chunk_overlap: chunkOverlap.value
      },
      { timeout: 60000 }
    )
    latencyMs.value = Date.now() - t0
    apiStatus.value = 'online'
    answer.value          = res.data
    retrievedChunks.value = res.data?.context ?? res.data?.chunks ?? res.data?.sources ?? []
  } catch (err) {
    latencyMs.value = Date.now() - t0
    if (err.code === 'ECONNREFUSED' || err.code === 'ERR_NETWORK') {
      apiStatus.value = 'offline'
      errorMsg.value  = `Cannot reach ${API_BASE}. Run: docker compose up expert-01`
    } else {
      errorMsg.value = err.response?.data?.detail ?? err.message
    }
  } finally {
    querying.value = false
  }
}

onMounted(checkHealth)
</script>

<style scoped>
.rag-view {
  max-width: 980px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

/* Header */
.view-header {
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  border: 1px solid #fecaca;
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
  margin: 0 0 1.25rem;
  line-height: 1.65;
}

/* Pipeline steps */
.pipeline-steps {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.25rem;
  background: rgba(255,255,255,0.6);
  border-radius: 0.6rem;
  padding: 0.75rem 1rem;
}

.pipeline-step {
  display: flex;
  align-items: center;
  gap: 0.35rem;
}

.step-icon { font-size: 1.1rem; }
.step-label { font-size: 0.8rem; font-weight: 600; color: #374151; }
.step-arrow { font-size: 0.65rem; color: #9ca3af; margin: 0 0.1rem; }

/* Tab content */
.tab-content {
  padding: 0.5rem 0;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.tab-intro {
  color: var(--p-text-muted-color, #64748b);
  font-size: 0.92rem;
  margin: 0;
}

/* KB actions */
.kb-add-row { display: flex; flex-direction: column; gap: 0.5rem; }
.kb-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }

/* Indexed docs */
.indexed-title {
  font-size: 0.95rem;
  font-weight: 600;
  margin: 0 0 0.5rem;
}

.indexed-doc-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--p-surface-200, #e2e8f0);
  border-radius: 0.5rem;
  margin-bottom: 0.4rem;
  background: var(--p-surface-0, #fff);
}

.doc-index {
  font-size: 0.75rem;
  font-weight: 700;
  color: #94a3b8;
  width: 28px;
  flex-shrink: 0;
}

.doc-preview {
  flex: 1;
  font-size: 0.85rem;
  color: #374151;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Query config */
.query-config {
  display: flex;
  gap: 1.5rem;
  flex-wrap: wrap;
}

.query-config-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.85rem;
}

.config-input { width: 110px; }

.query-input-row { display: flex; gap: 0.75rem; align-items: center; }

.query-example-row {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  flex-wrap: wrap;
}

.example-label { font-size: 0.82rem; color: var(--p-text-muted-color, #64748b); }
.example-chip { cursor: pointer; font-size: 0.78rem; }
.example-chip:hover { opacity: 0.8; }

.query-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }

.no-kb-warning {
  background: #fef9c3;
  border: 1px solid #fde047;
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  font-size: 0.88rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* Answer */
.answer-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-top: 1rem;
}

.answer-header {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.75rem 1.25rem;
  background: var(--p-surface-50, #f8fafc);
  border-bottom: 1px solid var(--p-surface-200, #e2e8f0);
}

.answer-header-title {
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.4rem;
  flex: 1;
}

.latency {
  font-size: 0.78rem;
  font-family: monospace;
  color: var(--p-text-muted-color, #64748b);
}

.answer-text {
  font-size: 1rem;
  line-height: 1.7;
  white-space: pre-wrap;
}

/* Context chunks */
.card-title-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
}

.ml-auto { margin-left: auto; }

.context-chunk {
  background: var(--p-surface-50, #f8fafc);
  border: 1px solid var(--p-surface-200, #e2e8f0);
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  margin-bottom: 0.6rem;
}

.chunk-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.4rem;
}

.chunk-score { font-size: 0.78rem; font-family: monospace; color: var(--p-text-muted-color, #64748b); }

.chunk-text {
  font-size: 0.87rem;
  color: #374151;
  line-height: 1.55;
  margin: 0;
}

/* Fade */
.fade-enter-active { transition: opacity 0.25s ease; }
.fade-enter-from   { opacity: 0; }
</style>
