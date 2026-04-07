<template>
  <div class="home-view">

    <!-- Hero ----------------------------------------------------------------->
    <section class="hero">
      <div class="hero-inner">
        <div class="hero-emoji">🤗</div>
        <h1 class="hero-title">HuggingFace Transformers Playground</h1>
        <p class="hero-subtitle">
          Explore <strong>60 interactive demos</strong> showcasing state-of-the-art transformer
          models across NLP, Computer Vision, Audio, and Multimodal AI — all running locally
          via Docker.
        </p>
        <div class="hero-stats">
          <div class="hero-stat">
            <span class="hero-stat-number">60</span>
            <span class="hero-stat-label">Apps</span>
          </div>
          <div class="hero-stat-divider" />
          <div class="hero-stat">
            <span class="hero-stat-number">3</span>
            <span class="hero-stat-label">Tiers</span>
          </div>
          <div class="hero-stat-divider" />
          <div class="hero-stat">
            <span class="hero-stat-number">4</span>
            <span class="hero-stat-label">Modalities</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Tier sections -------------------------------------------------------->
    <section v-for="tier in tiers" :key="tier.id" class="tier-section">
      <div class="tier-header">
        <span class="tier-badge" :style="{ background: tier.color }">{{ tier.icon }}</span>
        <div class="tier-header-text">
          <h2 class="tier-title">{{ tier.title }}</h2>
          <p class="tier-subtitle">{{ tier.description }}</p>
        </div>
        <Tag :value="`${tier.apps.length} apps`" :severity="tier.severity" class="tier-count-tag" />
      </div>

      <div class="apps-grid">
        <Card
          v-for="app in tier.apps"
          :key="app.path"
          class="app-card"
          @click="$router.push(app.path)"
        >
          <template #header>
            <div class="app-card-header" :style="{ background: tier.gradientLight }">
              <span class="app-card-number">{{ app.num }}</span>
              <i :class="['app-card-icon pi', app.icon]" :style="{ color: tier.accentColor }" />
            </div>
          </template>
          <template #title>{{ app.name }}</template>
          <template #subtitle>
            <Tag :value="tier.label" :severity="tier.severity" class="text-xs mb-1" />
          </template>
          <template #content>
            <p class="app-card-desc">{{ app.description }}</p>
            <div class="app-card-meta">
              <span class="app-card-port">
                <i class="pi pi-server" />
                :{{ app.port }}
              </span>
            </div>
          </template>
          <template #footer>
            <Button
              label="Launch App"
              icon="pi pi-arrow-right"
              icon-pos="right"
              :severity="tier.severity"
              class="w-full"
              @click.stop="$router.push(app.path)"
            />
          </template>
        </Card>
      </div>
    </section>
  </div>
</template>

<script setup>
import Card from 'primevue/card'
import Button from 'primevue/button'
import Tag from 'primevue/tag'

const tiers = [
  {
    id: 'beginner',
    title: 'Beginner',
    label: 'Beginner',
    icon: '🟢',
    severity: 'success',
    color: '#22c55e',
    accentColor: '#16a34a',
    gradientLight: 'linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%)',
    description: 'Foundational transformer tasks — ideal for learning core NLP, Vision, and AI concepts.',
    apps: [
      { num: '01', name: 'Sentiment Analysis',        path: '/beginner/sentiment-analysis',  port: 8001, icon: 'pi-heart',       description: 'Classify text sentiment as positive, negative, or neutral using transformer models.' },
      { num: '02', name: 'Named Entity Recognition',  path: '/beginner/ner',                 port: 8002, icon: 'pi-tag',        description: 'Extract named entities including people, places, and organizations from text.' },
      { num: '03', name: 'Question Answering',        path: '/beginner/question-answering',  port: 8003, icon: 'pi-question',   description: 'Answer questions based on a given context passage using BERT-style models.' },
      { num: '04', name: 'Text Generation',           path: '/beginner/text-generation',     port: 8004, icon: 'pi-pencil',     description: 'Generate coherent text continuations with GPT-style language models.' },
      { num: '05', name: 'Text Summarization',        path: '/beginner/text-summarization',  port: 8005, icon: 'pi-align-left', description: 'Condense long documents into concise summaries using seq2seq models.' },
      { num: '06', name: 'Translation',               path: '/beginner/translation',         port: 8006, icon: 'pi-globe',      description: 'Translate text between multiple languages using multilingual transformer models.' },
      { num: '07', name: 'Fill Mask',                 path: '/beginner/fill-mask',           port: 8007, icon: 'pi-filter',     description: 'Predict missing words in masked sentences using BERT-style models.' },
      { num: '08', name: 'Zero-Shot Classification',  path: '/beginner/zero-shot',           port: 8008, icon: 'pi-sliders-h',  description: 'Classify text into custom categories without any fine-tuning required.' },
      { num: '09', name: 'Feature Extraction',        path: '/beginner/feature-extraction',  port: 8009, icon: 'pi-chart-bar',  description: 'Extract dense vector embeddings from text for downstream tasks.' },
      { num: '10', name: 'Token Classification',      path: '/beginner/token-classification',port: 8010, icon: 'pi-list',       description: 'Label individual tokens with custom categories using sequence labeling.' },
      { num: '11', name: 'Text2Text Generation',      path: '/beginner/text2text',           port: 8011, icon: 'pi-arrows-h',   description: 'Transform text using encoder-decoder seq2seq transformer models.' },
      { num: '12', name: 'Language Detection',        path: '/beginner/language-detection',  port: 8012, icon: 'pi-map',        description: 'Automatically identify the language of any input text.' },
      { num: '13', name: 'Sentence Similarity',       path: '/beginner/sentence-similarity', port: 8013, icon: 'pi-link',       description: 'Compare semantic similarity between pairs of sentences.' },
      { num: '14', name: 'Image Classification',      path: '/beginner/image-classification',port: 8014, icon: 'pi-image',      description: 'Classify images into predefined categories with vision transformers.' },
      { num: '15', name: 'Object Detection',          path: '/beginner/object-detection',    port: 8015, icon: 'pi-search',     description: 'Detect and localize multiple objects in images using DETR.' },
      { num: '16', name: 'Image Segmentation',        path: '/beginner/image-segmentation',  port: 8016, icon: 'pi-th-large',   description: 'Segment images into semantic pixel regions with transformer models.' },
      { num: '17', name: 'Visual Question Answering', path: '/beginner/vqa',                 port: 8017, icon: 'pi-eye',        description: 'Answer natural language questions about image content.' },
      { num: '18', name: 'Document QA',               path: '/beginner/document-qa',         port: 8018, icon: 'pi-file',       description: 'Extract answers from scanned document images using LayoutLM.' },
      { num: '19', name: 'Table QA',                  path: '/beginner/table-qa',            port: 8019, icon: 'pi-table',      description: 'Query and extract information from structured tabular data.' },
      { num: '20', name: 'Conversational AI',         path: '/beginner/conversational-ai',   port: 8020, icon: 'pi-comments',   description: 'Multi-turn dialogue with transformer-based conversational models.' }
    ]
  },
  {
    id: 'advanced',
    title: 'Advanced',
    label: 'Advanced',
    icon: '🟡',
    severity: 'warning',
    color: '#f59e0b',
    accentColor: '#d97706',
    gradientLight: 'linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%)',
    description: 'Intermediate tasks involving custom training, multimodal inputs, and retrieval-based methods.',
    apps: [
      { num: '01', name: 'Custom NER Training',        path: '/advanced/custom-ner',                port: 8021, icon: 'pi-cog',              description: 'Train custom named entity recognition models on domain-specific datasets.' },
      { num: '02', name: 'Semantic Search',            path: '/advanced/semantic-search',           port: 8022, icon: 'pi-search-plus',      description: 'Dense retrieval and semantic search with bi-encoder sentence transformers.' },
      { num: '03', name: 'Code Generation',            path: '/advanced/code-generation',           port: 8023, icon: 'pi-code',             description: 'Generate code from natural language descriptions using CodeGen models.' },
      { num: '04', name: 'Multi-Label Classification', path: '/advanced/multi-label',               port: 8024, icon: 'pi-tags',             description: 'Assign multiple labels to text simultaneously with multi-output heads.' },
      { num: '05', name: 'Text Ranking',               path: '/advanced/text-ranking',              port: 8025, icon: 'pi-sort-amount-down', description: 'Re-rank documents by relevance using cross-encoder models.' },
      { num: '06', name: 'Speech Recognition',         path: '/advanced/speech-recognition',        port: 8026, icon: 'pi-microphone',       description: 'Transcribe audio to text with OpenAI Whisper models.' },
      { num: '07', name: 'Text to Speech',             path: '/advanced/text-to-speech',            port: 8027, icon: 'pi-volume-up',        description: 'Convert text to natural, high-quality speech audio.' },
      { num: '08', name: 'Image Captioning',           path: '/advanced/image-captioning',          port: 8028, icon: 'pi-camera',           description: 'Generate descriptive natural language captions for images.' },
      { num: '09', name: 'Video Classification',       path: '/advanced/video-classification',      port: 8029, icon: 'pi-video',            description: 'Classify video content into categories using temporal transformers.' },
      { num: '10', name: 'Depth Estimation',           path: '/advanced/depth-estimation',          port: 8030, icon: 'pi-eye',              description: 'Estimate depth maps from single monocular images.' },
      { num: '11', name: 'Table Extraction',           path: '/advanced/table-extraction',          port: 8031, icon: 'pi-table',            description: 'Extract and parse structured tables from document images.' },
      { num: '12', name: 'Cross-Lingual Transfer',     path: '/advanced/cross-lingual',             port: 8032, icon: 'pi-globe',            description: 'Apply transfer learning across multiple languages with mBERT.' },
      { num: '13', name: 'Abstractive Summarization',  path: '/advanced/abstractive-summarization', port: 8033, icon: 'pi-align-center',     description: 'Generate novel, coherent summaries of long documents.' },
      { num: '14', name: 'Extractive Summarization',   path: '/advanced/extractive-summarization',  port: 8034, icon: 'pi-align-left',       description: 'Select and combine key sentences to form document summaries.' },
      { num: '15', name: 'Multilingual QA',            path: '/advanced/multilingual-qa',           port: 8035, icon: 'pi-question',         description: 'Answer questions across multiple languages with multilingual models.' },
      { num: '16', name: 'Document Embedding',         path: '/advanced/document-embedding',        port: 8036, icon: 'pi-file',             description: 'Create dense vector embeddings for entire documents.' },
      { num: '17', name: 'Image Similarity',           path: '/advanced/image-similarity',          port: 8037, icon: 'pi-images',           description: 'Compare visual similarity between pairs of images.' },
      { num: '18', name: 'Audio Classification',       path: '/advanced/audio-classification',      port: 8038, icon: 'pi-headphones',       description: 'Classify audio clips using audio spectrogram transformers.' },
      { num: '19', name: 'Pose Estimation',            path: '/advanced/pose-estimation',           port: 8039, icon: 'pi-user',             description: 'Detect and track human body keypoints and poses in images.' },
      { num: '20', name: 'Multimodal Classification',  path: '/advanced/multimodal',                port: 8040, icon: 'pi-th-large',         description: 'Classify inputs using combined text and image features.' }
    ]
  },
  {
    id: 'expert',
    title: 'Expert',
    label: 'Expert',
    icon: '🔴',
    severity: 'danger',
    color: '#ef4444',
    accentColor: '#dc2626',
    gradientLight: 'linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%)',
    description: 'Production-grade and research-level techniques — fine-tuning, distillation, RAG, and beyond.',
    apps: [
      { num: '01', name: 'RAG Pipeline',               path: '/expert/rag-pipeline',           port: 8041, icon: 'pi-database',         description: 'Retrieval-augmented generation with vector databases for grounded responses.' },
      { num: '02', name: 'PEFT/LoRA Fine-tuning',      path: '/expert/peft-lora',              port: 8042, icon: 'pi-wrench',           description: 'Parameter-efficient fine-tuning with LoRA adapters on large language models.' },
      { num: '03', name: 'Knowledge Distillation',     path: '/expert/knowledge-distillation', port: 8043, icon: 'pi-graduation-cap',   description: 'Train compact student models by distilling knowledge from large teachers.' },
      { num: '04', name: 'Quantization',               path: '/expert/quantization',           port: 8044, icon: 'pi-compress',         description: 'Reduce model size and latency with INT8/INT4 quantization techniques.' },
      { num: '05', name: 'RLHF Pipeline',              path: '/expert/rlhf',                   port: 8045, icon: 'pi-chart-line',       description: 'Reinforcement learning from human feedback for aligning language models.' },
      { num: '06', name: 'Multi-Agent LLM',            path: '/expert/multi-agent',            port: 8046, icon: 'pi-sitemap',          description: 'Orchestrate multiple specialized LLM agents for complex reasoning tasks.' },
      { num: '07', name: 'Distributed Training',       path: '/expert/distributed-training',   port: 8047, icon: 'pi-server',           description: 'Scale transformer model training across multiple GPUs with DeepSpeed.' },
      { num: '08', name: 'Model Serving (Triton)',      path: '/expert/triton-serving',         port: 8048, icon: 'pi-cloud',            description: 'High-performance model inference with NVIDIA Triton Inference Server.' },
      { num: '09', name: 'Document Understanding',     path: '/expert/layoutlm',               port: 8049, icon: 'pi-file-pdf',         description: 'Parse complex document layouts with LayoutLMv3 for information extraction.' },
      { num: '10', name: 'Code Intelligence',          path: '/expert/code-intelligence',      port: 8050, icon: 'pi-code',             description: 'Advanced code analysis, completion, and bug detection with CodeLlama.' },
      { num: '11', name: 'Medical NER',                path: '/expert/medical-ner',            port: 8051, icon: 'pi-heart-fill',       description: 'Extract medical entities and relations from clinical text with BioBERT.' },
      { num: '12', name: 'Text to Image',              path: '/expert/text-to-image',          port: 8052, icon: 'pi-image',            description: 'Generate photorealistic images from text prompts with diffusion models.' },
      { num: '13', name: 'Video Understanding',        path: '/expert/video-understanding',    port: 8053, icon: 'pi-video',            description: 'Temporal understanding and analysis of long-form video content.' },
      { num: '14', name: 'Speaker Diarization',        path: '/expert/speaker-diarization',    port: 8054, icon: 'pi-users',            description: 'Identify and segment speech by speaker in multi-speaker audio.' },
      { num: '15', name: 'Protein Structure',          path: '/expert/protein-structure',      port: 8055, icon: 'pi-share-alt',        description: 'Predict 3D protein structures from amino acid sequences with ESMFold.' },
      { num: '16', name: 'Time Series Forecasting',    path: '/expert/time-series',            port: 8056, icon: 'pi-chart-line',       description: 'Temporal forecasting of multivariate time series with Temporal Fusion Transformers.' },
      { num: '17', name: 'Custom Model Architecture',  path: '/expert/custom-model',           port: 8057, icon: 'pi-cog',              description: 'Design, build, and train custom transformer architectures from scratch.' },
      { num: '18', name: 'ML Pipeline (MLflow)',       path: '/expert/mlflow-pipeline',        port: 8058, icon: 'pi-arrows-v',         description: 'End-to-end ML pipelines with experiment tracking and model registry.' },
      { num: '19', name: 'Multimodal Generation',      path: '/expert/multimodal-generation',  port: 8059, icon: 'pi-sparkles',         description: 'Generate and transform content across text, image, and audio modalities.' },
      { num: '20', name: 'Production RAG (Redis)',      path: '/expert/production-rag',         port: 8060, icon: 'pi-server',           description: 'Production-grade RAG system with Redis vector store and caching.' }
    ]
  }
]
</script>

<style scoped>
/* ── Hero ──────────────────────────────────────────────────────────────────── */
.hero {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 60%, #1e1b4b 100%);
  color: #f8fafc;
  border-radius: 1rem;
  padding: 3rem 2rem;
  text-align: center;
  margin-bottom: 2.5rem;
}

.hero-inner {
  max-width: 720px;
  margin: 0 auto;
}

.hero-emoji {
  font-size: 4rem;
  margin-bottom: 0.75rem;
  display: block;
}

.hero-title {
  font-size: clamp(1.6rem, 4vw, 2.4rem);
  font-weight: 800;
  margin: 0 0 1rem;
  letter-spacing: -0.03em;
}

.hero-subtitle {
  font-size: 1.05rem;
  color: #cbd5e1;
  line-height: 1.7;
  margin: 0 0 2rem;
}

.hero-stats {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.hero-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-stat-number {
  font-size: 2rem;
  font-weight: 800;
  color: #38bdf8;
  line-height: 1;
}

.hero-stat-label {
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: #94a3b8;
  margin-top: 0.2rem;
}

.hero-stat-divider {
  width: 1px;
  height: 40px;
  background: #334155;
}

/* ── Tier section ───────────────────────────────────────────────────────────── */
.tier-section {
  margin-bottom: 3rem;
}

.tier-header {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1.25rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid var(--p-surface-200, #e2e8f0);
}

.tier-badge {
  font-size: 1.8rem;
  width: 2.8rem;
  height: 2.8rem;
  border-radius: 0.6rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.tier-header-text {
  flex: 1;
}

.tier-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 0.25rem;
}

.tier-subtitle {
  color: var(--p-text-muted-color, #64748b);
  margin: 0;
  font-size: 0.92rem;
}

.tier-count-tag {
  flex-shrink: 0;
  margin-top: 0.25rem;
}

/* ── Apps grid ──────────────────────────────────────────────────────────────── */
.apps-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 1rem;
}

.app-card {
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.app-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.app-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem 0.5rem 0 0;
}

.app-card-number {
  font-size: 0.75rem;
  font-weight: 700;
  color: #64748b;
  letter-spacing: 0.05em;
}

.app-card-icon {
  font-size: 1.25rem;
}

.app-card-desc {
  font-size: 0.85rem;
  color: var(--p-text-muted-color, #64748b);
  line-height: 1.5;
  margin: 0 0 0.5rem;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.app-card-meta {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.app-card-port {
  font-size: 0.75rem;
  color: #94a3b8;
  display: flex;
  align-items: center;
  gap: 0.3rem;
}

.app-card-port .pi {
  font-size: 0.7rem;
}
</style>
