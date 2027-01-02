# TuxStyle: tecnologia

[In English](TECHNOLOGY.md) · [README](README.pt-BR.md)

O TuxStyle muda o visual de um desktop Linux inteiro a partir de uma janela: ícones, cores, bordas e botões das janelas, menus, barra e efeitos. A parte difícil é que cada ambiente guarda essas coisas em um lugar diferente, e alguns nem têm ajuste para elas. O programa traduz uma única descrição, chamada modo, para o que cada ambiente entende, sem root, e guarda o necessário para devolver o sistema ao que era.

## Stack

| Camada | Tecnologia | Por quê |
|---|---|---|
| Programa | Python 3.10 ou mais novo, PyGObject | Já vêm empacotados nas distribuições, com acesso direto ao GSettings e ao D-Bus. Nenhum pacote Python fora delas é necessário. |
| Janela | GTK 3 com WebKitGTK | A prévia é um pequeno desktop que funciona, mais fácil de desenhar com HTML e SVG do que com componentes comuns. |
| Página | JavaScript, CSS e WebGL, sem framework e sem etapa de build | Os arquivos do repositório são os que rodam. |
| Efeitos de janela | GLSL e os efeitos por script do KWin | O desenho roda na placa de vídeo, dentro do gerenciador de janelas. |
| Partes do KDE Plasma | Widgets QML, scripts do KWin, scripts do Plasma | Alcançam o que o Plasma não oferece como ajuste. |
| Outros ambientes | GSettings, `xfconf-query`, arquivos de configuração, CSS do GTK | O lugar nativo de cada um. |
| Ícones | SVG gerado em Python | Um desenho serve para qualquer cor, contorno e canto. |
| Atualização | Timer de usuário do systemd, polkit, SHA-256 | Verificação de hora em hora, e root só para instalar pacote do sistema. |

## Arquitetura

```mermaid
flowchart TD
  page["Página: prévia e controles"] <--> app["app.py: janela GTK"]
  cli["Comandos do terminal"] --> desk
  app --> modes["modes.py: modo conferido"]
  modes --> desk["desktop.py: uma classe por ambiente"]
  desk --> icons["icons: tema em SVG"]
  desk --> kde["KDE Plasma: KWin, Plasma, QML"]
  desk --> gset["GNOME, Cinnamon, MATE, Budgie: GSettings"]
  desk --> files["Xfce, LXQt e outros: xfconf e arquivos"]
  glsl["effects.glsl"] --> page
  glsl --> kde
  desk --> before["Estado guardado, para a volta"]
```

Um **modo** é um dicionário simples com tudo o que a pessoa escolheu, e um valor vazio significa "deixe como está". O [modes.py](tuxstyle/modes.py) confere cada campo, porque um modo pode vir de um arquivo feito por outra pessoa. O [desktop.py](tuxstyle/desktop.py) tem uma classe comum, `Desktop`, com a ordem do trabalho (ler, anotar, aplicar, assentar), e uma classe para cada família de ambientes. Cada classe declara em `can` o que consegue mudar, e a janela mostra o resto apagado.

A página e o programa trocam pequenas mensagens em JSON. A página nunca mexe no sistema: ela pede, e o Python decide.

## Decisões de engenharia

1. **O mesmo shader na prévia e no desktop.** Uma prévia escrita à parte logo deixaria de corresponder ao efeito real. Todos os desenhos por shader ficam em [effects.glsl](tuxstyle/web/effects.glsl), que a página compila com WebGL e o [effects.py](tuxstyle/effects.py) transforma em efeito do KWin. As escolhas são escritas como constantes em um shader para cada momento (abrir, fechar e assim por diante). O que aparece na prévia é o código que roda, e dois momentos nunca dividem valores.
2. **Medir o que se vê, e não a imagem.** Ícones do mesmo tamanho parecem diferentes quando o desenho tem espaço vazio em volta. Um widget invisível, em [sizes.py](tuxstyle/sizes.py), encontra o arquivo de cada ícone da barra, lê os pixels em uma tela de 64 por 64 e encontra a caixa realmente pintada. Pixels muito próximos da cor da barra não contam. O ícone então aumenta ou diminui, dentro de limites, para que todos pareçam do mesmo tamanho.
3. **A volta projetada primeiro.** Na primeira vez, o estado do sistema é anotado, inclusive quais ajustes não tinham valor, para que voltem a não ter. Ao aplicar outro modo, o que só o anterior havia mudado é restaurado antes. No `gtk.css` o programa só mexe em um trecho marcado, em [gtk.py](tuxstyle/gtk.py), e as linhas da pessoa ficam como estavam.
4. **Contornar o cache de ícones do Plasma.** Programas abertos só repintam os ícones quando uma cor muda, e o Plasma guarda cada imagem pelas cores com que foi pintada. O `settled()`, em [desktop.py](tuxstyle/desktop.py), desloca algumas cores em no máximo 3 de 255, para um tom não usado há pouco. Os ícones mudam na hora, e ninguém percebe a diferença. Na volta, as cores originais retornam exatamente.
5. **Estender o shader de outro efeito, só quando ele é reconhecido.** Um fundo translúcido desenhado como efeito separado esticava a imagem enquanto a janela mudava de tamanho. Quando o efeito *Rounded Corners* está instalado, o [overlays.py](tuxstyle/overlays.py) acrescenta o desenho a uma cópia do shader dele, na pasta pessoal. Se o texto não é um que ele conhece, ou se outra pessoa colocou um arquivo ali, nada é mudado e um efeito separado é usado.
6. **Atualização que redesenha o que está em uso.** Código novo não adianta se os arquivos que já estão no desktop vieram da versão antiga. O estado guardado anota qual versão os desenhou, e o `renew()` os refaz após a atualização, sem mudar nada de lugar. A janela só reinicia sozinha depois de algum tempo fora de uso.
7. **Uma página web que não navega.** A página é servida por um endereço que só existe dentro da janela, com política de conteúdo e contexto que não guarda nada, e qualquer outra navegação é recusada, em [app.py](tuxstyle/app.py). Nenhuma porta é aberta.

## Números

Contados neste repositório, versão 0.18.1.

| O quê | Quantidade |
|---|---|
| Python, em `tuxstyle/` (com o QML e os scripts que ele carrega) | 6.288 linhas em 29 arquivos |
| QML e JavaScript do menu iniciar | 873 linhas |
| QML e JavaScript da barra de tarefas | 667 linhas |
| C++ do estilo dos menus de contexto | 228 linhas |
| JavaScript da página (`app.js`, `dress.js`, `motion.js`) | 1.150 linhas |
| Efeitos de janela | 43, dos quais 33 desenhados por shader |
| `effects.glsl` | 397 linhas |
| Desenhos de ícone / nomes de ícone diferentes que eles atendem | 174 / 2.768 |
| Campos de um modo | 89 |
| Idiomas / textos em cada um | 18 / 322 |
| Testes automatizados | 63 |

## Qualidade e publicação

- [Os testes](tests/test_tuxstyle.py) conferem, entre outras coisas, que todo ícone em toda base é um SVG válido, que todo efeito gera um shader completo em cada momento, que os arquivos de configuração voltam como eram e que todos os idiomas estão completos.
- [O CI](.github/workflows/ci.yml) roda os testes em contêineres de Debian 12 e 13, Ubuntu 22.04 e 24.04 e Fedora.
- Uma tag de versão gera o `.deb`, o `.rpm` e o `.tar.gz`, grava o `SHA256SUMS` e cria a release com as notas do changelog. Há também um `PKGBUILD` para o Arch.
- O programa procura versão nova de hora em hora. A cópia na pasta pessoal é trocada depois de conferido o SHA-256. O pacote exige a senha de um administrador: o auxiliar que roda como root recebe só o número da versão, e ele mesmo baixa e confere o arquivo.
- Sessões reais de sete ambientes foram testadas à mão, como conta o [README](README.pt-BR.md).

## Privacidade e segurança

- Não há conta, telemetria nem dados de uso no código.
- **O que sai para a rede:** a procura por versão nova e o download, no GitHub. A procura pode ser desligada. O widget de previsão do tempo, opcional, consulta o Open-Meteo: começa pela cidade do fuso horário do sistema, e envia o nome pesquisado e as coordenadas do lugar.
- **Onde grava:** na pasta pessoal. O root só é usado para instalar ou atualizar um pacote do sistema.
- Modos de outras pessoas passam por uma lista de valores permitidos: cor precisa ser cor, número fica dentro de limites, e fonte é só um nome.
- Ao abrir o arquivo de uma atualização, só os arquivos do programa são extraídos.

## Limites conhecidos

- O KDE Plasma recebe tudo; os outros ambientes recebem a parte que permitem. A [tabela do README em inglês](README.md#on-each-desktop) mostra cada um.
- Os efeitos de janela existem só no KDE Plasma. Nele, os cantos redondos das janelas precisam do efeito *Rounded Corners*.
- Os menus de contexto do TuxStyle alcançam programas em Qt 6 instalados no sistema, em x86_64. Os de Flatpak, GTK e navegadores desenham os próprios.
- A barra de tarefas mostra as janelas ao vivo somente no Wayland; no X11 aparecem os ícones.
- O menu iniciar usa os aplicativos, as categorias e a busca do mesmo modelo que o Plasma usa no menu dele. Essa interface não é pública e pode mudar entre versões.
- O widget que ajusta tamanhos depende da estrutura interna do Plasma 6, que pode mudar entre versões.
- Programas que já estavam abertos podem precisar ser abertos de novo.
- Pantheon, Unity, COSMIC e os gerenciadores de janelas foram conferidos só pelos arquivos que o programa grava.
- Os testes automatizados não abrem uma sessão gráfica. Os pacotes têm soma de verificação, mas não assinatura.

## Licença e créditos

- TuxStyle: [GPL-3.0-or-later](LICENSE).
- Ícones do sistema e símbolos das pastas: [Tabler Icons](https://tabler.io/icons), MIT, © Paweł Kuna ([licença](tuxstyle/icons/LICENSE-tabler)).
- Usados do sistema, não distribuídos aqui: Python, PyGObject, GTK, WebKitGTK, KDE Plasma e KWin. O efeito *Rounded Corners* é um projeto separado.
- Previsão do tempo: Open-Meteo. Fonte do site: Overpass, [SIL Open Font License 1.1](docs/fontes).
