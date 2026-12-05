![Channel Newsroom](images/banner-es.png)

# Channel Newsroom

Espacio editorial para quien edita un canal de Telegram. Reúne notas de fuentes, escribe o genera un borrador, compruébalo con la fuente, aprueba el texto definitivo y envía una publicación cada vez.

[Pruébalo en el navegador](https://davidvoitenko.github.io/channel-newsroom/?lang=es) · [Todos los archivos de versiones](https://github.com/DavidVoitenko/channel-newsroom/releases/latest)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

## Descarga

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip). Descomprime el archivo y abre `Channel Newsroom.app`.
- [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Descomprime el archivo y abre `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Descomprime el archivo y abre `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Descomprime el archivo y ejecuta `./channel-newsroom` desde ese directorio.

## Prueba la demo

La app abre el navegador predeterminado. En **Idioma**, elige el idioma y luego **Cola de demostración**. Abre una noticia ficticia, edítala, guárdala y apruébala. La demo tiene una cola separada. No requiere cuenta ni clave API. Las solicitudes a modelos y el envío a Telegram están desactivados. La demo se restablece al recargar la página.

## Publica tu primera entrada

1. Cambia a **Mi cola**. Escribe un título, una URL de origen opcional y el texto. Elige **Añadir borrador**. También puedes importar archivos JSON, RSS o Atom codificados en UTF-8 de hasta 1 MB con **Importar desde un archivo** → **Importar borradores** o desde la línea de comandos.
2. Comprueba la fuente, edita el texto y aprueba el borrador. El título sirve como etiqueta editorial. Telegram recibe el cuerpo en texto sin formato.
3. Crea un bot de Telegram con [@BotFather](https://t.me/BotFather). Añádelo como administrador con permiso para publicar en un canal de prueba que controles.
4. Abre **Conexiones**. Introduce el token del bot y el nombre de usuario del canal, por ejemplo `@ExampleChannel`, o un ID de chat numérico negativo. Guarda la configuración.
5. En el borrador aprobado, elige **Vista previa para Telegram**. Comprueba el destino y el texto exacto, y luego elige **Enviar a Telegram** una sola vez.

## Genera un borrador editable

Abre **Conexiones** y elige un asistente de escritura. Para **OpenAI API**, introduce una [clave de proyecto](https://platform.openai.com/api-keys) y un modelo disponible. El uso de la API se factura por separado. Para **Codex CLI**, [instala la CLI](https://developers.openai.com/codex/cli/), ejecuta `codex login` en una terminal y reinicia la aplicación. Introduce las notas de la fuente, elige el idioma en **Idioma**, en el encabezado, y pulsa **Generar borrador**. El título y la URL opcional se quedan en el formulario. La generación envía las notas y el idioma al proveedor seleccionado. Comprueba las afirmaciones y edita el resultado antes de añadirlo a la cola. El título es obligatorio para añadir el borrador.

## Privacidad y problemas de entrega

La app funciona en `127.0.0.1`. Protege el enlace privado del navegador y las copias de seguridad. SQLite guarda borradores y recibos localmente en texto sin cifrar. La configuración de Telegram y OpenAI caduca al cerrar la app. Codex gestiona su propio inicio de sesión. Si Telegram rechaza un envío, revisa el bot, el destino y los permisos antes de devolver el borrador a revisión. Si el envío se interrumpe o su estado no está claro, revisa el canal y anota el ID del mensaje de Telegram si encuentras la publicación. La app no permite reenviar un intento bloqueado.
