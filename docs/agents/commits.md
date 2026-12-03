# Commits

The shared rules are in `~/www/home/docs/agents/commits.md`. This file adds what is different in `website`.

The guide's version (`v1.0`, `v1.1`, …) follows [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html), and the commit type decides the bump.

## Types

The product is the guide in `src/content/docs/`. Everything else is tooling around it.

| Type     | Use when                                                          | Bump  |
| -------- | ----------------------------------------------------------------- | ----- |
| `feat`   | New guide content players act on: a section, rule, role, page     | MINOR |
| `fix`    | Correction to guide content: wording, typo, wrong fact, dead link | PATCH |
| `docs`   | Repo docs: `README.md`, `AGENTS.md`, `GLOSSARY.md`, `docs/`       | none  |
| `style`  | Formatter output only, no wording change                          | none  |
| `build`  | Dependencies, `package.json`, Astro / Vite+ config                | none  |
| `ci`     | `.github/workflows/`                                              | none  |
| `chore`  | Housekeeping: `.gitignore`, tidying                               | none  |
| `revert` | Undoing a previous commit                                         | none  |

## Breaking changes

A change is breaking when players must change how they already play: a rule reversed, a role redefined. The footer states what players now do differently.

## Scope

The content folder that changed (`pochatok`, `osnovy`, `roli`, `uroky`, `trenuvannia`, `pryntsypy`, `planuvannia`, `dovidka`) or `site` for Starlight config and layout.

The description says the effect on the reader, not the edit: `fix(roli): make the FTL lead the fight in 4-5 squads`, not `fix(roli): update ftl.md`. A body explains when the change comes from an AAR.

## Changelog

`src/content/docs/dovidka/zminy.md` is for players; the commit message is for maintainers. Every `feat`, `fix` and breaking change that reaches a release gets a row there, written per role in Ukrainian, with no SHA or commit subject. The format lives in `README.md`.
