# Commits

Commit messages follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), written in English. The guide's version (`v1.0`, `v1.1`, …) follows [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html), and the commit type decides the bump.

Two readers: the doctrine council deciding what goes into the next version, and whoever runs `git log` a year from now to learn why a line exists.

## Format

```
<type>[(scope)][!]: <description>

[body]

[footers]
```

```
feat(fokusy): add marker sequence for squad leaders
```

## Types

The product is the guide in `src/content/docs/`. Everything else is tooling around it.

| Type     | Use when                                                          | Bump  |
| -------- | ----------------------------------------------------------------- | ----- |
| `feat`   | New guide content players act on: a section, rule, role, page     | MINOR |
| `fix`    | Correction to guide content: wording, typo, wrong fact, dead link | PATCH |
| `docs`   | Repo docs: `README.md`, `AGENTS.md`, `docs/`, `internal/`         | none  |
| `style`  | Formatter output only, no wording change                          | none  |
| `build`  | Dependencies, `package.json`, Astro / Vite+ config                | none  |
| `ci`     | `.github/workflows/`                                              | none  |
| `chore`  | Housekeeping: `.gitignore`, tidying                               | none  |
| `revert` | Undoing a previous commit                                         | none  |

One commit, one type. A change that fits two types is two commits.

**Breaking** (`!` before the colon, plus a `BREAKING CHANGE:` footer) means players must change how they already play: a rule reversed, a role redefined. It bumps MAJOR. The footer states what players now do differently.

## Scope

Optional. The content folder that changed (`struktura`, `roli`, `fokusy`, `pidhotovka`, `zminy`) or `site` for Starlight config and layout. Omit it when no single folder fits.

## Description

- Imperative, lowercase, no trailing period: it completes _"Applying this commit will…"_.
- 72 characters or fewer, type and scope included.
- The effect on the reader, not the edit: `fix(roli): make the TL lead the fight in 4-5 squads`, not `fix(roli): update serzhant.md`.

## Body and footers

The body explains **why**, wrapped at 72 columns. Write one when the change reverses a decision, comes from an AAR, or looks wrong without context.

Footers use git trailer form: `Closes #12`, `Refs #12`, `BREAKING CHANGE: …`, `Co-authored-by: …`. A revert carries `Refs: <sha>`.

## Changelog

`src/content/docs/zminy.md` is for players; the commit message is for maintainers. Every `feat`, `fix` and breaking change that reaches a release gets a row there, written per role in Ukrainian, with no SHA or commit subject. The format lives in `README.md`.

## Writing the message

```sh
git commit -F - <<'EOF'
feat(fokusy): add marker sequence for squad leaders

Three AARs in a row showed maps cluttered with duplicate markers.

Closes #7
EOF
```

A malformed message already on `main` stays; history rewrites cost more than the typo.
