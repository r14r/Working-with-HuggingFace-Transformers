<template>
  <AppView
    title="Image Segmentation"
    description="Segment images into semantic pixel regions with transformer models."
    :api-port="8016"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
