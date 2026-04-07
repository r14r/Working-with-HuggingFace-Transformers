<template>
  <AppView
    title="Knowledge Distillation"
    description="Train compact student models by distilling knowledge from large teachers."
    :api-port="8043"
  />
</template>

<script setup>
import AppView from '../AppView.vue'
</script>
