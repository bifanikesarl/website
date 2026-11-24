# Mise en production — bifanikesarl.com

Gunicorn (Python) + Nginx (serveur web) + PostgreSQL (base) sur le serveur Namecheap `153.79.251.116` (AlmaLinux 9, 1 Go de RAM).

| Élément | Emplacement sur le serveur |
|---|---|
| Code du site | `/srv/bifanike/app` |
| Configuration (mots de passe, clé secrète) | `/etc/bifanike.env` (créé automatiquement) |
| Fichiers statiques | `/srv/bifanike/staticfiles` |
| Images envoyées depuis la gestion | `/srv/bifanike/media` |
| CV et lettres (privés) | `/srv/bifanike/private_media` |
| Service Gunicorn | `bifanike` (`systemctl status bifanike`) |
| Site Nginx | `/etc/nginx/conf.d/bifanike.conf` |
| Gunicorn écoute sur | `127.0.0.1:8001` (jamais ouvert vers l'extérieur) |

---

## 1. DNS chez Namecheap (à faire en premier)

Namecheap → **Domain List** → `bifanikesarl.com` → **Manage** → **Advanced DNS** :

| Type | Host | Value | TTL |
|---|---|---|---|
| A Record | `@` | `153.79.251.116` | Automatic |
| A Record | `www` | `153.79.251.116` | Automatic |

Supprimez les enregistrements de parking (*CNAME www → parkingpage…* ou *URL Redirect*). La propagation prend de quelques minutes à quelques heures. Vérification depuis Windows : `nslookup bifanikesarl.com` doit répondre `153.79.251.116`.

> Si vos emails sont chez Namecheap (Private Email), ne touchez pas aux lignes **MX** et **TXT**.

## 2. Préparer le contenu sur votre PC (PowerShell, dans `D:\My files\bifan_website`)

Le contenu actuel (textes, services, comptes de la gestion, offres, messages) est dans `db.sqlite3`. On l'exporte :

```powershell
python -X utf8 manage.py dumpdata --natural-foreign --natural-primary --exclude contenttypes --exclude auth.permission --exclude sessions --indent 2 -o donnees.json
tar -czf media.tar.gz media
```

S'il existe un dossier `private_media` (CV déjà reçus) : `tar -czf private_media.tar.gz private_media`

## 3. Code par Git (méthode conseillée)

Sur le PC, envoyez d'abord le code à jour sur GitHub :

```powershell
git rm --cached db_sauvegarde_avant_image_pole.sqlite3
git add -A
git commit -m "Déploiement : Gunicorn, Nginx, PostgreSQL"
git push
```

Sur le serveur (une seule fois) :

```bash
dnf -y install git git-lfs && git lfs install
git clone https://github.com/bifanikesarl/website.git /root/bifanike-src
cd /root/bifanike-src && git lfs pull
```

Si le dépôt est privé, GitHub demande un identifiant et un **jeton d'accès** (GitHub → Settings → Developer settings → Personal access tokens, droit « Contents : read » sur ce dépôt) à coller comme mot de passe.

Le contenu (base et images) n'est pas dans Git : il passe par `scp` (`donnees.json` et `media.tar.gz`, étape 2) :

```powershell
scp donnees.json media.tar.gz root@153.79.251.116:/root/
```

Puis passez directement à l'étape 4 (`cd /root/bifanike-src && bash deploy/install.sh`).

## 3 bis. Sans Git : envoyer une archive

Le plus simple, depuis PowerShell (le code part avec ses images, sans la base locale) :

```powershell
tar -czf site.tar.gz --exclude=.git --exclude=media --exclude=private_media --exclude=*.sqlite3 --exclude=__pycache__ --exclude=.venv --exclude=*.tar.gz --exclude=donnees.json --exclude=.claude .
scp site.tar.gz donnees.json media.tar.gz root@153.79.251.116:/root/
```

(Remplacez `root` par votre utilisateur SSH s'il est différent ; ajoutez `private_media.tar.gz` si vous l'avez créé.)

## 4. Installer (sur le serveur)

```powershell
ssh root@153.79.251.116
```

Puis, sur le serveur :

```bash
mkdir -p /root/bifanike-src && tar -xzf /root/site.tar.gz -C /root/bifanike-src
cd /root/bifanike-src
bash deploy/install.sh
```

Le script ajoute 1 Go de swap, installe Python 3.11, PostgreSQL 16, Nginx et Certbot, crée la base (accès local sans mot de passe), génère la clé secrète, prépare les dossiers, règle SELinux, lance Gunicorn et ouvre HTTP/HTTPS dans le pare-feu.

## 5. Importer le contenu

```bash
cp /root/donnees.json /tmp/donnees.json && chmod 644 /tmp/donnees.json
sudo -u bifanike bash -c "set -a; . /etc/bifanike.env; set +a; cd /srv/bifanike/app; /srv/bifanike/venv/bin/python manage.py loaddata /tmp/donnees.json"
rm /tmp/donnees.json

tar -xzf /root/media.tar.gz -C /srv/bifanike/
chown -R bifanike:nginx /srv/bifanike/media && chmod -R g+rX /srv/bifanike/media && restorecon -R /srv/bifanike/media
# si vous avez des CV :
# tar -xzf /root/private_media.tar.gz -C /srv/bifanike/ && chown -R bifanike:bifanike /srv/bifanike/private_media

systemctl restart bifanike
```

Pour toute autre commande Django sur le serveur, même forme : remplacer `loaddata …` par la commande voulue (ex. `createsuperuser`).

Les comptes de la gestion (`/gestion/`) font partie de l'export : mêmes identifiants qu'en local. Pour repartir de zéro à la place : `manage.py seed_site` puis `manage.py createsuperuser`.

## 6. Activer le HTTPS (une fois le DNS propagé)

```bash
certbot --nginx -d bifanikesarl.com -d www.bifanikesarl.com --redirect -m bifanikes@gmail.com --agree-tos
systemctl enable --now certbot-renew.timer
```

Le certificat se renouvelle alors tout seul. Après avoir vérifié que `https://bifanikesarl.com` fonctionne, mettez `DJANGO_HSTS_SECONDS=31536000` dans `/etc/bifanike.env` puis `systemctl restart bifanike`.

## 6 bis. Sous-domaine de la gestion (invisible pour les moteurs de recherche)

La gestion est servie sur `espace-bfn7.bifanikesarl.com` ; `bifanikesarl.com/gestion/` répond 404.

1. Namecheap → Advanced DNS : **A Record** `espace-bfn7` → `153.79.251.116`.
2. Sur le serveur :

```bash
sed "s/ADMIN_HOST/espace-bfn7.bifanikesarl.com/" /srv/bifanike/app/deploy/nginx-bifanike-admin.conf > /etc/nginx/conf.d/bifanike-admin.conf
nginx -t && systemctl reload nginx
certbot --nginx -d espace-bfn7.bifanikesarl.com --redirect -m bifanikes@gmail.com --agree-tos
```

3. Dans `/etc/bifanike.env` : `DJANGO_ADMIN_HOST=espace-bfn7.bifanikesarl.com`, et ajouter ce nom à
   `DJANGO_ALLOWED_HOSTS` et `https://espace-bfn7.bifanikesarl.com` à `DJANGO_CSRF_TRUSTED_ORIGINS`,
   puis `systemctl restart bifanike`.

Le sous-domaine n'est lié nulle part, répond `X-Robots-Tag: noindex` et son `robots.txt` interdit tout.
Comme tout certificat HTTPS, son nom figure dans les journaux publics de certificats (crt.sh) :
la sécurité repose sur les mots de passe des comptes, pas sur le secret du nom.

## 7. Recevoir les demandes par email

Remplissez la partie « Courriel » de `/etc/bifanike.env` (serveur SMTP de votre messagerie, par ex. Namecheap Private Email : `mail.privateemail.com`, port 587), puis `systemctl restart bifanike`. Sans cela, les demandes et candidatures restent consultables dans `/gestion/`.

---

## Mettre à jour le site après une modification

Avec Git : `git push` sur le PC, puis sur le serveur :

```bash
cd /root/bifanike-src && git pull && git lfs pull && bash deploy/update.sh
```

Sans Git : recréer `site.tar.gz` (étape 3 bis) et l'envoyer. Sur le serveur :

```bash
rm -rf /root/bifanike-src && mkdir -p /root/bifanike-src && tar -xzf /root/site.tar.gz -C /root/bifanike-src
bash /root/bifanike-src/deploy/update.sh
```

La base, les images et les CV ne sont jamais touchés.

## Sauvegarde

```bash
sudo -u postgres pg_dump bifanike | gzip > /root/bifanike-$(date +%F).sql.gz
tar -czf /root/media-$(date +%F).tar.gz -C /srv/bifanike media private_media
```

À programmer chaque nuit (`crontab -e`) et à copier hors du serveur.

## En cas de problème

| Symptôme | Commande |
|---|---|
| Erreur 502 | `journalctl -u bifanike -n 50` (erreur Python ou Gunicorn arrêté) ; `getsebool httpd_can_network_connect` doit être `on` |
| Page sans style | `ls /srv/bifanike/staticfiles` puis relancer `deploy/update.sh` |
| Images absentes | droits de `/srv/bifanike/media` (étape 5) ; `ausearch -m avc -ts recent` (refus SELinux) |
| Erreur 400 « Bad Request » | `DJANGO_ALLOWED_HOSTS` dans `/etc/bifanike.env` |
| Erreur CSRF à la connexion | `DJANGO_CSRF_TRUSTED_ORIGINS` doit commencer par `https://` |
| Journal Nginx | `tail -n 50 /var/log/nginx/bifanike.error.log` |
