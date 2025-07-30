// frontend/.eslintrc.js
module.exports = {
    root: true,
    env: {
        node: true,
    },
    extends: [
        'plugin:vue/vue3-essential',
        'eslint:recommended',
    ],
    parserOptions: {
        requireConfigFile: false,  // ✅ ADD THIS LINE
    },
    rules: {
        'vue/multi-word-component-names': 'off'
    },
    globals: {
    defineEmits: 'readonly',
    defineProps: 'readonly',
    defineExpose: 'readonly',
    withDefaults: 'readonly'
}
}

