![Channel Newsroom](images/banner-hi.png)

# Channel Newsroom

एक Telegram चैनल संपादक का कार्यस्थल। स्रोत नोट जुटाएँ, मसौदा बनाएँ और जाँचें, अंतिम पाठ मंज़ूर करें, फिर पोस्ट भेजें।

[ब्राउज़र में आज़माएँ](https://davidvoitenko.github.io/channel-newsroom/?lang=hi) · [सभी रिलीज़ फ़ाइलें](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [CLI](cli.md)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

**डाउनलोड**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip)। फ़ाइलें निकालें और `Channel Newsroom.app` खोलें।
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip)। फ़ाइल निकालें और `Channel Newsroom.exe` खोलें।
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz)। फ़ाइल निकालें और निकाली गई डायरेक्टरी में `./channel-newsroom` चलाएँ।

## डेमो आज़माएँ

ऐप डिफ़ॉल्ट ब्राउज़र खोलता है। भाषा और **डेमो कतार** चुनें। काल्पनिक कहानी खोलें, पाठ संपादित कर सहेजें और मंज़ूर करें। डेमो की कतार अलग है। खाता या API key नहीं चाहिए। मॉडल अनुरोध और Telegram पर भेजना बंद हैं। ऑनलाइन बदलाव पेज दोबारा लोड करने पर रीसेट होते हैं।

## अपनी पहली पोस्ट प्रकाशित करें

1. **मेरी कतार** पर जाएँ। शीर्षक, वैकल्पिक स्रोत URL और मुख्य पाठ दर्ज करें। **ड्राफ़्ट जोड़ें** चुनें। कतार में जोड़ने के लिए शीर्षक आवश्यक है। GUI में **फ़ाइल से आयात करें** → **ड्राफ़्ट आयात करें** चुनकर या कमांड लाइन से स्थानीय UTF-8 JSON, RSS या Atom फ़ाइल आयात करें। फ़ाइल 1 MB तक की हो सकती है।
2. स्रोत जाँचें, मुख्य पाठ संपादित करें और मसौदे को मंज़ूर करें। शीर्षक संपादक के लिए लेबल है। Telegram पर केवल मुख्य पाठ सादे टेक्स्ट के रूप में जाता है।
3. [@BotFather](https://t.me/BotFather) के साथ Telegram bot बनाएँ। अपने परीक्षण चैनल में पोस्ट करने की अनुमति देकर उसे प्रशासक बनाएँ।
4. **कनेक्शन** खोलें। bot token और चैनल का username, जैसे `@ExampleChannel`, या ऋणात्मक संख्या वाली chat ID दर्ज करें। सेटिंग सहेजें।
5. मंज़ूर किए गए मसौदे में **Telegram के लिए पूर्वावलोकन** चुनें। गंतव्य और पूरा पाठ जाँचें, फिर **Telegram पर भेजें** एक बार चुनें।

## संपादन योग्य मसौदा बनाएँ

**कनेक्शन** खोलें और लेखन सहायक चुनें। **OpenAI API** के लिए [project key](https://platform.openai.com/api-keys) और उपलब्ध model दर्ज करें। API का उपयोग अलग से बिल किया जाता है। **Codex CLI** के लिए [CLI इंस्टॉल करें](https://developers.openai.com/codex/cli/), टर्मिनल में `codex login` चलाएँ और ऐप फिर से शुरू करें। शीर्षक और वैकल्पिक URL फ़ॉर्म में दर्ज करें। हेडर के **भाषा** मेनू से मसौदे की भाषा चुनें, स्रोत नोट दर्ज करें और **ड्राफ़्ट बनाएँ** चुनें। दावों की जाँच करें और मसौदे को कतार में जोड़ने से पहले संपादित करें। मसौदा बनाते समय केवल स्रोत नोट और मसौदे की भाषा चुने गए प्रदाता को भेजी जाती है। शीर्षक और URL जनरेशन के संदर्भ में शामिल नहीं होते।

## गोपनीयता और डिलीवरी की समस्याएँ

ऐप `127.0.0.1` पर चलता है। अपने निजी ब्राउज़र लिंक और बैकअप सुरक्षित रखें। मसौदे और रसीदें स्थानीय SQLite में सादे टेक्स्ट के रूप में रखे जाते हैं। ऐप बंद करने पर Telegram और OpenAI कनेक्शन सेटिंग समाप्त हो जाती हैं। Codex अपना साइन-इन खुद संभालता है। Telegram संदेश भेजने से मना करे तो मसौदे को समीक्षा के लिए वापस भेजने से पहले bot, गंतव्य और अनुमतियाँ जाँचें। डिलीवरी अनिश्चित हो या बीच में रुक जाए तो चैनल सीधे देखें और पोस्ट मिलने पर Telegram message ID दर्ज करें। लॉक किए गए प्रयास को ऐप से दोबारा नहीं भेजा जा सकता।
