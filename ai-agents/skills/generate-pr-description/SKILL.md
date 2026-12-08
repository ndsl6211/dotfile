---
name: generate-pr-description
description: Use when drafting, creating, or updating a pull request or merge request, writing its description, or summarizing branch changes for review.
---

# Generate PR Description

## Purpose

Produce an evidence-based PR description. Formatting and permission to publish are separate decisions.

## Inspect the Changes

- Establish the actual base branch from the user's explicit target, the existing PR, or verified repository context. A source branch or feature branch's upstream is not necessarily the base. Ask if ambiguous; do not assume `main`.
- Check whether the base ref is current. Obtain an up-to-date ref when permitted; otherwise disclose the limitation. Review `git diff <base-ref>...HEAD` and relevant commits. Inspect uncommitted changes separately; do not describe them as included commits.
- Read applicable repository instructions and PR templates, including an applicable organization default when available. If several templates apply, follow selection instructions or ask. If required guidance is inaccessible, report it and ask before publishing.

## Select the Format

Use this precedence for headings, language, and content:

1. The user's explicit requirements for this PR.
2. Applicable repository or organization template and conventions.
3. The shared fallback in [templates/default.md](templates/default.md), written in English.

For repository templates, preserve required fields, checklists, and comments compatible with the user's explicit requirements. Fill only supported facts. For the fallback, use `Summary`, `Changes`, and `Test`; omit template guidance comments from the completed description.

When the change affects deployment, data migration, compatibility, or requires manual steps, append `Risks and rollout` to the fallback. State the actual impact and required actions. Otherwise omit that section. Repository templates retain their own structure.

## Write the Description

- Explain why the change is needed and summarize meaningful changes, proportional to the diff.
- Report verification commands, results, failures, and unverified areas accurately. Check a box only when evidence confirms it. Distinguish local validation from CI; pending CI is not passing CI.
- Cite relevant issues or runs when available. Do not invent links, results, or deployment guarantees.

## Deliver According to the Request

| Request | Action |
| --- | --- |
| Draft or summarize only | Return the description inline; do not create files, push, or publish. |
| Save to a file | Use the requested path; ask for one if unspecified. Read an existing file and obtain overwrite permission before replacing it. |
| Explicitly create or update a PR | Prepare the description, then use the existing PR workflow within the authorized scope. Confirm the target and report the resulting URL. |

This skill grants no permission to merge, deploy, or modify unrelated files. An explicit PR request is not blocked by the draft-only behavior. Reuse a description file only when authorized; never automatically create or overwrite `PR_DESCRIPTION.md`.

## Common Mistakes

- Using the fallback without checking repository guidance.
- Comparing against a stale or assumed base branch.
- Treating description generation as permission to publish.
- Claiming completion before verifying the file or PR actually exists.
