![Channel Newsroom](images/banner-id.png)

# Channel Newsroom

Ruang kerja editorial untuk editor satu kanal Telegram. Kumpulkan catatan sumber, tulis atau buat draf, periksa draf berdasarkan sumbernya, setujui teks final, lalu kirim satu kiriman setiap kali.

[Coba di browser](https://davidvoitenko.github.io/channel-newsroom/?lang=id) · [Semua berkas rilis](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [CLI](cli.md)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

**Unduh**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Ekstrak berkasnya lalu buka `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Ekstrak berkasnya lalu buka `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Ekstrak berkasnya lalu jalankan `./channel-newsroom` dari direktori hasil ekstraksi.

## Coba demo

Aplikasi membuka browser default Anda. Pilih bahasa, lalu pilih **Antrean Demo**. Buka cerita fiktif, edit teksnya, simpan, lalu setujui. Mode demo memiliki antrean terpisah. Mode ini tidak memerlukan akun atau API key. Permintaan model dan pengiriman ke Telegram dinonaktifkan. Perubahan pada demo daring akan direset saat halaman dimuat ulang.

## Terbitkan kiriman pertama

1. Beralih ke **Antrean Saya**. Masukkan judul, URL sumber opsional, dan isi kiriman. Judul wajib diisi untuk menambahkan draf ke antrean. Pilih **Tambahkan draf**. Impor berkas UTF-8 lokal dari JSON, RSS, atau Atom hingga 1 MB melalui **Impor dari file** → **Impor draf** atau command line.
2. Periksa sumbernya, edit isi kiriman, lalu setujui draf. Judul berfungsi sebagai label editor. Telegram menerima isi kiriman sebagai teks biasa.
3. Buat bot Telegram dengan [@BotFather](https://t.me/BotFather). Jadikan bot administrator dengan izin untuk mengirim kiriman di kanal uji yang Anda kendalikan.
4. Buka **Koneksi**. Masukkan token bot dan nama pengguna kanal seperti `@ExampleChannel`, atau ID chat numerik negatif. Simpan pengaturan.
5. Pilih **Pratinjau untuk Telegram** pada draf yang sudah disetujui. Periksa tujuan dan teks persisnya, lalu pilih **Kirim ke Telegram** satu kali.

## Buat draf yang dapat diedit

Buka **Koneksi** dan pilih asisten penulisan. Untuk **OpenAI API**, masukkan [project key](https://platform.openai.com/api-keys) dan model yang tersedia. Penggunaan API ditagih secara terpisah. Untuk **Codex CLI**, [instal CLI](https://developers.openai.com/codex/cli/), jalankan `codex login` di terminal, lalu mulai ulang aplikasi. Masukkan judul dan URL opsional di formulir. Pilih bahasa draf dari menu **Bahasa** di header, masukkan catatan sumber, lalu pilih **Buat draf**. Periksa klaim dan edit hasilnya sebelum menambahkannya ke antrean. Hanya catatan sumber dan bahasa draf yang dikirim ke penyedia terpilih. Judul dan URL tidak disertakan dalam konteks pembuatan draf.

## Privasi dan masalah pengiriman

Aplikasi berjalan di `127.0.0.1`. Jaga keamanan tautan browser pribadi dan cadangan Anda. Draf dan tanda terima disimpan dalam teks biasa di SQLite lokal. Pengaturan koneksi Telegram dan OpenAI berakhir saat Anda menutup aplikasi. Codex mengelola proses masuknya sendiri. Jika Telegram menolak pengiriman, periksa bot, tujuan, dan izinnya sebelum mengembalikan draf untuk ditinjau. Jika status pengiriman tidak pasti atau terputus, periksa kanal secara langsung dan catat Telegram message ID jika kiriman ditemukan. Percobaan yang terkunci tidak dapat dikirim ulang dari aplikasi.
