#!/usr/bin/env bash
# Mise à jour du site après une modification du code (serveur AlmaLinux 9).
# À lancer en root, depuis le dossier du code mis à jour sur le serveur :
#     bash deploy/update.sh
# Le contenu (base PostgreSQL, images, CV) n'est jamais touché.
set -euo pipefail

APP_USER="bifanike"
BASE="/srv/bifanike"
APP="$BASE/app"
VENV="$BASE/venv"
ENV_FILE="/etc/bifanike.env"
SRC="$(cd "$(dirname "$0")/.." && pwd)"

if [ "$(id -u)" -ne 0 ]; then
    echo "Lancez ce script en root." >&2
    exit 1
fi

if head -c 40 "$SRC/static/img/bifanike-logo.png" | grep -q "git-lfs"; then
    echo "ERREUR : images Git LFS non téléchargées. Lancez « git lfs pull » puis recommencez." >&2
    exit 1
fi

echo "==> Copie du code"
if [ "$SRC" != "$APP" ]; then
    rsync -a --delete \
        --exclude '.git/' --exclude 'media/' --exclude 'private_media/' \
        --exclude '*.sqlite3' --exclude '__pycache__/' --exclude '.env' \
        --exclude 'staticfiles/' --exclude '.venv/' --exclude '.claude/' \
        "$SRC/" "$APP/"
fi
chown -R "$APP_USER":"$APP_USER" "$APP"

manage() {
    sudo -u "$APP_USER" bash -c "set -a; . '$ENV_FILE'; set +a; cd '$APP'; '$VENV/bin/python' manage.py $*"
}

echo "==> Dépendances, base et fichiers statiques"
sudo -u "$APP_USER" "$VENV/bin/pip" install -q -r "$APP/requirements.txt"
manage migrate --noinput
manage collectstatic --noinput
restorecon -R "$BASE/staticfiles" "$VENV/bin"

echo "==> Redémarrage"
cp "$APP/deploy/bifanike.service" /etc/systemd/system/bifanike.service
systemctl daemon-reload
systemctl restart bifanike
systemctl --no-pager --lines=5 status bifanike

echo "Site mis à jour."
