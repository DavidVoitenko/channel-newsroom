# Channel Newsroom

Tek bir Telegram kanal editörü için editoryal çalışma alanı. Kaynak notlarını toplayın, taslak yazın veya oluşturtun, metni kaynağa göre kontrol edin, son metni onaylayın ve her seferinde tek bir gönderi yayınlayın.

**İndirme**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Arşivi çıkarın ve `Channel Newsroom.app` dosyasını açın.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Arşivi çıkarın ve `Channel Newsroom.exe` dosyasını açın.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Arşivi çıkarın ve çıkarılan dizinde `./channel-newsroom` komutunu çalıştırın.

[Tüm sürüm dosyaları](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Tarayıcıda deneyin](https://davidvoitenko.github.io/channel-newsroom/) · [English](../README.md) · [CLI](cli.md)

## Demoyu deneyin

Uygulama varsayılan tarayıcınızı açar. Dilinizi, ardından **Demo queue** seçeneğini belirleyin. Kurgusal bir hikâyeyi açın, metnini düzenleyin, kaydedin ve onaylayın. Demo modunun ayrı bir kuyruğu vardır. Hesap veya API anahtarı gerekmez. Model istekleri ve Telegram gönderimi devre dışıdır. Çevrimiçi demoda yaptığınız değişiklikler sayfayı yenileyince sıfırlanır.

## İlk gönderinizi yayınlayın

1. **My queue** seçeneğine geçin. Bir başlık, isteğe bağlı bir kaynak URL'si ve metni girin. **Add draft** seçeneğini belirleyin. Yerel JSON, RSS veya Atom dosyalarını içe aktarma komut satırından kullanılabilir.
2. Kaynağı kontrol edin, metni düzenleyin ve taslağı onaylayın. Başlık editör etiketi olarak kullanılır. Telegram'a yalnızca gönderi metni iletilir.
3. [@BotFather](https://t.me/BotFather) ile bir Telegram botu oluşturun. Botu, yönettiğiniz test kanalına gönderi yayınlama izni olan bir yönetici olarak ekleyin.
4. **Connections** bölümünü açın. Bot token'ını ve `@ExampleChannel` gibi kanal kullanıcı adını ya da negatif sayısal chat ID'yi girin. Ayarları kaydedin.
5. Onaylanmış taslakta **Preview for Telegram** seçeneğini belirleyin. Hedefi ve metnin tamamını kontrol edin, ardından **Send to Telegram** seçeneğini bir kez kullanın.

## Düzenlenebilir taslak oluşturun

**Connections** bölümünü açın ve bir yazım asistanı seçin. **OpenAI API** için bir [proje anahtarı](https://platform.openai.com/api-keys) ve kullanılabilir bir model girin. API kullanımı ayrıca ücretlendirilir. **Codex CLI** için [CLI'ı yükleyin](https://developers.openai.com/codex/cli/), terminalde `codex login` komutunu çalıştırın ve uygulamayı yeniden başlatın. Kaynak notlarını ve taslak dilini girip **Generate draft** seçeneğini belirleyin. Oluşturma sırasında seçilen sağlayıcıya kaynak notları ve taslak dili gönderilir. Başlık ve URL formda yer alabilir, sağlayıcıya gönderilmez. İddiaları kaynağa göre doğrulayın ve sonucu düzenleyin. Taslağı kuyruğa eklemek için başlık gerekir.

## Gizlilik ve teslimat sorunları

Uygulama `127.0.0.1` üzerinde çalışır. Özel tarayıcı bağlantınızı ve yedeklerinizi güvende tutun. Taslaklar ve makbuzlar yerel SQLite veritabanında düz metin olarak saklanır. Telegram ve OpenAI bağlantı ayarları uygulamadan çıkınca silinir. Codex oturum açma işlemini kendisi yönetir. Telegram gönderimi reddederse taslağı incelemeye geri almadan önce botu, hedefi ve izinleri kontrol edin. Teslimat kesintiye uğradıysa veya durumu belirsizse kanalı doğrudan kontrol edin ve gönderiyi bulursanız Telegram message ID'yi kaydedin. Kilitlenmiş bir deneme uygulamadan yeniden gönderilemez.
