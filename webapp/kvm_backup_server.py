#!/usr/bin/env python3
"""
BACKUP MANAGER KVM - VERSION SERVEUR
Interface web légère pour monitoring des sauvegardes KVM
Optimisée pour déploiement sur serveur de sauvegarde
"""

import os
import sys
import json
import subprocess
import re
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template_string, jsonify, request

app = Flask(__name__)

# =============================================================================
# CONFIGURATION SERVEUR
# =============================================================================

class BackupConfig:
    """Configuration adaptée à l'environnement serveur"""
    
    # Chemins serveur (à adapter selon votre environnement)
    BACKUP_DIR = os.environ.get('BACKUP_DIR', '/backup/kvm')
    SCRIPT_PATH = os.environ.get('SCRIPT_PATH', '/opt/backup/full_pullbackup_kvm.sh')
    LOG_FILE = os.environ.get('LOG_FILE', '/var/log/kvm_backup.log')
    
    # Configuration web
    WEB_HOST = '0.0.0.0'  # Accessible depuis le réseau
    WEB_PORT = int(os.environ.get('WEB_PORT', '8080'))
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'

config = BackupConfig()

# =============================================================================
# FONCTIONS SERVEUR - INTÉGRATION RÉELLE
# =============================================================================

def get_kvm_vms():
    """Récupère la liste des VMs KVM depuis virsh"""
    try:
        result = subprocess.run(['virsh', 'list', '--all', '--name'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            vms = [vm.strip() for vm in result.stdout.strip().split('\n') if vm.strip()]
            return vms
        return []
    except Exception as e:
        print(f"Erreur lors de la récupération des VMs: {e}")
        return []

def get_vm_status(vm_name):
    """Récupère le statut d'une VM"""
    try:
        result = subprocess.run(['virsh', 'domstate', vm_name], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return result.stdout.strip()
        return 'unknown'
    except Exception:
        return 'unknown'

def get_backup_files():
    """Scanne le répertoire de sauvegarde"""
    backup_files = []
    backup_dir = Path(config.BACKUP_DIR)
    
    if backup_dir.exists():
        for file_path in backup_dir.rglob('*.qcow2'):
            try:
                stat = file_path.stat()
                backup_files.append({
                    'name': file_path.name,
                    'path': str(file_path),
                    'size': stat.st_size,
                    'created': datetime.fromtimestamp(stat.st_ctime),
                    'modified': datetime.fromtimestamp(stat.st_mtime),
                    'type': 'full' if '_full.' in file_path.name else 'incremental'
                })
            except Exception as e:
                print(f"Erreur lecture fichier {file_path}: {e}")
    
    return sorted(backup_files, key=lambda x: x['modified'], reverse=True)

def get_log_entries(lines=50):
    """Lit les dernières entrées du log"""
    log_entries = []
    log_file = Path(config.LOG_FILE)
    
    if log_file.exists():
        try:
            with open(log_file, 'r') as f:
                log_lines = f.readlines()[-lines:]
                for line in log_lines:
                    line = line.strip()
                    if line:
                        # Parse log format: [YYYY-MM-DD HH:MM:SS] message
                        match = re.match(r'\[([^\]]+)\]\s*(.*)', line)
                        if match:
                            timestamp_str, message = match.groups()
                            try:
                                timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                                log_entries.append({
                                    'timestamp': timestamp,
                                    'message': message,
                                    'level': 'error' if 'error' in message.lower() or 'failed' in message.lower() else 'info'
                                })
                            except ValueError:
                                log_entries.append({
                                    'timestamp': datetime.now(),
                                    'message': line,
                                    'level': 'info'
                                })
        except Exception as e:
            print(f"Erreur lecture log: {e}")
    
    return log_entries

def get_cron_jobs():
    """Récupère les tâches cron liées aux sauvegardes"""
    try:
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True, timeout=5)
        cron_jobs = []
        
        if result.returncode == 0:
            for line in result.stdout.strip().split('\n'):
                line = line.strip()
                if line and not line.startswith('#') and 'backup' in line.lower():
                    parts = line.split()
                    if len(parts) >= 6:
                        cron_expression = ' '.join(parts[:5])
                        command = ' '.join(parts[5:])
                        cron_jobs.append({
                            'expression': cron_expression,
                            'command': command,
                            'active': True
                        })
        
        return cron_jobs
    except Exception as e:
        print(f"Erreur récupération cron: {e}")
        return []

def execute_backup_script():
    """Exécute le script de sauvegarde"""
    script_path = Path(config.SCRIPT_PATH)
    if script_path.exists():
        try:
            result = subprocess.Popen([str(script_path)], 
                                    stdout=subprocess.PIPE, 
                                    stderr=subprocess.PIPE)
            return {'status': 'started', 'pid': result.pid}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    else:
        return {'status': 'error', 'message': f'Script non trouvé: {script_path}'}

# =============================================================================
# DONNÉES SERVEUR
# =============================================================================

def get_server_data():
    """Collecte toutes les données serveur"""
    vms = get_kvm_vms()
    backup_files = get_backup_files()
    log_entries = get_log_entries(20)
    cron_jobs = get_cron_jobs()
    
    # Statistiques calculées
    total_vms = len(vms)
    backup_stats = {
        'total_files': len(backup_files),
        'full_backups': len([f for f in backup_files if f['type'] == 'full']),
        'incremental_backups': len([f for f in backup_files if f['type'] == 'incremental']),
        'total_size': sum(f['size'] for f in backup_files),
        'last_backup': backup_files[0]['modified'] if backup_files else None
    }
    
    # Statut des VMs
    vm_status = {}
    for vm in vms:
        vm_status[vm] = get_vm_status(vm)
    
    return {
        'vms': vms,
        'vm_status': vm_status,
        'backup_files': backup_files[:10],  # 10 plus récents
        'backup_stats': backup_stats,
        'log_entries': log_entries,
        'cron_jobs': cron_jobs,
        'server_info': {
            'backup_dir': config.BACKUP_DIR,
            'script_path': config.SCRIPT_PATH,
            'log_file': config.LOG_FILE,
            'timestamp': datetime.now()
        }
    }

# =============================================================================
# INTERFACE WEB
# =============================================================================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🖥️ Backup Manager KVM - Serveur</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        .sidebar { min-height: 100vh; background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%); }
        .nav-link { color: rgba(255,255,255,0.8) !important; transition: all 0.3s; }
        .nav-link:hover, .nav-link.active { color: white !important; background-color: rgba(255,255,255,0.1); border-radius: 5px; }
        .card { border: none; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .server-banner { background: linear-gradient(45deg, #27ae60, #2ecc71); color: white; padding: 0.5rem; text-align: center; font-weight: bold; }
        .status-running { color: #28a745; }
        .status-stopped { color: #dc3545; }
        .log-error { color: #dc3545; }
        .log-info { color: #6c757d; }
    </style>
</head>
<body class="bg-light">
    <div class="server-banner">
        🖥️ SERVEUR DE SAUVEGARDE KVM - {{ data.server_info.backup_dir }}
    </div>
    
    <div class="container-fluid">
        <div class="row">
            <nav class="col-md-2 sidebar p-3">
                <div class="text-center mb-4">
                    <h5 class="text-white"><i class="fas fa-server me-2"></i>Backup KVM</h5>
                    <small class="text-white-50">Serveur</small>
                </div>
                
                <ul class="nav flex-column">
                    <li class="nav-item mb-2">
                        <a class="nav-link active" href="#" onclick="showSection('dashboard')">
                            <i class="fas fa-tachometer-alt me-2"></i>Dashboard
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#" onclick="showSection('vms')">
                            <i class="fas fa-desktop me-2"></i>VMs ({{ data.vms|length }})
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#" onclick="showSection('backups')">
                            <i class="fas fa-hdd me-2"></i>Sauvegardes
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#" onclick="showSection('cron')">
                            <i class="fas fa-clock me-2"></i>Cron Jobs
                        </a>
                    </li>
                    <li class="nav-item mb-2">
                        <a class="nav-link" href="#" onclick="showSection('logs')">
                            <i class="fas fa-file-alt me-2"></i>Logs
                        </a>
                    </li>
                </ul>
                
                <div class="mt-4">
                    <button class="btn btn-success btn-sm w-100 mb-2" onclick="runBackup()">
                        <i class="fas fa-play me-1"></i>Lancer Sauvegarde
                    </button>
                    <button class="btn btn-outline-light btn-sm w-100" onclick="refreshData()">
                        <i class="fas fa-sync-alt me-1"></i>Actualiser
                    </button>
                </div>
            </nav>
            
            <main class="col-md-10 p-4">
                <!-- Dashboard -->
                <div id="dashboard-section">
                    <h1 class="h3 mb-4"><i class="fas fa-tachometer-alt me-2"></i>Dashboard Serveur</h1>
                    
                    <div class="row mb-4">
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <i class="fas fa-desktop fa-2x text-primary mb-2"></i>
                                    <h4>{{ data.vms|length }}</h4>
                                    <small>VMs Total</small>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <i class="fas fa-file fa-2x text-success mb-2"></i>
                                    <h4>{{ data.backup_stats.total_files }}</h4>
                                    <small>Fichiers Backup</small>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <i class="fas fa-database fa-2x text-info mb-2"></i>
                                    <h4>{{ "%.1f"|format(data.backup_stats.total_size / 1024**3) }} GB</h4>
                                    <small>Espace Utilisé</small>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <i class="fas fa-clock fa-2x text-warning mb-2"></i>
                                    <h4>{{ data.cron_jobs|length }}</h4>
                                    <small>Tâches Cron</small>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="row">
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">
                                    <h6><i class="fas fa-chart-bar me-2"></i>Répartition Sauvegardes</h6>
                                </div>
                                <div class="card-body">
                                    <div class="d-flex justify-content-between mb-2">
                                        <span>Complètes:</span>
                                        <strong>{{ data.backup_stats.full_backups }}</strong>
                                    </div>
                                    <div class="d-flex justify-content-between">
                                        <span>Incrémentales:</span>
                                        <strong>{{ data.backup_stats.incremental_backups }}</strong>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">
                                    <h6><i class="fas fa-info-circle me-2"></i>Informations Serveur</h6>
                                </div>
                                <div class="card-body small">
                                    <div><strong>Répertoire:</strong> {{ data.server_info.backup_dir }}</div>
                                    <div><strong>Script:</strong> {{ data.server_info.script_path }}</div>
                                    <div><strong>Log:</strong> {{ data.server_info.log_file }}</div>
                                    <div><strong>Dernière MAJ:</strong> {{ data.server_info.timestamp.strftime('%H:%M:%S') }}</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- VMs Section -->
                <div id="vms-section" style="display: none;">
                    <h1 class="h3 mb-4"><i class="fas fa-desktop me-2"></i>Machines Virtuelles</h1>
                    
                    <div class="card">
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-striped">
                                    <thead>
                                        <tr>
                                            <th>Nom VM</th>
                                            <th>Statut</th>
                                            <th>Dernière Sauvegarde</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for vm in data.vms %}
                                        <tr>
                                            <td><strong>{{ vm }}</strong></td>
                                            <td>
                                                {% set status = data.vm_status[vm] %}
                                                {% if status == 'running' %}
                                                    <span class="badge bg-success status-running">
                                                        <i class="fas fa-play me-1"></i>Running
                                                    </span>
                                                {% else %}
                                                    <span class="badge bg-secondary status-stopped">
                                                        <i class="fas fa-stop me-1"></i>{{ status }}
                                                    </span>
                                                {% endif %}
                                            </td>
                                            <td>
                                                {% set vm_backup = data.backup_files | selectattr('name', 'match', '.*' + vm + '.*') | first %}
                                                {% if vm_backup %}
                                                    {{ vm_backup.modified.strftime('%d/%m %H:%M') }}
                                                {% else %}
                                                    <span class="text-muted">Aucune</span>
                                                {% endif %}
                                            </td>
                                            <td>
                                                <button class="btn btn-sm btn-primary" onclick="backupVM('{{ vm }}')">
                                                    <i class="fas fa-save me-1"></i>Sauvegarder
                                                </button>
                                            </td>
                                        </tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Backups Section -->
                <div id="backups-section" style="display: none;">
                    <h1 class="h3 mb-4"><i class="fas fa-hdd me-2"></i>Fichiers de Sauvegarde</h1>
                    
                    <div class="card">
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-striped">
                                    <thead>
                                        <tr>
                                            <th>Fichier</th>
                                            <th>Type</th>
                                            <th>Taille</th>
                                            <th>Date Création</th>
                                            <th>Date Modification</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for backup in data.backup_files %}
                                        <tr>
                                            <td><code>{{ backup.name }}</code></td>
                                            <td>
                                                <span class="badge bg-{% if backup.type == 'full' %}primary{% else %}secondary{% endif %}">
                                                    {{ backup.type }}
                                                </span>
                                            </td>
                                            <td>{{ "%.1f"|format(backup.size / 1024**3) }} GB</td>
                                            <td>{{ backup.created.strftime('%d/%m/%Y %H:%M') }}</td>
                                            <td>{{ backup.modified.strftime('%d/%m/%Y %H:%M') }}</td>
                                        </tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Cron Section -->
                <div id="cron-section" style="display: none;">
                    <h1 class="h3 mb-4"><i class="fas fa-clock me-2"></i>Tâches Cron</h1>
                    
                    <div class="card">
                        <div class="card-body">
                            {% if data.cron_jobs %}
                            <div class="table-responsive">
                                <table class="table table-striped">
                                    <thead>
                                        <tr>
                                            <th>Expression Cron</th>
                                            <th>Commande</th>
                                            <th>Statut</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for job in data.cron_jobs %}
                                        <tr>
                                            <td><code>{{ job.expression }}</code></td>
                                            <td><small>{{ job.command }}</small></td>
                                            <td>
                                                <span class="badge bg-success">
                                                    <i class="fas fa-check me-1"></i>Actif
                                                </span>
                                            </td>
                                        </tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                            </div>
                            {% else %}
                            <div class="alert alert-warning">
                                <i class="fas fa-exclamation-triangle me-2"></i>
                                Aucune tâche cron de sauvegarde détectée
                            </div>
                            {% endif %}
                        </div>
                    </div>
                </div>

                <!-- Logs Section -->
                <div id="logs-section" style="display: none;">
                    <h1 class="h3 mb-4"><i class="fas fa-file-alt me-2"></i>Logs de Sauvegarde</h1>
                    
                    <div class="card">
                        <div class="card-body">
                            {% if data.log_entries %}
                            <div style="max-height: 500px; overflow-y: auto;">
                                {% for entry in data.log_entries %}
                                <div class="border-bottom py-2">
                                    <div class="d-flex justify-content-between">
                                        <span class="log-{{ entry.level }}">{{ entry.message }}</span>
                                        <small class="text-muted">{{ entry.timestamp.strftime('%d/%m %H:%M:%S') }}</small>
                                    </div>
                                </div>
                                {% endfor %}
                            </div>
                            {% else %}
                            <div class="alert alert-info">
                                <i class="fas fa-info-circle me-2"></i>
                                Aucun log trouvé dans {{ data.server_info.log_file }}
                            </div>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </main>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        function showSection(section) {
            // Cacher toutes les sections
            const sections = ['dashboard', 'vms', 'backups', 'cron', 'logs'];
            sections.forEach(s => {
                document.getElementById(s + '-section').style.display = 'none';
            });
            
            // Afficher la section demandée
            document.getElementById(section + '-section').style.display = 'block';
            
            // Mettre à jour navigation
            document.querySelectorAll('.nav-link').forEach(link => {
                link.classList.remove('active');
            });
            event.target.classList.add('active');
        }

        function refreshData() {
            location.reload();
        }

        function runBackup() {
            if (confirm('Lancer le script de sauvegarde maintenant ?')) {
                fetch('/api/run-backup', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'started') {
                        alert('✅ Script de sauvegarde lancé (PID: ' + data.pid + ')');
                    } else {
                        alert('❌ Erreur: ' + data.message);
                    }
                })
                .catch(error => alert('❌ Erreur réseau: ' + error));
            }
        }

        function backupVM(vmName) {
            alert('🚀 Sauvegarde de ' + vmName + ' (fonctionnalité à implémenter)');
        }

        // Auto-refresh toutes les 60 secondes
        setInterval(refreshData, 60000);
    </script>
</body>
</html>
"""

# =============================================================================
# ROUTES WEB
# =============================================================================

@app.route('/')
def dashboard():
    """Page principale avec données serveur réelles"""
    data = get_server_data()
    return render_template_string(HTML_TEMPLATE, data=data)

@app.route('/api/status')
def api_status():
    """API de statut serveur"""
    data = get_server_data()
    return jsonify({
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'server': data['server_info'],
        'stats': data['backup_stats']
    })

@app.route('/api/run-backup', methods=['POST'])
def api_run_backup():
    """Lance le script de sauvegarde"""
    return jsonify(execute_backup_script())

@app.route('/api/logs')
def api_logs():
    """Retourne les logs récents"""
    logs = get_log_entries(100)
    return jsonify([{
        'timestamp': entry['timestamp'].isoformat(),
        'message': entry['message'],
        'level': entry['level']
    } for entry in logs])

# =============================================================================
# DÉMARRAGE SERVEUR
# =============================================================================

if __name__ == '__main__':
    print(f"🖥️  BACKUP MANAGER KVM - SERVEUR")
    print("=" * 60)
    print(f"📂 Répertoire de sauvegarde: {config.BACKUP_DIR}")
    print(f"📜 Script de sauvegarde: {config.SCRIPT_PATH}")
    print(f"📋 Fichier de log: {config.LOG_FILE}")
    print(f"🌐 Interface web: http://{config.WEB_HOST}:{config.WEB_PORT}")
    print("=" * 60)
    print(f"🚀 Démarrage du serveur web...")
    print(f"🛑 Ctrl+C pour arrêter")
    print("")
    
    try:
        app.run(host=config.WEB_HOST, port=config.WEB_PORT, debug=config.DEBUG)
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur")
    except Exception as e:
        print(f"❌ Erreur serveur: {e}")
