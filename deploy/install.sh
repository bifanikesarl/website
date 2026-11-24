#!/usr/bin/env bash
# Première installation du site BIFANIKE sur le serveur AlmaLinux 9 (ou Rocky / RHEL 9).
# À lancer en root, depuis le dossier du code copié sur le serveur :
#     bash deploy/install.sh
# Le script peut être relancé sans risque : il ne refait que ce qui manque.
set -euo pipefail

DOMAIN="bifanikesarl.com"
APP_USER="bifanike"
WEB_GROUP="nginx"
BASE="/srv/bifanike"
APP="$BASE/app"
VENV="$BASE/venv"
ENV_FILE="/etc/bifanike.env"
DB_NAME="bifanike"
PY="python3.11"
SRC="$(cd "$(dirname "$0")/.." && pwd)"

step() { echo; echo "==> $*"; }

if [ "$(id -u)" -ne 0 ]; then
    echo "Lancez ce script en root." >&2
    exit 1
fi

if head -c 40 "$SRC/static/img/bifanike-logo.png" | grep -q "git-lfs"; then
    echo "ERREUR : les images de static/ sont des pointeurs Git LFS, pas les vraies images." >&2
    echo "Dans le dossier cloné : « git lfs install && git lfs pull », puis relancez ce script." >&2
    exit 1
fi

step "Mémoire d'appoint (swap 1 Go : le serveur n'a que 1 Go de RAM)"
if ! swapon --show | grep -q '/swapfile'; then
    [ -f /swapfile ] || { fallocate -l 1G /swapfile || dd if=/dev/zero of=/swapfile bs=1M count=1024; }
    chmod 600 /swapfile
    mkswap /swapfile >/dev/null
    swapon /swapfile
    grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap defaults 0 0' >> /etc/fstab
fi

step "Paquets système"
dnf -y -q install epel-release
dnf -y -q module reset postgresql
dnf -y -q module enable postgresql:16
dnf -y -q install "$PY" "$PY-devel" gcc rsync tar openssl git git-lfs nginx \
    postgresql-server postgresql-contrib \
    policycoreutils-python-utils certbot python3-certbot-nginx

step "PostgreSQL"
[ -f /var/lib/pgsql/data/PG_VERSION ] || postgresql-setup --initdb
systemctl enable --now postgresql
# Connexion locale « peer » : l'utilisateur Linux bifanike entre dans la base bifanike sans mot de passe.
if [ "$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='$APP_USER'")" != "1" ]; then
    sudo -u postgres psql -v ON_ERROR_STOP=1 -c "CREATE ROLE $APP_USER LOGIN"
fi
if [ "$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='$DB_NAME'")" != "1" ]; then
    sudo -u postgres createdb -O "$APP_USER" "$DB_NAME"
fi

step "Utilisateur et dossiers"
id -u "$APP_USER" >/dev/null 2>&1 || useradd --system --create-home --home-dir "$BASE" --shell /bin/bash --user-group "$APP_USER"
usermod -aG "$WEB_GROUP" "$APP_USER"
mkdir -p "$APP" "$BASE/staticfiles" "$BASE/media" "$BASE/private_media"

step "Code du site → $APP"
if [ "$SRC" != "$APP" ]; then
    rsync -a --delete \
        --exclude '.git/' --exclude 'media/' --exclude 'private_media/' \
        --exclude '*.sqlite3' --exclude '__pycache__/' --exclude '.env' \
        --exclude 'staticfiles/' --exclude '.venv/' --exclude '.claude/' \
        "$SRC/" "$APP/"
fi

step "Fichier de configuration $ENV_FILE"
if [ ! -f "$ENV_FILE" ]; then
    SECRET="$(openssl rand -hex 48)"
    cat > "$ENV_FILE" <<EOF
# Configuration de production du site BIFANIKE (lue par systemd et par deploy/*.sh)
DJANGO_SECRET_KEY=$SECRET
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAIN,https://www.$DOMAIN
SITE_URL=https://$DOMAIN
DJANGO_HSTS_SECONDS=0

# Base PostgreSQL locale (connexion par socket, sans mot de passe)
POSTGRES_DB=$DB_NAME
POSTGRES_USER=$APP_USER
POSTGRES_PASSWORD=
POSTGRES_HOST=
POSTGRES_PORT=5432

STATIC_ROOT=$BASE/staticfiles
MEDIA_ROOT=$BASE/media
PRIVATE_MEDIA_ROOT=$BASE/private_media

# Courriel (à remplir pour recevoir les demandes et candidatures par email)
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=1
DEFAULT_FROM_EMAIL=site@$DOMAIN
CONTACT_RECIPIENT=
EOF
fi
chown root:"$APP_USER" "$ENV_FILE"
chmod 640 "$ENV_FILE"

step "Droits des dossiers"
chmod 755 "$BASE"
chown -R "$APP_USER":"$APP_USER" "$APP"
chown -R "$APP_USER":"$WEB_GROUP" "$BASE/staticfiles" "$BASE/media"
chmod 2775 "$BASE/staticfiles" "$BASE/media"
chown -R "$APP_USER":"$APP_USER" "$BASE/private_media"
chmod 700 "$BASE/private_media"

step "Environnement Python"
[ -x "$VENV/bin/python" ] || sudo -u "$APP_USER" "$PY" -m venv "$VENV"
sudo -u "$APP_USER" "$VENV/bin/pip" install -q --upgrade pip
sudo -u "$APP_USER" "$VENV/bin/pip" install -q -r "$APP/requirements.txt"

step "SELinux"
semanage fcontext -a -t httpd_sys_content_t "$BASE/staticfiles(/.*)?" 2>/dev/null || semanage fcontext -m -t httpd_sys_content_t "$BASE/staticfiles(/.*)?"
semanage fcontext -a -t httpd_sys_content_t "$BASE/media(/.*)?" 2>/dev/null || semanage fcontext -m -t httpd_sys_content_t "$BASE/media(/.*)?"
semanage fcontext -a -t bin_t "$VENV/bin(/.*)?" 2>/dev/null || semanage fcontext -m -t bin_t "$VENV/bin(/.*)?"
restorecon -R "$BASE"
# Nginx doit pouvoir transmettre les requêtes à Gunicorn (127.0.0.1:8001)
setsebool -P httpd_can_network_connect 1

manage() {
    sudo -u "$APP_USER" bash -c "set -a; . '$ENV_FILE'; set +a; cd '$APP'; '$VENV/bin/python' manage.py $*"
}

step "Tables de la base et fichiers statiques"
manage migrate --noinput
manage collectstatic --noinput
restorecon -R "$BASE/staticfiles"

step "Service Gunicorn"
cp "$APP/deploy/bifanike.service" /etc/systemd/system/bifanike.service
systemctl daemon-reload
systemctl enable bifanike
systemctl restart bifanike

step "Nginx"
if [ ! -f /etc/nginx/conf.d/bifanike.conf ]; then
    # Une seule fois : Certbot modifie ensuite ce fichier pour le HTTPS.
    cp "$APP/deploy/nginx-bifanike.conf" /etc/nginx/conf.d/bifanike.conf
fi
nginx -t
systemctl enable nginx
systemctl restart nginx

step "Pare-feu"
if systemctl is-active --quiet firewalld; then
    firewall-cmd --quiet --permanent --add-service=http --add-service=https
    firewall-cmd --quiet --reload
else
    echo "firewalld inactif : rien à ouvrir."
fi

step "Vérifications"
sleep 2
systemctl --no-pager --lines=0 status bifanike || true
curl -s -o /dev/null -w "Réponse du site (via Nginx) : HTTP %{http_code}\n" -H "Host: $DOMAIN" http://127.0.0.1/ || true
manage check --deploy || true

echo
echo "Installation terminée. Étapes suivantes : importer le contenu, puis activer le HTTPS (DEPLOIEMENT.md)."
