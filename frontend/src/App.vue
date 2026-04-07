<template>
  <div class="app-shell">
    <Menubar :model="menuItems" class="app-menubar">
      <template #start>
        <RouterLink to="/" class="app-brand">
          <span class="app-brand-emoji">🤗</span>
          <span class="app-brand-name">HF Transformers</span>
        </RouterLink>
      </template>
      <template #end>
        <div class="menubar-end">
          <Tag value="60 Apps" severity="info" />
        </div>
      </template>
    </Menubar>

    <main class="app-main">
      <RouterView />
    </main>

    <Toast position="bottom-right" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import Menubar from 'primevue/menubar'
import Tag from 'primevue/tag'
import Toast from 'primevue/toast'

const router = useRouter()

const menuItems = ref([
  {
    label: 'Home',
    icon: 'pi pi-home',
    command: () => router.push('/')
  },
  {
    label: 'Beginner',
    icon: 'pi pi-star',
    items: [
      { label: 'Sentiment Analysis',       icon: 'pi pi-heart',       command: () => router.push('/beginner/sentiment-analysis') },
      { label: 'Named Entity Recognition', icon: 'pi pi-tag',         command: () => router.push('/beginner/ner') },
      { label: 'Question Answering',       icon: 'pi pi-question',    command: () => router.push('/beginner/question-answering') },
      { label: 'Text Generation',          icon: 'pi pi-pencil',      command: () => router.push('/beginner/text-generation') },
      { label: 'Text Summarization',       icon: 'pi pi-align-left',  command: () => router.push('/beginner/text-summarization') },
      { label: 'Translation',              icon: 'pi pi-globe',       command: () => router.push('/beginner/translation') },
      { label: 'Fill Mask',                icon: 'pi pi-filter',      command: () => router.push('/beginner/fill-mask') },
      { label: 'Zero-Shot Classification', icon: 'pi pi-sliders-h',   command: () => router.push('/beginner/zero-shot') },
      { label: 'Feature Extraction',       icon: 'pi pi-chart-bar',   command: () => router.push('/beginner/feature-extraction') },
      { label: 'Token Classification',     icon: 'pi pi-list',        command: () => router.push('/beginner/token-classification') },
      { separator: true },
      { label: 'Text2Text Generation',     icon: 'pi pi-arrows-h',    command: () => router.push('/beginner/text2text') },
      { label: 'Language Detection',       icon: 'pi pi-map',         command: () => router.push('/beginner/language-detection') },
      { label: 'Sentence Similarity',      icon: 'pi pi-link',        command: () => router.push('/beginner/sentence-similarity') },
      { label: 'Image Classification',     icon: 'pi pi-image',       command: () => router.push('/beginner/image-classification') },
      { label: 'Object Detection',         icon: 'pi pi-search',      command: () => router.push('/beginner/object-detection') },
      { label: 'Image Segmentation',       icon: 'pi pi-th-large',    command: () => router.push('/beginner/image-segmentation') },
      { label: 'Visual Question Answering',icon: 'pi pi-eye',         command: () => router.push('/beginner/vqa') },
      { label: 'Document QA',              icon: 'pi pi-file',        command: () => router.push('/beginner/document-qa') },
      { label: 'Table QA',                 icon: 'pi pi-table',       command: () => router.push('/beginner/table-qa') },
      { label: 'Conversational AI',        icon: 'pi pi-comments',    command: () => router.push('/beginner/conversational-ai') }
    ]
  },
  {
    label: 'Advanced',
    icon: 'pi pi-star-fill',
    items: [
      { label: 'Custom NER Training',        icon: 'pi pi-cog',         command: () => router.push('/advanced/custom-ner') },
      { label: 'Semantic Search',            icon: 'pi pi-search-plus', command: () => router.push('/advanced/semantic-search') },
      { label: 'Code Generation',            icon: 'pi pi-code',        command: () => router.push('/advanced/code-generation') },
      { label: 'Multi-Label Classification', icon: 'pi pi-tags',        command: () => router.push('/advanced/multi-label') },
      { label: 'Text Ranking',               icon: 'pi pi-sort-amount-down', command: () => router.push('/advanced/text-ranking') },
      { label: 'Speech Recognition',         icon: 'pi pi-microphone',  command: () => router.push('/advanced/speech-recognition') },
      { label: 'Text to Speech',             icon: 'pi pi-volume-up',   command: () => router.push('/advanced/text-to-speech') },
      { label: 'Image Captioning',           icon: 'pi pi-camera',      command: () => router.push('/advanced/image-captioning') },
      { label: 'Video Classification',       icon: 'pi pi-video',       command: () => router.push('/advanced/video-classification') },
      { label: 'Depth Estimation',           icon: 'pi pi-eye',         command: () => router.push('/advanced/depth-estimation') },
      { separator: true },
      { label: 'Table Extraction',           icon: 'pi pi-table',       command: () => router.push('/advanced/table-extraction') },
      { label: 'Cross-Lingual Transfer',     icon: 'pi pi-globe',       command: () => router.push('/advanced/cross-lingual') },
      { label: 'Abstractive Summarization',  icon: 'pi pi-align-center',command: () => router.push('/advanced/abstractive-summarization') },
      { label: 'Extractive Summarization',   icon: 'pi pi-align-left',  command: () => router.push('/advanced/extractive-summarization') },
      { label: 'Multilingual QA',            icon: 'pi pi-question',    command: () => router.push('/advanced/multilingual-qa') },
      { label: 'Document Embedding',         icon: 'pi pi-file',        command: () => router.push('/advanced/document-embedding') },
      { label: 'Image Similarity',           icon: 'pi pi-images',      command: () => router.push('/advanced/image-similarity') },
      { label: 'Audio Classification',       icon: 'pi pi-headphones',  command: () => router.push('/advanced/audio-classification') },
      { label: 'Pose Estimation',            icon: 'pi pi-user',        command: () => router.push('/advanced/pose-estimation') },
      { label: 'Multimodal Classification',  icon: 'pi pi-th-large',    command: () => router.push('/advanced/multimodal') }
    ]
  },
  {
    label: 'Expert',
    icon: 'pi pi-bolt',
    items: [
      { label: 'RAG Pipeline',              icon: 'pi pi-database',    command: () => router.push('/expert/rag-pipeline') },
      { label: 'PEFT/LoRA Fine-tuning',     icon: 'pi pi-wrench',      command: () => router.push('/expert/peft-lora') },
      { label: 'Knowledge Distillation',    icon: 'pi pi-graduation-cap', command: () => router.push('/expert/knowledge-distillation') },
      { label: 'Quantization',              icon: 'pi pi-compress',    command: () => router.push('/expert/quantization') },
      { label: 'RLHF Pipeline',             icon: 'pi pi-chart-line',  command: () => router.push('/expert/rlhf') },
      { label: 'Multi-Agent LLM',           icon: 'pi pi-sitemap',     command: () => router.push('/expert/multi-agent') },
      { label: 'Distributed Training',      icon: 'pi pi-server',      command: () => router.push('/expert/distributed-training') },
      { label: 'Model Serving (Triton)',     icon: 'pi pi-cloud',       command: () => router.push('/expert/triton-serving') },
      { label: 'Document Understanding',    icon: 'pi pi-file-pdf',    command: () => router.push('/expert/layoutlm') },
      { label: 'Code Intelligence',         icon: 'pi pi-code',        command: () => router.push('/expert/code-intelligence') },
      { separator: true },
      { label: 'Medical NER',               icon: 'pi pi-heart-fill',  command: () => router.push('/expert/medical-ner') },
      { label: 'Text to Image',             icon: 'pi pi-image',       command: () => router.push('/expert/text-to-image') },
      { label: 'Video Understanding',       icon: 'pi pi-video',       command: () => router.push('/expert/video-understanding') },
      { label: 'Speaker Diarization',       icon: 'pi pi-users',       command: () => router.push('/expert/speaker-diarization') },
      { label: 'Protein Structure',         icon: 'pi pi-share-alt',   command: () => router.push('/expert/protein-structure') },
      { label: 'Time Series Forecasting',   icon: 'pi pi-chart-line',  command: () => router.push('/expert/time-series') },
      { label: 'Custom Model Architecture', icon: 'pi pi-cog',         command: () => router.push('/expert/custom-model') },
      { label: 'ML Pipeline (MLflow)',      icon: 'pi pi-arrows-v',    command: () => router.push('/expert/mlflow-pipeline') },
      { label: 'Multimodal Generation',     icon: 'pi pi-sparkles',    command: () => router.push('/expert/multimodal-generation') },
      { label: 'Production RAG (Redis)',    icon: 'pi pi-server',      command: () => router.push('/expert/production-rag') }
    ]
  }
])
</script>

<style>
* {
  box-sizing: border-box;
}

body {
  margin: 0;
  padding: 0;
  font-family: var(--p-font-family, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif);
  background-color: var(--p-surface-50, #f8fafc);
  color: var(--p-text-color, #1e293b);
}

.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-menubar {
  position: sticky;
  top: 0;
  z-index: 100;
  border-radius: 0 !important;
  border-left: none !important;
  border-right: none !important;
}

.app-brand {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
  color: inherit;
  padding-right: 1rem;
}

.app-brand-emoji {
  font-size: 1.6rem;
  line-height: 1;
}

.app-brand-name {
  font-weight: 700;
  font-size: 1.05rem;
  white-space: nowrap;
}

.menubar-end {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding-left: 0.5rem;
}

.app-main {
  flex: 1;
  padding: 1.5rem;
  max-width: 1400px;
  width: 100%;
  margin: 0 auto;
}

@media (max-width: 640px) {
  .app-brand-name {
    display: none;
  }

  .app-main {
    padding: 1rem 0.75rem;
  }
}
</style>
