# ShopVuln

La petite boutique en ligne utilisée pendant la formation **Sécurité des applications**.

> **Attention : cette application est volontairement vulnérable.**
> Utilisez-la uniquement sur votre machine, pendant les exercices. Ne l'installez jamais sur un serveur accessible depuis Internet, et n'y saisissez jamais un vrai mot de passe.

## Démarrer

Copiez les commandes une par une dans un terminal.

**1. Récupérer les fichiers**

```bash
git clone https://github.com/Seifpop/Securite_des_applications.git
```

**2. Entrer dans le dossier**

```bash
cd Securite_des_applications
```

**3. Lancer l'application**

```bash
docker compose up -d
```

Le premier lancement est plus long : Docker télécharge et prépare ce qu'il faut.

**4. Ouvrir la boutique** dans Firefox : http://localhost:5001

## Comptes de test

| Identifiant | Mot de passe |
|---|---|
| `alice` | `alice123` |
| `bob` | `bob456` |

Il existe aussi un compte `admin`. Son mot de passe n'est pas communiqué.

## Commandes utiles

| Ce que je veux faire | Commande |
|---|---|
| Voir si l'application tourne | `docker compose ps` |
| Voir le journal de l'application | `docker compose logs -f` (quitter avec `Ctrl` + `C`) |
| Remettre la boutique à zéro | `docker compose restart` |
| Arrêter l'application | `docker compose down` |
| Récupérer la dernière version des fichiers | `git pull` |

Lancez ces commandes depuis le dossier `Securite_des_applications`.

## Modifier le code

Le code se trouve dans le dossier `app`. Quand vous enregistrez un fichier, l'application se met à jour toute seule : attendez deux ou trois secondes, puis rechargez la page.

## En cas de problème

| Message ou problème | Quoi faire |
|---|---|
| `permission denied` avec Docker | `sudo usermod -aG docker $USER`, puis redémarrez la machine |
| `Cannot connect to the Docker daemon` | `sudo systemctl start docker` |
| `port is already allocated` | un autre programme utilise le port 5001 : fermez-le, puis relancez la commande |
| `no configuration file provided` | vous n'êtes pas dans le bon dossier : `cd ~/Securite_des_applications` |
| La page ne s'affiche pas après une modification du code | lisez l'erreur avec `docker compose logs --tail 30` |
