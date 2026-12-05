![Channel Newsroom](images/banner-fr.png)

# Channel Newsroom

Un espace éditorial pour la personne qui gère un canal Telegram. Rassemblez les notes de sources, rédigez ou générez un brouillon, vérifiez-le à partir de la source, approuvez le texte final, puis envoyez une publication à la fois.

[Essayez dans votre navigateur](https://davidvoitenko.github.io/channel-newsroom/?lang=fr) · [Tous les fichiers des versions](https://github.com/DavidVoitenko/channel-newsroom/releases/latest)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

## Téléchargement

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip). Décompressez l’archive et ouvrez `Channel Newsroom.app`.
- [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Décompressez l’archive et ouvrez `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Décompressez l’archive et ouvrez `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Décompressez l’archive et lancez `./channel-newsroom` depuis le répertoire extrait.

## Essayez la démo

L’app ouvre le navigateur par défaut. Dans l’en-tête, choisissez la langue avec **Langue**, puis **File d’attente de démonstration**. Ouvrez une actualité fictive, modifiez-la, enregistrez-la et approuvez-la. La démo a une file distincte. Aucun compte ni clé API n’est requis. Les requêtes aux modèles et l’envoi à Telegram sont désactivés. La démo se réinitialise au rechargement.

## Publiez votre premier message

1. Passez à **Ma file d’attente**. Saisissez un titre, une URL source facultative et le texte. Choisissez **Ajouter le brouillon**. Vous pouvez aussi importer des fichiers JSON, RSS ou Atom encodés en UTF-8 et pesant jusqu’à 1 Mo avec **Importer depuis un fichier** → **Importer les brouillons** ou en ligne de commande.
2. Vérifiez la source, modifiez le texte et approuvez le brouillon. Le titre sert de libellé éditorial. Telegram reçoit le corps en texte brut.
3. Créez un bot Telegram avec [@BotFather](https://t.me/BotFather). Ajoutez-le comme administrateur autorisé à publier dans un canal de test que vous contrôlez.
4. Ouvrez **Connexions**. Saisissez le jeton du bot et le nom d’utilisateur du canal, par exemple `@ExampleChannel`, ou un identifiant numérique négatif de discussion. Enregistrez les paramètres.
5. Dans le brouillon approuvé, choisissez **Aperçu pour Telegram**. Vérifiez la destination et le texte exact, puis choisissez **Envoyer sur Telegram** une seule fois.

## Générez un brouillon modifiable

Ouvrez **Connexions** et choisissez un assistant de rédaction. Pour **OpenAI API**, saisissez une [clé de projet](https://platform.openai.com/api-keys) et un modèle disponible. L’utilisation de l’API est facturée séparément. Pour **Codex CLI**, [installez la CLI](https://developers.openai.com/codex/cli/), lancez `codex login` dans un terminal et redémarrez l’application. Saisissez les notes de source, choisissez la langue avec **Langue** dans l’en-tête, puis **Générer un brouillon**. Le titre et l’URL facultative se renseignent dans le formulaire, sans être transmis au fournisseur. La génération lui envoie les notes et la langue. Vérifiez les affirmations et modifiez le résultat avant de l’ajouter à la file. Le titre est obligatoire pour ajouter le brouillon.

## Confidentialité et problèmes de livraison

L’app fonctionne sur `127.0.0.1`. Protégez le lien privé du navigateur et les sauvegardes. SQLite stocke les brouillons et reçus localement sans chiffrement. Les paramètres de connexion Telegram et OpenAI expirent à la fermeture de l’app. Codex gère sa propre connexion. Si Telegram refuse un envoi, vérifiez le bot, la destination et les autorisations avant de renvoyer le brouillon en révision. Si la livraison est incertaine ou interrompue, vérifiez le canal et notez l’identifiant du message Telegram si vous trouvez la publication. L’app ne permet pas de renvoyer une tentative verrouillée.
