<template>
  <AppView
    title="Speaker Diarization"
    description="Identify and segment speech by speaker in multi-speaker audio."
    :api-port="8054"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
