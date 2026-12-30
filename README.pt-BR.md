# TuxStyle

**O seu sistema, do seu jeito.** O TuxStyle redesenha os ícones do seu Linux inteiro nas cores que você escolher e guarda cada visual como um *modo*, com o nome que você der.

- **Ícones próprios.** Cerca de cem desenhos, uma silhueta para cada coisa, atendendo quase 3 mil nomes de ícone. As marcas continuam com os ícones delas.
- **Colorido, escuro, claro ou o seu.** Uma cor para tudo, contorno na cor que você quiser e a espessura dele. A prévia muda enquanto você mexe na cor.
- **O resto do sistema também.** Cor de destaque, janelas claras ou escuras, curvas, opacidade dos menus e da barra, onde o ambiente permitir.
- **O modo viaja.** Salve em um arquivo e abra em outro computador.
- **Sem medo.** Tudo fica na sua pasta pessoal, e *Voltar como era* desfaz.

No KDE Plasma funciona tudo (os cantos das janelas precisam do efeito *Rounded Corners*). No GNOME, os ícones, o claro/escuro e o destaque mais próximo dos nove que ele tem. Nos demais, os ícones. Até agora foi testado no KDE Plasma 6 (Fedora); no Debian 13, no Ubuntu 24.04 e no Arch o programa abre e grava os ícones, mas ainda não foi usado dentro de uma sessão completa do GNOME ou do Xfce.

## Instalar

Pegue o pacote na [versão mais recente](https://github.com/ramosbiro/tuxstyle/releases/latest):

- Fedora, openSUSE: `sudo dnf install ./tuxstyle-*.noarch.rpm`
- Debian, Ubuntu, Mint: `sudo apt install ./tuxstyle_*_all.deb`
- Arch: `makepkg -si` com o [packaging/PKGBUILD](packaging/PKGBUILD)
- Qualquer outro, ou sem root: `make install-user`

Ele procura versão nova de hora em hora. A cópia na pasta pessoal se atualiza sozinha; o pacote pede a sua senha.

## Licença

GPL-3.0-or-later. Os símbolos das pastas e os ícones de linha vêm do [Tabler Icons](https://tabler.io/icons) (MIT).
