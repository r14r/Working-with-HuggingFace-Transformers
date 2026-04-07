<template>
  <AppView
    title="Text Summarization"
    description="Condense long documents into concise summaries using seq2seq models."
    :api-port="8005"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
