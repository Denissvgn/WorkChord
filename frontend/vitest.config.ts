import { configDefaults, defineConfig } from 'vitest/config'

// Agents and reviewers that share a machine cap the worker count with WORKCHORD_TEST_WORKERS
// (docs/local-development.md). Unset, vitest sizes the pool to the machine as usual.
const workerCap = Number.parseInt(process.env.WORKCHORD_TEST_WORKERS ?? '', 10)

export default defineConfig({
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    include: ['src/**/*.test.{ts,tsx}'],
    // These navigation check files use Node's built-in test runner; npm run test:navigation runs them.
    exclude: [...configDefaults.exclude, 'src/navigation/*.check.test.ts'],
    // The slowest files take 5 to 12 seconds on an idle machine and several times that when
    // other suites compete for the cores; a timeout only needs to catch a test that hangs.
    testTimeout: 15_000,
    hookTimeout: 15_000,
    ...(workerCap > 0 ? { maxWorkers: workerCap } : {}),
    clearMocks: true,
    restoreMocks: true,
    unstubEnvs: true,
    unstubGlobals: true,
  },
})
