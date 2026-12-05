![Channel Newsroom](images/banner-pt.png)

# Channel Newsroom

Espaço editorial para quem edita um canal do Telegram. Reúna notas das fontes, escreva ou gere um rascunho, confira-o com a fonte, aprove o texto final e envie uma publicação por vez.

[Experimente no navegador](https://davidvoitenko.github.io/channel-newsroom/?lang=pt) · [Todos os arquivos das versões](https://github.com/DavidVoitenko/channel-newsroom/releases/latest)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

## Download

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip). Extraia o arquivo e abra `Channel Newsroom.app`.
- [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Extraia o arquivo e abra `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Extraia o arquivo e abra `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Extraia o arquivo e execute `./channel-newsroom` no diretório extraído.

## Experimente a demonstração

O app abre o navegador padrão. No cabeçalho, escolha o idioma em **Idioma** e depois **Fila de demonstração**. Abra uma notícia fictícia, edite o texto, salve e aprove. O modo de demonstração tem uma fila separada. Não exige conta nem chave de API. As solicitações a modelos e o envio para o Telegram ficam desativados. A demo online descarta as alterações ao recarregar a página.

## Publique sua primeira postagem

1. Mude para **Minha fila**. Informe um título, uma URL de origem opcional e o texto. Escolha **Adicionar rascunho**. Também é possível importar JSON, RSS ou Atom em UTF-8 até 1 MB com **Importar de arquivo** → **Importar rascunhos** ou pela linha de comando.
2. Confira a fonte, edite o texto e aprove o rascunho. O título funciona como identificação editorial. O Telegram recebe o corpo como texto simples.
3. Crie um bot do Telegram com [@BotFather](https://t.me/BotFather). Adicione-o como administrador com permissão para publicar em um canal de teste sob seu controle.
4. Abra **Conexões**. Informe o token do bot e o nome de usuário do canal, como `@ExampleChannel`, ou um ID numérico negativo do chat. Salve as configurações.
5. No rascunho aprovado, escolha **Prévia para o Telegram**. Confira o destino e o texto exato, depois escolha **Enviar para o Telegram** uma única vez.

## Gere um rascunho editável

Abra **Conexões** e escolha um assistente de escrita. Para **OpenAI API**, informe uma [chave de projeto](https://platform.openai.com/api-keys) e um modelo disponível. O uso da API é cobrado à parte. Para **Codex CLI**, [instale a CLI](https://developers.openai.com/codex/cli/), execute `codex login` em um terminal e reinicie o app. Informe as notas da fonte, escolha o idioma em **Idioma**, no cabeçalho, e então **Gerar rascunho**. O título e a URL opcional ficam no formulário. A geração envia as notas e o idioma ao provedor escolhido. Verifique as afirmações e edite o resultado antes de adicioná-lo à fila. O título é obrigatório para adicionar o rascunho.

## Privacidade e problemas de entrega

O app é executado em `127.0.0.1`. Proteja o link privado do navegador e os backups. Rascunhos e comprovantes ficam armazenados localmente em SQLite sem criptografia. As configurações de conexão do Telegram e da OpenAI expiram quando você fecha o app. O Codex gerencia o próprio login. Se o Telegram recusar um envio, confira o bot, o destino e as permissões antes de devolver o rascunho para revisão. Se a entrega for incerta ou interrompida, confira o canal diretamente e registre o ID da mensagem do Telegram caso encontre a postagem. Não é possível reenviar pelo app uma tentativa bloqueada.
