# Channel Newsroom

Workspace para sa editor ng Telegram channel. Magtipon ng source, gumawa at magsuri ng draft, aprubahan ito, at magpadala ng isang post kada beses.

**I-download**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). I-extract at buksan ang `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). I-extract at buksan ang `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). I-extract ang file at patakbuhin ang `./channel-newsroom` mula sa directory.

[Mga file ng lahat ng release](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Subukan sa browser](https://davidvoitenko.github.io/channel-newsroom/) · [English](../README.md) · [CLI](cli.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

## Subukan ang demo

Bubuksan ng app ang default browser. Piliin ang wika at **Demo queue**. Magbukas ng kathang-isip na kuwento, i-edit ang teksto nito, i-save at aprubahan ito. Hiwalay ang demo queue. Hindi kailangan ng account o API key. Naka-disable ang model request at pagpapadala sa Telegram. Nire-reset ito kapag ni-reload ang page.

## I-publish ang una mong post

1. Lumipat sa **My queue**. Maglagay ng pamagat, opsyonal na source URL at katawan ng post. Kailangan ang pamagat para maidagdag ang draft sa queue. Piliin ang **Add draft**. Mag-import ng lokal na UTF-8 JSON, RSS o Atom file hanggang 1 MB sa **Import from file** → **Import drafts** o command line.
2. Suriin ang source, i-edit ang katawan at aprubahan ang draft. Label ng editor ang pamagat. Plain text ang natatanggap ng Telegram.
3. Gumawa ng bot gamit ang [@BotFather](https://t.me/BotFather). Gawin itong administrator sa pansubok na channel mo para makapag-post ito.
4. Buksan ang **Connections**. Ilagay ang bot token at username ng channel gaya ng `@ExampleChannel`, o isang negatibong numeric chat ID. I-save ang mga setting.
5. Piliin ang **Preview for Telegram** sa aprubadong draft. Suriin ang destinasyon at ang eksaktong teksto, pagkatapos ay piliin nang isang beses ang **Send to Telegram**.

## Gumawa ng draft na puwedeng i-edit

Buksan ang **Connections** at pumili ng writing assistant. Para sa **OpenAI API**, ilagay ang [project key](https://platform.openai.com/api-keys) at isang available na modelo. Hiwalay ang singil sa paggamit ng API. Para sa **Codex CLI**, [i-install ang CLI](https://developers.openai.com/codex/cli/), patakbuhin ang `codex login` sa terminal at i-restart ang app. Ilagay ang pamagat at opsyonal na URL sa form. Piliin ang wika sa **Language** menu ng header, ilagay ang mga tala mula sa source at piliin ang **Generate draft**. Suriin at i-edit ang mga pahayag bago idagdag sa queue. Mga tala mula sa source at wika ng draft lamang ang ipinapadala sa napiling provider. Hindi kasama sa konteksto ng generation ang pamagat at URL.

## Privacy at problema sa pagpapadala

Tumatakbo ang app sa `127.0.0.1`. Ingatan ang pribadong browser link at backup. Nakaimbak sa lokal na SQLite bilang plain text ang mga draft at resibo. Nag-e-expire ang mga setting ng Telegram at OpenAI kapag isinara ang app. Si Codex ang namamahala sa pag-sign in nito. Kung tanggihan ng Telegram ang pagpapadala, tingnan ang bot, destinasyon at mga pahintulot bago ibalik sa review ang draft. Kung hindi tiyak o naputol ang delivery, tingnan ang channel at itala ang Telegram message ID kung makita mo ang post. Hindi na maipapadala muli sa app ang naka-lock na pagtatangka.
