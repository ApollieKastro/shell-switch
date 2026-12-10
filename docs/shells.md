# Бэкенды и конфиг

Конфиг лежит в `${XDG_CONFIG_HOME:-~/.config}/shell-switch/shells.json`. Без файла используются дефолты из `bin/shell-switch`.

## Верхний уровень

| Ключ | Тип | По умолчанию | Назначение |
|---|---|---|---|
| `backends` | массив | встроенный список | Оболочки и правила их запуска |
| `selector` | массив строк | автодетект | Команда меню (см. [selectors.md](selectors.md)) |
| `prompt` | строка | `Shell: ` | Приглашение в меню |
| `niri_dir` | строка | `~/.config/niri` | Каталог конфига niri |
| `reload` | массив массивов | `[["niri","msg","action","load-config-file"]]` | Команды перезагрузки конфига после смены хоткеев |

## Бэкенд

| Поле | Обязательное | Назначение |
|---|---|---|
| `id` | да | Идентификатор для `switch <id>`, а также имя файла хоткеев по умолчанию |
| `label` | да | Строка в меню и в выводе `status` |
| `match` | да | Правило, по которому процесс считается этой оболочкой |
| `unit` | — | systemd user-юнит: старт/стоп через `systemctl --user` |
| `start_cmd` | — | Команда запуска, если нет юнита |
| `extra_match` | — | Дополнительные правила, чьи процессы гасятся вместе с оболочкой, но не считаются её запуском |
| `post_start` | — | Команды после старта (например, восстановление обоев) |
| `config_path` | — | Файл, без которого оболочка считается недоступной |
| `keybinds` | — | Имя набора в `~/.config/niri/shells/<имя>.kdl` (по умолчанию `id`) |

Правила `match`:

| Поле | Смысл |
|---|---|
| `exe` | Список допустимых имён исполняемых файлов (`argv[0]` без пути) |
| `config` | Значение после `-c`/`--config` |
| `path_contains` | Подстрока в любом аргументе (для `qs -p .../quickshell/foo`) |
| `requires` | Аргумент, который обязан присутствовать (например, `run`) |

Если заданы `config` и `path_contains` одновременно, достаточно совпадения одного из них. Все правила сопоставляются с реальным argv из `/proc/<pid>/cmdline`, а не с текстом командной строки целиком.

## Примеры

### Юнит systemd

```json
{
  "id": "hyprpanel",
  "label": "HyprPanel",
  "unit": "hyprpanel.service",
  "match": { "exe": ["hyprpanel"] }
}
```

### Quickshell-конфиг без юнита

```json
{
  "id": "ii",
  "label": "illogical-impulse (ii)",
  "start_cmd": ["qs", "-c", "ii", "-n", "-d"],
  "match": { "exe": ["qs"], "config": "ii", "path_contains": "/quickshell/ii" },
  "config_path": "~/.config/quickshell/ii/shell.qml"
}
```

### Оболочка с процессом-компаньоном

Caelestia держит отдельный процесс карусели обоев, его надо гасить вместе с шеллом и поднимать при возврате:

```json
{
  "id": "caelestia",
  "label": "Caelestia",
  "unit": "caelestia-niri.service",
  "match": { "exe": ["qs"], "config": "caelestia", "path_contains": "/quickshell/caelestia" },
  "extra_match": [
    { "exe": ["qs"], "config": "wallpicker", "path_contains": "/quickshell/wallpicker" },
    { "exe": ["caelestia-niri-shim"] }
  ],
  "post_start": [
    ["qs", "-c", "wallpicker", "-n", "-d"],
    ["caelestia-wall", "restore"]
  ]
}
```

### Проверка правил перед добавлением

```bash
pgrep -af caelestia      # найти процесс
tr '\0' ' ' < /proc/$(pgrep -f 'qs -c caelestia' | head -1)/cmdline; echo
```

Затем `shell-switch status` — новая оболочка должна появиться в списке с нужным маркером, а `shell-switch switch <id>` — переключить на неё.

## Хоткеи

`shell-switch` подменяет симлинк `~/.config/niri/shell-keybinds.kdl` на `~/.config/niri/shells/<keybinds>.kdl` и вызывает команду из `reload`. Если каталога `shells` нет, шаг пропускается — инструмент работает и без niri.

Подключение в `~/.config/niri/config.kdl`:

```kdl
include "shell-keybinds.kdl"
include "shell-switch.kdl"
```
