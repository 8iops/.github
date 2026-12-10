# Repository context management

Every 8iops repository declares its place in the organization in
`.github/context.json` (schema: [`schema.json`](schema.json)). The shared
workflow turns that manifest into a README block that stays current, so
README, Pages and Wiki link to each other without hand maintenance.

## Two kinds of content

| Kind | Examples | Who writes it | How it lands |
| --- | --- | --- | --- |
| Deterministic | summary, related repositories, capability states, merged PR count, latest release | `render.py` from the manifest, source files and GitHub API | automated PR to the README block |
| Summaries | weekly digest, release notes, plain-language explanations | an agent, from a work order | reviewed PR or Wiki revision, never a direct write |

## Adopting it in a repository

1. Add `.github/context.json`.
2. Add a caller workflow:

```yaml
name: Context sync
on:
  schedule: [{cron: "17 3 * * *"}]
  workflow_dispatch:
  push:
    branches: [main]
    paths: [".github/context.json"]
jobs:
  sync:
    uses: 8iops/.github/.github/workflows/context-sync.yml@main
    permissions:
      contents: write
      pull-requests: write
    # with:
    #   closes-issue: "123"   # repositories whose PRs must close an issue
```

Pin `@main` to a commit SHA once the workflow is stable.

## Roadmap

1. Workflow per repository (now).
2. Org ruleset that requires the caller workflow in every repository.
3. Cross-organization link graph (8iops, re8ch) and agent summary work orders.
4. A GitHub App: webhook triggers, least-privilege installation tokens, and a
   machine identity that agents can also use.
