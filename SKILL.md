---
name: install-zhengyin-pet
description: Install, create, restore, or verify the official Noonwake Zhengyin animated pet for Codex from the bundled validated v2 package. Use when a user asks Codex to add the Zhengyin pet, generate the exact Zhengyin virtual-human pet, reinstall it, or check whether it is installed correctly.
---

# Install Zhengyin Pet

Install the exact bundled Zhengyin pet. Do not regenerate the artwork with an image model; the included v2 spritesheet is the approved source of truth.

## Workflow

1. Resolve this skill's directory and run:

   ```bash
   python3 <skill-dir>/scripts/install_pet.py
   ```

   If `CODEX_HOME` is set, the script respects it. Otherwise it installs under `~/.codex/pets/zhengyin`.

2. If the script reports that an existing package differs, stop and explain the conflict. Use `--force` only after the user explicitly approves replacing that existing Zhengyin pet.

3. Verify the installation:

   ```bash
   python3 <skill-dir>/scripts/install_pet.py --check
   ```

4. Report the installed `pet.json` and `spritesheet.webp` paths. Tell the user to restart or reload Codex if the pet does not appear immediately.

For an alternate Codex data directory, pass `--codex-home /absolute/path` to both commands.

## Rules

- Treat `assets/pet/spritesheet.webp`, `assets/pet/pet.json`, and `assets/pet/asset-manifest.json` as an inseparable package.
- Preserve `spriteVersionNumber: 2`; older versions do not support the bundled 8x11 atlas.
- Verify asset hashes before writing anything.
- Never overwrite a different installed Zhengyin package without explicit user approval.
- Do not edit, rescale, re-encode, or partially copy the spritesheet.
- Do not expose generation prompts or recreate the pet from unrelated character art.

## Asset Use

The bundled Zhengyin character asset is provided for installation and use as a Codex pet. Noonwake retains the character and artwork rights. Do not extract or republish the artwork separately from this skill without authorization.
