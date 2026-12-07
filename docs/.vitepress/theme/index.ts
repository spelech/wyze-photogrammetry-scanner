import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import DownloadCatalog from './components/DownloadCatalog.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('DownloadCatalog', DownloadCatalog)
  }
} satisfies Theme
