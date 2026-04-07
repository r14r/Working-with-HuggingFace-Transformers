<template>
  <AppView
    title="Zero-Shot Classification"
    description="Classify text into custom categories without any fine-tuning required."
    :api-port="8008"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
