<template>
  <AppView
    title="Medical NER"
    description="Extract medical entities and relations from clinical text with BioBERT."
    :api-port="8051"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
