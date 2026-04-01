# TUI-password-manager

<p align="center">
  <a href="README.md">🇬🇧 English</a> •
  <a href="docs/README.ru.md">🇷🇺 Русский</a>
</p>

Local password manager with Textual TUI and CLI commands.

![Timeline-1](https://github.com/user-attachments/assets/31c7f412-fd20-41fc-bc05-02ca933945cc)

## Features

- Encrypted password vault
- Interactive TUI mode
- CLI commands:
  - `list` — show entries
  - `add` — add entry
  - `copy-login` — copy username/login
  - `copy-password` — copy password

## Install dependencies

```bash
uv sync
```

## Run

### TUI mode

```bash
uv run pwdmng
```

If started without a subcommand, the TUI opens.

### CLI mode

All CLI commands ask for master password interactively.

List entries:

```bash
uv run pwdmng list
```

Add entry:

```bash
uv run pwdmng add --name github --username mylogin --secret "mypassword" --notes "work account"
```

Copy login to clipboard:

```bash
uv run pwdmng copy-login --name github
```

Copy password to clipboard:

```bash
uv run pwdmng copy-password --name github
```

Use custom vault path:

```bash
uv run pwdmng --vault ./vault/vault.bin list
```

## Entry format

Each entry has:

- `name` — service name (for example: github)
- `username` — login
- `secret` — password/secret
- `notes` — optional notes

## Notes

- If legacy `./vault` file already exists, the app supports it automatically.
- Default path is `./vault/vault.bin` (or legacy `./vault` if that file already exists).
