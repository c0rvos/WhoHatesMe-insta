# Notes de développement

Les commandes de lancement direct figurent dans le [README principal](../README.md).

## Structure

- `api_server.py` : serveur FastAPI local et interface web ; documentation de l'API à `/docs`.
- `frontend/` : interface web statique. Ces fichiers sont inclus dans le paquet Python.
- `main.py` : interface de bureau CustomTkinter.
- `app/services/instagram_service.py` : logique commune aux deux interfaces.
- `../pyproject.toml` : dépendances et commandes de lancement.

## Configuration locale

Les données et le fichier `.env` facultatif se trouvent dans `~/.whohateme/` par défaut. La variable d'environnement `WHOHATEME_DATA_DIR` permet de choisir un autre dossier. Ne publiez jamais les fichiers de session.

| Variable | Défaut | Description |
|---|---|---|
| `API_PORT` | `8000` | Port de l'interface web locale |
| `INSTAGRAM_RATE_LIMIT_DELAY` | `2` | Délai en secondes entre deux désabonnements |
| `INSTAGRAM_LOCALE` | `fr_MA` | Langue et région |
| `INSTAGRAM_COUNTRY` | `MA` | Code pays ISO |
| `INSTAGRAM_COUNTRY_CODE` | `212` | Indicatif téléphonique |
| `INSTAGRAM_TIMEZONE_OFFSET` | `3600` | Décalage horaire en secondes |

## Vérification

Depuis la racine du dépôt :

```sh
uv run --locked --python 3.12 --no-editable --extra desktop --extra test python -m unittest discover -s tests -v
```

Ces tests utilisent le paquet installé, sans se connecter à Instagram.
