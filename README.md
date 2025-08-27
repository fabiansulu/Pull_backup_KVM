# 🖥️ KVM Backup Manager

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)](https://flask.palletsprojects.com/)

Interface web moderne pour la gestion et le monitoring des sauvegardes de machines virtuelles KVM.

## 🎯 **Fonctionnalités**

- 📊 **Dashboard en temps réel** - Monitoring des VMs et sauvegardes
- 🖥️ **Gestion des VMs** - Statut et contrôle des machines virtuelles
- 💾 **Monitoring des sauvegardes** - Suivi des fichiers et espaces disque
- ⏰ **Gestion Cron** - Visualisation des tâches automatisées
- 📋 **Logs centralisés** - Consultation en temps réel
- 🔧 **API REST** - Intégration avec d'autres outils
- 🔒 **Sécurisé** - Utilisateur dédié et permissions restreintes

## 📸 **Aperçu**

```
┌─────────────────────────────────────────────────────────┐
│  🖥️  BACKUP MANAGER KVM - SERVEUR                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  📊 Dashboard    🖥️ VMs (5)    💾 Sauvegardes          │
│  ⏰ Cron Jobs    📋 Logs       🔧 API                   │
│                                                         │
│  ✅ 5 VMs        ✅ 12 Backups    ✅ 3 Cron Jobs       │
│  💾 15.2 GB      🕒 2h ago        🔄 Active             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## 🚀 **Installation Rapide**

### Prérequis
- Ubuntu/Debian/CentOS/RHEL
- Python 3.8+
- Accès root/sudo
- KVM/libvirt installé

### Installation en une commande

```bash
# 1. Cloner le projet
git clone https://github.com/votre-utilisateur/kvm-backup-manager.git
cd kvm-backup-manager

# 2. Installation automatique
sudo ./install.sh
```

C'est tout ! L'interface sera accessible sur `http://votre-serveur:8080`

## 📋 **Installation Détaillée**

### Étape 1 : Téléchargement
```bash
# Via Git
git clone https://github.com/votre-utilisateur/kvm-backup-manager.git
cd kvm-backup-manager

# Ou téléchargement direct
wget https://github.com/votre-utilisateur/kvm-backup-manager/archive/main.zip
unzip main.zip && cd kvm-backup-manager-main
```

### Étape 2 : Installation des dépendances
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3 python3-pip libvirt-clients

# CentOS/RHEL
sudo yum install python3 python3-pip libvirt-client

# Flask
pip3 install flask
```

### Étape 3 : Installation
```bash
# Installation automatique (recommandé)
sudo ./install.sh

# Ou installation manuelle
sudo ./install_manual.sh
```

### Étape 4 : Configuration
```bash
# Démarrage du service
sudo systemctl start kvm-backup-manager
sudo systemctl enable kvm-backup-manager

# Vérification
sudo systemctl status kvm-backup-manager
```

## ⚙️ **Configuration**

### Variables d'environnement
Éditez le service pour personnaliser :
```bash
sudo systemctl edit kvm-backup-manager
```

Ajoutez :
```ini
[Service]
Environment=BACKUP_DIR=/votre/backup/dir
Environment=SCRIPT_PATH=/votre/script/path
Environment=LOG_FILE=/votre/log/file
Environment=WEB_PORT=8080
Environment=DEBUG=false
```

### Tâches Cron
```bash
# Éditer le crontab de l'utilisateur backup
sudo crontab -u backup -e

# Exemples de tâches
0 2 * * * /opt/backup/full_pullbackup_kvm.sh
0 */6 * * * /opt/backup/full_pullbackup_kvm.sh incremental
30 4 * * 0 find /backup/kvm -name "*.qcow2" -mtime +30 -delete
```

## 🔧 **Utilisation**

### Interface Web
- **Dashboard** : `http://votre-serveur:8080`
- **API Status** : `http://votre-serveur:8080/api/status`

### Commandes de gestion
```bash
# Gestion du service
sudo systemctl start|stop|restart kvm-backup-manager
sudo systemctl status kvm-backup-manager

# Logs
sudo journalctl -f -u kvm-backup-manager
tail -f /var/log/kvm_backup.log

# API
curl http://localhost:8080/api/status
curl -X POST http://localhost:8080/api/run-backup
```

## 🏗️ **Architecture**

```
/opt/backup-manager/          # Application web
├── kvm_backup_server.py      # Serveur Flask

/opt/backup/                  # Scripts
├── full_pullbackup_kvm.sh    # Script de sauvegarde

/backup/kvm/                  # Sauvegardes
├── vm1_full.qcow2
├── vm1_inc_001.qcow2
└── ...

/var/log/kvm_backup.log       # Logs

Service systemd : kvm-backup-manager
Utilisateur : backup
Port : 8080
```

## 🔒 **Sécurité**

- ✅ **Utilisateur dédié** `backup` sans shell
- ✅ **Permissions restreintes** aux répertoires nécessaires  
- ✅ **Service systemd** natif
- ✅ **Logs sécurisés** avec rotation
- ✅ **Interface réseau local** (pas d'exposition internet)

### Firewall
```bash
# Ubuntu/ufw
sudo ufw allow 8080/tcp comment "KVM Backup Manager"

# CentOS/firewalld  
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --reload
```

## 🚨 **Dépannage**

### Service ne démarre pas
```bash
# Vérifier les logs
sudo journalctl -u kvm-backup-manager.service

# Vérifier Flask
python3 -c "import flask; print('Flask OK')"

# Vérifier les permissions
ls -la /opt/backup-manager/
```

### VMs non détectées
```bash
# Tester virsh en tant qu'utilisateur backup
sudo -u backup virsh list --all

# Ajouter au groupe libvirt si nécessaire
sudo usermod -a -G libvirt backup
```

### Interface inaccessible
```bash
# Vérifier le port
sudo netstat -tuln | grep 8080

# Vérifier le firewall
sudo ufw status
```

## 🔄 **Mise à jour**

```bash
# Arrêter le service
sudo systemctl stop kvm-backup-manager

# Mettre à jour le code
git pull origin main

# Redémarrer
sudo systemctl start kvm-backup-manager
```

## 📊 **Monitoring & Métriques**

### API Endpoints
| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Interface web principale |
| `/api/status` | GET | Statut serveur JSON |
| `/api/run-backup` | POST | Lancer sauvegarde |
| `/api/logs` | GET | Logs récents JSON |

### Métriques disponibles
- Nombre de VMs actives/inactives
- Espace disque utilisé pour les sauvegardes
- Dernière sauvegarde par VM
- Statut des tâches cron
- Logs d'erreurs et succès

## 🤝 **Contribution**

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push (`git push origin feature/nouvelle-fonctionnalite`)
5. Créer une Pull Request

## 📝 **Licence**

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🆘 **Support**

- 📧 **Issues** : [GitHub Issues](https://github.com/votre-utilisateur/kvm-backup-manager/issues)
- 📖 **Documentation** : [Wiki](https://github.com/votre-utilisateur/kvm-backup-manager/wiki)
- 💬 **Discussions** : [GitHub Discussions](https://github.com/votre-utilisateur/kvm-backup-manager/discussions)

## 🏆 **Environnements testés**

- ✅ Ubuntu 20.04/22.04 LTS
- ✅ Debian 10/11
- ✅ CentOS 7/8
- ✅ RHEL 8/9
- ✅ Python 3.8-3.11
- ✅ KVM/QEMU 4.0+

---

**⚡ Déployé en production sur des environnements critiques depuis 2025**
