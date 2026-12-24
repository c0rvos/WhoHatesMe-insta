from instagrapi import Client
from instagrapi.exceptions import TwoFactorRequired, LoginRequired, ClientError
from typing import Dict, List, Optional, Callable
from config import DATA_DIR, get_settings
import json
import re
import time
import traceback

settings = get_settings()


class ResilientClient(Client):
    """Client corrigé pour la suppression de qe/sync par Instagram (nov. 2026).

    Les versions d'instagrapi sans le correctif amont #2923 récupèrent la clé
    de chiffrement via GET /qe/sync/, endpoint désormais retiré (404 sans les
    en-têtes ig-set-password-encryption-*), d'où :
        TypeError: int() argument must be ... not 'NoneType'
    Cette surcharge reproduit la stratégie du correctif amont avec des
    primitives disponibles dans toutes les versions : POST launcher/sync
    (transport privé), lecture des en-têtes de last_response, fallback
    qe/sync, et erreur explicite si rien ne fonctionne.
    """

    def password_publickeys(self):
        # 1) Flux amont (#2923) : launcher/sync signé — les en-têtes ig-set-*
        #    y sont présents, y compris sur une réponse 4xx.
        try:
            self.private_request(
                "launcher/sync/",
                {"id": self.uuid, "server_config_retrieval": "1"},
                login=True,
            )
        except ClientError:
            pass  # les en-têtes peuvent être présents malgré l'exception
        last = getattr(self, "last_response", None)
        headers = last.headers if last is not None else {}
        key_id = headers.get("ig-set-password-encryption-key-id")
        pub_key = headers.get("ig-set-password-encryption-pub-key")
        if key_id and pub_key:
            return int(key_id), pub_key

        # 2) Fallback historique : GET qe/sync (encore actif sur certains réseaux)
        try:
            resp = self.public.get("https://i.instagram.com/api/v1/qe/sync/")
            key_id = resp.headers.get("ig-set-password-encryption-key-id")
            pub_key = resp.headers.get("ig-set-password-encryption-pub-key")
            if key_id and pub_key:
                return int(key_id), pub_key
        except Exception:
            pass

        raise ClientError(
            "Instagram n'a renvoyé aucune clé de chiffrement de mot de passe "
            "(launcher/sync et qe/sync). Mettez à jour instagrapi "
            "(pip install -U instagrapi) et réessayez."
        )


class InstagramService:
    def __init__(self):
        self.clients: Dict[str, Client] = {}
        self.sessions_dir = DATA_DIR / "sessions"
        self.exceptions_file = DATA_DIR / "instagram_exceptions.json"
        self.sessions_dir.mkdir(mode=0o700, parents=True, exist_ok=True)

    def _session_file(self, username: str):
        if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
            raise ValueError("Nom d'utilisateur Instagram invalide.")
        return self.sessions_dir / f"{username}.json"

    def save_session_to_file(self, username: str, client: Client):
        """Sauvegarder la session Instagram dans un fichier"""
        session_file = self._session_file(username)
        try:
            with session_file.open('w', encoding='utf-8') as f:
                json.dump(client.get_settings(), f)
        except Exception as e:
            print(f"Error saving session: {e}")

    def load_session_from_file(self, username: str) -> Optional[Client]:
        """Charger la session depuis un fichier"""
        session_file = self._session_file(username)
        try:
            if session_file.is_file():
                cl = ResilientClient()
                with session_file.open('r', encoding='utf-8') as f:
                    cl.set_settings(json.load(f))
                return cl
        except Exception as e:
            print(f"Error loading session: {e}")
        return None

    def load_exceptions(self) -> set:
        """Charger les comptes protégés"""
        try:
            if self.exceptions_file.is_file():
                with self.exceptions_file.open('r', encoding='utf-8') as f:
                    return set(json.load(f))
        except Exception as e:
            print(f"Error loading exceptions: {e}")
        return set()

    def save_exceptions(self, exceptions: set):
        """Sauvegarder les comptes protégés"""
        try:
            with self.exceptions_file.open('w', encoding='utf-8') as f:
                json.dump(sorted(exceptions), f, indent=2)
        except Exception as e:
            print(f"Error saving exceptions: {e}")

    def _friendly_login_error(self, error: Exception) -> str:
        """Traduire les exceptions Instagram en messages compréhensibles"""
        name = type(error).__name__
        msg = str(error)
        lower = msg.lower()

        if "out of date" in lower or name == "ClientNeedsUpgradeError":
            return (
                "Instagram a refusé la connexion (« version de l'application obsolète ») : "
                "blocage temporaire contre les clients non officiels, souvent déclenché "
                "après plusieurs tentatives rapprochées ou depuis une IP signalée.\n\n"
                "Solutions, dans l'ordre :\n"
                "1) Approuvez la connexion depuis l'app Instagram officielle "
                "(Paramètres → Sécurité → Activité de connexion) ou l'e-mail « C'est moi » ;\n"
                "2) Patientez 30-60 minutes sans réessayer ;\n"
                "3) Utilisez la « Connexion par sessionid » (bouton sous le formulaire) ;\n"
                "4) Essayez depuis une autre connexion (ex. partage de connexion mobile)."
            )
        if name in ("BadCredentials", "BadPassword") or "incorrect" in lower or "bad password" in lower:
            return "Identifiants incorrects. Vérifiez votre nom d'utilisateur et votre mot de passe."
        if name in ("ChallengeError", "ChallengeRequired", "ClientChallengeRequired") or "challenge" in lower:
            return (
                "Instagram demande une vérification supplémentaire. Ouvrez l'application "
                "Instagram officielle (ou vos e-mails) et approuvez la nouvelle connexion "
                "(« C'est moi »), puis réessayez."
            )
        if name in ("PleaseWaitFewMinutes", "ClientThrottledError") or "please wait" in lower or "rate limit" in lower:
            return "Trop de tentatives de connexion. Veuillez patienter quelques minutes avant de réessayer."
        if name == "TwoFactorRequired" or "two_factor" in lower:
            return "Code 2FA invalide ou expiré. Générez un nouveau code et réessayez."
        if name == "ReloginAttemptExceeded":
            return "Trop de reconnexions successives. Attendez un peu puis réessayez."
        if name in ("ClientUnauthorizedError", "ClientLoginRequired", "PrivateError") or (
            "unauthorized" in lower or "login_required" in lower
        ):
            return (
                "Session refusée : le sessionid est invalide, expiré ou appartient à un "
                "compte déconnecté. Reconnectez-vous à instagram.com dans votre navigateur, "
                "puis recopiez le cookie sessionid (F12 → Application → Cookies → instagram.com)."
            )
        return f"{name}: {msg}" if name != "Exception" else msg

    def _configure_client(self, cl: Client):
        """Aligner locale/pays/fuseau sur le profil régional (réduit les blocages « version obsolète »)"""
        for setter, value in (
            (cl.set_locale, settings.instagram_locale),
            (cl.set_country, settings.instagram_country),
            (cl.set_country_code, settings.instagram_country_code),
            (cl.set_timezone_offset, settings.instagram_timezone_offset),
        ):
            try:
                setter(value)
            except Exception:
                pass  # selon la version d'instagrapi, certains setters diffèrent

    def login_with_sessionid(self, username: str, sessionid: str) -> Dict:
        """Connexion via le cookie sessionid — contourne le login par mot de passe.

        C'est la parade fiable au blocage « version de l'application obsolète » :
        on réutilise une session déjà ouverte dans le navigateur, sans envoyer
        de mot de passe à Instagram.
        """
        sessionid = (sessionid or "").strip().strip('"').strip("'")
        if len(sessionid) < 30 or not sessionid[:1].isdigit():
            raise Exception(
                "sessionid invalide : collez la valeur complète du cookie "
                "(instagram.com → F12 → Application → Cookies → instagram.com → sessionid)."
            )

        cl = ResilientClient()
        self._configure_client(cl)
        try:
            cl.login_by_sessionid(sessionid)
            real_username = (getattr(cl, "username", None) or username or "").strip().lstrip("@")
            if not real_username:
                raise Exception("Impossible de déterminer le nom d'utilisateur lié à ce sessionid.")

            self.save_session_to_file(real_username, cl)
            self.clients[real_username] = cl
            user_id = getattr(cl, "user_id", None)
            return {
                "success": True,
                "requires_2fa": False,
                "message": "Connexion réussie via sessionid",
                "user_id": str(user_id) if user_id else None,
                "username": real_username,
            }
        except Exception as e:
            traceback.print_exc()
            raise Exception(self._friendly_login_error(e))

    def login(self, username: str, password: str) -> Dict:
        """Login à Instagram avec gestion de session"""
        # Essayer de charger une session existante
        cl = self.load_session_from_file(username)
        if cl:
            try:
                # Vérifier si la session est toujours valide
                cl.get_timeline_feed()
                self.clients[username] = cl
                user_id = cl.user_id
                return {
                    "success": True,
                    "requires_2fa": False,
                    "message": "Session restaurée avec succès",
                    "user_id": str(user_id)
                }
            except Exception:
                # Session expirée, continuer avec un nouveau login
                pass

        # Nouveau login
        cl = ResilientClient()
        self._configure_client(cl)
        try:
            logged = cl.login(username, password)
            if not logged:
                # Rare : Instagram refuse sans lever d'exception
                last = getattr(cl, "last_json", None) or {}
                raise Exception(str(last.get("message") or "Instagram a refusé la connexion sans explication."))

            user_id = cl.user_id_from_username(username)

            # Sauvegarder la session
            self.save_session_to_file(username, cl)

            self.clients[username] = cl
            return {
                "success": True,
                "requires_2fa": False,
                "message": "Connexion réussie",
                "user_id": str(user_id)
            }
        except TwoFactorRequired:
            return {
                "success": False,
                "requires_2fa": True,
                "message": "Code 2FA requis"
            }
        except Exception as e:
            traceback.print_exc()
            raise Exception(self._friendly_login_error(e))

    def verify_2fa(self, username: str, password: str, code: str) -> Dict:
        """Vérifier le code 2FA"""
        cl = ResilientClient()
        self._configure_client(cl)
        try:
            logged = cl.login(username, password, verification_code=code)
            if not logged:
                raise Exception("Instagram a refusé le code fourni.")

            user_id = cl.user_id_from_username(username)

            # Sauvegarder la session
            self.save_session_to_file(username, cl)

            self.clients[username] = cl
            return {
                "success": True,
                "requires_2fa": False,
                "message": "Vérification 2FA réussie",
                "user_id": str(user_id)
            }
        except TwoFactorRequired:
            raise Exception("Code 2FA invalide ou expiré. Générez un nouveau code et réessayez.")
        except Exception as e:
            traceback.print_exc()
            raise Exception(f"Échec de la vérification 2FA: {self._friendly_login_error(e)}")

    def analyze_followers(self, username: str) -> Dict:
        """Analyser les followers et following"""
        cl = self.clients.get(username)
        if not cl:
            raise ValueError("Non connecté. Veuillez vous connecter d'abord.")

        try:
            user_id = cl.user_id_from_username(username)

            print(f"Récupération des followers pour {username}...")
            followers = cl.user_followers(user_id)

            print(f"Récupération des following pour {username}...")
            following = cl.user_following(user_id)

            followers_ids = set(followers.keys())
            following_ids = set(following.keys())
            not_following_back_ids = following_ids - followers_ids

            exceptions = self.load_exceptions()

            non_followers = []
            for uid in not_following_back_ids:
                user = following[uid]
                non_followers.append({
                    "username": user.username,
                    "pk": str(uid),
                    "full_name": user.full_name or "",
                    "is_protected": user.username in exceptions
                })

            return {
                "followers_count": len(followers_ids),
                "following_count": len(following_ids),
                "non_followers_count": len(non_followers),
                "non_followers": non_followers
            }
        except Exception as e:
            raise Exception(f"Erreur lors de l'analyse: {str(e)}")

    def unfollow_users(
        self,
        username: str,
        user_pks: List[str],
        progress_callback: Optional[Callable] = None
    ) -> List[Dict]:
        """Désabonner plusieurs utilisateurs"""
        cl = self.clients.get(username)
        if not cl:
            raise ValueError("Non connecté")

        exceptions = self.load_exceptions()
        results = []

        for i, pk in enumerate(user_pks, 1):
            try:
                # Récupérer les infos utilisateur
                user_info = cl.user_info(int(pk))

                # Vérifier si protégé
                if user_info.username in exceptions:
                    results.append({
                        "pk": pk,
                        "username": user_info.username,
                        "success": False,
                        "error": "Compte protégé"
                    })
                    if progress_callback:
                        progress_callback(i, len(user_pks), user_info.username, False, "Protégé")
                    continue

                # Désabonner
                cl.user_unfollow(int(pk))
                results.append({
                    "pk": pk,
                    "username": user_info.username,
                    "success": True
                })

                print(f"✅ Désabonné de @{user_info.username} ({i}/{len(user_pks)})")
                if progress_callback:
                    progress_callback(i, len(user_pks), user_info.username, True, None)

                # Délai pour éviter le rate limiting
                time.sleep(settings.instagram_rate_limit_delay)

            except Exception as e:
                results.append({
                    "pk": pk,
                    "success": False,
                    "error": str(e)
                })
                print(f"❌ Erreur: {str(e)}")
                if progress_callback:
                    progress_callback(i, len(user_pks), pk, False, str(e))

        return results

    def add_exception(self, username: str):
        """Ajouter un compte à la liste de protection"""
        exceptions = self.load_exceptions()
        exceptions.add(username)
        self.save_exceptions(exceptions)

    def remove_exception(self, username: str):
        """Retirer un compte de la liste de protection"""
        exceptions = self.load_exceptions()
        exceptions.discard(username)
        self.save_exceptions(exceptions)

    def get_exceptions(self) -> List[str]:
        """Obtenir tous les comptes protégés"""
        return sorted(list(self.load_exceptions()))


# Instance globale
instagram_service = InstagramService()
