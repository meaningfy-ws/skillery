import hooks from 'eslint-plugin-react-hooks'
import tseslint from 'typescript-eslint'

const ban = (selector, message) => ({ selector, message })
// Every extension a bundler or `tsc` could load.
const ext = '{ts,tsx,mts,cts,js,jsx,mjs,cjs}'
// Any import, re-export or export-all whose specifier matches.
const from = (pattern) => ['ImportDeclaration', 'ExportNamedDeclaration', 'ExportAllDeclaration']
  .map((node) => `${node}[source.value=/${pattern}/]`).join(', ')
const adapter = ban(from('(^|\\/)(mock|live)(\\.[cm]?[jt]sx?)?(\\/index(\\.[cm]?[jt]sx?)?)?\\/?$'), 'Screens import a domain from generated/domains.')
const alias = ban(from('^(#|prototype(\\/|$))'), 'No # import alias and no import of the package by its own name: the bans read paths.')
const dynamic = ban('ImportExpression', 'No dynamic import: the bans read static imports.')
const glob = ban('MemberExpression[property.name=/^glob(Eager|EagerDefault)?$/]:has(MetaProperty)', 'No import.meta.glob.')
const query = ban('ImportDeclaration[source.value=/\\?/]', 'No ?raw or ?url import.')
const json = ban('ImportDeclaration[source.value=/\\.json/]', 'Only mock.ts loads JSON, from generated/.')
// `up` is the number of folders between the mock file and `src/`.
const jsonAnchored = (up) => ban(`ImportDeclaration[source.value=/\\.json/]:not([source.value=/^(\\.\\.\\/){${up}}generated\\/[\\w-]+\\.json$/])`, 'Mock data is written by the model step.')
const reexport = ban('ExportNamedDeclaration[source.value=/\\.json/], ExportAllDeclaration[source.value=/\\.json/]', 'Mock data is written by the model step.')
const marks = ['name', 'value'].map((key) => `[property.${key}=/^(skip|fixme|only|fail)$/]`)
const offTest = ":matches([object.name='test'], [object.object.name='test'])"
const skipOf = (...selectors) => ban([...selectors, `MemberExpression[computed=true]${offTest}`].join(', '), 'A gate is never passed by skipping a test.')
const skip = skipOf(...marks.map((mark) => `MemberExpression${mark}`))
// Under `src/` a model slot may be named `only` or `skip`: only a call, or a read off `test`, is a mark.
const skipInSrc = skipOf(...marks.flatMap((mark) => [`CallExpression > MemberExpression.callee${mark}`, `MemberExpression${mark}${offTest}`]))
const filters = '/^(grep|grepInvert|testIgnore|testMatch)$/'
const filter = ban(`Property[key.name=${filters}], Property[key.value=${filters}]`, 'A gate is never passed by skipping a test.')
const types = (...selectors) => ban([...selectors, 'TSTypeAliasDeclaration', 'TSEnumDeclaration'].join(', '), 'Domain types come from generated/types.')
// An adapter file exports only `const x = adapter<Port>()({ … })`, with the template's `adapter`,
// which is `up` folders above it: any other depth names a hand-written module.
const built = (up) => [
  "ExportNamedDeclaration > VariableDeclaration > VariableDeclarator:not([init.callee.callee.name='adapter'][init.callee.typeArguments.params.0.typeName.name='Port'][init.arguments.0.type='ObjectExpression'])",
  // An operation taken from elsewhere may have lost a parameter: each is a function written here.
  "CallExpression[callee.callee.name='adapter'] > ObjectExpression > :not(Property[value.type=/^(Arrow)?FunctionExpression$/])",
  ":matches(ExportNamedDeclaration:not([declaration.type='VariableDeclaration']), ExportDefaultDeclaration, ExportAllDeclaration, TSExportAssignment)",
  `Program:not(:has(ImportDeclaration[source.value=/^(\\.\\.\\/){${up}}adapter$/] > ImportSpecifier[imported.name='adapter'][local.name='adapter'])) > ExportNamedDeclaration`,
].map((selector) => ban(selector, 'Write `adapter<Port>()({ ... })`, each operation a function written inside it.'))
const tooDeep = ban(':matches(ExportNamedDeclaration, ExportDefaultDeclaration, ExportAllDeclaration, TSExportAssignment)', 'An adapter file sits at most one folder below its domain.')
const http = '/^(fetch|XMLHttpRequest)$/'
const page = '/^(window|globalThis|self)$/'
const rawOf = (object) => ban([
  `MemberExpression${object}[property.name=${http}]`,
  `MemberExpression${object}[property.value=${http}]`,
  `VariableDeclarator[init.name=${page}] > ObjectPattern > Property[key.name=${http}]`,
].join(', '), 'HTTP goes through src/http.ts.')
const raw = rawOf('')
// It would type an import that names no file type, and the bundler would still load the JSON.
const ambient = ban("TSModuleDeclaration[id.type='Literal']", 'No ambient module declaration: generated types are .ts.')
const paths = [adapter, alias, ambient, dynamic, glob, query, reexport]
const everywhere = [...paths, skip, raw]
const inSrc = [...paths, skipInSrc, raw]

// The `live` or `mock` adapter of each domain, as a file or a folder.
const adapterFiles = (side, data) => [
  [`${side}.${ext}`, [data(2), ...built(2)]],
  [`${side}/*.${ext}`, [data(3), ...built(3)]],
  [`${side}/*/**/*.${ext}`, [json, tooDeep]],
].map(([path, rules]) => ({ files: [`src/domains/*/${path}`], rules: { 'no-restricted-syntax': ['error', ...inSrc, types('TSInterfaceDeclaration'), ...rules] } }))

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
  { files: [`src/**/*.${ext}`], rules: { 'no-restricted-syntax': ['error', ...inSrc, json] } },
  { files: [`src/domains/**/*.${ext}`], rules: { 'no-restricted-syntax': ['error', ...inSrc, json, types('TSInterfaceDeclaration', 'ClassDeclaration')] } },
  { files: [`src/domains/*/port.${ext}`], rules: { 'no-restricted-syntax': ['error', ...inSrc, json, types("TSInterfaceDeclaration[id.name!='Port']", 'ClassDeclaration')] } },
  ...adapterFiles('live', () => json),
  ...adapterFiles('mock', jsonAnchored),
  // A Playwright test may call `route.fetch()`.
  { files: [`tests/**/*.${ext}`], rules: { 'no-restricted-syntax': ['error', ...paths, skip, json, rawOf(`[object.name=${page}]`)] } },
  { files: [`playwright.config.${ext}`], rules: { 'no-restricted-syntax': ['error', ...everywhere, json, filter] } },
  { files: ['src/http.ts'], rules: { 'no-restricted-globals': 'off' } },
  { files: ['**/*.d.{ts,mts,cts}'], rules: { 'no-restricted-syntax': ['error', ban('Program', 'No hand-written declaration file: generated types are .ts.')] } },
)
