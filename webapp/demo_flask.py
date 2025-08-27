#!/usr/bin/env python3
"""
DÉMONSTRATION SIMPLE - Backup Manager KVM
Interface web avec Flask pour visualiser la gestion des sauvegardes
"""

from flask import Flask, render_template_string
import json
from datetime import datetime

app = Flask(__name__)

# Données de démonstration
demo_data = {
    'total_vms': 5,
    'total_servers': 2,
    'backup_stats': {
        'total': 12,
        'success': 10,
        'failed': 2,
        'running': 0,
        'pending': 0
    },
    'active_cron_jobs': 3,
    'recent_jobs': [
        {
            'vm_name': 'web-server-01',
            'backup_type': 'Complète',
            'status': 'Réussie',
            'created_at': '2025-08-26 14:30:00',
            'file_size': '2.0 GB',
            'status_class': 'success'
        },
        {
            'vm_name': 'database-01',
            'backup_type': 'Incrémentielle',
            'status': 'Réussie',
            'created_at': '2025-08-26 13:15:00',
            'file_size': '512 MB',
            'status_class': 'success'
        },
        {
            'vm_name': 'mail-server-01',
            'backup_type': 'Complète',
            'status': 'Échouée',
            'created_at': '2025-08-26 12:00:00',
            'file_size': '-',
            'status_class': 'danger'
        }
    ],
    'cron_jobs': [
        {
            'name': 'Sauvegarde quotidienne VMs',
            'cron_expression': '0 2 * * *',
            'is_active': True,
            'description': 'Sauvegarde automatique quotidienne de toutes les VMs'
        },
        {
            'name': 'Nettoyage hebdomadaire',
            'cron_expression': '30 4 * * 0',
            'is_active': True,
            'description': 'Nettoyage des anciennes sauvegardes (>30 jours)'
        },
        {
            'name': 'Vérification intégrité',
            'cron_expression': '0 6 * * 1',
            'is_active': False,
            'description': 'Vérification de l\'intégrité des sauvegardes'
        }
    ]
}

# Template HTML principal
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚀 DEMO - Backup Manager KVM</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        .sidebar {
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .nav-link {
            color: rgba(255,255,255,0.8) !important;
            transition: all 0.3s;
        }
        .nav-link:hover, .nav-link.active {
            color: white !important;
            background-color: rgba(255,255,255,0.1);
            border-radius: 5px;
        }
        .card {
            border: none;
            box-shadow: 0 0.125rem 0.25rem rgba(0,0,0,0.075);
            transition: transform 0.2s;
        }
        .card:hover {
            transform: translateY(-2px);
            box-shadow: 0 0.5rem 1rem rgba(0,0,0,0.15);
        }
        .status-badge {
            font-size: 0.75rem;
        }
        .demo-banner {
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
            color: white;
            padding: 0.5rem;
            text-align: center;
            font-weight: bold;
        }
    </style>
</head>
<body class="bg-light">
    <div class="demo-banner">
        🚀 MODE DÉMONSTRATION - BACKUP MANAGER KVM
    </div>
    
    <div class="container-fluid">
        <div class="row">
            <!-- Sidebar -->
            <nav class="col-md-2 sidebar p-3">
                <div class="text-center mb-4">
                    <h5 class="text-white"><i class="fas fa-server me-2"></i>Backup Manager</h5>
                    <small class="text-white-50">v1.0 - Demo</small>
                </div>
                
                <ul class="nav flex-column">
                    <li class="nav-item mb-2">
                        <a class="nav-link active" href="#dashboard" onclick="showDashboard()">
                            <i class="fas fa-tachometer-alt me-2"></i>Dashboard
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#cron" onclick="showCronStatus()">
                            <i class="fas fa-clock me-2"></i>Statut Cron
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#script" onclick="showScript()">
                            <i class="fas fa-code me-2"></i>Script KVM
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#about" onclick="showAbout()">
                            <i class="fas fa-info-circle me-2"></i>À propos
                        </a>
                    </li>
                </ul>
            </nav>
            
            <!-- Main content -->
            <main class="col-md-10 p-4">
                <!-- Dashboard Section -->
                <div id="dashboard-section">
                    <div class="d-flex justify-content-between align-items-center mb-4">
                        <h1 class="h2"><i class="fas fa-tachometer-alt me-2"></i>Dashboard</h1>
                        <div class="text-muted">
                            <i class="fas fa-sync-alt me-1"></i>Dernière mise à jour: {{ datetime.now().strftime('%H:%M:%S') }}
                        </div>
                    </div>

                    <!-- Cartes métriques -->
                    <div class="row mb-4">
                        <div class="col-md-3 mb-3">
                            <div class="card text-center border-primary">
                                <div class="card-body">
                                    <i class="fas fa-desktop fa-2x text-primary mb-2"></i>
                                    <h4 class="card-title text-primary">{{ data.total_vms }}</h4>
                                    <p class="card-text">Machines Virtuelles</p>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3 mb-3">
                            <div class="card text-center border-success">
                                <div class="card-body">
                                    <i class="fas fa-server fa-2x text-success mb-2"></i>
                                    <h4 class="card-title text-success">{{ data.total_servers }}</h4>
                                    <p class="card-text">Serveurs KVM</p>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3 mb-3">
                            <div class="card text-center border-info">
                                <div class="card-body">
                                    <i class="fas fa-hdd fa-2x text-info mb-2"></i>
                                    <h4 class="card-title text-info">{{ data.backup_stats.total }}</h4>
                                    <p class="card-text">Sauvegardes (24h)</p>
                                    <small class="text-muted">
                                        <span class="text-success">{{ data.backup_stats.success }} ✓</span> | 
                                        <span class="text-danger">{{ data.backup_stats.failed }} ✗</span>
                                    </small>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3 mb-3">
                            <div class="card text-center border-warning">
                                <div class="card-body">
                                    <i class="fas fa-clock fa-2x text-warning mb-2"></i>
                                    <h4 class="card-title text-warning">{{ data.active_cron_jobs }}</h4>
                                    <p class="card-text">Tâches Cron Actives</p>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Graphique de statut -->
                    <div class="row mb-4">
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">
                                    <h5><i class="fas fa-chart-pie me-2"></i>Statut des Sauvegardes</h5>
                                </div>
                                <div class="card-body">
                                    <div class="progress mb-2">
                                        <div class="progress-bar bg-success" style="width: 83%">Réussies (83%)</div>
                                    </div>
                                    <div class="progress mb-2">
                                        <div class="progress-bar bg-danger" style="width: 17%">Échouées (17%)</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">
                                    <h5><i class="fas fa-calendar-alt me-2"></i>Prochaines Tâches</h5>
                                </div>
                                <div class="card-body">
                                    <ul class="list-unstyled">
                                        <li><i class="fas fa-clock text-primary me-2"></i>Sauvegarde quotidienne - 02:00</li>
                                        <li><i class="fas fa-clock text-info me-2"></i>Nettoyage hebdomadaire - Dim 04:30</li>
                                        <li><i class="fas fa-clock text-warning me-2"></i>Vérification intégrité - Lun 06:00</li>
                                    </ul>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Table des sauvegardes récentes -->
                    <div class="card">
                        <div class="card-header">
                            <h5><i class="fas fa-history me-2"></i>Sauvegardes Récentes</h5>
                        </div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-striped table-hover">
                                    <thead class="table-dark">
                                        <tr>
                                            <th><i class="fas fa-desktop me-1"></i>VM</th>
                                            <th><i class="fas fa-layer-group me-1"></i>Type</th>
                                            <th><i class="fas fa-check-circle me-1"></i>Statut</th>
                                            <th><i class="fas fa-calendar me-1"></i>Date</th>
                                            <th><i class="fas fa-file me-1"></i>Taille</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for job in data.recent_jobs %}
                                        <tr>
                                            <td><strong>{{ job.vm_name }}</strong></td>
                                            <td>
                                                <span class="badge bg-{% if job.backup_type == 'Complète' %}primary{% else %}secondary{% endif %}">
                                                    {{ job.backup_type }}
                                                </span>
                                            </td>
                                            <td>
                                                <span class="badge bg-{{ job.status_class }}">
                                                    <i class="fas fa-{% if job.status == 'Réussie' %}check{% else %}times{% endif %} me-1"></i>
                                                    {{ job.status }}
                                                </span>
                                            </td>
                                            <td>{{ job.created_at }}</td>
                                            <td>{{ job.file_size }}</td>
                                        </tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Cron Status Section -->
                <div id="cron-section" style="display: none;">
                    <div class="d-flex justify-content-between align-items-center mb-4">
                        <h1 class="h2"><i class="fas fa-clock me-2"></i>Statut des Tâches Cron</h1>
                        <button class="btn btn-primary" onclick="refreshCron()">
                            <i class="fas fa-sync-alt me-1"></i>Actualiser
                        </button>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h5><i class="fas fa-list me-2"></i>Tâches Cron Configurées</h5>
                        </div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-striped">
                                    <thead class="table-dark">
                                        <tr>
                                            <th>Nom</th>
                                            <th>Expression Cron</th>
                                            <th>Statut</th>
                                            <th>Description</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for job in data.cron_jobs %}
                                        <tr>
                                            <td><strong>{{ job.name }}</strong></td>
                                            <td><code class="bg-light p-1">{{ job.cron_expression }}</code></td>
                                            <td>
                                                {% if job.is_active %}
                                                    <span class="badge bg-success">
                                                        <i class="fas fa-check me-1"></i>Actif
                                                    </span>
                                                {% else %}
                                                    <span class="badge bg-danger">
                                                        <i class="fas fa-times me-1"></i>Inactif
                                                    </span>
                                                {% endif %}
                                            </td>
                                            <td>{{ job.description }}</td>
                                        </tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>

                    <div class="alert alert-info mt-4">
                        <h6><i class="fas fa-info-circle me-2"></i>Guide des Expressions Cron :</h6>
                        <div class="row">
                            <div class="col-md-6">
                                <ul class="mb-0">
                                    <li><code>0 2 * * *</code> - Tous les jours à 2h00</li>
                                    <li><code>30 4 * * 0</code> - Tous les dimanches à 4h30</li>
                                </ul>
                            </div>
                            <div class="col-md-6">
                                <ul class="mb-0">
                                    <li><code>*/15 * * * *</code> - Toutes les 15 minutes</li>
                                    <li><code>0 6 * * 1</code> - Tous les lundis à 6h00</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Script Section -->
                <div id="script-section" style="display: none;">
                    <div class="d-flex justify-content-between align-items-center mb-4">
                        <h1 class="h2"><i class="fas fa-code me-2"></i>Script de Sauvegarde KVM</h1>
                        <div>
                            <button class="btn btn-success me-2" onclick="runScript()">
                                <i class="fas fa-play me-1"></i>Exécuter
                            </button>
                            <button class="btn btn-outline-primary" onclick="editScript()">
                                <i class="fas fa-edit me-1"></i>Éditer
                            </button>
                        </div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h5><i class="fas fa-file-code me-2"></i>full_pullbackup_kvm.sh</h5>
                        </div>
                        <div class="card-body">
                            <p class="text-muted">Script modifié pour effectuer des sauvegardes complètes avant les incrémentales.</p>
                            <div class="alert alert-success">
                                <h6><i class="fas fa-check-circle me-2"></i>Fonctionnalités principales :</h6>
                                <ul class="mb-0">
                                    <li>✅ Vérification des sauvegardes complètes existantes</li>
                                    <li>✅ Création automatique de sauvegarde complète si nécessaire</li>
                                    <li>✅ Gestion des snapshots incrémentaux</li>
                                    <li>✅ Logging détaillé des opérations</li>
                                    <li>✅ Vérification de l'intégrité des fichiers</li>
                                </ul>
                            </div>
                            
                            <div class="bg-dark text-light p-3 rounded">
<pre><code>#!/bin/bash
# Script de sauvegarde KVM avec vérification complète
# Modifié pour effectuer une sauvegarde complète avant les incrémentales

# Configuration
BACKUP_DIR="/backup/kvm"
LOG_FILE="/var/log/kvm_backup.log"

# Fonction de logging
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# Vérification des sauvegardes complètes
check_full_backup() {
    local vm_name="$1"
    local full_backup_file="$BACKUP_DIR/${vm_name}_full.qcow2"
    
    if [[ ! -f "$full_backup_file" ]]; then
        log "Aucune sauvegarde complète trouvée pour $vm_name"
        return 1
    fi
    
    return 0
}

# Exécution de la sauvegarde
for vm in $(virsh list --all --name); do
    log "Traitement de la VM: $vm"
    
    if ! check_full_backup "$vm"; then
        log "Création d'une sauvegarde complète pour $vm"
        # Logique de sauvegarde complète...
    else
        log "Création d'une sauvegarde incrémentielle pour $vm"
        # Logique de sauvegarde incrémentielle...
    fi
done

log "Sauvegarde terminée avec succès"</code></pre>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- About Section -->
                <div id="about-section" style="display: none;">
                    <div class="d-flex justify-content-between align-items-center mb-4">
                        <h1 class="h2"><i class="fas fa-info-circle me-2"></i>À propos</h1>
                    </div>

                    <div class="row">
                        <div class="col-md-8">
                            <div class="card">
                                <div class="card-header">
                                    <h5><i class="fas fa-project-diagram me-2"></i>Backup Manager KVM</h5>
                                </div>
                                <div class="card-body">
                                    <p class="lead">Interface web pour la gestion des sauvegardes de machines virtuelles KVM.</p>
                                    
                                    <h6><i class="fas fa-star me-2"></i>Fonctionnalités :</h6>
                                    <ul>
                                        <li>📊 Dashboard en temps réel</li>
                                        <li>🕒 Gestion des tâches Cron</li>
                                        <li>📋 Historique des sauvegardes</li>
                                        <li>🖥️ Interface intuitive</li>
                                        <li>🔍 Monitoring détaillé</li>
                                    </ul>

                                    <h6><i class="fas fa-tools me-2"></i>Technologies :</h6>
                                    <ul>
                                        <li>🐍 Python Flask</li>
                                        <li>🎨 Bootstrap 5</li>
                                        <li>💾 KVM/QEMU</li>
                                        <li>⚙️ Bash Scripts</li>
                                    </ul>
                                </div>
                            </div>
                        </div>
                        
                        <div class="col-md-4">
                            <div class="card">
                                <div class="card-header">
                                    <h5><i class="fas fa-chart-bar me-2"></i>Statistiques</h5>
                                </div>
                                <div class="card-body">
                                    <div class="d-flex justify-content-between mb-2">
                                        <span>Uptime:</span>
                                        <strong>99.9%</strong>
                                    </div>
                                    <div class="d-flex justify-content-between mb-2">
                                        <span>Version:</span>
                                        <strong>1.0-demo</strong>
                                    </div>
                                    <div class="d-flex justify-content-between mb-2">
                                        <span>Dernière MAJ:</span>
                                        <strong>26/08/2025</strong>
                                    </div>
                                    <div class="d-flex justify-content-between">
                                        <span>Environnement:</span>
                                        <span class="badge bg-warning">DEMO</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        function showDashboard() {
            hideAllSections();
            document.getElementById('dashboard-section').style.display = 'block';
            updateActiveNav(0);
        }

        function showCronStatus() {
            hideAllSections();
            document.getElementById('cron-section').style.display = 'block';
            updateActiveNav(1);
        }

        function showScript() {
            hideAllSections();
            document.getElementById('script-section').style.display = 'block';
            updateActiveNav(2);
        }

        function showAbout() {
            hideAllSections();
            document.getElementById('about-section').style.display = 'block';
            updateActiveNav(3);
        }

        function hideAllSections() {
            document.getElementById('dashboard-section').style.display = 'none';
            document.getElementById('cron-section').style.display = 'none';
            document.getElementById('script-section').style.display = 'none';
            document.getElementById('about-section').style.display = 'none';
        }

        function updateActiveNav(index) {
            const navLinks = document.querySelectorAll('.nav-link');
            navLinks.forEach(link => link.classList.remove('active'));
            navLinks[index].classList.add('active');
        }

        function refreshCron() {
            alert('🔄 Actualisation du statut des tâches Cron...');
        }

        function runScript() {
            if (confirm('Êtes-vous sûr de vouloir exécuter le script de sauvegarde ?')) {
                alert('🚀 Script de sauvegarde lancé en arrière-plan');
            }
        }

        function editScript() {
            alert('📝 Ouverture de l\'éditeur de script...');
        }

        // Auto-refresh dashboard toutes les 30 secondes
        setInterval(() => {
            if (document.getElementById('dashboard-section').style.display !== 'none') {
                console.log('🔄 Actualisation automatique du dashboard');
            }
        }, 30000);
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD_TEMPLATE, data=demo_data, datetime=datetime)

@app.route('/api/status')
def api_status():
    return {
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'data': demo_data
    }

if __name__ == '__main__':
    print("🚀 DÉMARRAGE - BACKUP MANAGER KVM (Démonstration)")
    print("=" * 60)
    print("📱 Interface web : http://localhost:5000")
    print("🔧 API Status : http://localhost:5000/api/status")
    print("=" * 60)
    print("🛑 Appuyez sur Ctrl+C pour arrêter")
    print("")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
