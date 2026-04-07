<template>
  <AppView
    title="Question Answering"
    description="Answer questions based on a given context passage using BERT-style models."
    :api-port="8003"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
