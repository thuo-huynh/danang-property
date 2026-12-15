import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// base './' so the site works under https://<user>.github.io/danang-property/
export default defineConfig({ base: './', plugins: [react()] });
