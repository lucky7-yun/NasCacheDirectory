module.exports = [
  {
    files: ['**/*.{js,ts,vue}'],
    languageOptions: {
      parser: require('vue-eslint-parser'),
      parserOptions: {
        parser: require('@typescript-eslint/parser'),
        ecmaVersion: 'latest',
        sourceType: 'module',
        extraFileExtensions: ['.vue'],
      },
      globals: {
        window: 'readonly',
        document: 'readonly',
      },
    },
    ignores: ['dist/**', 'node_modules/**'],
    rules: {},
  },
];
