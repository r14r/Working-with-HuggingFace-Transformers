<template>
  <AppView
    title="Fill Mask"
    description="Predict missing words in masked sentences using BERT-style models."
    :api-port="8007"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
