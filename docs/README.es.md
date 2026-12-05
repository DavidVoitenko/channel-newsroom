# Channel Newsroom

Un espacio editorial para quien edita un canal de Telegram. Reúne notas de fuentes, escribe o genera un borrador, compruébalo con la fuente, aprueba el texto definitivo y envía una publicación cada vez.

## Descarga

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip). Descomprime el archivo y abre `Channel Newsroom.app`.
- [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Descomprime el archivo y abre `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Descomprime el archivo y abre `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Descomprime el archivo y ejecuta `./channel-newsroom` desde ese directorio.

[Todos los archivos de versiones](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Pruébalo en el navegador](https://davidvoitenko.github.io/channel-newsroom/) · [English](../README.md) · [Português](README.pt.md)

## Prueba la demo

La aplicación abre tu navegador predeterminado. En **Language**, en el encabezado, elige el idioma y luego **Demo queue**. Abre una noticia ficticia, edita el texto, guárdalo y apruébalo. El modo de demostración tiene una cola independiente. No requiere cuenta ni clave de API. Las solicitudes a modelos y el envío a Telegram están desactivados. La demo en línea descarta los cambios al volver a cargar la página.

## Publica tu primera entrada

1. Cambia a **My queue**. Escribe un título, una URL de origen opcional y el texto. Elige **Add draft**. También puedes importar archivos JSON, RSS o Atom codificados en UTF-8 de hasta 1 MB con **Import from file** → **Import drafts** o desde la línea de comandos.
2. Comprueba la fuente, edita el texto y aprueba el borrador. El título sirve como etiqueta editorial. Telegram recibe el cuerpo en texto sin formato.
3. Crea un bot de Telegram con [@BotFather](https://t.me/BotFather). Añádelo como administrador con permiso para publicar en un canal de prueba que controles.
4. Abre **Connections**. Introduce el token del bot y el nombre de usuario del canal, por ejemplo `@ExampleChannel`, o un ID de chat numérico negativo. Guarda la configuración.
5. En el borrador aprobado, elige **Preview for Telegram**. Comprueba el destino y el texto exacto, y luego elige **Send to Telegram** una sola vez.

## Genera un borrador editable

Abre **Connections** y elige un asistente de escritura. Para **OpenAI API**, introduce una [clave de proyecto](https://platform.openai.com/api-keys) y un modelo disponible. El uso de la API se factura por separado. Para **Codex CLI**, [instala la CLI](https://developers.openai.com/codex/cli/), ejecuta `codex login` en una terminal y reinicia la aplicación. Introduce las notas de la fuente, elige el idioma en **Language**, en el encabezado, y pulsa **Generate draft**. El título y la URL opcional se introducen en el formulario, pero no se envían al proveedor. La generación envía las notas y el idioma al proveedor seleccionado. Comprueba las afirmaciones y edita el resultado antes de añadirlo a la cola. El título es obligatorio para añadir el borrador.

## Privacidad y problemas de entrega

La aplicación se ejecuta en `127.0.0.1`. Mantén a salvo el enlace privado del navegador y las copias de seguridad. Los borradores y los recibos se guardan localmente en SQLite sin cifrar. La configuración de conexión con Telegram y OpenAI caduca al cerrar la aplicación. Codex administra su propio inicio de sesión. Si Telegram rechaza un envío, comprueba el bot, el destino y los permisos antes de devolver el borrador a revisión. Si la entrega queda interrumpida o su estado no está claro, revisa directamente el canal y registra el ID del mensaje de Telegram si encuentras la publicación. La aplicación no permite volver a enviar un intento bloqueado.
