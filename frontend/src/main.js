import { createApp } from 'vue'

// Self-hosted fonts (no request to Google when the page loads)
import '@fontsource/playfair-display/400.css'
import '@fontsource/playfair-display/400-italic.css'
import '@fontsource/crimson-pro/300.css'
import '@fontsource/crimson-pro/400.css'
import '@fontsource/crimson-pro/500.css'
import '@fontsource/dm-mono/400.css'

import './styles/base.css'
import App from './App.vue'

createApp(App).mount('#app')
