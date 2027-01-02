import { defineConfig } from 'vite';

export default defineConfig({
  root: '.',
  publicDir: 'public',
  build: {
    outDir: 'dist',
    target: 'es2022',
    minify: 'esbuild',
    rollupOptions: {
      input: 'index.html',
      output: {
        format: 'es',
        entryFileNames: '[name]-[hash].js',
        chunkFileNames: '[name]-[hash].js',
        assetFileNames: '[name]-[hash].[ext]'
      }
    }
  },
  server: { port: 3000, host: true },
  define: { 'import.meta.env.PROD': JSON.stringify(process.env.NODE_ENV === 'production') }
});