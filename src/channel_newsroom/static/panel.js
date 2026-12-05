'use strict';

function readAccessToken() {
  const key = 'channel-newsroom-access';
  const access = new URLSearchParams(location.hash.slice(1)).get('access');
  if (access !== null) history.replaceState(null, '', location.pathname + location.search);
  try {
    if (access !== null) sessionStorage.setItem(key, access);
    return sessionStorage.getItem(key);
  } catch {
    // Storage may be disabled. Keep access for the current page only.
    return access;
  }
}

const accessToken = readAccessToken();
window.addEventListener('hashchange', () => {
  if (new URLSearchParams(location.hash.slice(1)).has('access')) location.reload();
});

const labels = {
  en: {
    forbidden: 'Open this panel using its private link.',
    title: 'Editorial review',
    language: 'Language',
    addTitle: 'New draft',
    draftTitle: 'Title',
    source: 'Source URL',
    body: 'Draft text',
    add: 'Add draft',
    draftsTitle: 'Drafts',
    empty: 'No drafts yet.',
    decision: 'Decision',
    draft: 'Awaiting review',
    approve: 'Approve',
    return: 'Request changes',
    approved: 'Approved',
    returned: 'Changes requested',
    sending: 'Sending',
    sent: 'Sent',
    uncertain: 'Delivery uncertain',
    rejected: 'Delivery rejected',
    submitting: 'Saving…',
    saved: 'Saved.',
    not_found: 'This draft no longer exists.',
    invalid_draft: 'Check the title, source URL and text, or reload the draft if its status changed.',
    too_large: 'The request exceeds 64 KiB. Shorten the draft and try again.',
    error: 'Could not complete the request. Reload the page and try again.',
  },
  ru: {
    forbidden: 'Откройте панель по приватной ссылке.',
    title: 'Редакционная проверка',
    language: 'Язык',
    addTitle: 'Новый черновик',
    draftTitle: 'Заголовок',
    source: 'Ссылка на источник',
    body: 'Текст черновика',
    add: 'Добавить черновик',
    draftsTitle: 'Черновики',
    empty: 'Черновиков пока нет.',
    decision: 'Решение',
    draft: 'На проверке',
    approve: 'Одобрить',
    return: 'На доработку',
    approved: 'Одобрено',
    returned: 'На доработке',
    sending: 'Отправляется',
    sent: 'Отправлено',
    uncertain: 'Статус отправки неизвестен',
    rejected: 'Отправка отклонена',
    submitting: 'Сохраняется…',
    saved: 'Сохранено.',
    not_found: 'Этот черновик больше не существует.',
    invalid_draft: 'Проверьте заголовок, ссылку и текст. Если статус изменился, обновите страницу.',
    too_large: 'Запрос превышает 64 КиБ. Сократите черновик и попробуйте снова.',
    error: 'Не удалось выполнить запрос. Обновите страницу и попробуйте снова.',
  },
  uk: {
    forbidden: 'Відкрийте панель за приватним посиланням.',
    title: 'Редакторська перевірка',
    language: 'Мова',
    addTitle: 'Нова чернетка',
    draftTitle: 'Заголовок',
    source: 'Посилання на джерело',
    body: 'Текст чернетки',
    add: 'Додати чернетку',
    draftsTitle: 'Чернетки',
    empty: 'Чернеток поки немає.',
    decision: 'Рішення',
    draft: 'На перевірці',
    approve: 'Схвалити',
    return: 'Повернути на доопрацювання',
    approved: 'Схвалено',
    returned: 'На доопрацюванні',
    sending: 'Надсилається',
    sent: 'Надіслано',
    uncertain: 'Стан надсилання невідомий',
    rejected: 'Надсилання відхилено',
    submitting: 'Зберігається…',
    saved: 'Збережено.',
    not_found: 'Цієї чернетки більше немає.',
    invalid_draft: 'Перевірте заголовок, посилання й текст. Якщо стан змінився, оновіть сторінку.',
    too_large: 'Запит перевищує 64 КіБ. Скоротіть чернетку й спробуйте ще раз.',
    error: 'Не вдалося виконати запит. Оновіть сторінку та спробуйте ще раз.',
  },
  "es": {
    "forbidden": "Abre el panel con su enlace privado.",
    "title": "Revisión editorial",
    "language": "Idioma",
    "addTitle": "Nuevo borrador",
    "draftTitle": "Título",
    "source": "URL de origen",
    "body": "Texto del borrador",
    "add": "Añadir borrador",
    "draftsTitle": "Borradores",
    "empty": "Aún no hay borradores.",
    "decision": "Decisión",
    "draft": "Pendiente de revisión",
    "approve": "Aprobar",
    "return": "Devolver para revisión",
    "approved": "Aprobado",
    "returned": "Devuelto para revisión",
    "sending": "Enviando",
    "sent": "Enviado",
    "uncertain": "Entrega incierta",
    "rejected": "Entrega rechazada",
    "submitting": "Guardando…",
    "saved": "Guardado.",
    "not_found": "Este borrador ya no existe.",
    "invalid_draft": "Comprueba el título, la URL de origen y el texto, o vuelve a cargar el borrador si su estado ha cambiado.",
    "too_large": "La solicitud supera los 64 KiB. Acorta el borrador e inténtalo de nuevo.",
    "error": "No se pudo completar la solicitud. Vuelve a cargar la página e inténtalo de nuevo."
  },
  "pt": {
    "forbidden": "Abra o painel com o seu link privado.",
    "title": "Revisão editorial",
    "language": "Idioma",
    "addTitle": "Novo rascunho",
    "draftTitle": "Título",
    "source": "URL de origem",
    "body": "Texto do rascunho",
    "add": "Adicionar rascunho",
    "draftsTitle": "Rascunhos",
    "empty": "Ainda não há rascunhos.",
    "decision": "Decisão",
    "draft": "Aguardando revisão",
    "approve": "Aprovar",
    "return": "Devolver para revisão",
    "approved": "Aprovado",
    "returned": "Devolvido para revisão",
    "sending": "Enviando",
    "sent": "Enviado",
    "uncertain": "Entrega incerta",
    "rejected": "Entrega rejeitada",
    "submitting": "Salvando…",
    "saved": "Salvo.",
    "not_found": "Este rascunho não existe mais.",
    "invalid_draft": "Confira o título, a URL de origem e o texto, ou recarregue o rascunho se o status tiver mudado.",
    "too_large": "A solicitação excede 64 KiB. Encurte o rascunho e tente novamente.",
    "error": "Não foi possível concluir a solicitação. Recarregue a página e tente novamente."
  },
  "de": {
    "forbidden": "Öffne das Panel über den privaten Link.",
    "title": "Redaktionelle Prüfung",
    "language": "Sprache",
    "addTitle": "Neuer Entwurf",
    "draftTitle": "Titel",
    "source": "Quell-URL",
    "body": "Entwurfstext",
    "add": "Entwurf hinzufügen",
    "draftsTitle": "Entwürfe",
    "empty": "Noch keine Entwürfe.",
    "decision": "Entscheidung",
    "draft": "Wartet auf Prüfung",
    "approve": "Freigeben",
    "return": "Zur Überarbeitung zurückgeben",
    "approved": "Freigegeben",
    "returned": "Zur Überarbeitung zurückgegeben",
    "sending": "Wird gesendet",
    "sent": "Gesendet",
    "uncertain": "Zustellung unklar",
    "rejected": "Zustellung abgelehnt",
    "submitting": "Wird gespeichert…",
    "saved": "Gespeichert.",
    "not_found": "Dieser Entwurf ist nicht mehr vorhanden.",
    "invalid_draft": "Prüfe Titel, Quell-URL und Text oder lade den Entwurf erneut, falls sich sein Status geändert hat.",
    "too_large": "Die Anfrage überschreitet 64 KiB. Kürze den Entwurf und versuche es erneut.",
    "error": "Die Anfrage konnte nicht abgeschlossen werden. Lade die Seite neu und versuche es erneut."
  },
  "fr": {
    "forbidden": "Ouvrez le panneau via son lien privé.",
    "title": "Révision éditoriale",
    "language": "Langue",
    "addTitle": "Nouveau brouillon",
    "draftTitle": "Titre",
    "source": "URL de la source",
    "body": "Texte du brouillon",
    "add": "Ajouter le brouillon",
    "draftsTitle": "Brouillons",
    "empty": "Aucun brouillon pour le moment.",
    "decision": "Décision",
    "draft": "En attente de révision",
    "approve": "Approuver",
    "return": "Renvoyer pour révision",
    "approved": "Approuvé",
    "returned": "Renvoyé pour révision",
    "sending": "Envoi en cours",
    "sent": "Envoyé",
    "uncertain": "Livraison incertaine",
    "rejected": "Livraison rejetée",
    "submitting": "Enregistrement…",
    "saved": "Enregistré.",
    "not_found": "Ce brouillon n’existe plus.",
    "invalid_draft": "Vérifiez le titre, l’URL de la source et le texte, ou rechargez le brouillon si son statut a changé.",
    "too_large": "La requête dépasse 64 Kio. Raccourcissez le brouillon et réessayez.",
    "error": "Impossible de terminer la requête. Rechargez la page et réessayez."
  },
  "it": {
    "forbidden": "Apri il pannello tramite il suo link privato.",
    "title": "Revisione editoriale",
    "language": "Lingua",
    "addTitle": "Nuova bozza",
    "draftTitle": "Titolo",
    "source": "URL della fonte",
    "body": "Testo della bozza",
    "add": "Aggiungi bozza",
    "draftsTitle": "Bozze",
    "empty": "Nessuna bozza per ora.",
    "decision": "Decisione",
    "draft": "In attesa di revisione",
    "approve": "Approva",
    "return": "Restituisci per revisione",
    "approved": "Approvata",
    "returned": "Restituita per revisione",
    "sending": "Invio in corso",
    "sent": "Inviata",
    "uncertain": "Consegna incerta",
    "rejected": "Consegna rifiutata",
    "submitting": "Salvataggio…",
    "saved": "Salvata.",
    "not_found": "Questa bozza non esiste più.",
    "invalid_draft": "Controlla il titolo, l’URL della fonte e il testo, oppure ricarica la bozza se il suo stato è cambiato.",
    "too_large": "La richiesta supera 64 KiB. Accorcia la bozza e riprova.",
    "error": "Impossibile completare la richiesta. Ricarica la pagina e riprova."
  },
  "pl": {
    "forbidden": "Otwórz panel za pomocą prywatnego linku.",
    "title": "Recenzja redakcyjna",
    "language": "Język",
    "addTitle": "Nowa wersja robocza",
    "draftTitle": "Tytuł",
    "source": "Adres URL źródła",
    "body": "Tekst wersji roboczej",
    "add": "Dodaj wersję roboczą",
    "draftsTitle": "Wersje robocze",
    "empty": "Brak wersji roboczych.",
    "decision": "Decyzja",
    "draft": "Oczekuje na sprawdzenie",
    "approve": "Zatwierdź",
    "return": "Zwróć do poprawy",
    "approved": "Zatwierdzono",
    "returned": "Zwrócono do poprawy",
    "sending": "Wysyłanie",
    "sent": "Wysłano",
    "uncertain": "Niepewny status dostarczenia",
    "rejected": "Odrzucono dostarczenie",
    "submitting": "Zapisywanie…",
    "saved": "Zapisano.",
    "not_found": "Ta wersja robocza już nie istnieje.",
    "invalid_draft": "Sprawdź tytuł, adres URL źródła i tekst albo wczytaj ponownie wersję roboczą, jeśli zmienił się jej status.",
    "too_large": "Żądanie przekracza 64 KiB. Skróć wersję roboczą i spróbuj ponownie.",
    "error": "Nie udało się wykonać żądania. Wczytaj stronę ponownie i spróbuj jeszcze raz."
  },
  "nl": {
    "forbidden": "Open het paneel via de privélink.",
    "title": "Redactionele beoordeling",
    "language": "Taal",
    "addTitle": "Nieuw concept",
    "draftTitle": "Titel",
    "source": "Bron-URL",
    "body": "Concepttekst",
    "add": "Concept toevoegen",
    "draftsTitle": "Concepten",
    "empty": "Er zijn nog geen concepten.",
    "decision": "Beslissing",
    "draft": "Wacht op beoordeling",
    "approve": "Goedkeuren",
    "return": "Terugsturen voor aanpassing",
    "approved": "Goedgekeurd",
    "returned": "Teruggestuurd voor aanpassing",
    "sending": "Bezig met verzenden",
    "sent": "Verzonden",
    "uncertain": "Bezorging onzeker",
    "rejected": "Bezorging geweigerd",
    "submitting": "Bezig met opslaan…",
    "saved": "Opgeslagen.",
    "not_found": "Dit concept bestaat niet meer.",
    "invalid_draft": "Controleer de titel, bron-URL en tekst, of laad het concept opnieuw als de status is gewijzigd.",
    "too_large": "Het verzoek is groter dan 64 KiB. Maak het concept korter en probeer het opnieuw.",
    "error": "Het verzoek kon niet worden voltooid. Laad de pagina opnieuw en probeer het opnieuw."
  },
  "sv": {
    "forbidden": "Öppna panelen via den privata länken.",
    "title": "Redaktionell granskning",
    "language": "Språk",
    "addTitle": "Nytt utkast",
    "draftTitle": "Titel",
    "source": "Käll-URL",
    "body": "Utkasttext",
    "add": "Lägg till utkast",
    "draftsTitle": "Utkast",
    "empty": "Det finns inga utkast ännu.",
    "decision": "Beslut",
    "draft": "Väntar på granskning",
    "approve": "Godkänn",
    "return": "Skicka tillbaka för ändring",
    "approved": "Godkänt",
    "returned": "Tillbakaskickat för ändring",
    "sending": "Skickar",
    "sent": "Skickat",
    "uncertain": "Osäker leverans",
    "rejected": "Leverans avvisad",
    "submitting": "Sparar…",
    "saved": "Sparat.",
    "not_found": "Det här utkastet finns inte längre.",
    "invalid_draft": "Kontrollera titeln, käll-URL:en och texten, eller läs in utkastet igen om statusen har ändrats.",
    "too_large": "Begäran överskrider 64 KiB. Korta ned utkastet och försök igen.",
    "error": "Begäran kunde inte slutföras. Läs in sidan igen och försök igen."
  },
  "tr": {
    "forbidden": "Paneli özel bağlantısıyla açın.",
    "title": "Editoryal inceleme",
    "language": "Dil",
    "addTitle": "Yeni taslak",
    "draftTitle": "Başlık",
    "source": "Kaynak URL'si",
    "body": "Taslak metni",
    "add": "Taslak ekle",
    "draftsTitle": "Taslaklar",
    "empty": "Henüz taslak yok.",
    "decision": "Karar",
    "draft": "İnleme bekliyor",
    "approve": "Onayla",
    "return": "Düzenleme için geri gönder",
    "approved": "Onaylandı",
    "returned": "Düzenleme istendi",
    "sending": "Gönderiliyor",
    "sent": "Gönderildi",
    "uncertain": "Teslimat belirsiz",
    "rejected": "Teslimat reddedildi",
    "submitting": "Kaydediliyor…",
    "saved": "Kaydedildi.",
    "not_found": "Bu taslak artık mevcut değil.",
    "invalid_draft": "Başlığı, kaynak URL'sini ve metni kontrol edin veya durumu değiştiyse taslağı yeniden yükleyin.",
    "too_large": "İstek 64 KiB sınırını aşıyor. Taslağı kısaltıp yeniden deneyin.",
    "error": "İstek tamamlanamadı. Sayfayı yenileyip yeniden deneyin."
  },
  "hi": {
    "forbidden": "पैनल को उसके निजी लिंक से खोलें।",
    "title": "संपादकीय समीक्षा",
    "language": "भाषा",
    "addTitle": "नया ड्राफ़्ट",
    "draftTitle": "शीर्षक",
    "source": "स्रोत URL",
    "body": "ड्राफ़्ट का पाठ",
    "add": "ड्राफ़्ट जोड़ें",
    "draftsTitle": "ड्राफ़्ट",
    "empty": "अभी कोई ड्राफ़्ट नहीं है।",
    "decision": "निर्णय",
    "draft": "समीक्षा की प्रतीक्षा में",
    "approve": "मंज़ूर करें",
    "return": "सुधार के लिए वापस भेजें",
    "approved": "मंज़ूर किया गया",
    "returned": "सुधार के लिए लौटाया गया",
    "sending": "भेजा जा रहा है",
    "sent": "भेज दिया गया",
    "uncertain": "डिलीवरी की स्थिति अनिश्चित है",
    "rejected": "डिलीवरी अस्वीकार की गई",
    "submitting": "सहेजा जा रहा है…",
    "saved": "सहेज लिया गया।",
    "not_found": "यह ड्राफ़्ट अब मौजूद नहीं है।",
    "invalid_draft": "शीर्षक, स्रोत URL और पाठ जाँचें, या स्थिति बदल गई हो तो ड्राफ़्ट फिर से लोड करें।",
    "too_large": "अनुरोध 64 KiB से बड़ा है। ड्राफ़्ट छोटा करके फिर कोशिश करें।",
    "error": "अनुरोध पूरा नहीं हो सका। पृष्ठ फिर से लोड करें और दोबारा कोशिश करें।"
  },
  "fil": {
    "forbidden": "Buksan ang panel gamit ang pribadong link nito.",
    "title": "Pagsusuring editoryal",
    "language": "Wika",
    "addTitle": "Bagong draft",
    "draftTitle": "Pamagat",
    "source": "URL ng pinagmulan",
    "body": "Teksto ng draft",
    "add": "Magdagdag ng draft",
    "draftsTitle": "Mga draft",
    "empty": "Wala pang mga draft.",
    "decision": "Pasya",
    "draft": "Naghihintay ng pagsusuri",
    "approve": "Aprubahan",
    "return": "Ibalik para ayusin",
    "approved": "Naaprubahan",
    "returned": "Ibinalik para ayusin",
    "sending": "Ipinapadala",
    "sent": "Naipadala",
    "uncertain": "Hindi tiyak ang paghahatid",
    "rejected": "Tinanggihan ang paghahatid",
    "submitting": "Sine-save…",
    "saved": "Na-save.",
    "not_found": "Wala na ang draft na ito.",
    "invalid_draft": "Tingnan ang pamagat, URL ng pinagmulan, at teksto, o i-reload ang draft kung nagbago ang status nito.",
    "too_large": "Higit sa 64 KiB ang kahilingan. Paikliin ang draft at subukan muli.",
    "error": "Hindi nakumpleto ang kahilingan. I-reload ang pahina at subukan muli."
  },
  "id": {
    "forbidden": "Buka panel melalui tautan pribadinya.",
    "title": "Tinjauan editorial",
    "language": "Bahasa",
    "addTitle": "Draf baru",
    "draftTitle": "Judul",
    "source": "URL sumber",
    "body": "Teks draf",
    "add": "Tambahkan draf",
    "draftsTitle": "Draf",
    "empty": "Belum ada draf.",
    "decision": "Keputusan",
    "draft": "Menunggu peninjauan",
    "approve": "Setujui",
    "return": "Kembalikan untuk diperbaiki",
    "approved": "Disetujui",
    "returned": "Dikembalikan untuk diperbaiki",
    "sending": "Mengirim",
    "sent": "Terkirim",
    "uncertain": "Status pengiriman tidak pasti",
    "rejected": "Pengiriman ditolak",
    "submitting": "Menyimpan…",
    "saved": "Tersimpan.",
    "not_found": "Draf ini sudah tidak ada.",
    "invalid_draft": "Periksa judul, URL sumber, dan teks, atau muat ulang draf jika statusnya berubah.",
    "too_large": "Permintaan melebihi 64 KiB. Persingkat draf dan coba lagi.",
    "error": "Permintaan tidak dapat diselesaikan. Muat ulang halaman dan coba lagi."
  }
};

const language = document.getElementById('language');
const newDraft = document.getElementById('new-draft');
const drafts = document.getElementById('drafts');
const status = document.getElementById('status');
const addButton = newDraft.querySelector('button');
const chooseLanguage = code => Object.hasOwn(labels, code);
const preferredLanguage = navigator.languages.map(value => value.toLowerCase().split('-')[0]);
const queryLanguage = new URLSearchParams(location.search).get('lang');
language.value = [queryLanguage, ...preferredLanguage].find(chooseLanguage) || 'en';

const reviewActions = {
  draft: ['approve', 'return'],
  returned: ['approve', 'return'],
  approved: ['return'],
  rejected: ['return'],
};
const busy = new Set();
const queue = new Map();
const pendingText = new Map();
let loaded = false;
let csrfToken;
let message = '';

function add(parent, tag, value) {
  const element = document.createElement(tag);
  if (value !== undefined) element.textContent = value;
  parent.append(element);
  return element;
}

function fitTextarea(textarea) {
  textarea.style.boxSizing = 'border-box';
  textarea.style.maxWidth = '100%';
}

function showMessage(key) {
  message = key;
  const translations = labels[language.value];
  status.textContent = key ? translations[key] || translations.error : '';
}

async function request(path, data) {
  if (!accessToken) throw new Error('forbidden');
  const headers = {'X-Panel-Token': accessToken};
  const options = {headers, mode: 'same-origin', redirect: 'error'};
  if (data !== undefined) {
    options.method = 'POST';
    options.body = JSON.stringify(data);
    headers['Content-Type'] = 'application/json';
    headers['X-CSRF-Token'] = csrfToken;
  }
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}

function renderDrafts() {
  const t = labels[language.value];
  drafts.replaceChildren();
  if (loaded && !queue.size) add(drafts, 'p', t.empty);
  for (const draft of queue.values()) {
    const section = add(drafts, 'section');
    add(section, 'h3', draft.title);
    if (draft.source_url) add(section, 'p', t.source + ' · ' + draft.source_url);
    const state = Object.hasOwn(t, draft.status) ? t[draft.status] : draft.status;
    add(section, 'p', t.decision + ' · ' + state);
    const actions = reviewActions[draft.status];
    if (!actions) {
      for (const line of draft.body.split('\n')) add(section, 'p', line);
      continue;
    }

    const label = add(section, 'label', t.body);
    add(label, 'br');
    const text = add(label, 'textarea');
    text.rows = 8;
    text.cols = 44;
    fitTextarea(text);
    text.disabled = busy.has(draft.id);
    text.value = pendingText.get(draft.id) ?? draft.body;
    text.oninput = () => pendingText.set(draft.id, text.value);
    add(section, 'br');
    for (const action of actions) {
      const button = add(section, 'button', t[action]);
      button.disabled = busy.has(draft.id);
      button.onclick = async () => {
        const body = text.value;
        if (!body.trim()) {
          showMessage('invalid_draft');
          text.focus();
          return;
        }
        busy.add(draft.id);
        showMessage('submitting');
        renderDrafts();
        try {
          const result = await request('/api/drafts/' + draft.id + '/review', {
            action, body, revision: draft.revision,
          });
          queue.set(draft.id, result.draft);
          pendingText.delete(draft.id);
          showMessage('saved');
        } catch (error) {
          showMessage(error.message);
        } finally {
          busy.delete(draft.id);
          renderDrafts();
        }
      };
    }
  }
}

function translate() {
  const lang = language.value;
  document.documentElement.lang = lang;
  document.title = labels[lang].title;
  for (const label of document.querySelectorAll('[data-label]')) {
    label.textContent = labels[lang][label.dataset.label];
  }
  showMessage(message);
  renderDrafts();
}

language.onchange = () => {
  const url = new URL(location.href);
  url.searchParams.set('lang', language.value);
  history.replaceState(null, '', url);
  translate();
};
newDraft.onsubmit = async event => {
  event.preventDefault();
  if (!loaded || addButton.disabled) return;
  const fields = Object.fromEntries(new FormData(newDraft));
  for (const field of newDraft.elements) field.disabled = true;
  showMessage('submitting');
  try {
    const result = await request('/api/drafts', fields);
    const id = result.draft.id;
    const record = pendingText.has(id) || busy.has(id) ? queue.get(id) : result.draft;
    const previous = [...queue];
    queue.clear();
    queue.set(id, record);
    for (const [id, draft] of previous) {
      if (id !== result.draft.id) queue.set(id, draft);
    }
    newDraft.reset();
    showMessage('saved');
    renderDrafts();
  } catch (error) {
    showMessage(error.message);
  } finally {
    for (const field of newDraft.elements) field.disabled = false;
  }
};

document.body.style.overflowWrap = 'anywhere';
fitTextarea(newDraft.elements.body);
translate();
request('/api/drafts').then(result => {
  csrfToken = result.token;
  for (const draft of result.drafts) queue.set(draft.id, draft);
  loaded = true;
  addButton.disabled = false;
  renderDrafts();
}).catch(error => showMessage(error.message));
