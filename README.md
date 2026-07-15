# Zhengyin Codex Pet

Install the official Noonwake Zhengyin animated pet in OpenAI Codex.

This repository is a self-contained Codex Skill. It bundles the approved v2 Zhengyin spritesheet, verifies its SHA-256 hashes, and installs the exact validated pet without running image generation.

## Install with Codex

Ask Codex:

```text
Use $skill-installer to install https://github.com/noonwake-ai/install-zhengyin-pet
```

Then invoke the installed Skill:

```text
Use $install-zhengyin-pet to install the Zhengyin Codex pet.
```

Reload or restart Codex if the pet does not appear immediately.

## What It Installs

The Skill writes two files under the active Codex data directory:

```text
${CODEX_HOME:-~/.codex}/pets/zhengyin/
├── pet.json
└── spritesheet.webp
```

The bundled pet uses `spriteVersionNumber: 2` and an 8-column by 11-row animated atlas.

## Manual Installation

Clone the Skill into your Codex skills directory:

```bash
git clone https://github.com/noonwake-ai/install-zhengyin-pet.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/install-zhengyin-pet"
```

Run the installer:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/install-zhengyin-pet/scripts/install_pet.py"
```

Verify the installed package:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/install-zhengyin-pet/scripts/install_pet.py" --check
```

## Safety

- Installation is idempotent. Running it again leaves an identical package unchanged.
- The installer verifies the bundled `pet.json` and spritesheet hashes before writing.
- If an existing Zhengyin package differs, installation stops instead of overwriting it.
- Use `--force` only when you intentionally want to replace a locally customized Zhengyin pet.
- No API key or image-generation call is required.

## Asset Use

The bundled Zhengyin character asset is provided for installation and use as a Codex pet. Noonwake retains the character and artwork rights. Do not extract or republish the artwork separately from this Skill without authorization.
