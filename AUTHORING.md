# Authoring Quantinuum AI Skills

This repository contains portable agent skills for Quantinuum developer tools.
The quality bar is that an agent can follow the documented workflow without
guessing identifiers, using stale API shapes, exposing credentials, or
accidentally spending quantum-compute credits.

## Repository layout

Place each skill in a root-level directory whose name exactly matches the
`name` in its `SKILL.md`:

```text
skill-name/
├── SKILL.md
├── requirements.txt      # only when runnable examples need dependencies
├── references/           # detailed material loaded on demand
├── examples/             # runnable, focused examples
├── scripts/              # deterministic helpers, when justified
└── assets/                # files copied or used in generated output
```

Only `SKILL.md` is required. Do not add a README, changelog, installation
guide, or per-skill license. Put repository-level information in this file or
the root README.

## `SKILL.md` format

Use YAML frontmatter containing only `name` and `description`:

```yaml
---
name: skill-name
description: One dense paragraph describing what the skill does and the user wording that should trigger it.
---
```

- Use lowercase letters, digits, and hyphens in skill names.
- Make the description cover both capability and trigger conditions.
- Write the body as imperative instructions for another agent.
- Keep the body concise and normally below 500 lines.
- Put detailed APIs, variants, and long examples in `references/` or
  `examples/`; link every resource directly from `SKILL.md`.
- Avoid duplicating the same guidance in the body and a reference file.
- Use `references/` and `examples/` consistently, not singular variants.

## Dependencies and versions

Skills target the current stable [Quantinuum Nexus Developer Platform](https://docs.quantinuum.com/platform/releases/)
release series, currently `quantinuum-nexus~=26.2.0` (CPython `>=3.12, <3.15`;
Python 3.14 is not supported on Intel macOS or x86_64 Rosetta on Apple Silicon).
Specify `quantinuum-nexus~=26.2.0` in each skill-local `requirements.txt`
together with any non-Quantinuum packages imported directly by that skill's
examples. Do not commit full lock files, and do not list unpinned Quantinuum
component packages that could drift ahead of the platform release series.

`quantinuum-nexus` is a metadata-only metapackage: there is no
`quantinuum_nexus` Python module to import. Import the underlying component
packages (`guppylang`, `guppyft`, `guppyalgos`, `hugr_qir`, `qnexus`,
`selene_sim`, `pytket`) directly.

Validate with a fresh Python `>=3.12, <3.15` environment using:

```bash
python -m pip install -r skill-name/requirements.txt
python -m pip check
python -m pip freeze
```

Record the exact versions used in the pull-request description. A recorded
test version is evidence, not a permanent compatibility promise. When a new
Nexus Developer Platform release series changes component versions or behavior,
update the platform series constraint and revalidate the affected skills.

## Safety and live services

- Resolve account identity and scope before creating or changing resources.
- Never guess a project, backend, region, organization, or billing scope when
  several choices are available.
- Query live device status, quotas, and cost estimates before submissions.
- Ask for explicit confirmation immediately before any billed execution.
- Ask for explicit confirmation before deleting data or performing another
  irreversible operation.
- Use uniquely named disposable resources for live tests. Prefer archiving test
  projects to deleting them, and report anything left behind.
- Never commit secrets, tokens, account identifiers, downloaded results, local
  environments, caches, build artifacts, or live test data.

## Validate before opening a pull request

Perform every applicable check manually; this repository does not currently
run CI.

1. Confirm the folder name matches the frontmatter `name` and that the
   frontmatter contains only `name` and `description`.
2. Run the skill validator and fix every reported issue:

   ```bash
   python /path/to/skill-creator/scripts/quick_validate.py skill-name
   ```

3. Check that all relative Markdown links resolve and that external links point
   to current official documentation.
4. Create a fresh Python `>=3.12, <3.15` environment, install `skill-name/requirements.txt`,
   confirm dependency consistency with `python -m pip check`, and run every
   example and copy-pasteable command. Check the result, not only the exit code.
5. Exercise expected failures and safety branches, including ambiguous scope,
   invalid authentication, timeouts, partial results, and paid or destructive
   operations where applicable.
6. Forward-test the skill with a fresh agent on realistic prompts without
   providing the intended answer. Keep test artifacts outside the repository.
7. Review the diff for credentials, personal data, generated artifacts, and
   unrelated changes.

For a live Nexus test, authenticate interactively, verify the active identity,
use a uniquely named project, and execute only on a target confirmed at test
time to be non-billable. Otherwise stop before submission. Never use QPU
hardware or a billed emulator as an unapproved smoke test.

## Pull-request scope and evidence

Use one skill addition or focused skill update per pull request. Update the root
README catalog in the same pull request. For a multi-skill rollout, merge the
repository scaffolding first and branch each later pull request from the newly
updated `main`.

Include the following in the pull-request description:

- Scope and intended trigger phrases.
- Source provenance for imported material, including a commit when available.
- Official documentation checked and the date checked.
- Operating system, Python version, and exact installed package versions.
- Commands run and representative sanitized outputs.
- Fresh-agent prompts and a short assessment of their results.
- Live service, project, job, and cleanup evidence when applicable, with
  account-identifying information removed.
- Known limitations and follow-up work.

Imported skills are independent copies. Their original repositories remain
unchanged, and this repository does not provide automatic synchronization.
Submit later fixes independently to whichever copies should receive them.

