import hooks from 'eslint-plugin-react-hooks'
import tseslint from 'typescript-eslint'

const ban = (selector, message) => ({ selector, message })
const adapter = ban('ImportDeclaration[source.value=/(^|\\/)(mock|live)(\\.[jt]sx?)?$/], ExportNamedDeclaration[source.value=/(^|\\/)(mock|live)(\\.[jt]sx?)?$/], ExportAllDeclaration[source.value=/(^|\\/)(mock|live)(\\.[jt]sx?)?$/]', 'Screens import a domain from generated/domains.')
const dynamic = ban('ImportExpression', 'No dynamic import: the bans read static imports.')
const glob = ban("MemberExpression[property.name=/^glob/][object.type='MetaProperty']", 'No import.meta.glob.')
const query = ban('ImportDeclaration[source.value=/\\?/]', 'No ?raw or ?url import.')
const json = ban('ImportDeclaration[source.value=/\\.json/]', 'Only mock.ts loads JSON, from generated/.')
const jsonAnchored = ban('ImportDeclaration[source.value=/\\.json/]:not([source.value=/^\\.\\.\\/\\.\\.\\/generated\\/[\\w-]+\\.json$/])', 'Mock data is written by the model step.')
const reexport = ban('ExportNamedDeclaration[source.value=/\\.json/], ExportAllDeclaration[source.value=/\\.json/]', 'Mock data is written by the model step.')
const skip = ban('MemberExpression[property.name=/^(skip|fixme|only|fail)$/], MemberExpression[property.value=/^(skip|fixme|only|fail)$/]', 'A gate is never passed by skipping a test.')
const type = ban("TSInterfaceDeclaration[id.name!='Port'], TSTypeAliasDeclaration", 'Domain types come from generated/types.')
const built = ban("ExportNamedDeclaration > VariableDeclaration > VariableDeclarator:not([init.callee.callee.name='adapter'][init.callee.typeArguments.params.0.typeName.name='Port'])", 'Write `adapter<Port>()({ ... })`.')
const raw = ban("MemberExpression[property.name='fetch']", 'HTTP goes through src/http.ts.')
const everywhere = [adapter, dynamic, glob, query, reexport, skip, raw]

export default tseslint.config(
  { ignores: ['dist', 'src/generated', 'test-results', 'playwright-report', '*.config.js'] },
  ...tseslint.configs.recommendedTypeChecked,
  { languageOptions: { parserOptions: { projectService: true } } },
  hooks.configs.flat.recommended,
  {
    rules: {
      'no-restricted-syntax': ['error', ...everywhere, json],
      'no-restricted-globals': ['error', 'fetch', 'XMLHttpRequest'],
      '@typescript-eslint/method-signature-style': ['error', 'property'],
      '@typescript-eslint/ban-ts-comment': ['error', { 'ts-expect-error': true, 'ts-ignore': true, 'ts-nocheck': true }],
    },
  },
  { files: ['src/domains/*/*.ts'], rules: { 'no-restricted-syntax': ['error', ...everywhere, json, type] } },
  { files: ['src/domains/*/live.ts'], rules: { 'no-restricted-syntax': ['error', ...everywhere, json, type, built] } },
  { files: ['src/domains/*/mock.ts'], rules: { 'no-restricted-syntax': ['error', ...everywhere, jsonAnchored, type, built] } },
  { files: ['src/http.ts'], rules: { 'no-restricted-globals': 'off' } },
)
