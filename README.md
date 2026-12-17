# Quantinuum AI Skills

Agent skills that teach AI coding agents how to use Quantinuum developer
tools. The repository follows the portable `SKILL.md` format used by Codex,
Claude Code, Cursor, and other compatible agents.

## Skills

| Skill | Description |
| --- | --- |
| [`guppyalgos`](guppyalgos/) | Compose and validate Guppy quantum algorithms using guppyalgos primitives, including LCU, Hamiltonian simulation, QROM, state preparation, and estimation. |
| [`guppyft`](guppyft/) | Encode, emulate, and verify fault-tolerant Guppy programs with Steane error correction, QEC policies, magic-state factories, logical operations, and custom QEC architectures. |
| [`guppylang`](guppylang/) | Write, debug, optimize, and review Guppy 1.2 programs and libraries, including linear register assembly, value types, custom coherent modifiers, TKET compile-time optimization, separate linking, and local emulator diagnostics. |
| [`guppyonh2`](guppyonh2/) | Write and validate Guppy programs for System Model H2 and Reimei through hugr-qir, with hardware constraints, feedforward, QIR export, and typed result decoding. |
| [`qnexus`](qnexus/) | Use Quantinuum Nexus from Python to manage projects, programs, devices, compilation, execution, costs, quotas, jobs, and results safely. |
| [`selene`](selene/) | Run, test, and debug Guppy, HUGR, or QIR programs with Selene simulators, error models, runtimes, replay, event hooks, and result diagnostics. |

## Install

Install with the [skills CLI](https://skills.sh/):

```bash
# Select skills and target agents interactively.
npx skills add Quantinuum/ai-skills

# Install every skill without prompts.
npx skills add Quantinuum/ai-skills --all -y

# Install one skill from the catalog.
npx skills add Quantinuum/ai-skills -s <skill-name>

# Install at user level instead of in the current project.
npx skills add Quantinuum/ai-skills -g
```

Alternatively, copy a skill directory into the skills directory used by your
agent. For example:

```bash
mkdir -p .agents/skills
cp -R <skill-name> .agents/skills/
```

The skills themselves are Markdown instructions. Runnable examples and local
validation target the [Quantinuum Nexus Developer Platform](https://docs.quantinuum.com/platform/releases/)
(`quantinuum-nexus~=26.2.0` on CPython `>=3.12, <3.15`; Python 3.14 is not
supported on Intel macOS):

```bash
python -m pip install "quantinuum-nexus~=26.2.0"
python -m pip check
```

`quantinuum-nexus` is a dependency metapackage with no `quantinuum_nexus`
Python module to import; install per-skill requirements (including any third-party
extras) with `python -m pip install -r <skill-name>/requirements.txt`.

## Conventions

- Resolve the authenticated account, project, organization, region, and
  backend from live state. Ask the user when more than one valid choice exists.
- Query current device availability, quotas, and costs instead of relying on
  hard-coded platform state.
- Never print, commit, or embed credentials and access tokens.
- Obtain explicit confirmation before a billed submission or an irreversible
  operation such as deleting a Nexus project.
- Prefer syntax checking and simulation before emulator or hardware execution.

## Contributing

See [`AUTHORING.md`](AUTHORING.md) for repository structure, skill-writing
conventions, validation requirements, and the required pull-request evidence.
Keep one skill addition or focused skill update per pull request.

## License

Licensed under the Apache License 2.0. See [`LICENSE`](LICENSE).
