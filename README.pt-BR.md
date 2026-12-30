# TuxStyle

**O seu sistema, do seu jeito.** O TuxStyle redesenha os ícones do seu Linux inteiro nas cores que você escolher e guarda cada visual como um *modo*, com o nome que você der.

**[Experimente no site](https://ramosbiro.github.io/tuxstyle/?lang=pt)**, antes de instalar qualquer coisa.

- **Ícones próprios.** Cerca de 170 desenhos, uma silhueta para cada coisa, atendendo quase 3 mil nomes de ícone. Os programas ficam com o logotipo deles, dentro da nossa moldura se você quiser.
- **Colorido, escuro, claro ou o seu.** Uma cor para tudo, e depois você troca só o que quiser. As cores que você cria ficam salvas na paleta.
- **Janelas.** Fundo, barra de título, botões, transparência e a borda da janela em evidência: ter ou não, a cor e a espessura.
- **Efeitos de janela (KDE Plasma).** Fogo, incinerar, poeira, estilhaços, portal, holograma, chuva de códigos, gelatina, lâmpada mágica e outros, ao abrir, fechar, minimizar, maximizar, arrastar e redimensionar. Cada um com velocidade, intensidade, direção, opacidade e duas cores.
- **Menu iniciar, menus e barra.** Cor, borda, opacidade, curva, lugar na tela e tamanho, até o do relógio.
- **Uma prévia que funciona.** Uma pequena área de trabalho com todos os ícones: segure um para abrir o menu, minimize a janela, abra o menu iniciar.
- **O modo viaja.** Salve em um arquivo e abra em outro computador.
- **Sem medo.** Tudo fica na sua pasta pessoal, e *Voltar como era* desfaz.

No KDE Plasma funciona tudo (os cantos das janelas precisam do efeito *Rounded Corners*). Nos outros, cada ambiente permite uma parte, e o que ele não permite aparece apagado na janela do programa; a tabela completa está no [README em inglês](README.md). No GNOME, a barra de cima precisa da extensão *User Themes* e a posição da barra precisa da *Dash to Dock*. O que já estava aberto pega o visual novo quando abrir de novo. No LXQt, numa conta que nunca teve ícones próprios, saia e entre uma vez para os ícones aparecerem.

![Janela do TuxStyle](docs/img/window.png)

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
