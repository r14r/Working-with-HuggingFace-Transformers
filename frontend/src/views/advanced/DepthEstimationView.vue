<template>
  <AppView
    title="Depth Estimation"
    description="Estimate depth maps from single monocular images."
    :api-port="8030"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
