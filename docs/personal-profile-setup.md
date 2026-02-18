# Personal Profile Setup

For this account, GitHub is currently rendering profile content from:

- `anand-testcompare/.github/profile/README.md`

## Steps

1. Keep `anand-testcompare/.github` for templates/shared docs and profile content.
2. Keep profile content in `profile/README.md` in this repo.
3. Generate grouped repo sections from live metadata when repos change.

## Generate Grouped Profile README (Public Only)

From this `.github` repo:

```bash
python3 scripts/generate_profile_readme.py \
  --owner anand-testcompare \
  --output profile/README.md
```

## Optional (Include Private Repo Names)

```bash
python3 scripts/generate_profile_readme.py \
  --owner anand-testcompare \
  --output profile/README.md \
  --include-private
```

## Verify Source

```bash
curl -L -s https://github.com/anand-testcompare | rg "profile/README"
```

## Important

Listing private repositories in profile README makes those names public.
