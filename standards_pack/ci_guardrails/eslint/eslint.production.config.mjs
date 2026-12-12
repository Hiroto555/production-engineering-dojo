import tseslint from "typescript-eslint";

// 導入先のリポジトリの最上位から --config で読み込みます。
export default [
  {
    files: ["src/**/*.{ts,tsx,mts,cts}"],
    languageOptions: {
      parser: tseslint.parser,
      parserOptions: {
        projectService: true,
        tsconfigRootDir: process.cwd(),
      },
    },
    plugins: { "@typescript-eslint": tseslint.plugin },
    rules: {
      "@typescript-eslint/no-misused-promises": ["error", { checksConditionals: true }],
      "@typescript-eslint/no-floating-promises": ["error", { ignoreVoid: false }],
      "@typescript-eslint/await-thenable": "error",
    },
  },
];
