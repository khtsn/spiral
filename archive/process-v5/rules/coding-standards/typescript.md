# Coding standards: TypeScript

Adapted from the `typescript-best-practices` skill in cursor/plugins (pstack). Applies to every `.ts` and `.tsx` file. Rules marked **lint** are enforced by `templates/repo/ci-checks.md`; the rest are checked in review.

| Rule | Summary | Enforced by |
|------|---------|-------------|
| Discriminated unions | Model variants with a `kind` literal so impossible states can't be represented. No bags of optional fields. | Review |
| Branded types | Brand primitives with `& { readonly __brand: "X" }` so they can't be mixed up. Validate once at the boundary. A brand comes from a verifying type guard (`input is AgentId`), never from `as`. | Review |
| Constructive modelling | Build the shape so the illegal value can't be constructed: `[T, ...T[]]` for non-empty, `[T, T][]` for even length, `start` plus `duration` for a range. | Review |
| Simplest total type | Keep `T[]` while every operation stays total. Strengthen to `NonEmpty<T>` only where the loose type forces `!`, a cast or a "should never happen" throw. | Review |
| `unknown` over `any` | External data is `unknown`. | Lint: no explicit `any` |
| Schemas before guards | Use the repo's runtime schema library and infer the type from the schema (such as `z.infer`) before writing a property-by-property guard. | Review |
| No `as` casts | Cast only after validation. | Lint: no type assertions, except `as const` |
| Narrowing order | Discriminant switch, then `in`, then `typeof`/`instanceof`, then a user-defined guard, then `as`. | Review |
| Type guards | Must verify the claim. Name them `isX` or `hasX`. A lying guard is worse than `as`. | Review, unit test per guard |
| Exhaustiveness | `const _exhaustive: never = x;` in default arms so a new variant is a compile error. | Lint: switch exhaustiveness |
| `satisfies` over `as` | Checks the value without widening literal types. | Lint: no type assertions |
| Boundary validation | Parse where data comes in, into a named domain type. `Record<string, unknown>` stops at that parse. Trust types inside. | Review, integration tests |
| Derived types | Use `Pick`, `Omit`, `Parameters`, `ReturnType`, `Awaited`, `typeof` before declaring a new interface. | Review |
| Object arguments | Pass one object, not positional arguments, except on hot paths (per-frame render, tokenisers, parsers). | Lint: max parameters |
| Real tests | Don't mock what you can run. Use the framework's real test primitives with leak checks, and verify UI in a running build. Mock only what can't run locally. | Review (`rules/testing.md`) |
| Structured telemetry | Structured logger with enough context to debug from an id. No `console.log` in shipped code. | Lint: no console |

## Compiler and lint settings
- `tsconfig`: `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`.
- typescript-eslint rules: `no-explicit-any`, `consistent-type-assertions` with `assertionStyle: "never"` (allow `as const`), `switch-exhaustiveness-check`, `no-non-null-assertion`, `max-params`, `no-console`.
- Each lint rule must fail on a deliberate violation before it is relied on (no-prose rule).

The source skill also points to two principle skills (type-system discipline and boundary discipline) that were not imported. Their core ideas are in the rows above.
