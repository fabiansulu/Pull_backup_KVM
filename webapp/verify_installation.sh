#!/bin/bash
# =============================================================================
# SCRIPT DE VÉRIFICATION POST-INSTALLATION
# À exécuter sur le serveur après l'installation
# =============================================================================

set -e

echo "🔍 VÉRIFICATION BACKUP MANAGER KVM"
echo "=================================="
echo ""

# Configuration
INSTALL_DIR="/opt/backup-manager"
BACKUP_DIR="/backup/kvm"
SCRIPT_PATH="/opt/backup/full_pullbackup_kvm.sh"
LOG_FILE="/var/log/kvm_backup.log"
SERVICE_NAME="kvm-backup-manager"
WEB_PORT="8080"

ERRORS=0

# Fonction de vérification
check_item() {
    local description="$1"
    local command="$2"
    
    printf "%-50s" "$description"
    
    if eval "$command" &>/dev/null; then
        echo "✅ OK"
        return 0
    else
        echo "❌ ERREUR"
        return 1
    fi
}

echo "📋 VÉRIFICATIONS SYSTÈME"
echo "========================"

# Vérifications des fichiers
check_item "Répertoire d'installation" "test -d $INSTALL_DIR" || ((ERRORS++))
check_item "Fichier webapp principal" "test -f $INSTALL_DIR/kvm_backup_server.py" || ((ERRORS++))
check_item "Script de sauvegarde" "test -f $SCRIPT_PATH" || ((ERRORS++))
check_item "Répertoire de sauvegarde" "test -d $BACKUP_DIR" || ((ERRORS++))
check_item "Fichier de log" "test -f $LOG_FILE" || ((ERRORS++))

echo ""
echo "🔐 VÉRIFICATIONS PERMISSIONS"
echo "============================"

# Vérifications des permissions
check_item "Utilisateur backup existe" "id backup" || ((ERRORS++))
check_item "Propriétaire install dir" "test \$(stat -c '%U' $INSTALL_DIR) = 'backup'" || ((ERRORS++))
check_item "Propriétaire backup dir" "test \$(stat -c '%U' $BACKUP_DIR) = 'backup'" || ((ERRORS++))
check_item "Script exécutable" "test -x $SCRIPT_PATH" || ((ERRORS++))
check_item "Webapp exécutable" "test -x $INSTALL_DIR/kvm_backup_server.py" || ((ERRORS++))

echo ""
echo "🐍 VÉRIFICATIONS PYTHON"
echo "======================="

# Vérifications Python
check_item "Python3 disponible" "command -v python3" || ((ERRORS++))
check_item "Flask installé" "python3 -c 'import flask'" || ((ERRORS++))

echo ""
echo "🖥️  VÉRIFICATIONS KVM"
echo "===================="

# Vérifications KVM
check_item "virsh disponible" "command -v virsh" || ((ERRORS++))
check_item "Accès libvirt (backup user)" "sudo -u backup virsh list --all" || ((ERRORS++))

echo ""
echo "⚙️  VÉRIFICATIONS SERVICE"
echo "======================="

# Vérifications service
check_item "Fichier service systemd" "test -f /etc/systemd/system/$SERVICE_NAME.service" || ((ERRORS++))
check_item "Service activé" "systemctl is-enabled $SERVICE_NAME" || ((ERRORS++))
check_item "Service démarré" "systemctl is-active $SERVICE_NAME" || ((ERRORS++))

echo ""
echo "🌐 VÉRIFICATIONS RÉSEAU"
echo "======================"

# Vérifications réseau
check_item "Port $WEB_PORT accessible" "netstat -tuln | grep :$WEB_PORT" || ((ERRORS++))
check_item "Interface web répond" "curl -s http://localhost:$WEB_PORT/api/status | grep -q 'running'" || ((ERRORS++))

echo ""
echo "📊 INFORMATIONS SYSTÈME"
echo "======================"

# Informations utiles
echo "🖥️  Adresse IP serveur : $(hostname -I | awk '{print $1}')"
echo "🌐 Interface web : http://$(hostname -I | awk '{print $1}'):$WEB_PORT"
echo "📂 Répertoire sauvegardes : $BACKUP_DIR"
echo "📋 Fichier de log : $LOG_FILE"
echo "👤 Utilisateur service : backup"

# VMs détectées
echo ""
echo "🖥️  VMs DÉTECTÉES :"
VM_COUNT=$(sudo -u backup virsh list --all --name 2>/dev/null | wc -l)
if [ "$VM_COUNT" -gt 0 ]; then
    sudo -u backup virsh list --all --name 2>/dev/null | while read vm; do
        if [ -n "$vm" ]; then
            status=$(sudo -u backup virsh domstate "$vm" 2>/dev/null || echo "unknown")
            echo "   • $vm ($status)"
        fi
    done
else
    echo "   ⚠️  Aucune VM détectée"
fi

# Espace disque
echo ""
echo "💾 ESPACE DISQUE :"
df -h "$BACKUP_DIR" 2>/dev/null || echo "   ⚠️  Répertoire non accessible"

# Tâches cron
echo ""
echo "⏰ TÂCHES CRON (backup user) :"
CRON_JOBS=$(sudo -u backup crontab -l 2>/dev/null | grep -v '^#' | grep -v '^$' | wc -l)
if [ "$CRON_JOBS" -gt 0 ]; then
    sudo -u backup crontab -l 2>/dev/null | grep -v '^#' | grep -v '^$' | while read line; do
        echo "   • $line"
    done
else
    echo "   ⚠️  Aucune tâche cron configurée"
fi

echo ""
echo "📋 RÉSUMÉ"
echo "========="

if [ $ERRORS -eq 0 ]; then
    echo "✅ TOUS LES TESTS PASSENT !"
    echo ""
    echo "🎉 Installation réussie !"
    echo "🌐 Interface accessible : http://$(hostname -I | awk '{print $1}'):$WEB_PORT"
    echo ""
    echo "💡 Commandes utiles :"
    echo "   systemctl status $SERVICE_NAME"
    echo "   journalctl -f -u $SERVICE_NAME"
    echo "   curl http://localhost:$WEB_PORT/api/status"
else
    echo "❌ $ERRORS ERREUR(S) DÉTECTÉE(S)"
    echo ""
    echo "🔧 Actions suggérées :"
    echo "   • Vérifiez les permissions avec 'ls -la $INSTALL_DIR'"
    echo "   • Consultez les logs avec 'journalctl -u $SERVICE_NAME'"
    echo "   • Vérifiez l'installation de Flask avec 'pip3 install flask'"
    echo "   • Ajoutez l'utilisateur backup au groupe libvirt : 'usermod -a -G libvirt backup'"
fi

echo ""
