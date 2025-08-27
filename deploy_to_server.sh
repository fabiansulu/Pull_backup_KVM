#!/bin/bash
# =============================================================================
# SCRIPT DE TRANSFERT VERS SERVEUR
# =============================================================================

set -e

# Configuration (à adapter selon votre environnement)
SERVEUR_IP="${1:-192.168.1.100}"
SERVEUR_USER="${2:-root}"
LOCAL_DIR="/home/authentik/Documents/devops/backupsolutions/scripts"

echo "🚀 TRANSFERT VERS SERVEUR DE SAUVEGARDE"
echo "======================================="
echo "🖥️  Serveur cible: $SERVEUR_USER@$SERVEUR_IP"
echo "📂 Répertoire local: $LOCAL_DIR"
echo ""

# Vérification de la connectivité
echo "🔍 Test de connectivité..."
if ! ping -c 1 "$SERVEUR_IP" &> /dev/null; then
    echo "❌ Serveur $SERVEUR_IP non accessible"
    exit 1
fi

if ! ssh "$SERVEUR_USER@$SERVEUR_IP" "echo 'Test SSH OK'" &> /dev/null; then
    echo "❌ Connexion SSH échouée"
    echo "💡 Vérifiez vos clés SSH ou utilisez ssh-copy-id"
    exit 1
fi

echo "✅ Serveur accessible"

# Création du package de déploiement
echo "📦 Création du package de déploiement..."
cd "$LOCAL_DIR"

# Création d'un répertoire temporaire de déploiement
DEPLOY_DIR="/tmp/kvm-backup-deploy"
rm -rf "$DEPLOY_DIR"
mkdir -p "$DEPLOY_DIR"

# Copie des fichiers essentiels
cp full_pullbackup_kvm.sh "$DEPLOY_DIR/"
cp -r webapp/ "$DEPLOY_DIR/"

# Création du script d'installation
cat > "$DEPLOY_DIR/install.sh" << 'EOF'
#!/bin/bash
set -e

echo "🖥️  INSTALLATION BACKUP MANAGER KVM"
echo "=================================="

# Configuration par défaut
INSTALL_DIR="/opt/backup-manager"
BACKUP_DIR="/backup/kvm"
SCRIPT_DIR="/opt/backup"
LOG_FILE="/var/log/kvm_backup.log"
WEB_PORT="8080"
SERVICE_USER="backup"

# Création des répertoires
echo "📁 Création des répertoires..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$BACKUP_DIR"
mkdir -p "$SCRIPT_DIR"
mkdir -p "$(dirname "$LOG_FILE")"

# Installation de Python et Flask (mode offline si nécessaire)
echo "🐍 Installation des dépendances..."
if command -v apt-get &> /dev/null; then
    echo "Tentative d'installation via apt..."
    if apt-get update && apt-get install -y python3 python3-pip libvirt-clients; then
        echo "✅ Installation APT réussie"
    else
        echo "⚠️  Problème réseau détecté, installation manuelle requise"
        echo "📋 Vérifiez que python3 et libvirt-clients sont installés"
    fi
elif command -v yum &> /dev/null; then
    yum install -y python3 python3-pip libvirt-client || echo "⚠️  Erreur YUM"
elif command -v dnf &> /dev/null; then
    dnf install -y python3 python3-pip libvirt-client || echo "⚠️  Erreur DNF"
fi

# Installation Flask avec gestion d'erreur
echo "🐍 Installation de Flask..."
if pip3 install flask; then
    echo "✅ Flask installé avec succès"
else
    echo "⚠️  Erreur Flask - Tentative installation locale..."
    python3 -m pip install --user flask || echo "❌ Échec installation Flask"
fi

# Création de l'utilisateur de service
if ! id "$SERVICE_USER" &>/dev/null; then
    echo "👤 Création de l'utilisateur $SERVICE_USER..."
    useradd -r -s /bin/false -d "$INSTALL_DIR" "$SERVICE_USER"
fi

# Copie des fichiers
echo "📋 Installation des fichiers..."
cp webapp/kvm_backup_server.py "$INSTALL_DIR/"
cp full_pullbackup_kvm.sh "$SCRIPT_DIR/"

# Permissions
echo "🔐 Configuration des permissions..."
chown -R "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR"
chown -R "$SERVICE_USER:$SERVICE_USER" "$BACKUP_DIR"
touch "$LOG_FILE"
chown "$SERVICE_USER:$SERVICE_USER" "$LOG_FILE"
chmod +x "$SCRIPT_DIR/full_pullbackup_kvm.sh"
chmod +x "$INSTALL_DIR/kvm_backup_server.py"

# Création du service systemd
echo "⚙️  Création du service systemd..."
cat > /etc/systemd/system/kvm-backup-manager.service << EOSERVICE
[Unit]
Description=KVM Backup Manager Web Interface
After=network.target

[Service]
Type=simple
User=$SERVICE_USER
WorkingDirectory=$INSTALL_DIR
Environment=BACKUP_DIR=$BACKUP_DIR
Environment=SCRIPT_PATH=$SCRIPT_DIR/full_pullbackup_kvm.sh
Environment=LOG_FILE=$LOG_FILE
Environment=WEB_PORT=$WEB_PORT
Environment=DEBUG=false
ExecStart=/usr/bin/python3 $INSTALL_DIR/kvm_backup_server.py
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOSERVICE

# Configuration du firewall (si ufw disponible)
if command -v ufw &> /dev/null; then
    echo "🔥 Configuration du firewall..."
    ufw allow "$WEB_PORT/tcp" comment "KVM Backup Manager"
fi

# Activation du service
echo "🚀 Activation du service..."
systemctl daemon-reload
systemctl enable kvm-backup-manager.service

echo ""
echo "✅ INSTALLATION TERMINÉE !"
echo "========================="
echo ""
echo "🌐 Interface web : http://$(hostname -I | awk '{print $1}'):$WEB_PORT"
echo ""
echo "📋 Commandes utiles :"
echo "  systemctl start kvm-backup-manager      # Démarrer"
echo "  systemctl stop kvm-backup-manager       # Arrêter"
echo "  systemctl status kvm-backup-manager     # Statut"
echo "  journalctl -f -u kvm-backup-manager     # Logs"
echo ""
echo "🚀 Pour démarrer maintenant :"
echo "  systemctl start kvm-backup-manager"
echo ""
EOF

chmod +x "$DEPLOY_DIR/install.sh"

# Transfert vers le serveur
echo "📤 Transfert vers le serveur..."
scp -r "$DEPLOY_DIR" "$SERVEUR_USER@$SERVEUR_IP:/tmp/"

echo "✅ Transfert terminé"
echo ""
echo "🔧 PROCHAINES ÉTAPES :"
echo "======================"
echo ""
echo "1. Connectez-vous au serveur :"
echo "   ssh $SERVEUR_USER@$SERVEUR_IP"
echo ""
echo "2. Lancez l'installation :"
echo "   cd /tmp/kvm-backup-deploy"
echo "   ./install.sh"
echo ""
echo "3. Démarrez le service :"
echo "   systemctl start kvm-backup-manager"
echo ""
echo "4. Vérifiez l'interface :"
echo "   http://$SERVEUR_IP:8080"
echo ""

# Nettoyage
rm -rf "$DEPLOY_DIR"

echo "🎉 Prêt pour l'installation !"
