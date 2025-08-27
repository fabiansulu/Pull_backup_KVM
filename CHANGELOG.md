# Changelog

Toutes les modifications notables de ce projet seront documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

## [Non publié]

### Ajouté
- Support pour les environnements avec restrictions réseau
- Détection automatique de l'arborescence des fichiers
- Installation intelligente avec gestion d'erreurs

## [1.0.0] - 2025-08-26

### Ajouté
- Interface web Flask pour monitoring KVM
- Dashboard temps réel avec métriques
- Gestion des machines virtuelles via virsh
- Monitoring des fichiers de sauvegarde
- Visualisation des tâches cron
- Consultation des logs en temps réel
- API REST pour intégration
- Service systemd pour auto-démarrage
- Script de sauvegarde KVM optimisé
- Installation automatique via script
- Documentation complète
- Support multi-distributions Linux

### Sécurité
- Utilisateur dédié `backup` sans shell
- Permissions restreintes
- Configuration firewall automatique
- Logs sécurisés avec rotation

### Infrastructure
- Déploiement via GitHub
- Scripts d'installation robustes
- Vérification post-installation
- Support environments production

## [0.2.0] - 2025-08-26

### Ajouté
- Script Django initial (remplacé par Flask)
- Interface Bootstrap responsive
- Gestion des modèles de données

### Modifié
- Migration de Django vers Flask pour simplicité
- Optimisation pour serveurs de sauvegarde
- Réduction des dépendances

## [0.1.0] - 2025-08-26

### Ajouté
- Script bash de sauvegarde KVM initial
- Correction pour sauvegardes complètes avant incrémentales
- Gestion des snapshots qcow2
- Logging des opérations

### Corrigé
- Vérification existence sauvegardes complètes
- Logique de création incrémentale
