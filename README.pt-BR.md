# TuxStyle

**O seu sistema, do seu jeito.** O TuxStyle redesenha os ícones do seu Linux inteiro nas cores que você escolher e guarda cada visual como um *modo*, com o nome que você der.

- **Ícones próprios.** Cerca de cem desenhos, uma silhueta para cada coisa, atendendo quase 3 mil nomes de ícone. As marcas continuam com os ícones delas.
- **Colorido, escuro, claro ou o seu.** Uma cor para tudo, contorno na cor que você quiser e a espessura dele. A prévia muda enquanto você mexe na cor.
- **O resto do sistema também.** Cor de destaque, janelas claras ou escuras, curvas, opacidade dos menus e da barra, onde o ambiente permitir.
- **O modo viaja.** Salve em um arquivo e abra em outro computador.
- **Sem medo.** Tudo fica na sua pasta pessoal, e *Voltar como era* desfaz.

No KDE Plasma funciona tudo (os cantos das janelas precisam do efeito *Rounded Corners*). GNOME, Cinnamon, MATE, Budgie, Xfce e LXQt mudam ícones, claro/escuro, destaque, menus e barra; no GNOME, a barra de cima precisa da extensão *User Themes*, e no LXQt a curva só vale nos programas GTK. No COSMIC, Hyprland, Sway e outros gerenciadores de janelas mudam os ícones e os programas GTK. O que já estava aberto pega a curva, a opacidade e o destaque quando abrir de novo. No LXQt, numa conta que nunca teve ícones próprios, saia e entre uma vez para os ícones aparecerem.

Testado em sessão completa, com foto de antes, depois e da volta: KDE Plasma 6, GNOME 48, Cinnamon, MATE, Xfce, LXQt e Budgie. Instalado e aberto em sistemas limpos: Debian 13, Ubuntu 24.04, Fedora, Arch, openSUSE Tumbleweed, Linux Mint 22 e Alpine. Nos demais, só foi conferido o que o programa grava: [conte como foi](https://github.com/ramosbiro/tuxstyle/issues/new/choose).

## Instalar

Pegue o pacote na [versão mais recente](https://github.com/ramosbiro/tuxstyle/releases/latest):

- Fedora, openSUSE: `sudo dnf install ./tuxstyle-*.noarch.rpm`
- Debian, Ubuntu, Mint: `sudo apt install ./tuxstyle_*_all.deb`
- Arch: `makepkg -si` com o [packaging/PKGBUILD](packaging/PKGBUILD)
- Qualquer outro, ou sem root: `make install-user`

Ele procura versão nova de hora em hora. A cópia na pasta pessoal se atualiza sozinha; o pacote pede a sua senha.

## Licença

GPL-3.0-or-later. Os símbolos das pastas e os ícones de linha vêm do [Tabler Icons](https://tabler.io/icons) (MIT).
