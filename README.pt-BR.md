# TuxStyle

**O seu Linux, do seu jeito.** Ícones, janelas, menus, barra e efeitos de janela nas cores que você escolher. Um botão muda tudo, outro volta como era.

![Uma área de trabalho que troca de visual sozinha: colorido, neon, tangerina, rubi, oceano, sakura e ouro, cada um com outro efeito de janela](docs/img/show.webp)

**[Experimente no site, antes de instalar qualquer coisa](https://ramosbiro.github.io/tuxstyle/?lang=pt)** · [Instalar](#instalar) · [In English](README.md)

## As janelas entram em cena

São 43 efeitos ao abrir, fechar, minimizar, maximizar, arrastar e redimensionar, no KDE Plasma. Cada um com seus ajustes e duas cores. Escolha vários para o mesmo momento, e eles tocam em sequência ou por sorteio.

![Vinte e quatro dos efeitos, entre eles fogo, portal, estilhaçar, chuva de códigos, gelo, raio, buraco negro, confete, bolhas e velocidade da luz](docs/img/effects-pt.webp)

## Um desenho para cada coisa, em qualquer cor

Cerca de 170 desenhos próprios atendem quase 3 mil nomes de ícone. Os programas ficam com o logotipo deles, dentro da nossa moldura se você quiser.

![Parede de ícones que passa das cores originais para roxo, laranja, verde-água, rosa, vermelho e dourado](docs/img/icons.webp)

## Cada visual é um modo com nome

Colorido, escuro, claro ou o seu. Uma cor para tudo, e depois você troca só o que quiser: fundo, barra de título, botões, bordas, curva, opacidade, menu iniciar, barra e até o relógio. O modo vira um arquivo e vai para outro computador. No KDE Plasma, também é possível escolher, item por item, o que aparece ao lado do relógio, o que fica no balão da seta e o que não aparece.

![Nove visuais: Colorido, Neon, Tangerina, Rubi, Oceano, Sakura, Ouro, Limão e Tinta](docs/img/looks.webp)

## Um menu iniciar próprio

No KDE Plasma, o TuxStyle traz o próprio menu iniciar. Um aplicativo arrastado sobre outro cria um grupo, que abre sobre o menu com a mesma borda e a mesma curva. Aplicativos de A a Z, coluna lateral completa, só com ícones ou oculta, usados recentemente, botões do rodapé à escolha, e nome e ícone de cada item alterados ali mesmo. Feito para o dedo tanto quanto para o mouse, e um botão devolve o menu do Plasma.

![O menu iniciar do TuxStyle: favoritos com grupos, um grupo aberto, as opções de um aplicativo e a lista de A a Z](docs/img/start.webp)

## Uma barra de tarefas própria

Os aplicativos da barra, também no KDE Plasma: janelas ao vivo ao passar o mouse, opções com a borda e a curva do tema, uma linha para cada janela, o número de notificações no ícone e o andamento de uma cópia abaixo dele. Segure um aplicativo para ver as opções e continue segurando para mover. Um botão devolve a do Plasma.

![A barra de tarefas do TuxStyle: duas janelas de um aplicativo, ao vivo, e as opções](docs/img/bar.webp)

## Menus de contexto também

Os menus dos programas em Qt 6, da área de trabalho e da barra usam a borda, a curva e o fundo do modo, com linhas mais altas no toque. Na barra de tarefas, cada programa aberto pode ser fechado ou, quando não responde, encerrado.

## Texto, como num editor

Fonte, tamanho, negrito e itálico. A cor e a opacidade das letras, a sombra, o brilho e o contorno, cada um com sua cor e intensidade. No KDE Plasma vale para todas as janelas, barras de título e menus.

## Transparente só onde você quiser

De 0 a 100, cada um por conta própria: a janela inteira, só o fundo dela (ícones e letras ficam firmes), a barra de título, as bordas, os ícones e os menus.

## Uma prévia que funciona

Uma pequena área de trabalho com todos os ícones. Toque na parte que quer mudar, segure um ícone para abrir o menu, arraste a janela, abra o menu iniciar. Tudo fica na sua pasta pessoal, e *Voltar como era* desfaz.

![A janela do TuxStyle: uma pequena área de trabalho e, ao lado, as cores da janela em uso](docs/img/window.webp)

## Em cada ambiente

No KDE Plasma funciona tudo (os cantos das janelas precisam do efeito *Rounded Corners*). Nos outros, cada ambiente permite uma parte, e o que ele não permite aparece apagado na janela do programa; a tabela completa está no [README em inglês](README.md). No GNOME, a barra de cima precisa da extensão *User Themes* e a posição da barra precisa da *Dash to Dock*. O que já estava aberto pega o visual novo quando abrir de novo. No LXQt, numa conta que nunca teve ícones próprios, saia e entre uma vez para os ícones aparecerem.

![GNOME em roxo, Cinnamon em laranja, Budgie em rosa, Xfce em azul, MATE em dourado e LXQt em vermelho](docs/img/desktops.webp)

Testado em sessão completa, com foto de antes, depois e da volta: KDE Plasma 6, GNOME 48, Cinnamon, MATE, Xfce, LXQt e Budgie. Instalado e aberto em sistemas limpos: Debian 13, Ubuntu 24.04, Fedora, Arch, openSUSE Tumbleweed, Linux Mint 22 e Alpine. Nos demais, só foi conferido o que o programa grava: [conte como foi](https://github.com/ramosbiro/tuxstyle/issues/new/choose).

## Instalar

Pegue o pacote na [versão mais recente](https://github.com/ramosbiro/tuxstyle/releases/latest):

- Fedora, openSUSE: `sudo dnf install ./tuxstyle-*.noarch.rpm`
- Debian, Ubuntu, Mint: `sudo apt install ./tuxstyle_*_all.deb`
- Arch: `makepkg -si` com o [packaging/PKGBUILD](packaging/PKGBUILD)
- Qualquer outro, ou sem root: `make install-user`

Ele procura versão nova de hora em hora. A cópia na pasta pessoal se atualiza sozinha; o pacote pede a sua senha.

## Tecnologia

- **Stack:** Python, GTK 3 e WebKitGTK na janela; JavaScript e WebGL na prévia; GLSL, QML e scripts do KWin no KDE Plasma. Sem framework e sem nada para compilar.
- **Ideia central:** um modo é uma descrição única e conferida do visual. Uma classe para cada família de ambientes a traduz para os ajustes nativos, e antes anota como tudo estava, para a volta.
- **Efeitos:** a prévia e o KWin executam o mesmo código de shader.
- **Qualidade:** 46 testes automatizados, executados em cinco imagens de Debian, Ubuntu e Fedora. As atualizações são conferidas por SHA-256.

As decisões, os números e os limites estão em [TECNOLOGIA.md](TECNOLOGIA.md).

## Apoie
Este projeto é feito por uma pessoa só, nas horas livres, e é gratuito, sem anúncios e sem cadastro. Se ele foi útil para você, o seu apoio, de qualquer valor, ajuda a dar continuidade ao trabalho. **[Apoiar por Pix](https://ramosbiro.github.io/apoio/?lang=pt)**

## Licença

GPL-3.0-or-later. Os símbolos das pastas e os ícones do sistema vêm do [Tabler Icons](https://tabler.io/icons) (MIT).
