<template>
  <div class="markdown-viewer" :class="{ 'dark-mode': darkMode }" :style="readerStyles">
    <div v-html="sanitizedHtml" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'

const props = defineProps({
  content: { type: String, default: '' },
  fontSize: { type: Number, default: 16 },
  lineHeight: { type: Number, default: 1.8 },
  darkMode: { type: Boolean, default: false }
})

marked.setOptions({
  breaks: true,
  gfm: true,
  highlight: function (code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  }
})

const readerStyles = computed(() => ({
  fontSize: props.fontSize + 'px',
  lineHeight: props.lineHeight
}))

const sanitizedHtml = computed(() => {
  if (!props.content) return ''
  const html = marked.parse(props.content)
  return DOMPurify.sanitize(html)
})
</script>

<style scoped>
.markdown-viewer {
  padding: 20px;
  background: #fff;
  color: #333;
  border-radius: 8px;
  min-height: 400px;
  transition: background 0.3s, color 0.3s;
}
.markdown-viewer.dark-mode {
  background: #1a1a2e;
  color: #e0e0e0;
}
.markdown-viewer :deep(h1) { font-size: 1.8em; border-bottom: 2px solid #eee; padding-bottom: 8px; }
.markdown-viewer :deep(h2) { font-size: 1.5em; border-bottom: 1px solid #eee; padding-bottom: 6px; }
.markdown-viewer :deep(h3) { font-size: 1.3em; }
.markdown-viewer :deep(p) { margin: 12px 0; }
.markdown-viewer :deep(img) { max-width: 100%; border-radius: 4px; }
.markdown-viewer :deep(blockquote) { border-left: 4px solid #409eff; padding: 8px 16px; margin: 12px 0; background: #f5f7fa; }
.markdown-viewer :deep(code) { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-family: monospace; }
.markdown-viewer :deep(pre) { background: #f5f7fa; padding: 16px; border-radius: 6px; overflow-x: auto; }
.markdown-viewer :deep(pre code) { background: none; padding: 0; }
.markdown-viewer :deep(table) { border-collapse: collapse; width: 100%; margin: 12px 0; }
.markdown-viewer :deep(th), .markdown-viewer :deep(td) { border: 1px solid #ddd; padding: 8px 12px; text-align: left; }
.markdown-viewer :deep(th) { background: #f5f7fa; font-weight: 600; }
.dark-mode :deep(h1), .dark-mode :deep(h2) { border-color: #333; }
.dark-mode :deep(blockquote) { background: #16213e; border-color: #409eff; }
.dark-mode :deep(code) { background: #333; color: #e0e0e0; }
.dark-mode :deep(pre) { background: #16213e; }
.dark-mode :deep(th) { background: #16213e; }
.dark-mode :deep(td) { border-color: #333; }
</style>
