PREFIX  ?= /usr/local
DESTDIR ?=
DATADIR  = $(PREFIX)/share
ID       = io.github.ramosbiro.TuxStyle
VERSION := $(shell sed -n 's/^__version__ = "\(.*\)"/\1/p' tuxstyle/__init__.py)
APP      = $(DESTDIR)$(DATADIR)/tuxstyle/tuxstyle
PYTHON  ?= /usr/bin/python3

.PHONY: menus check install install-user uninstall-user deb rpm dist clean

check:
	$(PYTHON) -m unittest discover -s tests

install:
	install -d $(APP)/icons $(APP)/i18n $(APP)/web $(DESTDIR)$(PREFIX)/bin
	install -m644 tuxstyle/*.py tuxstyle/*.svg $(APP)/
	install -m644 tuxstyle/icons/*.py tuxstyle/icons/*.json tuxstyle/icons/LICENSE-tabler $(APP)/icons/
	install -m644 tuxstyle/i18n/*.py tuxstyle/i18n/*.json $(APP)/i18n/
	install -m644 tuxstyle/web/* $(APP)/web/
	install -d $(APP)/start/contents/ui $(APP)/start/contents/config
	install -m644 tuxstyle/start/metadata.json $(APP)/start/
	install -m644 tuxstyle/start/contents/ui/* $(APP)/start/contents/ui/
	install -m644 tuxstyle/start/contents/config/* $(APP)/start/contents/config/
	if [ -f tuxstyle/qt/tuxstyle.so ]; then install -Dm644 tuxstyle/qt/tuxstyle.so $(APP)/qt/tuxstyle.so; fi
	install -d $(APP)/tasks/contents/ui $(APP)/tasks/contents/config
	install -m644 tuxstyle/tasks/metadata.json $(APP)/tasks/
	install -m644 tuxstyle/tasks/contents/ui/* $(APP)/tasks/contents/ui/
	install -m644 tuxstyle/tasks/contents/config/* $(APP)/tasks/contents/config/
	sed 's|@datadir@|$(DATADIR)|' data/tuxstyle.in > $(DESTDIR)$(PREFIX)/bin/tuxstyle
	chmod 755 $(DESTDIR)$(PREFIX)/bin/tuxstyle
	install -Dm644 data/$(ID).desktop $(DESTDIR)$(DATADIR)/applications/$(ID).desktop
	install -Dm644 data/$(ID).svg $(DESTDIR)$(DATADIR)/icons/hicolor/scalable/apps/$(ID).svg
	install -Dm644 data/$(ID).metainfo.xml $(DESTDIR)$(DATADIR)/metainfo/$(ID).metainfo.xml
	install -Dm644 data/tuxstyle.1 $(DESTDIR)$(DATADIR)/man/man1/tuxstyle.1
ifndef NO_SYSTEM
	sed 's|@datadir@|$(DATADIR)|' data/install-update.in > $(DESTDIR)$(DATADIR)/tuxstyle/install-update
	chmod 755 $(DESTDIR)$(DATADIR)/tuxstyle/install-update
	install -d $(DESTDIR)$(DATADIR)/polkit-1/actions
	sed 's|@datadir@|$(DATADIR)|' data/$(ID).policy.in > $(DESTDIR)$(DATADIR)/polkit-1/actions/$(ID).policy
endif

# Only your home folder, for read-only systems.
install-user:
	$(MAKE) install PREFIX=$(HOME)/.local NO_SYSTEM=1
	sed -i 's|^Exec=tuxstyle|Exec=$(HOME)/.local/bin/tuxstyle|' $(HOME)/.local/share/applications/$(ID).desktop

uninstall-user:
	-$(HOME)/.local/bin/tuxstyle --back
	-systemctl --user disable --now tuxstyle-update.timer
	rm -f $(HOME)/.config/autostart/$(ID).Tray.desktop
	rm -rf $(HOME)/.local/share/tuxstyle $(HOME)/.local/share/tuxstyle-qt
	rm -f $(HOME)/.local/bin/tuxstyle $(HOME)/.local/share/applications/$(ID).desktop $(HOME)/.local/share/icons/hicolor/scalable/apps/$(ID).svg \
	      $(HOME)/.local/share/metainfo/$(ID).metainfo.xml $(HOME)/.local/share/man/man1/tuxstyle.1 $(HOME)/.config/systemd/user/tuxstyle-update.service $(HOME)/.config/systemd/user/tuxstyle-update.timer

# The style of the context menus, with the oldest Qt 6 that is still in use: it works with the newer ones.
menus:
	mkdir -p tuxstyle/qt
	docker run --rm --security-opt label=disable -v "$(CURDIR)":/work debian:12 sh -ec 'apt-get -qq update >/dev/null; apt-get -qq install -y --no-install-recommends cmake g++ make qt6-base-dev libgl-dev >/dev/null 2>&1; \
	  cmake -S /work/menus -B /tmp/made -DCMAKE_BUILD_TYPE=Release >/dev/null; cmake --build /tmp/made; cp /tmp/made/tuxstyle.so /work/tuxstyle/qt/; chown -R '$$(id -u):$$(id -g)' /work/tuxstyle/qt'

dist:
	mkdir -p dist
	tar czf dist/tuxstyle-$(VERSION).tar.gz --exclude=__pycache__ --transform 's|^|tuxstyle-$(VERSION)/|' tuxstyle menus data tests packaging Makefile LICENSE README.md README.pt-BR.md CHANGELOG.md

deb: ; packaging/deb.sh $(VERSION)
rpm: dist ; packaging/rpm.sh $(VERSION)

clean: ; rm -rf dist build
