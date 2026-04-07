<template>
  <AppView
    title="Text to Image"
    description="Generate photorealistic images from text prompts with diffusion models."
    :api-port="8052"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
