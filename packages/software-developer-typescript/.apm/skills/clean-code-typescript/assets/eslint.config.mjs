// Enforces the clean-code-typescript guide, which follows the Google TypeScript style guide.
// typescript-eslint supports a limited range of TypeScript versions (8.77: below 6.1), so pin it:
// npm install --save-dev eslint @eslint/js typescript-eslint "typescript@<6.1"
import eslint from '@eslint/js';
import { defineConfig } from 'eslint/config';
import typescriptEslint from 'typescript-eslint';

const ABBREVIATIONS = [
  'acc', 'amt', 'arr', 'btn', 'cb', 'cfg', 'ctx', 'cur', 'curr', 'el', 'elem', 'err', 'evt', 'fn', 'idx',
  'len', 'msg', 'num', 'obj', 'opts', 'prev', 'qty', 'req', 'res', 'ret', 'str', 'temp', 'tmp', 'usr', 'val',
];

// A callback that a framework calls can return a cleanup function, for example in `useEffect` or `$effect`.
const NAMED_FUNCTION =
  ':matches(FunctionDeclaration, MethodDefinition > FunctionExpression, VariableDeclarator > ArrowFunctionExpression)';

const HARD_TO_READ = [
  {
    selector: `${NAMED_FUNCTION} > BlockStatement > ReturnStatement > :matches(ArrowFunctionExpression, FunctionExpression)`,
    message: 'Do not return a function. Use a class with a constructor and a named method.',
  },
  {
    selector: 'ArrowFunctionExpression > ArrowFunctionExpression.body',
    message: 'Do not return a function. Use a class with a constructor and a named method.',
  },
  {
    selector: 'CallExpression[callee.property.name="reduce"] > ArrowFunctionExpression[body.type!="BinaryExpression"]',
    message: 'Use reduce only for a sum. Build objects, maps and arrays in a for...of loop.',
  },
  {
    selector: 'CallExpression[callee.property.name="then"]',
    message: 'Use await.',
  },
  {
    selector: ':matches(PropertyDefinition, MethodDefinition) > PrivateIdentifier',
    message: 'Use the private keyword, not #.',
  },
];

const NESTED_DECLARATION = {
  selector: ':function FunctionDeclaration',
  message: 'Move this function to module level and pass it what it needs.',
};

const NAMING_CONVENTION = [
  { selector: 'typeLike', format: ['PascalCase'] },
  { selector: 'enumMember', format: ['UPPER_CASE'] },
  { selector: 'function', format: ['camelCase'] },
  { selector: 'variable', modifiers: ['destructured'], format: null },
  { selector: 'variable', format: ['camelCase', 'UPPER_CASE'] },
  { selector: 'memberLike', modifiers: ['private'], format: ['camelCase', 'UPPER_CASE'] },
];

// A React component is a function or a constant with a capital letter.
const NAMING_CONVENTION_REACT = [
  { selector: ['function', 'variable'], format: ['camelCase', 'PascalCase', 'UPPER_CASE'] },
  ...NAMING_CONVENTION.filter((rule) => rule.selector !== 'function' && rule.selector !== 'variable'),
];

const FORBIDDEN_TS_COMMENTS = { 'ts-ignore': true, 'ts-nocheck': true };

export default defineConfig(
  { ignores: ['dist/**', 'coverage/**'] },
  {
    files: ['**/*.ts', '**/*.tsx'],
    extends: [eslint.configs.recommended, typescriptEslint.configs.strictTypeChecked],
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    rules: {
      // Names
      'id-length': ['error', { min: 2, properties: 'never', exceptions: ['T', 'x', 'y', 'z'] }],
      'id-denylist': ['error', ...ABBREVIATIONS],
      '@typescript-eslint/naming-convention': ['error', ...NAMING_CONVENTION],

      // Traps
      'eqeqeq': ['error', 'always', { null: 'ignore' }],
      'no-restricted-globals': [
        'error',
        { name: 'parseInt', message: "Use Number(text) and check the result. parseInt accepts '12abc'." },
        { name: 'parseFloat', message: "Use Number(text) and check the result. parseFloat accepts '12abc'." },
      ],

      // Flat code
      'complexity': ['error', 10],
      'default-case-last': 'error',
      'func-style': ['error', 'declaration', { allowTypeAnnotation: true }],
      'max-depth': ['error', 3],
      'max-lines-per-function': ['error', { max: 40, skipBlankLines: true, skipComments: true }],
      'max-nested-callbacks': ['error', 1],
      'max-params': ['error', 4],
      'no-implicit-coercion': 'error',
      'no-nested-ternary': 'error',
      'no-restricted-syntax': ['error', ...HARD_TO_READ, NESTED_DECLARATION],

      // Types. strictTypeChecked already forbids `any`, `!`, unbound methods and floating promises.
      '@typescript-eslint/array-type': ['error', { default: 'array-simple' }],
      '@typescript-eslint/ban-ts-comment': ['error', { ...FORBIDDEN_TS_COMMENTS, 'ts-expect-error': true }],
      '@typescript-eslint/consistent-type-assertions': [
        'error',
        { assertionStyle: 'as', objectLiteralTypeAssertions: 'never' },
      ],
      '@typescript-eslint/consistent-type-imports': 'error',
      '@typescript-eslint/explicit-function-return-type': ['error', { allowExpressions: true }],
      '@typescript-eslint/no-unsafe-type-assertion': 'error',
      '@typescript-eslint/prefer-readonly': 'error',
      '@typescript-eslint/restrict-template-expressions': ['error', { allowNumber: true }],
      '@typescript-eslint/switch-exhaustiveness-check': ['error', { requireDefaultForNonUnion: true }],
    },
  },
  {
    // A React component is a function with its event handlers and its markup inside.
    files: ['**/*.tsx'],
    rules: {
      '@typescript-eslint/explicit-function-return-type': 'off',
      '@typescript-eslint/naming-convention': ['error', ...NAMING_CONVENTION_REACT],
      'func-style': ['error', 'declaration', { allowArrowFunctions: true }],
      'max-lines-per-function': ['error', { max: 120, skipBlankLines: true, skipComments: true }],
      'max-nested-callbacks': ['error', 2],
      'no-restricted-syntax': ['error', ...HARD_TO_READ],
    },
  },
  {
    // describe > it > callback
    files: ['**/*.{test,spec}.ts', '**/*.{test,spec}.tsx'],
    rules: {
      '@typescript-eslint/ban-ts-comment': [
        'error',
        { ...FORBIDDEN_TS_COMMENTS, 'ts-expect-error': 'allow-with-description' },
      ],
      'max-lines-per-function': 'off',
      'max-nested-callbacks': ['error', 4],
    },
  },
);
