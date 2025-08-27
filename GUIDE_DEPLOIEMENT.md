# 🚀 GUIDE DE DÉPLOIEMENT SERVEUR KVM

## 📋 **Méthode 1 : Déploiement Automatique (Recommandé)**

### Sur votre machine locale :

```bash
# 1. Rendre le script exécutable
chmod +x deploy_to_server.sh

# 2. Lancer le déploiement (remplacez par l'IP de votre serveur)
./deploy_to_server.sh 192.168.1.100 root

# 3. Suivre les instructions affichées
```

### Sur le serveur de sauvegarde :

```bash
# 1. Se connecter
ssh root@192.168.1.100

# 2. Installer
cd /tmp/kvm-backup-deploy
./install.sh

# 3. Démarrer
systemctl start kvm-backup-manager

# 4. Vérifier
systemctl status kvm-backup-manager
```

---

## 🔧 **Méthode 2 : Installation Manuelle**

### Étape 1 : Transfert des fichiers

```bash
# Sur votre machine locale
scp -r scripts/webapp/ root@SERVEUR_IP:/opt/
scp scripts/full_pullbackup_kvm.sh root@SERVEUR_IP:/opt/backup/
```

### Étape 2 : Installation sur le serveur

```bash
# Se connecter au serveur
ssh root@SERVEUR_IP

# Installation des dépendances
apt-get update  # ou yum update
apt-get install -y python3 python3-pip libvirt-clients
pip3 install flask

# Création des répertoires
mkdir -p /opt/backup-manager
mkdir -p /backup/kvm
mkdir -p /opt/backup
mkdir -p /var/log

# Création de l'utilisateur
useradd -r -s /bin/false -d /opt/backup-manager backup

# Copie et permissions
cp /opt/webapp/kvm_backup_server.py /opt/backup-manager/
chmod +x /opt/backup/full_pullbackup_kvm.sh
chmod +x /opt/backup-manager/kvm_backup_server.py
chown -R backup:backup /opt/backup-manager
chown -R backup:backup /backup/kvm
touch /var/log/kvm_backup.log
chown backup:backup /var/log/kvm_backup.log
```

### Étape 3 : Création du service systemd

```bash
# Créer le fichier de service
cat > /etc/systemd/system/kvm-backup-manager.service << EOF
[Unit]
Description=KVM Backup Manager Web Interface
After=network.target

[Service]
Type=simple
User=backup
WorkingDirectory=/opt/backup-manager
Environment=BACKUP_DIR=/backup/kvm
Environment=SCRIPT_PATH=/opt/backup/full_pullbackup_kvm.sh
Environment=LOG_FILE=/var/log/kvm_backup.log
Environment=WEB_PORT=8080
Environment=DEBUG=false
ExecStart=/usr/bin/python3 /opt/backup-manager/kvm_backup_server.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# Activation
systemctl daemon-reload
systemctl enable kvm-backup-manager.service
systemctl start kvm-backup-manager.service
```

### Étape 4 : Configuration firewall (optionnel)

```bash
# Ubuntu/Debian avec ufw
ufw allow 8080/tcp

# CentOS/RHEL avec firewalld
firewall-cmd --permanent --add-port=8080/tcp
firewall-cmd --reload

# iptables
iptables -A INPUT -p tcp --dport 8080 -j ACCEPT
```

---

## ⚙️ **Configuration Post-Installation**

### 1. Adapter les chemins (si nécessaire)

Éditer les variables d'environnement dans le service :

```bash
systemctl edit kvm-backup-manager.service
```

Ajouter :
```ini
[Service]
Environment=BACKUP_DIR=/votre/chemin/backup
Environment=SCRIPT_PATH=/votre/chemin/script.sh
Environment=LOG_FILE=/votre/chemin/log.log
Environment=WEB_PORT=8080
```

### 2. Configuration des tâches cron

```bash
# Éditer le crontab de l'utilisateur backup
crontab -u backup -e

# Ajouter les tâches de sauvegarde
0 2 * * * /opt/backup/full_pullbackup_kvm.sh >> /var/log/kvm_backup.log 2>&1
0 */6 * * * /opt/backup/full_pullbackup_kvm.sh incremental >> /var/log/kvm_backup.log 2>&1
```

### 3. Test des permissions KVM

```bash
# Tester l'accès aux VMs (en tant qu'utilisateur backup)
sudo -u backup virsh list --all
```

Si erreur de permissions :
```bash
# Ajouter l'utilisateur backup au groupe libvirt
usermod -a -G libvirt backup
```

---

## 🔍 **Vérification et Monitoring**

### Commandes de vérification :

```bash
# Statut du service
systemctl status kvm-backup-manager

# Logs en temps réel
journalctl -f -u kvm-backup-manager

# Test de l'interface web
curl http://localhost:8080/api/status

# Vérification des VMs
virsh list --all

# Espace disque sauvegardes
df -h /backup/kvm
```

### Endpoints disponibles :

- **Interface web** : `http://SERVEUR_IP:8080`
- **API status** : `http://SERVEUR_IP:8080/api/status`
- **API logs** : `http://SERVEUR_IP:8080/api/logs`
- **Lancer sauvegarde** : `POST http://SERVEUR_IP:8080/api/run-backup`

---

## 🚨 **Dépannage**

### Service ne démarre pas :
```bash
journalctl -u kvm-backup-manager.service
```

### Erreur permissions :
```bash
ls -la /opt/backup-manager/
ls -la /backup/kvm/
```

### Flask non trouvé :
```bash
pip3 install flask
# ou
python3 -m pip install flask
```

### VMs non détectées :
```bash
sudo -u backup virsh list --all
usermod -a -G libvirt backup
```

---

## 🎯 **Résultat Final**

Une fois installé, vous aurez :

- ✅ **Interface web** accessible sur le port 8080
- ✅ **Service systemd** qui démarre automatiquement
- ✅ **Monitoring en temps réel** des VMs et sauvegardes
- ✅ **Intégration complète** avec votre script KVM
- ✅ **Logs centralisés** et accessibles via l'interface
- ✅ **API REST** pour intégration avec d'autres outils

🎉 **Votre serveur de sauvegarde est maintenant équipé d'une interface web moderne !**
