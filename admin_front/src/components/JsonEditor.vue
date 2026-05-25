<template>
  <div class="json-editor-wrapper">
    <codemirror
      v-model="localValue"
      :extensions="extensions"
      :style="{ height: height + 'px' }"
      :disabled="readonly"
      @change="onChange"
    />
    <div v-if="error" class="json-error">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { Codemirror } from 'vue-codemirror'
import { json } from '@codemirror/lang-json'
import { oneDark } from '@codemirror/theme-one-dark'

const props = defineProps({
  modelValue: { type: String, default: '{}' },
  height: { type: Number, default: 200 },
  readonly: { type: Boolean, default: false }
})

const emit = defineEmits(['update:modelValue', 'validate'])

const error = ref('')
const localValue = ref(props.modelValue)

const extensions = computed(() => [json(), oneDark])

watch(() => props.modelValue, (val) => {
  localValue.value = val
  validate(val)
})

const validate = (val) => {
  try {
    JSON.parse(val)
    error.value = ''
    emit('validate', { valid: true, error: null })
  } catch (e) {
    error.value = `JSON解析错误: ${e.message}`
    emit('validate', { valid: false, error: e.message })
  }
}

const onChange = (val) => {
  emit('update:modelValue', val)
  validate(val)
}
</script>

<style scoped>
.json-editor-wrapper {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
}
.json-editor-wrapper :deep(.cm-editor) {
  font-size: 13px;
}
.json-editor-wrapper :deep(.cm-editor.cm-focused) {
  outline: none;
}
.json-error {
  color: #f56c6c;
  font-size: 12px;
  padding: 4px 8px;
  background: #fef0f0;
  border-top: 1px solid #fde2e2;
}
</style>
