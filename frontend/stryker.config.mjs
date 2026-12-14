const config = {
  packageManager: "npm",
  testRunner: "vitest",
  coverageAnalysis: "perTest",
  mutate: ["src/services/relationshipApi.ts"],
  reporters: ["clear-text", "json"],
  jsonReporter: {
    fileName: "reports/mutation/mutation.json",
  },
  thresholds: {
    high: 100,
    low: 100,
    break: 100,
  },
  vitest: {
    configFile: "vitest.config.mts",
  },
};

export default config;
