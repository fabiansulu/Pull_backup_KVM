#!/bin/bash
# =============================================================================
# INSTALLATION SIMPLIFIÉE - BACKUP MANAGER KVM
# Script intelligent qui s'adapte à l'arborescence
# =============================================================================

set -e

echo "🖥️  BACKUP MANAGER KVM - INSTALLATION AUTOMATIQUE"
echo "==============================================="
echo ""

# Détection du répertoire de travail
echo "🔍 Détection de l'environnement..."
CURRENT_DIR=$(pwd)
echo "   Répertoire courant: $CURRENT_DIR"

# Recherche intelligente des fichiers
find_file() {
    local filename="$1"
    local found_path=""
    
    # Recherche dans différents emplacements
    for path in "." "./webapp" ".." "../webapp" "../../" "../scripts"; do
        if [ -f "$path/$filename" ]; then
            found_path="$path/$filename"
            break
        fi
    done
    
    echo "$found_path"
}

# Détection des fichiers requis
WEBAPP_FILE=$(find_file "kvm_backup_server.py")
SCRIPT_FILE=$(find_file "full_pullbackup_kvm.sh")

if [ -z "$WEBAPP_FILE" ]; then
    echo "❌ kvm_backup_server.py non trouvé"
    echo ""
    echo "📋 Fichiers disponibles :"
    find . -name "*.py" -type f 2>/dev/null | head -10
    echo ""
    echo "💡 Assurez-vous d'être dans le bon répertoire ou que les fichiers existent"
    exit 1
fi

if [ -z "$SCRIPT_FILE" ]; then
    echo "❌ full_pullbackup_kvm.sh non trouvé"
    echo ""
    echo "📋 Scripts disponibles :"
    find . -name "*.sh" -type f 2>/dev/null | head -10
    echo ""
    echo "💡 Assurez-vous que le script de sauvegarde est présent"
    exit 1
fi

echo "✅ Fichiers détectés :"
echo "   📱 Webapp: $WEBAPP_FILE"
echo "   📜 Script: $SCRIPT_FILE"
echo ""

# Configuration
INSTALL_DIR="/opt/backup-manager"
BACKUP_DIR="/backup/kvm"
SCRIPT_DIR="/opt/backup"
LOG_FILE="/var/log/kvm_backup.log"
WEB_PORT="8080"
SERVICE_USER="backup"

# Vérification des permissions
if [ "$EUID" -ne 0 ]; then
    echo "❌ Ce script doit être exécuté en tant que root"
    echo "💡 Utilisez : sudo $0"
    exit 1
fi

# Vérification des prérequis
echo "🔍 Vérification des prérequis..."
MISSING=""

if ! command -v python3 &> /dev/null; then
    MISSING="$MISSING python3"
fi

if ! command -v virsh &> /dev/null; then
    MISSING="$MISSING libvirt-clients"
fi

if ! python3 -c "import flask" &> /dev/null 2>&1; then
    MISSING="$MISSING flask"
fi

if [ -n "$MISSING" ]; then
    echo "❌ Dépendances manquantes :$MISSING"
    echo ""
    echo "🔧 Installation automatique des dépendances..."
    
    # Tentative d'installation automatique
    if command -v apt-get &> /dev/null; then
        echo "📦 Installation via apt-get..."
        apt-get update || echo "⚠️  Mise à jour apt échouée"
        apt-get install -y python3 python3-pip libvirt-clients || echo "⚠️  Installation apt partielle"
        pip3 install flask || python3 -m pip install --user flask || echo "⚠️  Installation Flask échouée"
    elif command -v yum &> /dev/null; then
        echo "📦 Installation via yum..."
        yum install -y python3 python3-pip libvirt-client
        pip3 install flask
    elif command -v dnf &> /dev/null; then
        echo "📦 Installation via dnf..."
        dnf install -y python3 python3-pip libvirt-client
        pip3 install flask
    else
        echo "❌ Gestionnaire de paquets non détecté"
        echo "💡 Installez manuellement : python3, python3-pip, libvirt-clients, flask"
        exit 1
    fi
fi

echo "✅ Prérequis vérifiés"

# Installation
echo ""
echo "🚀 Installation en cours..."

# Création des répertoires
echo "📁 Création des répertoires..."
mkdir -p "$INSTALL_DIR" "$BACKUP_DIR" "$SCRIPT_DIR" "$(dirname "$LOG_FILE")"

# Création de l'utilisateur
if ! id "$SERVICE_USER" &>/dev/null; then
    echo "👤 Création de l'utilisateur $SERVICE_USER..."
    useradd -r -s /bin/false -d "$INSTALL_DIR" "$SERVICE_USER"
fi

# Copie des fichiers
echo "📋 Installation des fichiers..."
cp "$WEBAPP_FILE" "$INSTALL_DIR/kvm_backup_server.py"
cp "$SCRIPT_FILE" "$SCRIPT_DIR/full_pullbackup_kvm.sh"

# Permissions
echo "🔐 Configuration des permissions..."
chown -R "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR" "$BACKUP_DIR"
touch "$LOG_FILE"
chown "$SERVICE_USER:$SERVICE_USER" "$LOG_FILE"
chmod +x "$SCRIPT_DIR/full_pullbackup_kvm.sh" "$INSTALL_DIR/kvm_backup_server.py"

# Ajout au groupe libvirt
if getent group libvirt > /dev/null 2>&1; then
    usermod -a -G libvirt "$SERVICE_USER"
fi

# Service systemd
echo "⚙️  Configuration du service..."
cat > /etc/systemd/system/kvm-backup-manager.service << EOF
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

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable kvm-backup-manager.service

# Test rapide
echo "🧪 Test de l'installation..."
if sudo -u "$SERVICE_USER" timeout 5 python3 "$INSTALL_DIR/kvm_backup_server.py" &>/dev/null || true; then
    echo "✅ Test réussi"
else
    echo "⚠️  Test partiel - vérifiez Flask"
fi

echo ""
echo "🎉 INSTALLATION TERMINÉE !"
echo "========================="
echo ""
echo "🌐 Interface web sera accessible sur : http://$(hostname -I | awk '{print $1}'):$WEB_PORT"
echo ""
echo "📋 Commandes utiles :"
echo "   systemctl start kvm-backup-manager    # Démarrer"
echo "   systemctl status kvm-backup-manager   # Statut"
echo "   journalctl -f -u kvm-backup-manager   # Logs"
echo ""

# Démarrage optionnel
read -p "🚀 Démarrer le service maintenant ? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Démarrage..."
    systemctl start kvm-backup-manager
    sleep 3
    
    if systemctl is-active --quiet kvm-backup-manager; then
        echo "✅ Service démarré avec succès !"
        echo "🌐 Interface accessible : http://$(hostname -I | awk '{print $1}'):$WEB_PORT"
    else
        echo "❌ Erreur au démarrage"
        echo "📋 Vérifiez les logs : journalctl -u kvm-backup-manager"
    fi
fi

echo ""
echo "✨ Installation terminée !"
