# Personal Profile Setup

For this account, GitHub is currently rendering profile content from:

- `anand-testcompare/.github/profile/README.md`

## Steps

1. Keep `anand-testcompare/.github` for templates/shared docs and profile content.
2. Keep profile content in `profile/README.md` in this repo.
3. Generate grouped, topic-driven repo sections from live metadata when repos change.

## Generate Grouped Profile README (Public Only)

From this `.github` repo:

```bash
python3 scripts/generate_profile_readme.py \
  --owner anand-testcompare \
  --output profile/README.md
```

Default behavior:

- Builds discrete sections by topics/metadata (for example, a dedicated Palantir section plus Misc fallback).
- Pulls selected public repos from `OpenOntologyProject` and `silkietools` using relevance scoring.
- Adds a per-repo visibility tag (`[public]` / `[private]`).

## Optional (Include Private Repo Names)

```bash
python3 scripts/generate_profile_readme.py \
  --owner anand-testcompare \
  --output profile/README.md \
  --include-private
```

## Optional (Customize External Org Inputs)

```bash
python3 scripts/generate_profile_readme.py \
  --owner anand-testcompare \
  --extra-owner OpenOntologyProject \
  --extra-owner silkietools \
  --max-extra-per-owner 1 \
  --output profile/README.md
```

## Verify Source

```bash
curl -L -s https://github.com/anand-testcompare | rg "profile/README"
```

## Important

Listing private repositories in profile README makes those names public.
