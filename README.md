# LocalRAG

Posez vos questions à vos documents, directement depuis le terminal, sans qu'aucune donnée ne quitte votre ordinateur.

LocalRAG lit vos fichiers (PDF, Word, Markdown, texte), retrouve les passages qui correspondent à votre question, puis demande à un modèle de langage local de répondre en s'appuyant uniquement sur ces passages. Si la réponse n'est pas dans vos documents, il vous le dit au lieu d'inventer.

## Pourquoi ce projet

J'ai voulu un outil simple pour interroger mes propres documents, sans compte, sans clé API et sans abonnement. Tout fonctionne en local grâce à [Ollama](https://ollama.com), dans un seul fichier Python facile à lire et à modifier.

## Ce dont vous avez besoin

- Python 3.9 ou plus récent
- Ollama installé et en cours d'exécution

## Installation

Téléchargez les deux modèles utilisés par le projet :

```bash
ollama pull nomic-embed-text
ollama pull qwen3:4b-instruct
```

Installez ensuite les bibliothèques Python :

```bash
pip install requests numpy pypdf python-docx
```

## Utilisation

Placez vos documents dans un dossier `docs/` à côté du script, puis lancez :

```bash
python rag.py
```

Au démarrage, le programme lit et analyse vos fichiers. Une fois l'indexation terminée, posez vos questions. Tapez `exit` ou `quit` pour quitter.

Exemple :

```
Indexation terminée : 14 chunks

Ask: Combien de jours de télétravail par semaine ?

Le télétravail est autorisé jusqu'à 3 jours par semaine, après validation du responsable.

Sources:
- politique_conges.docx (page 1)
```

Chaque réponse est suivie des fichiers et des pages dont elle provient, pour que vous puissiez vérifier par vous-même.

## Comment ça fonctionne

Au lancement, vos documents sont découpés en petits passages d'environ 180 mots, qui se chevauchent légèrement pour ne pas couper une idée en deux. Chaque passage est ensuite transformé en une suite de nombres qui représente son sens.

Quand vous posez une question, elle subit la même transformation. Le programme garde les trois passages les plus proches de votre question et les transmet au modèle, avec la consigne de ne répondre qu'à partir de ce texte.

## Personnalisation

Les réglages se trouvent en haut du fichier `rag.py` :

| Paramètre | Valeur par défaut | À quoi ça sert |
|---|---|---|
| `EMBED_MODEL` | `nomic-embed-text` | Comprendre le sens des textes |
| `CHAT_MODEL` | `qwen3:4b-instruct` | Rédiger la réponse |
| `DOCS_DIR` | `docs` | Dossier de vos documents |
| `CHUNK_SIZE` | `180` | Taille d'un passage, en mots |
| `OVERLAP` | `40` | Chevauchement entre deux passages |

Le nombre de passages utilisés pour répondre se règle avec le paramètre `k` de la fonction `retrieve` (3 par défaut). Si les réponses vous semblent incomplètes, essayez 4 ou 5.

## Limites actuelles

- Les tableaux contenus dans les fichiers Word ne sont pas lus.
- Seuls les PDF indiquent un vrai numéro de page. Pour les autres formats, la source affiche « page 1 ».
- Les PDF issus d'un scan, sans texte sélectionnable, ne sont pas pris en charge.
- Les documents sont réanalysés à chaque lancement.
- Le programme ne garde pas la mémoire de la conversation : chaque question est indépendante.

## En cas de problème

**Le programme ne parvient pas à se connecter à Ollama.** Vérifiez qu'Ollama est bien lancé, au besoin avec `ollama serve`.

**Un modèle est introuvable.** Relancez les deux commandes `ollama pull` de la section Installation.

**Le message « Aucun document trouvé » s'affiche.** Vérifiez que le dossier `docs/` existe et qu'il contient des fichiers `.pdf`, `.docx`, `.md` ou `.txt`.

## Pistes d'évolution

- Lire les tableaux des documents Word
- Enregistrer l'index pour éviter de tout réanalyser à chaque lancement
- Ignorer les passages trop éloignés de la question
- Proposer une interface web

## Licence

Libre d'utilisation à des fins personnelles et éducatives.
