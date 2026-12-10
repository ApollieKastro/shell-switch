.PHONY: install install-bin install-desktop uninstall test lint clean

PREFIX ?= $(HOME)/.local
BINDIR = $(PREFIX)/bin
APPDIR = $(PREFIX)/share/applications
SCRIPT = bin/shell-switch
DESKTOP = examples/shell-switch.desktop

install: install-bin install-desktop

install-bin:
	install -Dm755 $(SCRIPT) $(BINDIR)/shell-switch

install-desktop:
	install -Dm644 $(DESKTOP) $(APPDIR)/shell-switch.desktop

uninstall:
	rm -f $(BINDIR)/shell-switch
	rm -f $(APPDIR)/shell-switch.desktop
	@echo "конфиг и логи не удалены: ~/.config/shell-switch, ~/.local/state/shell-switch"

test:
	python3 -m unittest discover -s tests -v

lint:
	@test -z "$$(python3 -m pyflakes $(SCRIPT) 2>&1)" || python3 -m pyflakes $(SCRIPT)
	python3 -m py_compile $(SCRIPT)

clean:
	rm -rf __pycache__ tests/__pycache__ bin/__pycache__
