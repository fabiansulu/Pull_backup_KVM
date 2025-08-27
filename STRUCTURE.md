# 📂 Structure du Projet KVM Backup Manager

```
kvm-backup-manager/
├── 📄 README.md                    # Documentation principale
├── 📄 LICENSE                      # Licence MIT
├── 📄 CHANGELOG.md                 # Historique des versions
├── 📄 config.example               # Configuration d'exemple
├── 📜 full_pullbackup_kvm.sh       # Script de sauvegarde KVM ⭐
├── 📜 deploy_to_server.sh          # Script de déploiement réseau
├── 📁 webapp/                      # Application web
│   ├── 🐍 kvm_backup_server.py     # Serveur Flask principal ⭐
│   ├── 📜 install.sh               # Installation automatique ⭐
│   ├── 📜 install_manual.sh        # Installation manuelle
│   ├── 📜 verify_installation.sh   # Vérification post-install
│   ├── 📄 README_SERVEUR.md        # Doc spécifique serveur
│   ├── 📄 crontab_example          # Exemples tâches cron
│   └── 🐍 demo_flask.py            # Démonstration locale
├── 📁 versions/                    # Historique scripts
└── 📁 .venv/                       # Env Python (développement)
```

## 🎯 **Fichiers Essentiels pour Production**

### **Installation :**
- `webapp/install.sh` - **Script d'installation principal** ⭐
- `webapp/install_manual.sh` - Installation avec contrôle manuel
- `webapp/verify_installation.sh` - Vérification post-installation

### **Application :**
- `webapp/kvm_backup_server.py` - **Serveur web Flask** ⭐
- `full_pullbackup_kvm.sh` - **Script de sauvegarde KVM** ⭐

### **Configuration :**
- `config.example` - Configuration d'exemple
- `webapp/crontab_example` - Tâches cron recommandées

### **Documentation :**
- `README.md` - Guide complet
- `webapp/README_SERVEUR.md` - Documentation serveur
- `CHANGELOG.md` - Historique des versions

## 🚀 **Pour les Sysadmins - Installation en 3 étapes**

```bash
# 1. Télécharger
git clone https://github.com/votre-repo/kvm-backup-manager.git
cd kvm-backup-manager

# 2. Installer
sudo webapp/install.sh

# 3. Vérifier
webapp/verify_installation.sh
```

## 📦 **Structure après Installation sur le Serveur**

```
/opt/backup-manager/              # Application
├── kvm_backup_server.py          # Serveur Flask

/opt/backup/                      # Scripts
├── full_pullbackup_kvm.sh        # Script sauvegarde

/backup/kvm/                      # Sauvegardes
├── vm1_full.qcow2
├── vm1_inc_*.qcow2
└── ...

/var/log/kvm_backup.log           # Logs

/etc/systemd/system/              # Service
└── kvm-backup-manager.service
```

## 🔧 **Gestion Post-Installation**

```bash
# Service
systemctl start|stop|status kvm-backup-manager

# Logs
journalctl -f -u kvm-backup-manager
tail -f /var/log/kvm_backup.log

# Interface web
http://serveur:8080

# API
curl http://serveur:8080/api/status
```
