<script setup>
import SchedulerApp from './components/SchedulerApp.vue'
</script>

<template>
  <div class="app-container">
    <SchedulerApp />
  </div>
</template>

<style>
/* Global styles for full-width layout */
html, body {
  margin: 0 !important;
  padding: 0 !important;
  background: white !important;
  width: 100% !important;
  overflow-x: auto !important;
}

#app {
  margin: 0 !important;
  padding: 0 !important;
  background: white !important;
  width: 100vw !important;
  min-height: 100vh !important;
}

.app-container {
  width: 100vw !important;
  margin: 0 !important;
  padding: 0 !important;
  background: white !important;
  min-height: 100vh !important;
  position: relative !important;
}
</style>
