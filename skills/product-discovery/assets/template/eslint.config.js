import hooks from 'eslint-plugin-react-hooks'
import tseslint from 'typescript-eslint'

const ban = (selector, message) => ({ selector, message })
// Every extension a bundler or `tsc` could load.
const ext = '{ts,tsx,mts,cts,js,jsx,mjs,cjs}'
// Any import, re-export or export-all whose specifier matches.
const from = (pattern) => ['ImportDeclaration', 'ExportNamedDeclaration', 'ExportAllDeclaration']
  .map((node) => `${node}[source.value=/${pattern}/]`).join(', ')
const adapter = ban(from('(^|\\/)(mock|live)(\\.[cm]?[jt]sx?)?(\\/index(\\.[cm]?[jt]sx?)?)?\\/?$'), 'Screens import a domain from generated/domains.')
const alias = ban(from('^#'), 'No # import alias: the bans read paths.')
const dynamic = ban('ImportExpression', 'No dynamic import: the bans read static imports.')
const glob = ban("MemberExpression[property.name=/^glob/][object.type='MetaProperty']", 'No import.meta.glob.')
const query = ban('ImportDeclaration[source.value=/\\?/]', 'No ?raw or ?url import.')
const json = ban('ImportDeclaration[source.value=/\\.json/]', 'Only mock.ts loads JSON, from generated/.')
const jsonAnchored = ban('ImportDeclaration[source.value=/\\.json/]:not([source.value=/^\\.\\.\\/\\.\\.\\/generated\\/[\\w-]+\\.json$/])', 'Mock data is written by the model step.')
const reexport = ban('ExportNamedDeclaration[source.value=/\\.json/], ExportAllDeclaration[source.value=/\\.json/]', 'Mock data is written by the model step.')
const skip = ban('MemberExpression[property.name=/^(skip|fixme|only|fail)$/], MemberExpression[property.value=/^(skip|fixme|only|fail)$/]', 'A gate is never passed by skipping a test.')
const type = ban("TSInterfaceDeclaration[id.name!='Port'], TSTypeAliasDeclaration", 'Domain types come from generated/types.')
// An adapter file exports only `const x = adapter<Port>()(…)`, with the template's `adapter`,
// which is `up` folders above it: any other depth names a hand-written module.
const built = (up) => [
  "ExportNamedDeclaration > VariableDeclaration > VariableDeclarator:not([init.callee.callee.name='adapter'][init.callee.typeArguments.params.0.typeName.name='Port'])",
  ":matches(ExportNamedDeclaration:not([declaration.type='VariableDeclaration']), ExportDefaultDeclaration, ExportAllDeclaration, TSExportAssignment)",
  `Program:not(:has(ImportDeclaration[source.value=/^(\\.\\.\\/){${up}}adapter$/] > ImportSpecifier[imported.name='adapter'][local.name='adapter'])) > ExportNamedDeclaration`,
].map((selector) => ban(selector, 'Write `adapter<Port>()({ ... })`.'))
const tooDeep = ban(':matches(ExportNamedDeclaration, ExportDefaultDeclaration, ExportAllDeclaration, TSExportAssignment)', 'An adapter file sits at most one folder below its domain.')
const raw = ban("MemberExpression[property.name='fetch']", 'HTTP goes through src/http.ts.')
// It would type an import that names no file type, and the bundler would still load the JSON.
const ambient = ban("TSModuleDeclaration[id.type='Literal']", 'No ambient module declaration: generated types are .ts.')
const everywhere = [adapter, alias, ambient, dynamic, glob, query, reexport, skip, raw]

// The `live` or `mock` adapter of each domain, as a file or a folder.
const adapterFiles = (side, data) => [
  [`${side}.${ext}`, built(2)],
  [`${side}/*.${ext}`, built(3)],
  [`${side}/*/**/*.${ext}`, [tooDeep]],
].map(([path, rules]) => ({ files: [`src/domains/*/${path}`], rules: { 'no-restricted-syntax': ['error', ...everywhere, data, type, ...rules] } }))

export default tseslint.config(
  // Every project file is linted but the three real config files; `eslint.config.js` alone is not typed.
  { ignores: ['dist', 'src/generated', 'test-results', 'playwright-report', 'eslint.config.js'] },
  { files: [`**/*.${ext}`] },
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
  { files: [`src/domains/**/*.${ext}`], rules: { 'no-restricted-syntax': ['error', ...everywhere, json, type] } },
  ...adapterFiles('live', json),
  ...adapterFiles('mock', jsonAnchored),
  { files: ['src/http.ts'], rules: { 'no-restricted-globals': 'off' } },
  { files: ['**/*.d.{ts,mts,cts}'], rules: { 'no-restricted-syntax': ['error', ban('Program', 'No hand-written declaration file: generated types are .ts.')] } },
)
