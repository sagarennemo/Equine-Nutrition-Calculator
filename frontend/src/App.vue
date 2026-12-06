<script setup>
import AppHeader from './components/AppHeader.vue'
import IntroView from './components/IntroView.vue'
import HayStep from './components/HayStep.vue'
import HorseStep from './components/HorseStep.vue'
import ResultStep from './components/ResultStep.vue'
import AboutView from './components/AboutView.vue'
import { state } from './state'
</script>

<template>
  <AppHeader />
  <main id="main">
    <IntroView v-if="state.view === 'intro'" />
    <HayStep v-else-if="state.view === 'hay'" />
    <HorseStep v-else-if="state.view === 'horse'" />
    <ResultStep v-else-if="state.view === 'result'" />
    <AboutView v-else-if="state.view === 'about'" />
  </main>
</template>
