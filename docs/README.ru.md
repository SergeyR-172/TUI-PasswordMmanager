# TUI-password-manager

<p align="center">
  <a href="../README.md">🇬🇧 English</a> •
  <a href="README.ru.md">🇷🇺 Русский</a>
</p>

Локальный менеджер паролей с интерфейсом Textual TUI и CLI-командами.

![Timeline-1](https://github.com/user-attachments/assets/31c7f412-fd20-41fc-bc05-02ca933945cc)

## Возможности

- Зашифрованное хранилище паролей
- Интерактивный TUI-режим
- CLI-команды:
  - `list` — показать записи
  - `add` — добавить запись
  - `copy-login` — скопировать логин
  - `copy-password` — скопировать пароль

## Установка зависимостей

```bash
uv sync
```

## Запуск

### TUI-режим

```bash
uv run pwdmng
```

Если запустить без подкоманды — откроется TUI.

### CLI-режим

Все CLI-команды интерактивно запрашивают мастер-пароль.

Список записей:

```bash
uv run pwdmng list
```

Добавить запись:

```bash
uv run pwdmng add --name github --username mylogin --secret "mypassword" --notes "work account"
```

Скопировать логин в буфер обмена:

```bash
uv run pwdmng copy-login --name github
```

Скопировать пароль в буфер обмена:

```bash
uv run pwdmng copy-password --name github
```

Использовать кастомный путь к vault:

```bash
uv run pwdmng --vault ./vault/vault.bin list
```

## Формат записи

Каждая запись содержит:

- `name` — сервис (например, github)
- `username` — логин
- `secret` — пароль/секрет
- `notes` — заметки (опционально)

## Примечания

- Если в проекте уже есть legacy-файл `./vault`, приложение поддерживает его автоматически.
- По умолчанию используется путь `./vault/vault.bin` (или legacy `./vault`, если этот файл уже существует).
