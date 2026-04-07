<template>
  <AppView
    title="Protein Structure"
    description="Predict 3D protein structures from amino acid sequences with ESMFold."
    :api-port="8055"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
