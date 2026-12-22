# ShopVuln · Jour 3

La petite boutique en ligne utilisée pendant la formation **Sécurité des applications**, dans la version du **Jour 3** : les réparations du Jour 2 sont faites, et le fichier de tests `app/test_boutique.py` est déjà en place.

> **Attention : cette application est encore en partie vulnérable.**
> Utilisez-la uniquement sur votre machine, pendant les exercices. Ne l'installez jamais sur un serveur accessible depuis Internet, et n'y saisissez jamais un vrai mot de passe.

## Démarrer

Copiez les commandes une par une dans un terminal.

**1. Arrêter la boutique des jours précédents** (les deux utilisent le port 5001). Dans le dossier `Securite_des_applications` :

```bash
docker compose down
```

**2. Récupérer les fichiers du Jour 3**, dans un nouveau dossier rangé à côté

```bash
cd ..
git clone -b jour3 https://github.com/Seifpop/Securite_des_applications.git shopvuln-jour3
```

**3. Entrer dans le dossier**

```bash
cd shopvuln-jour3
```

**4. Lancer l'application**

```bash
docker compose up -d
```

**5. Ouvrir la boutique** dans Firefox : http://localhost:5001

Votre ancien dossier `Securite_des_applications` ne change pas : vous pouvez toujours y revenir.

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
| Lancer les tests | `docker compose exec web python -m unittest -v test_boutique` |
| Remettre la boutique à zéro | `docker compose restart` |
| Arrêter l'application | `docker compose down` |

Lancez ces commandes depuis le dossier `shopvuln-jour3`.

## En cas de problème

| Message ou problème | Quoi faire |
|---|---|
| `port is already allocated` | l'ancienne boutique tourne encore : faites l'étape 1, puis relancez `docker compose up -d` |
| `permission denied` avec Docker | `sudo usermod -aG docker $USER`, puis redémarrez la machine |
| `Cannot connect to the Docker daemon` | `sudo systemctl start docker` |
| `no configuration file provided` | vous n'êtes pas dans le bon dossier : placez-vous dans `shopvuln-jour3` |
| La page ne s'affiche pas après une modification du code | lisez l'erreur avec `docker compose logs --tail 30` |
