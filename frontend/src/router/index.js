import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue')
    },

    // ── Beginner (ports 8001-8020) ───────────────────────────────────────────
    { path: '/beginner/sentiment-analysis',  name: 'sentiment-analysis',  component: () => import('../views/beginner/SentimentAnalysisView.vue') },
    { path: '/beginner/ner',                 name: 'ner',                 component: () => import('../views/beginner/NamedEntityRecognitionView.vue') },
    { path: '/beginner/question-answering',  name: 'question-answering',  component: () => import('../views/beginner/QuestionAnsweringView.vue') },
    { path: '/beginner/text-generation',     name: 'text-generation',     component: () => import('../views/beginner/TextGenerationView.vue') },
    { path: '/beginner/text-summarization',  name: 'text-summarization',  component: () => import('../views/beginner/TextSummarizationView.vue') },
    { path: '/beginner/translation',         name: 'translation',         component: () => import('../views/beginner/TranslationView.vue') },
    { path: '/beginner/fill-mask',           name: 'fill-mask',           component: () => import('../views/beginner/FillMaskView.vue') },
    { path: '/beginner/zero-shot',           name: 'zero-shot',           component: () => import('../views/beginner/ZeroShotClassificationView.vue') },
    { path: '/beginner/feature-extraction',  name: 'feature-extraction',  component: () => import('../views/beginner/FeatureExtractionView.vue') },
    { path: '/beginner/token-classification',name: 'token-classification',component: () => import('../views/beginner/TokenClassificationView.vue') },
    { path: '/beginner/text2text',           name: 'text2text',           component: () => import('../views/beginner/Text2textGenerationView.vue') },
    { path: '/beginner/language-detection',  name: 'language-detection',  component: () => import('../views/beginner/LanguageDetectionView.vue') },
    { path: '/beginner/sentence-similarity', name: 'sentence-similarity', component: () => import('../views/beginner/SentenceSimilarityView.vue') },
    { path: '/beginner/image-classification',name: 'image-classification',component: () => import('../views/beginner/ImageClassificationView.vue') },
    { path: '/beginner/object-detection',    name: 'object-detection',    component: () => import('../views/beginner/ObjectDetectionView.vue') },
    { path: '/beginner/image-segmentation',  name: 'image-segmentation',  component: () => import('../views/beginner/ImageSegmentationView.vue') },
    { path: '/beginner/vqa',                 name: 'vqa',                 component: () => import('../views/beginner/VisualQuestionAnsweringView.vue') },
    { path: '/beginner/document-qa',         name: 'document-qa',         component: () => import('../views/beginner/DocumentQaView.vue') },
    { path: '/beginner/table-qa',            name: 'table-qa',            component: () => import('../views/beginner/TableQaView.vue') },
    { path: '/beginner/conversational-ai',   name: 'conversational-ai',   component: () => import('../views/beginner/ConversationalAiView.vue') },

    // ── Advanced (ports 8021-8040) ───────────────────────────────────────────
    { path: '/advanced/custom-ner',                name: 'custom-ner',                component: () => import('../views/advanced/CustomNerTrainingView.vue') },
    { path: '/advanced/semantic-search',           name: 'semantic-search',           component: () => import('../views/advanced/SemanticSearchView.vue') },
    { path: '/advanced/code-generation',           name: 'code-generation',           component: () => import('../views/advanced/CodeGenerationView.vue') },
    { path: '/advanced/multi-label',               name: 'multi-label',               component: () => import('../views/advanced/MultiLabelClassificationView.vue') },
    { path: '/advanced/text-ranking',              name: 'text-ranking',              component: () => import('../views/advanced/TextRankingView.vue') },
    { path: '/advanced/speech-recognition',        name: 'speech-recognition',        component: () => import('../views/advanced/SpeechRecognitionView.vue') },
    { path: '/advanced/text-to-speech',            name: 'text-to-speech',            component: () => import('../views/advanced/TextToSpeechView.vue') },
    { path: '/advanced/image-captioning',          name: 'image-captioning',          component: () => import('../views/advanced/ImageCaptioningView.vue') },
    { path: '/advanced/video-classification',      name: 'video-classification',      component: () => import('../views/advanced/VideoClassificationView.vue') },
    { path: '/advanced/depth-estimation',          name: 'depth-estimation',          component: () => import('../views/advanced/DepthEstimationView.vue') },
    { path: '/advanced/table-extraction',          name: 'table-extraction',          component: () => import('../views/advanced/TableExtractionView.vue') },
    { path: '/advanced/cross-lingual',             name: 'cross-lingual',             component: () => import('../views/advanced/CrossLingualTransferView.vue') },
    { path: '/advanced/abstractive-summarization', name: 'abstractive-summarization', component: () => import('../views/advanced/AbstractiveSummarizationView.vue') },
    { path: '/advanced/extractive-summarization',  name: 'extractive-summarization',  component: () => import('../views/advanced/ExtractiveSummarizationView.vue') },
    { path: '/advanced/multilingual-qa',           name: 'multilingual-qa',           component: () => import('../views/advanced/MultilingualQaView.vue') },
    { path: '/advanced/document-embedding',        name: 'document-embedding',        component: () => import('../views/advanced/DocumentEmbeddingView.vue') },
    { path: '/advanced/image-similarity',          name: 'image-similarity',          component: () => import('../views/advanced/ImageSimilarityView.vue') },
    { path: '/advanced/audio-classification',      name: 'audio-classification',      component: () => import('../views/advanced/AudioClassificationView.vue') },
    { path: '/advanced/pose-estimation',           name: 'pose-estimation',           component: () => import('../views/advanced/PoseEstimationView.vue') },
    { path: '/advanced/multimodal',                name: 'multimodal',                component: () => import('../views/advanced/MultimodalClassificationView.vue') },

    // ── Expert (ports 8041-8060) ─────────────────────────────────────────────
    { path: '/expert/rag-pipeline',             name: 'rag-pipeline',             component: () => import('../views/expert/RagPipelineView.vue') },
    { path: '/expert/peft-lora',                name: 'peft-lora',                component: () => import('../views/expert/PeftLoraFinetuningView.vue') },
    { path: '/expert/knowledge-distillation',   name: 'knowledge-distillation',   component: () => import('../views/expert/KnowledgeDistillationView.vue') },
    { path: '/expert/quantization',             name: 'quantization',             component: () => import('../views/expert/QuantizationView.vue') },
    { path: '/expert/rlhf',                     name: 'rlhf',                     component: () => import('../views/expert/RlhfPipelineView.vue') },
    { path: '/expert/multi-agent',              name: 'multi-agent',              component: () => import('../views/expert/MultiAgentLlmView.vue') },
    { path: '/expert/distributed-training',     name: 'distributed-training',     component: () => import('../views/expert/DistributedTrainingView.vue') },
    { path: '/expert/triton-serving',           name: 'triton-serving',           component: () => import('../views/expert/ModelServingTritonView.vue') },
    { path: '/expert/layoutlm',                 name: 'layoutlm',                 component: () => import('../views/expert/DocumentUnderstandingLayoutlmView.vue') },
    { path: '/expert/code-intelligence',        name: 'code-intelligence',        component: () => import('../views/expert/CodeIntelligenceView.vue') },
    { path: '/expert/medical-ner',              name: 'medical-ner',              component: () => import('../views/expert/MedicalNerView.vue') },
    { path: '/expert/text-to-image',            name: 'text-to-image',            component: () => import('../views/expert/TextToImageView.vue') },
    { path: '/expert/video-understanding',      name: 'video-understanding',      component: () => import('../views/expert/VideoUnderstandingView.vue') },
    { path: '/expert/speaker-diarization',      name: 'speaker-diarization',      component: () => import('../views/expert/SpeakerDiarizationView.vue') },
    { path: '/expert/protein-structure',        name: 'protein-structure',        component: () => import('../views/expert/ProteinStructureView.vue') },
    { path: '/expert/time-series',              name: 'time-series',              component: () => import('../views/expert/TimeSeriesForecastingView.vue') },
    { path: '/expert/custom-model',             name: 'custom-model',             component: () => import('../views/expert/CustomModelArchitectureView.vue') },
    { path: '/expert/mlflow-pipeline',          name: 'mlflow-pipeline',          component: () => import('../views/expert/MlPipelineMlflowView.vue') },
    { path: '/expert/multimodal-generation',    name: 'multimodal-generation',    component: () => import('../views/expert/MultimodalGenerationView.vue') },
    { path: '/expert/production-rag',           name: 'production-rag',           component: () => import('../views/expert/ProductionRagRedisView.vue') },

    // Catch-all
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ]
})

export default router
