# 🚀 BACKUP MANAGER KVM - DÉPLOIEMENT SERVEUR

## 📦 **Structure de Déploiement**

```
scripts/
├── deploy_to_server.sh              # Script de déploiement automatique ⭐
├── GUIDE_DEPLOIEMENT.md             # Guide complet de déploiement
├── full_pullbackup_kvm.sh           # Script KVM corrigé
└── webapp/                          # Application web serveur
    ├── kvm_backup_server.py         # Serveur Flask optimisé ⭐
    ├── deploy_server.sh             # Script d'installation serveur
    ├── verify_installation.sh       # Vérification post-installation ⭐
    ├── README_SERVEUR.md            # Documentation serveur
    └── crontab_example              # Exemple de configuration cron
```

## 🎯 **DÉPLOIEMENT EN 3 ÉTAPES**

### **Étape 1 : Transfert automatique**
```bash
# Sur votre machine locale
cd /home/authentik/Documents/devops/backupsolutions/scripts
./deploy_to_server.sh 192.168.1.100 root
```

### **Étape 2 : Installation sur le serveur**
```bash
# Sur le serveur de sauvegarde
ssh root@192.168.1.100
cd /tmp/kvm-backup-deploy
./install.sh
```

### **Étape 3 : Démarrage et vérification**
```bash
# Démarrer le service
systemctl start kvm-backup-manager

# Vérifier l'installation
./verify_installation.sh

# Accéder à l'interface
# http://192.168.1.100:8080
```

## ⚙️ **Configuration Serveur**

### Structure finale sur le serveur :
```
/opt/backup-manager/              # Application web
├── kvm_backup_server.py         # Serveur Flask

/opt/backup/                     # Scripts
├── full_pullbackup_kvm.sh      # Script de sauvegarde

/backup/kvm/                     # Sauvegardes
├── vm1_full.qcow2
├── vm1_inc_001.qcow2
└── ...

/var/log/kvm_backup.log          # Logs
/etc/systemd/system/kvm-backup-manager.service  # Service
```

### Variables d'environnement :
- `BACKUP_DIR=/backup/kvm`
- `SCRIPT_PATH=/opt/backup/full_pullbackup_kvm.sh`
- `LOG_FILE=/var/log/kvm_backup.log`
- `WEB_PORT=8080`

## 🔧 **Commandes de Gestion**

```bash
# Gestion du service
systemctl start|stop|restart kvm-backup-manager
systemctl status kvm-backup-manager
systemctl enable kvm-backup-manager  # Auto-démarrage

# Logs et monitoring
journalctl -f -u kvm-backup-manager  # Logs temps réel
tail -f /var/log/kvm_backup.log      # Logs des sauvegardes

# Test de l'API
curl http://localhost:8080/api/status
curl -X POST http://localhost:8080/api/run-backup

# Vérification
./verify_installation.sh  # Script de diagnostic complet
```

## 🌐 **Interface Web Serveur**

Une fois déployé, l'interface offre :

### **Dashboard** 
- Monitoring temps réel des VMs KVM
- Statistiques des sauvegardes
- Espace disque utilisé

### **Gestion des VMs**
- Liste des VMs avec statut (virsh)
- Dernières sauvegardes par VM
- Lancement de sauvegardes individuelles

### **Monitoring des Sauvegardes**
- Liste des fichiers réels dans `/backup/kvm`
- Taille et dates de création
- Distinction complète/incrémentale

### **Tâches Cron**
- Détection automatique des tâches cron
- Statut des planifications
- Guide des expressions cron

### **Logs en Temps Réel**
- Lecture du fichier `/var/log/kvm_backup.log`
- Filtrage par niveau (info/erreur)
- Actualisation automatique

## 🔒 **Sécurité et Production**

- ✅ **Utilisateur dédié** : Service s'exécute sous l'utilisateur `backup`
- ✅ **Permissions limitées** : Accès restreint aux répertoires nécessaires
- ✅ **Service systemd** : Gestion native du système
- ✅ **Firewall** : Configuration automatique du port 8080
- ✅ **Logs sécurisés** : Journalisation systemd + fichier dédié

## 🚨 **Dépannage Rapide**

```bash
# Service ne démarre pas
journalctl -u kvm-backup-manager.service

# Interface inaccessible
netstat -tuln | grep 8080
systemctl status kvm-backup-manager

# VMs non détectées
sudo -u backup virsh list --all
usermod -a -G libvirt backup

# Erreur Flask
pip3 install flask
python3 -c "import flask; print('Flask OK')"
```

## 🎉 **Résultat**

**Interface de production accessible 24/7** pour :
- ✅ Monitoring des sauvegardes KVM
- ✅ Gestion des tâches automatisées
- ✅ Surveillance de l'espace disque
- ✅ Exécution manuelle des sauvegardes
- ✅ Consultation des logs en temps réel

**🌐 Accès : http://SERVEUR_IP:8080**
