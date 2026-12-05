# Agent Skills

[简体中文](README.md) | [English](README.en.md)

Agent Skills for AI coding assistants: actionable engineering guidance for C/C++, SQLite, Git workflows, and Windows deployments; plus a curated, use-based index of third-party skills to explore. Bundled skills follow the standard Agent Skills format and work in any tool that supports it.

- [Repository skills](#repository-skills)
- [Third-party skills](#third-party-skills)
- [Installation](#installation)
- [Repository layout](#repository-layout)
- [Usage examples](#usage-examples)

## Repository skills

All bundled skills live under `personal_skill/`; each is a self-contained directory with a `SKILL.md` plus `scripts/`, `references/`, and other supporting files.

| Skill | Version | Description |
|---|---|---|
| [cpp-code-standard](personal_skill/cpp-code-standard/SKILL.md) | 1.0.4 | C/C++ naming, formatting, comments, types, and modern C++ practices, with a header checker. |
| [git-workflow-standard](personal_skill/git-workflow-standard/SKILL.md) | 1.0.1 | Git workflow standards: Conventional Commits, branch naming, merging and releases, and history safety, with commit linting, index scanning, and hook installation scripts. |
| [installer-extract](personal_skill/installer-extract/SKILL.md) | 1.0.3 | Windows installer extraction and deployment, shortcuts, launch verification, and updates. |
| [scan-skill-repos](personal_skill/scan-skill-repos/SKILL.md) | 1.1.0 | Discover and verify GitHub skill repositories and refresh star counts in the bilingual catalog. |
| [sqlite3-expert](personal_skill/sqlite3-expert/SKILL.md) | 0.1.0 | SQLite SQL, schema and index design, dialect features, transactions, migrations, and application integration, with a read-only inspector and executable example tests. |

## Third-party skills

Third-party skills and tools are indexed by use under [third_party_skill/](third_party_skill/README.en.md): [Chinese](third_party_skill/README.md) | [English](third_party_skill/README.en.md).

This repository only indexes these skills; the code, copyright, and licenses remain with the upstream repositories. Read the upstream LICENSE before use.

## Installation

The prompt below installs only the skills bundled in this repository. Third-party skills must be installed from their own repositories.

Send this prompt to a coding assistant with network and file access:

```text
Install all bundled skills from https://github.com/Miaoge-Ge/agent-skills.

The repository uses the standard Agent Skills format. Skills live under personal_skill/.
Recursively find every skill directory containing a SKILL.md under that folder, read the SKILL.md first, then copy the complete skill directory (including references, scripts, and all other supporting files) into the user-level skills directory supported by this tool.
If a skill with the same name already exists, compare versions first and preserve local customizations.
When done, list the installed skill names, versions, and installation paths.
```

To install a single skill, replace the path with the target skill directory, for example:

```text
Install the skill personal_skill/cpp-code-standard from https://github.com/Miaoge-Ge/agent-skills.

The repository uses the standard Agent Skills format. Read the SKILL.md in that directory first, then copy the complete skill directory (including references, scripts, and all other supporting files) into the user-level skills directory supported by this tool.
If a skill with the same name already exists, compare versions first and preserve local customizations.
When done, report the skill name, version, and installation path.
```

## Repository layout

```text
agent-skills/
├── personal_skill/
│   ├── cpp-code-standard/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   ├── scripts/check_headers.py
│   │   └── tests/
│   ├── git-workflow-standard/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   ├── scripts/
│   │   └── tests/
│   ├── installer-extract/
│   │   └── SKILL.md
│   ├── scan-skill-repos/
│   │   ├── SKILL.md
│   │   ├── references/descriptions.json
│   │   ├── scripts/  # scan_skill_repos.py, requirements.txt
│   │   └── tests/
│   └── sqlite3-expert/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── references/
│       ├── assets/order_schema.sql
│       ├── scripts/inspect_sqlite.py
│       └── tests/
├── third_party_skill/ # third-party skill index
│   ├── README.md
│   └── README.en.md
├── cyg_skill/          # private submodule, pointer only
├── scripts/
│   └── validate_skills.py
├── skills.sh.json
├── README.md
├── README.en.md
└── LICENSE
```

`cyg_skill/` is a submodule pointing at the private [cyg-skills](https://github.com/Miaoge-Ge/cyg-skills) repository: this public repository stores only a commit pointer, never the files.

## Usage examples

```text
Use cpp-code-standard to check my current C/C++ changes, and do not modify code yet.
```

```text
Use installer-extract to unpack the installer and verify shortcuts and launch.
```

```text
Use git-workflow-standard to check the commit messages on this branch and write a Conventional Commits commit.
```

```text
Use sqlite3-expert to review my SQLite schema and queries, check constraints and redundant indexes, and validate the proposed SQL improvements.
```

## License

MIT — see [LICENSE](LICENSE).
