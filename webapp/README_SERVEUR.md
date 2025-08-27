# BACKUP MANAGER KVM - VERSION SERVEUR

## 🎯 Description

Interface web légère optimisée pour déploiement sur serveur de sauvegarde KVM.
Intégration directe avec le script `full_pullbackup_kvm.sh` modifié.

## 🚀 Déploiement Rapide

```bash
# 1. Cloner les fichiers sur votre serveur de sauvegarde
scp -r webapp/ root@serveur-backup:/tmp/

# 2. Se connecter au serveur
ssh root@serveur-backup

# 3. Déployer
cd /tmp/webapp
chmod +x deploy_server.sh
./deploy_server.sh

# 4. Démarrer le service
systemctl start kvm-backup-manager
```

## 📁 Structure Serveur

```
/opt/backup-manager/          # Application web
├── kvm_backup_server.py      # Serveur Flask
└── ...

/opt/backup/                  # Scripts
├── full_pullbackup_kvm.sh    # Script modifié
└── ...

/backup/kvm/                  # Répertoire sauvegardes
├── vm1_full.qcow2
├── vm1_inc_001.qcow2
└── ...

/var/log/kvm_backup.log       # Logs
```

## ⚙️ Configuration

Variables d'environnement (dans le service systemd) :

```bash
BACKUP_DIR=/backup/kvm        # Répertoire des sauvegardes
SCRIPT_PATH=/opt/backup/full_pullbackup_kvm.sh
LOG_FILE=/var/log/kvm_backup.log
WEB_PORT=8080                 # Port de l'interface web
DEBUG=false                   # Mode debug
```

## 🌐 Fonctionnalités Serveur

### Dashboard
- Monitoring en temps réel des VMs
- Statistiques des sauvegardes
- Espace disque utilisé
- Statut des VMs (virsh)

### Gestion des Sauvegardes
- Liste des fichiers de sauvegarde réels
- Taille et dates des fichiers
- Distinction complète/incrémentale
- Lancement manuel du script

### Monitoring Cron
- Détection automatique des tâches cron
- Statut des planifications
- Intégration avec crontab

### Logs en Temps Réel
- Lecture du fichier de log réel
- Filtrage par niveau (info/error)
- Actualisation automatique

## 🔧 Intégrations Serveur

### Script KVM
- Exécution directe via l'interface
- Lecture des logs en temps réel
- Vérification de l'existence des sauvegardes

### Système
- Service systemd pour auto-démarrage
- Utilisateur dédié `backup`
- Gestion des permissions

### Réseau
- Interface accessible sur le réseau
- Configuration firewall incluse
- API REST pour intégration

## 📋 Commandes Serveur

```bash
# Gestion du service
systemctl start|stop|restart kvm-backup-manager
systemctl status kvm-backup-manager

# Logs
journalctl -f -u kvm-backup-manager

# Configuration
systemctl edit kvm-backup-manager  # Variables d'environnement

# Test manuel
python3 /opt/backup-manager/kvm_backup_server.py
```

## 🔒 Sécurité

- Interface accessible uniquement sur le réseau local
- Utilisateur dédié sans shell
- Logs sécurisés
- Pas d'exposition externe par défaut

## 🔍 Monitoring

### API Endpoints
- `GET /` - Interface web
- `GET /api/status` - Statut JSON
- `POST /api/run-backup` - Lancer sauvegarde
- `GET /api/logs` - Logs JSON

### Métriques
- Nombre de VMs
- Espace utilisé
- Dernière sauvegarde
- Statut des tâches

## 🚨 Prérequis Serveur

- Python 3.6+
- Flask (`pip3 install flask`)
- libvirt-clients (virsh)
- Accès aux VMs KVM
- Droits sur `/backup/kvm`

## 📞 Support

Interface optimisée pour environnement de production critique :
- Monitoring 24/7
- Logs détaillés
- API pour intégration
- Service système stable
