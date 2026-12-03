import nextCoreWebVitals from 'eslint-config-next/core-web-vitals';

const config = [
  ...nextCoreWebVitals,
  {
    ignores: ['.next/**', 'node_modules/**', 'public/**', 'scripts/**', 'tests/**', 'docs/**'],
    rules: {
      'react/no-unescaped-entities': 'off',
      // Existing client hydration flows intentionally restore browser state in effects.
      'react-hooks/set-state-in-effect': 'off',
    },
  },
];

export default config;
