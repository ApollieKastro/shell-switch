# shell-switch

Быстрое переключение между установленными Wayland desktop shell: текущая оболочка гасится, выбранная поднимается, а вместе с ней меняется набор хоткеев в niri.

```
$ shell-switch menu
● Caelestia
○ Dux Shell (DMS)
○ Noctalia
○ iNiR
○ illogical-impulse (ii)
```

## Возможности

- Один выбор — одна активная оболочка: всё лишнее останавливается, выбранное запускается.
- Работает и с systemd-юнитами (`caelestia-niri.service`, `dms.service`, ...), и с прямым запуском (`qs -c ii -n -d`).
- Определяет запущенные оболочки по argv процесса, а не по тексту командной строки — чужие процессы с похожими словами не трогает.
- Переключает набор хоткеев niri: активная оболочка получает свой файл биндов, остальные отключаются.
- Меню на любом dmenu-совместимом лаунчере: fuzzel, rofi, wofi, vicinae (автодетект по наличию в `PATH`).
- Журнал переключений в `~/.local/state/shell-switch/switch.log`.
- Одна зависимость — Python 3.10+ и стандартная библиотека.

## Поддерживаемые оболочки

| id | Оболочка | Как запускается по умолчанию |
|---|---|---|
| `caelestia` | [Caelestia](https://github.com/caelestia-dots/shell) | `caelestia-niri.service` + `qs -c wallpicker` + `caelestia-wall restore` |
| `dms` | [Dux Shell / DMS](https://github.com/AvengeMedia/DankMaterialShell) | `dms.service` |
| `noctalia` | [Noctalia](https://github.com/noctalia-dev/noctalia-shell) | `noctalia.service` |
| `inir` | [iNiR](https://github.com/snowarch/inir) | `inir.service` |
| `ii` | illogical-impulse | `qs -c ii -n -d` |

Это дефолты из `bin/shell-switch`. Список, команды и правила детекта меняются в `~/.config/shell-switch/shells.json` — см. [docs/shells.md](docs/shells.md).

## Требования

- Linux с Wayland (проверено на niri; логика не привязана к композитору, кроме части с хоткеями).
- Python 3.10+.
- `systemctl --user` для юнит-оболочек.
- Лаунчер для `menu`: fuzzel, rofi, wofi или vicinae. Для `switch`/`status` он не нужен.
- niri — только если нужна смена наборов хоткеев.

## Установка

```bash
git clone https://github.com/ApollieKastro/shell-switch.git
cd shell-switch
make install
```

`make install` кладёт `shell-switch` в `~/.local/bin` и `.desktop`-файл в `~/.local/share/applications`. Префикс меняется: `make install PREFIX=/usr/local` (тогда нужен sudo).

Вручную:

```bash
install -Dm755 bin/shell-switch ~/.local/bin/shell-switch
install -Dm644 examples/shell-switch.desktop ~/.local/share/applications/shell-switch.desktop
```

## Быстрый старт

```bash
shell-switch status          # что запущено и какой набор хоткеев активен
shell-switch list            # доступные id
shell-switch switch dms      # переключиться на DMS
shell-switch menu            # выбрать из меню (fuzzel/rofi/wofi/vicinae)
```

Горячая клавиша — обычный бинд композитора:

```kdl
binds {
    Mod+Shift+D { spawn "shell-switch" "menu"; }
}
```

Пункт «Переключить оболочку» появляется в лаунчере приложений после `make install`.

## Настройка

Конфиг: `~/.config/shell-switch/shells.json` (создаётся вручную, без него работают дефолты). Полная схема — [docs/shells.md](docs/shells.md).

Минимальный пример:

```json
{
  "backends": [
    {
      "id": "caelestia",
      "label": "Caelestia",
      "unit": "caelestia-niri.service",
      "match": { "exe": ["qs"], "config": "caelestia", "path_contains": "/quickshell/caelestia" },
      "post_start": [["caelestia-wall", "restore"]]
    },
    {
      "id": "my-shell",
      "label": "My Shell",
      "start_cmd": ["my-shell", "--daemon"],
      "match": { "exe": ["my-shell"] }
    }
  ]
}
```

Ключи верхнего уровня:

| Ключ | Назначение |
|---|---|
| `backends` | Список оболочек (полностью заменяет дефолтный) |
| `selector` | Команда меню вместо автодетекта, например `["rofi", "-dmenu", "-p", "Оболочка: "]` |
| `prompt` | Текст-приглашение в меню |
| `niri_dir` | Каталог конфига niri (по умолчанию `~/.config/niri`) |
| `reload` | Команда перезагрузки конфига композитора (по умолчанию `niri msg action load-config-file`) |

## Хоткеи в niri

Идея: в `config.kdl` подключается один симлинк `shell-keybinds.kdl`, а `shell-switch` при переключении перенаправляет его на набор активной оболочки и перезагружает конфиг.

```
~/.config/niri/
├── config.kdl
├── shell-keybinds.kdl -> shells/caelestia.kdl
├── shell-switch.kdl
└── shells/
    ├── caelestia.kdl
    ├── dms.kdl
    ├── noctalia.kdl
    ├── inir.kdl
    ├── ii.kdl
    └── empty.kdl
```

В `config.kdl`:

```kdl
include "shell-keybinds.kdl"
include "shell-switch.kdl"
```

В `shell-switch.kdl` — бинд, который остаётся неизменным при любой оболочке:

```kdl
binds {
    Mod+Shift+D repeat=false hotkey-overlay-title="Переключение оболочки" {
        spawn "shell-switch" "menu";
    }
}
```

Наборы хоткеев — обычные kdl-файлы с одним `binds { ... }`. У `dms` набор может быть просто включением:

```kdl
include "/home/user/.config/niri/dms/binds.kdl"
```

Если у оболочки нет своего набора, оставьте `shells/<id>.kdl` пустым или укажите в бэкенде `"keybinds": "empty"`.

Важно: niri применяет последнее объявление для одного сочетания, а `shell-switch` подключает активный набор после основных биндов — поэтому набор оболочки выигрывает. Не кладите бинд переключателя внутрь наборов: он должен жить в `shell-switch.kdl`.

## Лаунчеры

Подробно, с флагами и переменными: [docs/selectors.md](docs/selectors.md).

| Лаунчер | Автодетект | Команда |
|---|---|---|
| fuzzel | да | `fuzzel -d -p "Shell: "` |
| rofi | да | `rofi -dmenu -p "Shell: "` |
| wofi | да | `wofi -d -p "Shell: "` |
| vicinae | да | `vicinae dmenu -p "Shell: "` |

Свой лаунчер задаётся в конфиге:

```json
{ "selector": ["vicinae", "dmenu", "-p", "Оболочка: ", "--no-section", "-W", "520"] }
```

Контракт простой: команда читает строки из stdin, печатает выбранную строку в stdout и выходит с кодом 0. Подойдёт любой dmenu-клон.

## Добавление своей оболочки

1. Узнайте, как оболочка запускается: юнит (`systemctl --user status ...`) или прямая команда.
2. Узнайте, как её опознать в процессах: `pgrep -af`, посмотрите argv (`/proc/<pid>/cmdline`).
3. Добавьте бэкенд в `shells.json` по образцу из [docs/shells.md](docs/shells.md).
4. Если нужны хоткеи — создайте `~/.config/niri/shells/<id>.kdl` и при желании `"keybinds": "<имя>"`.
5. Проверьте: `shell-switch status`, `shell-switch switch <id>`, `shell-switch menu`.

## Как это работает

1. Для каждой оболочки ищется живой процесс по правилу `match`: имя исполняемого файла (`exe`) плюс необязательные `config` (`-c/--config`), `path_contains` (`-p/--path`) и `requires` (аргумент).
2. Все найденные оболочки, кроме выбранной, останавливаются: сначала `systemctl --user stop <unit>`, затем SIGTERM по процессам, через 6 секунд — SIGKILL.
3. Выбранная оболочка перезапускается: юнит через `systemctl --user start`, иначе `start_cmd` в отдельной сессии; после старта выполняются `post_start`-команды.
4. Скрипт ждёт появления процесса до 15 секунд; если не дождался — ошибка и запись в лог.
5. Если есть `~/.config/niri/shells` — подменяется симлинк `shell-keybinds.kdl` и перезагружается конфиг композитора.

Скрипт никогда не трогает процессы других пользователей и не убивает себя и своих родителей.

## Диагностика

| Симптом | Что проверить |
|---|---|
| `оболочка недоступна: нет конфига` | `config_path` в бэкенде, файл действительно существует |
| `не удалось запустить ...` | `systemctl --user status <unit>` или `journalctl --user -u <unit> -n 50` |
| Меню не открывается | установлен ли лаунчер, работает ли `selector` вручную из терминала |
| Хоткеи не меняются | есть ли `~/.config/niri/shells`, подключён ли `include "shell-keybinds.kdl"`, проходит ли `niri validate` |
| Оболочка запускается без окружения | для niri-шимов добавьте `Environment=` в юнит, а не в скрипт |
| Что происходило | `tail ~/.local/state/shell-switch/switch.log` |

## Структура

```
bin/shell-switch                основной скрипт
examples/shells.json            пример конфига со всеми бэкендами
examples/shell-switch.desktop   desktop-файл
examples/niri/                  сниппеты для niri
docs/selectors.md               fuzzel, rofi, wofi, vicinae и свой лаунчер
docs/shells.md                  схема бэкендов и примеры
tests/                          unit-тесты матчера процессов
```

Тесты:

```bash
python3 -m unittest discover -s tests -v
```

## Лицензия

MIT, см. [LICENSE](LICENSE).
