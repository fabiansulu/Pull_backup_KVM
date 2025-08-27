#!/bin/bash
# =============================================================================
# INSTALLATION MANUELLE SIMPLIFIÉE - BACKUP MANAGER KVM
# Pour serveurs avec problèmes réseau ou restrictions
# =============================================================================

set -e

echo "🖥️  INSTALLATION MANUELLE BACKUP MANAGER KVM"
echo "==========================================="

# Configuration
INSTALL_DIR="/opt/backup-manager"
BACKUP_DIR="/backup/kvm"
SCRIPT_DIR="/opt/backup"
LOG_FILE="/var/log/kvm_backup.log"
WEB_PORT="8080"
SERVICE_USER="backup"

echo "📋 Configuration :"
echo "   Install dir: $INSTALL_DIR"
echo "   Backup dir: $BACKUP_DIR"
echo "   Script dir: $SCRIPT_DIR"
echo "   Log file: $LOG_FILE"
echo "   Web port: $WEB_PORT"
echo ""

# Vérification des prérequis
echo "🔍 Vérification des prérequis..."
missing_deps=()

if ! command -v python3 &> /dev/null; then
    missing_deps+=("python3")
fi

if ! command -v virsh &> /dev/null; then
    missing_deps+=("libvirt-clients")
fi

if ! python3 -c "import flask" &> /dev/null; then
    missing_deps+=("flask")
fi

if [ ${#missing_deps[@]} -gt 0 ]; then
    echo "❌ Dépendances manquantes : ${missing_deps[*]}"
    echo ""
    echo "🔧 Actions à effectuer :"
    for dep in "${missing_deps[@]}"; do
        case $dep in
            "python3")
                echo "   • Installer Python3 : apt-get install python3"
                ;;
            "libvirt-clients")
                echo "   • Installer libvirt : apt-get install libvirt-clients"
                ;;
            "flask")
                echo "   • Installer Flask : pip3 install flask"
                echo "     ou télécharger le package Flask manuellement"
                ;;
        esac
    done
    echo ""
    echo "Relancez ce script après avoir installé les dépendances."
    exit 1
fi

echo "✅ Tous les prérequis sont satisfaits"

# Création des répertoires
echo "📁 Création des répertoires..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$BACKUP_DIR"
mkdir -p "$SCRIPT_DIR"
mkdir -p "$(dirname "$LOG_FILE")"

# Création de l'utilisateur de service
if ! id "$SERVICE_USER" &>/dev/null; then
    echo "👤 Création de l'utilisateur $SERVICE_USER..."
    useradd -r -s /bin/false -d "$INSTALL_DIR" "$SERVICE_USER" || {
        echo "❌ Erreur création utilisateur. Continuons..."
    }
fi

# Détection automatique de l'arborescence
WEBAPP_FILE=""
SCRIPT_FILE=""

# Recherche du fichier webapp
if [ -f "kvm_backup_server.py" ]; then
    WEBAPP_FILE="kvm_backup_server.py"
elif [ -f "webapp/kvm_backup_server.py" ]; then
    WEBAPP_FILE="webapp/kvm_backup_server.py"
elif [ -f "../kvm_backup_server.py" ]; then
    WEBAPP_FILE="../kvm_backup_server.py"
else
    echo "❌ Fichier kvm_backup_server.py non trouvé"
    echo "   Recherché dans : ./, ./webapp/, ../"
    ls -la | grep -E "(kvm_backup|webapp)"
    exit 1
fi

# Recherche du script de sauvegarde
if [ -f "full_pullbackup_kvm.sh" ]; then
    SCRIPT_FILE="full_pullbackup_kvm.sh"
elif [ -f "../full_pullbackup_kvm.sh" ]; then
    SCRIPT_FILE="../full_pullbackup_kvm.sh"
elif [ -f "../../full_pullbackup_kvm.sh" ]; then
    SCRIPT_FILE="../../full_pullbackup_kvm.sh"
else
    echo "❌ Fichier full_pullbackup_kvm.sh non trouvé"
    echo "   Recherché dans : ./, ../, ../../"
    find . -name "*.sh" -type f 2>/dev/null | head -5
    exit 1
fi

echo "✅ Fichiers détectés :"
echo "   Webapp: $WEBAPP_FILE"
echo "   Script: $SCRIPT_FILE"

# Copie des fichiers
echo "📋 Installation des fichiers..."
cp "$WEBAPP_FILE" "$INSTALL_DIR/"
cp "$SCRIPT_FILE" "$SCRIPT_DIR/"

# Permissions
echo "🔐 Configuration des permissions..."
chown -R "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR" 2>/dev/null || echo "⚠️  Permissions utilisateur ignorées"
chown -R "$SERVICE_USER:$SERVICE_USER" "$BACKUP_DIR" 2>/dev/null || echo "⚠️  Permissions backup dir ignorées"
touch "$LOG_FILE"
chown "$SERVICE_USER:$SERVICE_USER" "$LOG_FILE" 2>/dev/null || echo "⚠️  Permissions log ignorées"
chmod +x "$SCRIPT_DIR/full_pullbackup_kvm.sh"
chmod +x "$INSTALL_DIR/kvm_backup_server.py"

# Ajout utilisateur au groupe libvirt
if getent group libvirt > /dev/null 2>&1; then
    echo "🔑 Ajout de $SERVICE_USER au groupe libvirt..."
    usermod -a -G libvirt "$SERVICE_USER" 2>/dev/null || echo "⚠️  Ajout groupe libvirt ignoré"
fi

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
Environment=PYTHONPATH=/usr/local/lib/python3.10/site-packages:/usr/lib/python3/dist-packages
ExecStart=/usr/bin/python3 $INSTALL_DIR/kvm_backup_server.py
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOSERVICE

# Activation du service
echo "🚀 Activation du service..."
systemctl daemon-reload
systemctl enable kvm-backup-manager.service

# Test du service
echo "🧪 Test de l'application..."
if sudo -u "$SERVICE_USER" python3 "$INSTALL_DIR/kvm_backup_server.py" --help &>/dev/null; then
    echo "✅ Application testée avec succès"
else
    echo "⚠️  Test application échoué - vérifiez Flask"
fi

echo ""
echo "✅ INSTALLATION TERMINÉE !"
echo "========================="
echo ""
echo "🌐 Interface web : http://$(hostname -I | awk '{print $1}'):$WEB_PORT"
echo ""
echo "📋 Commandes de gestion :"
echo "  systemctl start kvm-backup-manager      # Démarrer"
echo "  systemctl stop kvm-backup-manager       # Arrêter"
echo "  systemctl status kvm-backup-manager     # Statut"
echo "  journalctl -f -u kvm-backup-manager     # Logs"
echo ""

# Test de démarrage
read -p "Voulez-vous démarrer le service maintenant ? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🚀 Démarrage du service..."
    systemctl start kvm-backup-manager
    sleep 2
    systemctl status kvm-backup-manager --no-pager -l
fi

echo ""
echo "🎉 Installation terminée ! Vérifiez l'interface web."
