"""
Backup MaxSAP - Versão Corrigida com Agendador
Corrigido erro de conversão de datetime no carregamento do JSON
"""

import sys
import os
import json
import time
import threading
import requests
import schedule
import winreg
import socket
import subprocess
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any, Callable
from dataclasses import dataclass, asdict, field
from enum import Enum
from urllib.parse import urlparse

# PyQt6
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


def get_app_base_dir() -> str:
    """Retorna diretório base estável para .py e .exe (PyInstaller)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


APP_BASE_DIR = get_app_base_dir()


def app_path(*parts: str) -> str:
    return os.path.join(APP_BASE_DIR, *parts)

# ============================================================================
# CONFIGURAÇÃO DE LOGGING
# ============================================================================

def setup_logging():
    """Configura logging para arquivo e console"""
    logs_dir = app_path("logs")
    os.makedirs(logs_dir, exist_ok=True)
    
    # Nome do arquivo de log com data
    log_filename = os.path.join(logs_dir, f"backup_{datetime.now().strftime('%Y%m%d')}.log")
    
    # Configuração de logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

# Inicializa logging
logger = setup_logging()
logger.info("=" * 80)
logger.info("BACKUP MaxSAP iniciado")
logger.info("=" * 80)

# SINAIS THREAD-SAFE PARA PYQT
# ============================================================================

class BackupSignals(QObject):
    """Sinais thread-safe para comunicação entre threads"""
    status = pyqtSignal(str)
    progress = pyqtSignal(int)
    speed = pyqtSignal(str)
    complete = pyqtSignal(str)
    error = pyqtSignal(str)
    history = pyqtSignal(str)
    backup_started = pyqtSignal()
    backup_finished = pyqtSignal(bool)

# ============================================================================
# CONFIGURAÇÕES E CLASSES DE DADOS
# ============================================================================

class CompressionType(Enum):
    NONE = "Sem compressão"
    GZ = "GZ (.gz)"
    ZIP = "ZIP (.zip)"

class DayOfWeek(Enum):
    SEGUNDA = 0
    TERCA = 1
    QUARTA = 2
    QUINTA = 3
    SEXTA = 4
    SABADO = 5
    DOMINGO = 6

# Abreviações usadas apenas na exibição resumida do agendamento
ABBR_DAY_NAMES = {
    DayOfWeek.SEGUNDA: "Seg",
    DayOfWeek.TERCA: "Ter",
    DayOfWeek.QUARTA: "Qua",
    DayOfWeek.QUINTA: "Qui",
    DayOfWeek.SEXTA: "Sex",
    DayOfWeek.SABADO: "Sab",
    DayOfWeek.DOMINGO: "Dom",
}

@dataclass
class ServerConfig:
    name: str
    ip_address: str
    port: int = 80
    backup_path: str = "/backup.gz"
    protocol: str = "http"
    username: Optional[str] = None
    password: Optional[str] = None
    active: bool = True
    last_status: str = "Desconhecido"
    last_check: Optional[datetime] = None

@dataclass
class BackupSchedule:
    enabled: bool = True
    hour: int = 2
    minute: int = 0
    days: List[DayOfWeek] = field(default_factory=lambda: [
        DayOfWeek.SEGUNDA, DayOfWeek.TERCA, DayOfWeek.QUARTA,
        DayOfWeek.QUINTA, DayOfWeek.SEXTA
    ])
    run_on_startup: bool = False
    run_in_background: bool = True

@dataclass
class BackupSettings:
    compression: CompressionType = CompressionType.GZ
    max_backup_files: int = 10
    backup_folder: str = "backups"
    network_speed_limit: Optional[int] = None
    verify_integrity: bool = True
    delete_old_backups: bool = True
    notification_enabled: bool = True
    start_with_windows: bool = False
    minimize_to_tray: bool = True
    auto_check_status: bool = True
    check_interval: int = 300  # 5 minutos
    # Email settings
    email_enabled: bool = False
    email_from: str = ""
    email_to: str = ""
    email_smtp_server: str = "smtp.gmail.com"
    email_smtp_port: int = 587
    email_password: str = ""
    email_send_log: bool = True
    email_send_on_success: bool = True
    email_send_on_error: bool = True

class ConfigManager:
    CONFIG_FILE = app_path("configs", "settings.json")
    
    def __init__(self):
        self.servers: List[ServerConfig] = []
        self.schedule = BackupSchedule()
        self.settings = BackupSettings()
        self.selected_server: Optional[str] = None
        self.load()

    def _normalize_backup_folder(self, folder: Optional[str]) -> str:
        """Normaliza pasta de backup para caminho absoluto estável."""
        if not folder:
            return app_path("backups")
        if os.path.isabs(folder):
            return folder
        return app_path(folder)
    
    def load(self):
        """Carrega configurações do arquivo"""
        os.makedirs(app_path("configs"), exist_ok=True)
        
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Carrega servidores
                servers_data = data.get('servers', [])
                self.servers = []
                for server_data in servers_data:
                    # Converte last_check de string para datetime se existir
                    if 'last_check' in server_data and server_data['last_check']:
                        try:
                            server_data['last_check'] = datetime.fromisoformat(
                                server_data['last_check'].replace('Z', '+00:00')
                            )
                        except (ValueError, AttributeError):
                            server_data['last_check'] = None
                    
                    # Remove campos extras que podem estar no JSON
                    server_data_clean = {k: v for k, v in server_data.items() 
                                       if k in ServerConfig.__annotations__}
                    self.servers.append(ServerConfig(**server_data_clean))
                
                # Carrega agendamento
                schedule_data = data.get('schedule', {})
                self.schedule = BackupSchedule(
                    enabled=schedule_data.get('enabled', True),
                    hour=schedule_data.get('hour', 2),
                    minute=schedule_data.get('minute', 0),
                    days=[DayOfWeek(d) for d in schedule_data.get('days', [0,1,2,3,4])],
                    run_on_startup=schedule_data.get('run_on_startup', False),
                    run_in_background=schedule_data.get('run_in_background', True)
                )
                
                # Carrega configurações
                settings_data = data.get('settings', {})
                self.settings = BackupSettings(
                    compression=CompressionType(settings_data.get('compression', 'GZ')),
                    max_backup_files=settings_data.get('max_backup_files', 10),
                    backup_folder=self._normalize_backup_folder(settings_data.get('backup_folder', 'backups')),
                    network_speed_limit=settings_data.get('network_speed_limit'),
                    verify_integrity=settings_data.get('verify_integrity', True),
                    delete_old_backups=settings_data.get('delete_old_backups', True),
                    notification_enabled=settings_data.get('notification_enabled', True),
                    start_with_windows=settings_data.get('start_with_windows', False),
                    minimize_to_tray=settings_data.get('minimize_to_tray', True),
                    auto_check_status=settings_data.get('auto_check_status', True),
                    check_interval=settings_data.get('check_interval', 300),
                    email_enabled=settings_data.get('email_enabled', False),
                    email_from=settings_data.get('email_from', ''),
                    email_to=settings_data.get('email_to', ''),
                    email_smtp_server=settings_data.get('email_smtp_server', 'smtp.gmail.com'),
                    email_smtp_port=settings_data.get('email_smtp_port', 587),
                    email_password=settings_data.get('email_password', ''),
                    email_send_log=settings_data.get('email_send_log', True),
                    email_send_on_success=settings_data.get('email_send_on_success', True),
                    email_send_on_error=settings_data.get('email_send_on_error', True)
                )
                
                self.selected_server = data.get('selected_server')
                
            except Exception as e:
                print(f"Erro ao carregar configurações: {e}")
                import traceback
                traceback.print_exc()
                self.create_default_config()
        else:
            self.create_default_config()
            self.save()
    
    def create_default_config(self):
        """Cria configuração padrão"""
        self.servers = [
            ServerConfig(
                name="Servidor Principal",
                ip_address="192.168.150.2",
                backup_path="/backup.gz"
            )
        ]
        self.schedule = BackupSchedule()
        self.settings = BackupSettings(backup_folder=app_path("backups"))
    
    def save(self):
        """Salva configurações no arquivo"""
        try:
            data = {
                'servers': [],
                'schedule': {
                    'enabled': self.schedule.enabled,
                    'hour': self.schedule.hour,
                    'minute': self.schedule.minute,
                    'days': [d.value for d in self.schedule.days],
                    'run_on_startup': self.schedule.run_on_startup,
                    'run_in_background': self.schedule.run_in_background
                },
                'settings': {
                    'compression': self.settings.compression.value,
                    'max_backup_files': self.settings.max_backup_files,
                    'backup_folder': self.settings.backup_folder,
                    'network_speed_limit': self.settings.network_speed_limit,
                    'verify_integrity': self.settings.verify_integrity,
                    'delete_old_backups': self.settings.delete_old_backups,
                    'notification_enabled': self.settings.notification_enabled,
                    'start_with_windows': self.settings.start_with_windows,
                    'minimize_to_tray': self.settings.minimize_to_tray,
                    'auto_check_status': self.settings.auto_check_status,
                    'check_interval': self.settings.check_interval,
                    'email_enabled': self.settings.email_enabled,
                    'email_from': self.settings.email_from,
                    'email_to': self.settings.email_to,
                    'email_smtp_server': self.settings.email_smtp_server,
                    'email_smtp_port': self.settings.email_smtp_port,
                    'email_password': self.settings.email_password,
                    'email_send_log': self.settings.email_send_log,
                    'email_send_on_success': self.settings.email_send_on_success,
                    'email_send_on_error': self.settings.email_send_on_error
                },
                'selected_server': self.selected_server
            }
            
            # Converte datetime para string ISO para salvar
            for server in self.servers:
                server_dict = asdict(server)
                if server_dict['last_check'] and isinstance(server_dict['last_check'], datetime):
                    server_dict['last_check'] = server_dict['last_check'].isoformat()
                data['servers'].append(server_dict)
            
            with open(self.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, default=str)
            
            logger.info(f"Configurações salvas em {self.CONFIG_FILE}")
            logger.info(f"Servidores salvos: {[s.name for s in self.servers]}")
            return True
        except Exception as e:
            logger.error(f"Erro ao salvar configurações: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_server(self, name: str) -> Optional[ServerConfig]:
        """Obtém servidor pelo nome"""
        for server in self.servers:
            if server.name == name:
                return server
        return None
    
    def add_server(self, server: ServerConfig):
        """Adiciona um servidor"""
        self.servers.append(server)
        return self.save()
    
    def remove_server(self, name: str):
        """Remove um servidor pelo nome"""
        self.servers = [s for s in self.servers if s.name != name]
        return self.save()
    
    def update_server_status(self, name: str, status: str):
        """Atualiza status do servidor"""
        for server in self.servers:
            if server.name == name:
                server.last_status = status
                server.last_check = datetime.now()
                break
        self.save()

# ============================================================================
# AGENDADOR DE TAREFAS (THREAD-SAFE)
# ============================================================================

class TaskScheduler(QObject):
    """Gerencia agendamento de backups de forma thread-safe"""
    
    backup_triggered = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.scheduler_thread = None
        self.is_running = False
        self.schedule_config = None
        self._thread_lock = threading.Lock()
    
    def days_to_schedule(self, days: List[DayOfWeek]) -> List[Callable]:
        """Converte dias para funções do schedule"""
        day_map = {
            DayOfWeek.SEGUNDA: schedule.every().monday,
            DayOfWeek.TERCA: schedule.every().tuesday,
            DayOfWeek.QUARTA: schedule.every().wednesday,
            DayOfWeek.QUINTA: schedule.every().thursday,
            DayOfWeek.SEXTA: schedule.every().friday,
            DayOfWeek.SABADO: schedule.every().saturday,
            DayOfWeek.DOMINGO: schedule.every().sunday
        }
        
        return [day_map[day] for day in days if day in day_map]
    
    def setup_schedule(self, schedule_config: BackupSchedule):
        """Configura o agendamento"""
        self.schedule_config = schedule_config
        
        # Limpa agendamentos anteriores
        schedule.clear()
        
        if not schedule_config.enabled:
            print("Agendamento desabilitado")
            return
        
        # Configura hora
        time_str = f"{schedule_config.hour:02d}:{schedule_config.minute:02d}"
        print(f"Configurando agendamento para {time_str}")
        
        # Configura dias
        schedule_days = self.days_to_schedule(schedule_config.days)
        
        if not schedule_days:
            print("Nenhum dia selecionado para agendamento")
            return
        
        # Cria agendamento para cada dia
        for day_scheduler in schedule_days:
            day_scheduler.at(time_str).do(self.execute_backup)
        logger.info(f"Agendamento ativo para {time_str} em {len(schedule_days)} dia(s)")
    
    def execute_backup(self):
        """Executa o backup agendado e emite sinal thread-safe"""
        logger.info(f"Executando backup agendado")
        self.backup_triggered.emit()
    
    def run_scheduler(self):
        """Executa o agendador em loop"""
        self.is_running = True
        logger.info("Agendador iniciado")
        
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(1)  # Verificação frequente para maior precisão/reliabilidade
            except Exception as e:
                logger.error(f"Erro no agendador: {e}")
                time.sleep(5)
    
    def start(self, schedule_config: BackupSchedule):
        """Inicia o agendador em thread separada"""
        self.setup_schedule(schedule_config)

        with self._thread_lock:
            # Se já existe thread ativa, apenas mantém o novo schedule.
            if self.scheduler_thread and self.scheduler_thread.is_alive():
                if not self.is_running:
                    # Reativa loop caso tenha sido parado e ainda esteja vivo.
                    self.is_running = True
                logger.info("Agendador já estava ativo; agenda atualizada")
                return

            # Cria nova thread de agendamento de forma determinística.
            self.is_running = True
            self.scheduler_thread = threading.Thread(
                target=self.run_scheduler,
                daemon=True
            )
            self.scheduler_thread.start()
    
    def stop(self):
        """Para o agendador"""
        with self._thread_lock:
            self.is_running = False
            schedule.clear()
            thread = self.scheduler_thread

        if thread and thread.is_alive():
            thread.join(timeout=2)

        with self._thread_lock:
            self.scheduler_thread = None
        print("Agendador parado")

# ============================================================================
# UTILITÁRIOS DE REDE E PING
# ============================================================================

class NetworkUtils:
    """Utilitários para verificação de rede"""
    
    @staticmethod
    def ping_host(host: str, timeout: int = 2) -> bool:
        """Faz ping em um host"""
        try:
            # Para Windows
            if os.name == 'nt':
                param = '-n' if os.name == 'nt' else '-c'
                command = ['ping', param, '1', '-w', str(timeout * 1000), host]
                # Oculta janela do console no Windows
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startupinfo, creationflags=subprocess.CREATE_NO_WINDOW)
            else:
                command = ['ping', '-c', '1', '-W', str(timeout), host]
                result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            return result.returncode == 0
            
        except Exception as e:
            print(f"Erro ao fazer ping em {host}: {e}")
            return False
    
    @staticmethod
    def check_port(host: str, port: int, timeout: int = 2) -> bool:
        """Verifica se uma porta está aberta"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except Exception as e:
            print(f"Erro ao verificar porta {port} em {host}: {e}")
            return False
    
    @staticmethod
    def check_http_service(server: ServerConfig, timeout: int = 5) -> Dict[str, Any]:
        """Verifica se o serviço HTTP está respondendo"""
        try:
            url = f"{server.protocol}://{server.ip_address}:{server.port}{server.backup_path}"
            response = requests.head(url, timeout=timeout)
            
            return {
                'online': True,
                'status_code': response.status_code,
                'message': f"HTTP {response.status_code}"
            }
        except requests.exceptions.ConnectionError:
            return {
                'online': False,
                'status_code': None,
                'message': "Falha na conexão"
            }
        except requests.exceptions.Timeout:
            return {
                'online': False,
                'status_code': None,
                'message': "Timeout"
            }
        except Exception as e:
            return {
                'online': False,
                'status_code': None,
                'message': f"Erro: {str(e)}"
            }
    
    @staticmethod
    def check_server_status(server: ServerConfig) -> Dict[str, Any]:
        """Verifica status completo do servidor"""
        start_time = time.time()
        
        # Primeiro verifica se responde ao ping
        ping_result = NetworkUtils.ping_host(server.ip_address)
        
        # Verifica se a porta está aberta
        port_result = NetworkUtils.check_port(server.ip_address, server.port)
        
        # Verifica serviço HTTP
        http_result = NetworkUtils.check_http_service(server)
        
        elapsed_time = time.time() - start_time
        
        status_summary = "Online" if (ping_result and port_result and http_result['online']) else "Offline"
        
        return {
            'server_name': server.name,
            'ip_address': server.ip_address,
            'ping': ping_result,
            'port_open': port_result,
            'http_service': http_result,
            'status': status_summary,
            'response_time': round(elapsed_time * 1000, 2),  # ms
            'timestamp': datetime.now()
        }

# ============================================================================
# DIÁLOGOS CORRIGIDOS - COM CORREÇÃO DO ERRO DE INVOCAÇÃO
# ============================================================================

class ServerDialog(QDialog):
    """Diálogo para adicionar/editar servidor com validação - CORRIGIDO"""
    
    def __init__(self, parent=None, server=None, existing_names=None):
        super().__init__(parent)
        self.server = server
        self.existing_names = existing_names or []
        
        self.setWindowTitle("Configurar Servidor")
        self.setModal(True)
        self.setMinimumWidth(450)
        
        layout = QVBoxLayout(self)
        
        # Formulário
        form_group = QGroupBox("Informações do Servidor")
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Ex: Servidor Financeiro")
        form_layout.addRow("Nome *:", self.name_edit)
        
        self.ip_edit = QLineEdit()
        self.ip_edit.setPlaceholderText("192.168.1.100")
        form_layout.addRow("Endereço IP *:", self.ip_edit)
        
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(80)
        form_layout.addRow("Porta:", self.port_spin)
        
        self.protocol_combo = QComboBox()
        self.protocol_combo.addItems(["http", "https"])
        form_layout.addRow("Protocolo:", self.protocol_combo)
        
        self.path_edit = QLineEdit()
        self.path_edit.setText("/backup.gz")
        form_layout.addRow("Caminho do backup:", self.path_edit)
        
        self.active_check = QCheckBox("Servidor ativo")
        self.active_check.setChecked(True)
        form_layout.addRow(self.active_check)
        
        # Botão de teste
        self.test_btn = QPushButton("🔍 Testar Conexão")
        self.test_btn.clicked.connect(self.test_connection)
        form_layout.addRow("", self.test_btn)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Mensagem de status
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(self.status_label)
        
        # Botões
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
        
        if server:
            self.load_server_data()
        
        # Flag para controlar thread de teste
        self.test_thread_running = False
    
    def load_server_data(self):
        if self.server:
            self.name_edit.setText(self.server.name)
            self.ip_edit.setText(self.server.ip_address)
            self.port_spin.setValue(self.server.port)
            self.protocol_combo.setCurrentText(self.server.protocol)
            self.path_edit.setText(self.server.backup_path)
            self.active_check.setChecked(self.server.active)
    
    def test_connection(self):
        """Testa conexão com o servidor"""
        if self.test_thread_running:
            return
            
        ip = self.ip_edit.text().strip()
        if not ip:
            self.status_label.setText("Digite um endereço IP para testar")
            self.status_label.setStyleSheet("color: red;")
            return
        
        self.test_btn.setEnabled(False)
        self.test_btn.setText("Testando...")
        self.test_thread_running = True
        
        # Cria servidor temporário para teste
        temp_server = ServerConfig(
            name="Teste",
            ip_address=ip,
            port=self.port_spin.value(),
            protocol=self.protocol_combo.currentText(),
            backup_path=self.path_edit.text()
        )
        
        # Executa teste em thread separada
        def test_thread():
            try:
                result = NetworkUtils.check_server_status(temp_server)
                
                # Usa QTimer para atualizar a interface na thread principal
                QTimer.singleShot(0, lambda: self.update_test_result(result))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.update_test_error(str(e)))
        
        threading.Thread(target=test_thread, daemon=True).start()
    
    def update_test_result(self, result):
        """Atualiza resultado do teste na interface - CORREÇÃO AQUI"""
        self.test_btn.setEnabled(True)
        self.test_btn.setText("🔍 Testar Conexão")
        self.test_thread_running = False
        
        if result['status'] == 'Online':
            self.status_label.setText(
                f"✅ Servidor ONLINE - Ping: {'OK' if result['ping'] else 'FALHA'}, "
                f"Porta: {'ABERTA' if result['port_open'] else 'FECHADA'}, "
                f"HTTP: {result['http_service']['message']}"
            )
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.status_label.setText(
                f"❌ Servidor OFFLINE - {result['http_service']['message']}"
            )
            self.status_label.setStyleSheet("color: red;")
    
    def update_test_error(self, error_msg):
        """Atualiza mensagem de erro no teste"""
        self.test_btn.setEnabled(True)
        self.test_btn.setText("🔍 Testar Conexão")
        self.test_thread_running = False
        
        self.status_label.setText(f"❌ Erro no teste: {error_msg}")
        self.status_label.setStyleSheet("color: red;")
    
    def validate_and_accept(self):
        """Valida os dados antes de aceitar"""
        name = self.name_edit.text().strip()
        ip = self.ip_edit.text().strip()
        
        errors = []
        
        if not name:
            errors.append("O nome do servidor é obrigatório")
        
        if not ip:
            errors.append("O endereço IP é obrigatório")
        
        # Verifica se o nome já existe (exceto se estiver editando)
        if name in self.existing_names and (not self.server or self.server.name != name):
            errors.append(f"Já existe um servidor com o nome '{name}'")
        
        if errors:
            QMessageBox.warning(self, "Erros de Validação", "\n".join(errors))
            return
        
        self.accept()
    
    def get_server(self):
        return ServerConfig(
            name=self.name_edit.text().strip(),
            ip_address=self.ip_edit.text().strip(),
            port=self.port_spin.value(),
            protocol=self.protocol_combo.currentText(),
            backup_path=self.path_edit.text().strip(),
            active=self.active_check.isChecked(),
            last_status="Não verificado",
            last_check=None
        )

class SettingsDialog(QDialog):
    """Diálogo de configurações corrigido"""
    
    def __init__(self, parent=None, config_manager=None):
        super().__init__(parent)
        self.config_manager = config_manager
        
        self.setWindowTitle("Configurações")
        self.setModal(True)
        self.setMinimumSize(700, 500)
        self.setGeometry(150, 100, 800, 650)
        
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Aba Backup
        backup_tab = QWidget()
        backup_layout = QFormLayout(backup_tab)
        
        self.compression_combo = QComboBox()
        for comp in CompressionType:
            self.compression_combo.addItem(comp.value, comp)
        backup_layout.addRow("Tipo de compressão:", self.compression_combo)
        
        self.max_backups_spin = QSpinBox()
        self.max_backups_spin.setRange(1, 100)
        # Slider + spinbox for max backups
        self.max_backups_slider = QSlider(Qt.Orientation.Horizontal)
        self.max_backups_slider.setRange(1, 100)
        self.max_backups_slider.setSingleStep(1)
        self.max_backups_label = QLabel("1")

        self.max_backups_slider.valueChanged.connect(lambda v: self._on_max_backups_slider_changed(v))
        self.max_backups_spin.valueChanged.connect(lambda v: self.max_backups_slider.setValue(v))

        max_container = QWidget()
        max_layout = QVBoxLayout(max_container)
        hl_max = QHBoxLayout()
        hl_max.addWidget(self.max_backups_spin)
        hl_max.addWidget(self.max_backups_label)
        max_layout.addLayout(hl_max)
        max_layout.addWidget(self.max_backups_slider)

        backup_layout.addRow("Máximo de backups:", max_container)
        
        self.backup_folder_edit = QLineEdit()
        self.browse_button = QPushButton("Procurar...")
        self.browse_button.clicked.connect(self.browse_backup_folder)
        
        folder_layout = QHBoxLayout()
        folder_layout.addWidget(self.backup_folder_edit)
        folder_layout.addWidget(self.browse_button)
        backup_layout.addRow("Pasta de backup:", folder_layout)
        
        self.verify_check = QCheckBox("Verificar integridade após backup")
        backup_layout.addRow(self.verify_check)
        
        self.delete_old_check = QCheckBox("Excluir backups antigos automaticamente")
        backup_layout.addRow(self.delete_old_check)
        
        # Aba Rede
        network_tab = QWidget()
        network_layout = QFormLayout(network_tab)
        
        self.speed_limit_spin = QSpinBox()
        self.speed_limit_spin.setRange(0, 100000)
        self.speed_limit_spin.setSuffix(" KB/s")
        self.speed_limit_spin.setSpecialValueText("Ilimitada")
        # Slider + spinbox for speed limit
        self.speed_limit_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_limit_slider.setRange(0, 100000)
        self.speed_limit_slider.setSingleStep(100)
        self.speed_limit_slider.setPageStep(1000)
        self.speed_limit_label = QLabel("0 KB/s")

        self.speed_limit_slider.valueChanged.connect(lambda v: self._on_speed_slider_changed(v))
        self.speed_limit_spin.valueChanged.connect(lambda v: self.speed_limit_slider.setValue(v))

        speed_container = QWidget()
        speed_layout = QVBoxLayout(speed_container)
        hl_speed = QHBoxLayout()
        hl_speed.addWidget(self.speed_limit_spin)
        hl_speed.addWidget(self.speed_limit_label)
        speed_layout.addLayout(hl_speed)
        speed_layout.addWidget(self.speed_limit_slider)

        network_layout.addRow("Velocidade máxima:", speed_container)
        
        # Aba Monitoramento
        monitor_tab = QWidget()
        monitor_layout = QFormLayout(monitor_tab)
        
        self.auto_check_check = QCheckBox("Verificar status dos servidores automaticamente")
        monitor_layout.addRow(self.auto_check_check)
        
        self.check_interval_spin = QSpinBox()
        self.check_interval_spin.setRange(60, 3600)
        self.check_interval_spin.setSuffix(" segundos")
        self.check_interval_spin.setValue(300)
        # Slider + spinbox for check interval
        self.check_interval_slider = QSlider(Qt.Orientation.Horizontal)
        self.check_interval_slider.setRange(60, 3600)
        self.check_interval_slider.setSingleStep(10)
        self.check_interval_label = QLabel("300 s")

        self.check_interval_slider.valueChanged.connect(lambda v: self._on_check_interval_slider_changed(v))
        self.check_interval_spin.valueChanged.connect(lambda v: self.check_interval_slider.setValue(v))

        interval_container = QWidget()
        interval_layout = QVBoxLayout(interval_container)
        hl_interval = QHBoxLayout()
        hl_interval.addWidget(self.check_interval_spin)
        hl_interval.addWidget(self.check_interval_label)
        interval_layout.addLayout(hl_interval)
        interval_layout.addWidget(self.check_interval_slider)

        monitor_layout.addRow("Intervalo de verificação:", interval_container)
        
        # Aba Sistema
        system_tab = QWidget()
        system_layout = QVBoxLayout(system_tab)
        
        self.start_with_windows_check = QCheckBox("Iniciar com Windows")
        system_layout.addWidget(self.start_with_windows_check)
        
        self.minimize_to_tray_check = QCheckBox("Minimizar para bandeja do sistema")
        system_layout.addWidget(self.minimize_to_tray_check)
        
        self.notification_check = QCheckBox("Mostrar notificações")
        system_layout.addWidget(self.notification_check)
        
        system_layout.addStretch()
        
        # Aba Email
        email_tab = QWidget()
        email_layout = QVBoxLayout(email_tab)
        
        self.email_enabled_check = QCheckBox("✉️ Habilitar envio de email")
        email_layout.addWidget(self.email_enabled_check)
        
        email_group = QGroupBox("Configurações SMTP")
        email_form = QFormLayout(email_group)
        
        self.email_from_edit = QLineEdit()
        self.email_from_edit.setPlaceholderText("seu.email@gmail.com")
        email_form.addRow("Email de origem:", self.email_from_edit)
        
        self.email_to_edit = QLineEdit()
        self.email_to_edit.setPlaceholderText("destino@example.com")
        email_form.addRow("Email de destino:", self.email_to_edit)
        
        self.email_smtp_edit = QLineEdit()
        self.email_smtp_edit.setText("smtp.gmail.com")
        email_form.addRow("Servidor SMTP:", self.email_smtp_edit)
        
        self.email_port_spin = QSpinBox()
        self.email_port_spin.setRange(1, 65535)
        self.email_port_spin.setValue(587)
        email_form.addRow("Porta SMTP:", self.email_port_spin)
        
        self.email_password_edit = QLineEdit()
        self.email_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.email_password_edit.setPlaceholderText("Senha ou token de aplicativo")
        email_form.addRow("Senha:", self.email_password_edit)
        
        email_layout.addWidget(email_group)
        
        # Opções de envio
        options_group = QGroupBox("Opções de Envio")
        options_layout = QVBoxLayout(options_group)
        
        self.email_send_log_check = QCheckBox("Incluir log do backup no email")
        self.email_send_log_check.setChecked(True)
        options_layout.addWidget(self.email_send_log_check)
        
        self.email_success_check = QCheckBox("Enviar email quando backup suceder")
        self.email_success_check.setChecked(True)
        options_layout.addWidget(self.email_success_check)
        
        self.email_error_check = QCheckBox("Enviar email quando houver erro")
        self.email_error_check.setChecked(True)
        options_layout.addWidget(self.email_error_check)
        
        email_layout.addWidget(options_group)
        email_layout.addStretch()
        
        # Cria abas
        self.tabs = QTabWidget()
        self.tabs.addTab(backup_tab, "💾 Backup")
        self.tabs.addTab(network_tab, "🌐 Rede")
        self.tabs.addTab(monitor_tab, "👁️ Monitoramento")
        self.tabs.addTab(system_tab, "⚙️ Sistema")
        self.tabs.addTab(email_tab, "✉️ Email")
        
        layout.addWidget(self.tabs)
        
        # Botões
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.Apply
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        apply_btn = buttons.button(QDialogButtonBox.StandardButton.Apply)
        apply_btn.clicked.connect(self.apply_settings)
        
        layout.addWidget(buttons)
    
    def browse_backup_folder(self):
        """Abre diálogo para selecionar pasta de backup"""
        current_folder = self.backup_folder_edit.text()
        if not os.path.exists(current_folder):
            current_folder = os.path.expanduser("~")
        
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecionar Pasta para Salvar Backups",
            current_folder,
            QFileDialog.Option.ShowDirsOnly
        )
        
        if folder:
            self.backup_folder_edit.setText(folder)

    # Slider handlers to keep UI in sync
    def _on_speed_slider_changed(self, v):
        try:
            self.speed_limit_spin.blockSignals(True)
            self.speed_limit_spin.setValue(v)
            self.speed_limit_spin.blockSignals(False)
            if v == 0:
                self.speed_limit_label.setText("Ilimitada")
            else:
                self.speed_limit_label.setText(f"{v} KB/s")
        except Exception:
            pass

    def _on_max_backups_slider_changed(self, v):
        try:
            self.max_backups_spin.blockSignals(True)
            self.max_backups_spin.setValue(v)
            self.max_backups_spin.blockSignals(False)
            self.max_backups_label.setText(f"{v} Arquivos")
        except Exception:
            pass

    def _on_check_interval_slider_changed(self, v):
        try:
            self.check_interval_spin.blockSignals(True)
            self.check_interval_spin.setValue(v)
            self.check_interval_spin.blockSignals(False)
            self.check_interval_label.setText(f"{v} s")
        except Exception:
            pass
    
    def load_settings(self):
        """Carrega configurações atuais"""
        settings = self.config_manager.settings
        
        self.compression_combo.setCurrentText(settings.compression.value)
        self.max_backups_spin.setValue(settings.max_backup_files)
        self.backup_folder_edit.setText(settings.backup_folder)
        self.verify_check.setChecked(settings.verify_integrity)
        self.delete_old_check.setChecked(settings.delete_old_backups)
        
        self.speed_limit_spin.setValue(settings.network_speed_limit or 0)
        # Ensure sliders and labels reflect current settings
        try:
            if hasattr(self, 'speed_limit_slider'):
                self.speed_limit_slider.setValue(settings.network_speed_limit or 0)
                if settings.network_speed_limit:
                    self.speed_limit_label.setText(f"{settings.network_speed_limit} KB/s")
                else:
                    self.speed_limit_label.setText("Ilimitada")
        except Exception:
            pass

        try:
            if hasattr(self, 'max_backups_slider'):
                self.max_backups_slider.setValue(settings.max_backup_files)
                self.max_backups_label.setText(f"{settings.max_backup_files} Arquivos")
                self.max_backups_spin.setValue(settings.max_backup_files)
        except Exception:
            pass

        try:
            if hasattr(self, 'check_interval_slider'):
                self.check_interval_slider.setValue(self.check_interval_spin.value())
                self.check_interval_label.setText(f"{self.check_interval_spin.value()} s")
        except Exception:
            pass
        
        self.auto_check_check.setChecked(settings.auto_check_status)
        self.check_interval_spin.setValue(settings.check_interval)
        
        self.start_with_windows_check.setChecked(settings.start_with_windows)
        self.minimize_to_tray_check.setChecked(settings.minimize_to_tray)
        self.notification_check.setChecked(settings.notification_enabled)
        
        # Carrega configurações de email
        try:
            self.email_enabled_check.setChecked(settings.email_enabled)
            self.email_from_edit.setText(settings.email_from)
            self.email_to_edit.setText(settings.email_to)
            self.email_smtp_edit.setText(settings.email_smtp_server)
            self.email_port_spin.setValue(settings.email_smtp_port)
            self.email_password_edit.setText(settings.email_password)
            self.email_send_log_check.setChecked(settings.email_send_log)
            self.email_success_check.setChecked(settings.email_send_on_success)
            self.email_error_check.setChecked(settings.email_send_on_error)
        except Exception:
            pass
    
    def apply_settings(self):
        """Aplica as configurações"""
        try:
            settings = self.config_manager.settings
            
            settings.compression = self.compression_combo.currentData()
            settings.max_backup_files = self.max_backups_spin.value()
            backup_folder = self.backup_folder_edit.text().strip()
            if backup_folder and not os.path.isabs(backup_folder):
                backup_folder = app_path(backup_folder)
            settings.backup_folder = backup_folder or app_path("backups")
            settings.verify_integrity = self.verify_check.isChecked()
            settings.delete_old_backups = self.delete_old_check.isChecked()
            
            speed_limit = self.speed_limit_spin.value()
            settings.network_speed_limit = speed_limit if speed_limit > 0 else None
            
            settings.auto_check_status = self.auto_check_check.isChecked()
            settings.check_interval = self.check_interval_spin.value()
            
            settings.notification_enabled = self.notification_check.isChecked()
            settings.minimize_to_tray = self.minimize_to_tray_check.isChecked()
            
            # Salva configurações de email
            settings.email_enabled = self.email_enabled_check.isChecked()
            settings.email_from = self.email_from_edit.text()
            settings.email_to = self.email_to_edit.text()
            settings.email_smtp_server = self.email_smtp_edit.text()
            settings.email_smtp_port = self.email_port_spin.value()
            settings.email_password = self.email_password_edit.text()
            settings.email_send_log = self.email_send_log_check.isChecked()
            settings.email_send_on_success = self.email_success_check.isChecked()
            settings.email_send_on_error = self.email_error_check.isChecked()
            
            old_startup_setting = settings.start_with_windows
            settings.start_with_windows = self.start_with_windows_check.isChecked()
            
            if old_startup_setting != settings.start_with_windows:
                if settings.start_with_windows:
                    self.add_to_startup()
                else:
                    self.remove_from_startup()
            
            if self.config_manager.save():
                QMessageBox.information(self, "Configurações", "Configurações aplicadas com sucesso!")
            else:
                QMessageBox.warning(self, "Aviso", "Houve um problema ao salvar as configurações")
            
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao aplicar configurações: {str(e)}")
    
    def add_to_startup(self):
        """Adiciona aplicativo à inicialização do Windows"""
        try:
            app_path = os.path.abspath(sys.argv[0])
            
            if len(app_path) > 260:
                import ctypes
                buf = ctypes.create_unicode_buffer(260)
                ctypes.windll.kernel32.GetShortPathNameW(app_path, buf, 260)
                app_path = buf.value
            
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_ALL_ACCESS
            )
            
            winreg.SetValueEx(
                key,
                "BackupMaxSAP",
                0,
                winreg.REG_SZ,
                f'"{app_path}" --minimized'
            )
            
            winreg.CloseKey(key)
            return True
        except Exception as e:
            print(f"Erro ao adicionar ao startup: {e}")
            return False
    
    def remove_from_startup(self):
        """Remove aplicativo da inicialização do Windows"""
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_ALL_ACCESS
            )
            
            try:
                winreg.DeleteValue(key, "BackupMaxSAP")
            except WindowsError:
                pass
            
            winreg.CloseKey(key)
            return True
            
        except Exception as e:
            print(f"Erro ao remover do startup: {e}")
            return False
    
    def accept(self):
        """Salva configurações ao fechar com OK"""
        self.apply_settings()
        super().accept()

# ============================================================================
# UTILITÁRIO DE EMAIL
# ============================================================================

class EmailUtils:
    """Utilitário para envio de emails com logs"""
    
    @staticmethod
    def send_backup_email(settings: BackupSettings, subject: str, success: bool, log_content: str = ""):
        """Envia email com resultado do backup"""
        try:
            if not settings.email_enabled:
                return False
            
            # Verifica se deve enviar baseado no resultado
            if success and not settings.email_send_on_success:
                return False
            if not success and not settings.email_send_on_error:
                return False
            
            # Importa módulo de email
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            # Cria mensagem
            msg = MIMEMultipart()
            msg['From'] = settings.email_from
            msg['To'] = settings.email_to
            msg['Subject'] = subject
            
            # Prepara corpo do email
            body = f"""
<html>
    <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
        <div style="background-color: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <h2 style="color: {'#27ae60' if success else '#e74c3c'};">
                {'✅ Backup Concluído com Sucesso!' if success else '❌ Erro no Backup'}
            </h2>
            <p>Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>
            <hr style="border: none; border-top: 1px solid #ddd; margin: 15px 0;">
            """
            
            # Adiciona log se configurado
            if settings.email_send_log and log_content:
                body += f"""
            <h3>📋 Log do Backup:</h3>
            <pre style="background-color: #f8f8f8; padding: 10px; border-radius: 4px; overflow-x: auto; font-size: 12px;">
{log_content}
            </pre>
            """
            
            body += """
        </div>
    </body>
</html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Conecta e envia
            logger.info(f"Enviando email para {settings.email_to}...")
            
            with smtplib.SMTP(settings.email_smtp_server, settings.email_smtp_port) as server:
                server.starttls()
                server.login(settings.email_from, settings.email_password)
                server.send_message(msg)
            
            logger.info(f"✅ Email enviado com sucesso para {settings.email_to}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao enviar email: {e}")
            return False

# ============================================================================
# CLASSE PRINCIPAL COMPLETA
# ============================================================================

class MainWindow(QMainWindow):
    server_checked = pyqtSignal()
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.backup_worker = None
        self.backup_thread = None
        self.task_scheduler = TaskScheduler()
        self.settings_dialog = None
        self.status_check_timer = QTimer()
        # System tray
        self.tray_icon = None
        self.tray_menu = None
        
        self.init_ui()
        self.load_servers()
        self.setup_connections()
        self.server_checked.connect(self._on_server_checked)
        self.start_status_monitor()

        # Se a verificação automática estiver habilitada, execute uma checagem inicial em background
        if self.config_manager.settings.auto_check_status:
            QTimer.singleShot(500, self.check_all_servers_background)

        # Inicia agendador
        self.task_scheduler.start(self.config_manager.schedule)
    
    def init_ui(self):
        self.setWindowTitle("BACKUP MaxSAP v5.0")
        self.setGeometry(100, 50, 1100, 900)
        
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Título
        title = QLabel("🛡️ BACKUP MaxSAP v5.0")
        title.setObjectName('appTitle')
        title.setStyleSheet("""
            QLabel#appTitle {
                font-size: 24px;
                font-weight: 900;
                padding: 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #60c5ff, 
                    stop:0.33 #3aa0ff,
                    stop:0.66 #1e7fd9,
                    stop:1 #0a4fa8);
                color: #ffffff;
                border-radius: 8px;
            }
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        title.setMaximumHeight(72)
        title.setMaximumWidth(1200)
        layout.addWidget(title)
        
        # Painel principal
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Painel esquerdo - Servidores
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        server_header = QHBoxLayout()
        server_header.addWidget(QLabel("📡 Servidores"))
        self.check_all_btn = QPushButton("🔍 Verificar Todos")
        self.check_all_btn.clicked.connect(self.check_all_servers)
        # Give more horizontal space so the label is readable
        self.check_all_btn.setFixedWidth(180)
        server_header.addWidget(self.check_all_btn)
        server_header.addStretch()
        
        left_layout.addLayout(server_header)
        
        self.server_list = QListWidget()
        # minimal inline style so stylesheet controls colors
        self.server_list.setStyleSheet("""
            QListWidget::item { padding: 5px; }
        """)
        left_layout.addWidget(self.server_list)
        
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Adicionar")
        btn_add.clicked.connect(self.add_server)
        btn_edit = QPushButton("✏️ Editar")
        btn_edit.clicked.connect(self.edit_server)
        btn_remove = QPushButton("🗑️ Remover")
        btn_remove.clicked.connect(self.remove_server)
        btn_check = QPushButton("🔍 Verificar")
        btn_check.clicked.connect(self.check_selected_server)
        
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_remove)
        btn_layout.addWidget(btn_check)
        
        left_layout.addLayout(btn_layout)
        
        # Painel direito - Controles
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Status
        self.status_label = QLabel("✅ Pronto para backup")
        self.status_label.setStyleSheet("font-size: 14px; padding: 5px;")
        right_layout.addWidget(self.status_label)
        
        # Speed: label + progress bar (visual indicator of current speed relative to limit)
        self.speed_label = QLabel("Velocidade: -- KB/s")
        self.speed_bar = QProgressBar()
        self.speed_bar.setObjectName("speedBar")
        self.speed_bar.setRange(0, 100)
        self.speed_bar.setValue(0)
        self.speed_bar.setTextVisible(False)

        speed_container = QWidget()
        speed_layout = QHBoxLayout(speed_container)
        speed_layout.setContentsMargins(0, 0, 0, 0)
        speed_layout.addWidget(self.speed_label)
        speed_layout.addWidget(self.speed_bar)
        right_layout.addWidget(speed_container)

        # Backup progress: label + progress bar
        self.progress_label = QLabel("Progresso: -- %")
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("downloadProgressBar")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)

        progress_container = QWidget()
        progress_layout = QHBoxLayout(progress_container)
        progress_layout.setContentsMargins(0, 0, 0, 0)
        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)
        right_layout.addWidget(progress_container)
        
        # Controles - Seleção de Servidor
        server_section = QWidget()
        server_section_layout = QVBoxLayout(server_section)
        server_section_layout.setSpacing(6)
        server_section_layout.setContentsMargins(0, 0, 0, 0)
        
        server_label = QLabel("📡 Servidor para Backup:")
        server_label.setStyleSheet("font-weight: 600; font-size: 11px; color: #3aa0ff;")
        server_section_layout.addWidget(server_label)
        
        self.server_combo = QComboBox()
        self.server_combo.setStyleSheet("""
            QComboBox {
                background-color: #2f3336;
                color: #ffffff;
                border: 2px solid #3a3f44;
                border-radius: 6px;
                padding: 8px;
                font-weight: 500;
            }
            QComboBox:hover {
                border: 2px solid #3aa0ff;
                background-color: #383d42;
            }
            QComboBox:focus {
                border: 2px solid #3aa0ff;
                background-color: #383d42;
            }
            QComboBox::drop-down {
                border: none;
                width: 24px;
            }
            QComboBox::down-arrow {
                image: url(down_arrow.png);
                width: 12px;
            }
        """)
        self.server_combo.setMinimumHeight(36)
        server_section_layout.addWidget(self.server_combo)
        
        right_layout.addWidget(server_section)
        
        # Buttons: Start, Pause, Stop (same size)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_row.setContentsMargins(0, 0, 0, 0)

        self.backup_btn = QPushButton("🚀 Iniciar")
        self.backup_btn.setObjectName("primaryButton")

        self.pause_btn = QPushButton("⏸️ Pausar")
        self.pause_btn.setObjectName("pauseButton")

        self.stop_btn = QPushButton("⏹️ Parar")
        self.stop_btn.setObjectName("stopButton")

        self.backup_all_btn = QPushButton("📦 Backup Todos")
        self.backup_all_btn.setObjectName("backupAllButton")

        for b in (self.backup_btn, self.pause_btn, self.stop_btn):
            b.setProperty('small', True)
            b.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        # backup all button matches visual style but slightly smaller
        self.backup_all_btn.setProperty('small', True)
        self.backup_all_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        self.pause_btn.setEnabled(False)
        self.stop_btn.setEnabled(False)
        self.backup_all_btn.setEnabled(True)

        self.backup_btn.clicked.connect(self.start_backup)
        self.pause_btn.clicked.connect(self.toggle_pause_backup)
        self.stop_btn.clicked.connect(self.stop_backup)
        self.backup_all_btn.clicked.connect(self.backup_all_servers)

        btn_row.addWidget(self.backup_btn)
        btn_row.addWidget(self.pause_btn)
        btn_row.addWidget(self.stop_btn)
        btn_row.addWidget(self.backup_all_btn)

        right_layout.addLayout(btn_row)
        
        # Agendamento - Atualizado
        right_layout.addWidget(QLabel("⏰ Agendamento:"))
        
        # Atualize esta linha para mostrar status correto
        schedule_text = "Agendamento desabilitado"
        if self.config_manager.schedule.enabled:
            days = self.config_manager.schedule.days
            days_str = ", ".join([ABBR_DAY_NAMES.get(d, d.name.title()) for d in days])
            time_str = f"{self.config_manager.schedule.hour:02d}:{self.config_manager.schedule.minute:02d}"
            schedule_text = f"Agendado para {time_str} ({days_str})"
        
        self.schedule_label = QLabel(schedule_text)
        right_layout.addWidget(self.schedule_label)
        
        btn_schedule = QPushButton("📅 Configurar Agendamento")
        btn_schedule.clicked.connect(self.configure_schedule)
        right_layout.addWidget(btn_schedule)
        
        # Configurações
        btn_settings = QPushButton("⚙️ Configurações Gerais")
        btn_settings.clicked.connect(self.open_settings)
        right_layout.addWidget(btn_settings)
        
        right_layout.addStretch()
        
        # Status dos servidores
        status_group = QGroupBox("📊 Status dos Servidores")
        status_layout = QVBoxLayout()
        # Use a rich text label with wrapping so we can format details in a table-like view
        self.server_status_label = QLabel("<i>Status: Aguardando verificação...</i>")
        self.server_status_label.setStyleSheet("padding: 8px;")
        self.server_status_label.setWordWrap(True)
        self.server_status_label.setTextFormat(Qt.TextFormat.RichText)
        self.server_status_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.server_status_label.setMinimumHeight(140)
        self.server_status_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.MinimumExpanding)
        status_layout.addWidget(self.server_status_label)
        status_group.setLayout(status_layout)
        right_layout.addWidget(status_group)
        
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 500])

        # Constrain the main content width and center it so UI doesn't stretch when maximized
        container_wrapper = QWidget()
        container_wrapper_layout = QVBoxLayout(container_wrapper)
        container_wrapper_layout.setContentsMargins(0, 0, 0, 0)
        container_wrapper_layout.addWidget(splitter)
        container_wrapper.setMaximumWidth(1200)

        h_center = QHBoxLayout()
        h_center.addStretch(1)
        h_center.addWidget(container_wrapper)
        h_center.addStretch(1)

        layout.addLayout(h_center)
        
        # Barra de status
        self.statusBar().showMessage("Sistema pronto")
        try:
            brand = QLabel("LUCAS G TECH")
            brand.setStyleSheet("color: #c7d0d8; font-weight: 600; padding-right:8px;")
            self.statusBar().addPermanentWidget(brand)
        except Exception:
            pass
        
        # Setup system tray (se minimize_to_tray está habilitado)
        if self.config_manager.settings.minimize_to_tray:
            self.setup_tray()
    
    def setup_connections(self):
        """Configura conexões de sinais"""
        self.task_scheduler.backup_triggered.connect(self.on_scheduled_backup)
        self.server_list.currentRowChanged.connect(self.on_server_selected)
        # Quando o combo de servidores for alterado, atualiza a seleção à esquerda
        try:
            # Connect the int overload to ensure we receive an index (not the text overload)
            self.server_combo.currentIndexChanged[int].connect(self.on_server_combo_changed)
        except Exception:
            try:
                # Fallback: regular connect
                self.server_combo.currentIndexChanged.connect(self.on_server_combo_changed)
            except Exception:
                pass

    def on_server_combo_changed(self, index):
        """Sincroniza seleção do combo com a lista à esquerda e atualiza o painel de status."""
        try:
            if index is None:
                return
            if index < 0 or index >= self.server_combo.count():
                return
            # bloqueia sinais da lista para evitar loops
            self.server_list.blockSignals(True)
            self.server_list.setCurrentRow(index)
            self.server_list.blockSignals(False)
            # Atualiza painel de status
            self.on_server_selected(index)
        except Exception:
            pass
    
    def start_status_monitor(self):
        """Inicia monitoramento periódico de status"""
        if self.config_manager.settings.auto_check_status:
            interval = self.config_manager.settings.check_interval * 1000  # Convert to ms
            self.status_check_timer.timeout.connect(self.check_all_servers_background)
            self.status_check_timer.start(interval)
    
    def load_servers(self):
        """Carrega servidores na interface"""
        # Salva o nome do servidor selecionado antes de limpar
        selected_server_name = None
        if self.server_list.currentRow() >= 0 and self.server_list.currentRow() < len(self.config_manager.servers):
            selected_server_name = self.config_manager.servers[self.server_list.currentRow()].name
        
        self.server_list.clear()
        self.server_combo.clear()
        
        for server in self.config_manager.servers:
            # Ícone de status
            status_icon = "🟢" if server.last_status == "Online" else "🔴" if server.last_status == "Offline" else "⚪"
            
            # Texto do item
            item_text = f"{status_icon} {server.name}\n   📡 {server.ip_address}:{server.port}"
            if server.last_status and server.last_check:
                try:
                    if isinstance(server.last_check, datetime):
                        last_check_str = server.last_check.strftime("%d/%m %H:%M")
                    else:
                        # Se for string, tenta converter
                        last_check_str = datetime.fromisoformat(str(server.last_check)).strftime("%d/%m %H:%M")
                except (ValueError, AttributeError):
                    last_check_str = "Data inválida"
                    
                item_text += f"\n   📅 {server.last_status} - {last_check_str}"
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, server.name)
            self.server_list.addItem(item)
            
            # Adiciona ao combo box
            self.server_combo.addItem(server.name)
        
        # Restaura a seleção se havia um servidor selecionado
        if selected_server_name:
            for i in range(self.server_list.count()):
                item = self.server_list.item(i)
                if item.data(Qt.ItemDataRole.UserRole) == selected_server_name:
                    self.server_list.setCurrentRow(i)
                    self.server_combo.setCurrentText(selected_server_name)
                    break
        elif self.server_list.count() > 0:
            # Seleciona o primeiro servidor por padrão
            self.server_list.setCurrentRow(0)
            if self.server_combo.count() > 0:
                self.server_combo.setCurrentIndex(0)
    
    def on_server_selected(self, row):
        """Quando um servidor é selecionado na lista"""
        if row >= 0 and row < len(self.config_manager.servers):
            server = self.config_manager.servers[row]
            # Show basic info immediately
            html = self._format_server_html(server)
            self.server_status_label.setText(html)

            # Also perform a quick async detailed check to populate ping/port/http/response time
            def detail_check():
                try:
                    result = NetworkUtils.check_server_status(server)
                    QTimer.singleShot(0, lambda: self._update_selected_server_full(server.name, result))
                except Exception:
                    pass

            threading.Thread(target=detail_check, daemon=True).start()

            # Also sync combo box selection to the list selection (block signals to avoid loops)
            try:
                self.server_combo.blockSignals(True)
                self.server_combo.setCurrentIndex(row)
                self.server_combo.blockSignals(False)
            except Exception:
                pass

    def _format_server_html(self, server: ServerConfig, detailed: dict = None) -> str:
        """Format server info as HTML for display. If `detailed` is provided include extra fields."""
        name = server.name
        ip = server.ip_address
        port = server.port
        protocol = server.protocol
        path = server.backup_path
        active = 'Sim' if server.active else 'Não'
        status = server.last_status or 'Não verificado'
        last_check = ''
        if server.last_check:
            try:
                if isinstance(server.last_check, datetime):
                    last_check = server.last_check.strftime('%d/%m/%Y %H:%M:%S')
                else:
                    last_check = datetime.fromisoformat(str(server.last_check)).strftime('%d/%m/%Y %H:%M:%S')
            except Exception:
                last_check = 'Data inválida'

        # Basic table
        rows = [
            ("Nome", name),
            ("Endereço", f"{ip}:{port}"),
            ("Protocolo", protocol),
            ("Caminho", path),
            ("Ativo", active),
            ("Status", status),
            ("Última verificação", last_check)
        ]

        # Add detailed fields if available
        if detailed:
            ping = '✅' if detailed.get('ping') else '❌'
            port_open = '✅' if detailed.get('port_open') else '❌'
            http_msg = detailed.get('http_service', {}).get('message', '')
            resp = f"{detailed.get('response_time', 0)} ms"
            rows.extend([
                ("Ping", ping),
                ("Porta TCP", port_open),
                ("HTTP", http_msg),
                ("Tempo resposta", resp)
            ])

        # Build HTML
        html = '<div style="font-family:Segoe UI, Arial; color:#e6eef6;">'
        html += '<table cellspacing="4" cellpadding="2">'
        for k, v in rows:
            html += f'<tr><td style="vertical-align:top; font-weight:600; padding-right:12px; color:#cfe7ff;">{k}:</td>'
            html += f'<td style="vertical-align:top;">{v or "-"}</td></tr>'
        html += '</table></div>'
        return html

    def _update_selected_server_full(self, server_name: str, result: dict):
        """Update the server status box with detailed info if the selected server matches."""
        try:
            # Only update if the currently selected server is the same
            cur_row = self.server_list.currentRow()
            if cur_row >= 0 and cur_row < len(self.config_manager.servers):
                cur_server = self.config_manager.servers[cur_row]
                if cur_server.name == server_name:
                    html = self._format_server_html(cur_server, detailed=result)
                    self.server_status_label.setText(html)
                    # Also update stored status/time
                    status_text = 'Online' if result.get('status') == 'Online' else 'Offline'
                    self.config_manager.update_server_status(server_name, status_text)
        except Exception:
            pass

    def _on_speed_text(self, text: str):
        """Parse speed text (e.g. 'Velocidade: 123.4 KB/s') and update the speed_bar visually.

        If a network speed limit is set in settings, use it as 100% reference; otherwise
        map 1000 KB/s to 100% as a reasonable default.
        """
        try:
            import re
            m = re.search(r"([-+]?[0-9]*\.?[0-9]+)\s*KB/s", text)
            if not m:
                # no numeric speed found -> set indeterminate low
                self.speed_bar.setValue(0)
                return

            speed_kb = float(m.group(1))
            limit = self.config_manager.settings.network_speed_limit or 1000.0
            if limit <= 0:
                limit = 1000.0

            pct = int(min(100, (speed_kb / float(limit)) * 100))
            self.speed_bar.setValue(pct)
        except Exception:
            pass

    def _on_backup_progress(self, value: int):
        try:
            self.progress_bar.setValue(value)
            self.progress_label.setText(f"Progresso: {int(value)} %")
        except Exception:
            pass

    def _on_status_text(self, text: str):
        """Centraliza a atualização do `status_label` adicionando um emoji apropriado.

        Regras simples baseadas em palavras-chave:
        - paus / pause -> ⏸️
        - retom / resume -> ▶️
        - inici / em andamento / download -> 🔄
        - conclu / pronto / sucesso -> ✅
        - erro / falh / interromp -> ❌
        - cancelar / parar -> ⏹️
        - default -> ℹ️
        """
        try:
            lower = (text or '').lower()
            emoji = 'ℹ️'
            if 'paus' in lower:
                emoji = '⏸️'
            elif 'retom' in lower or 'resume' in lower or 'retomar' in lower:
                emoji = '▶️'
            elif 'inici' in lower or 'andamento' in lower or 'download' in lower:
                emoji = '🔄'
            elif 'conclu' in lower or 'pronto' in lower or 'sucesso' in lower:
                emoji = '✅'
            elif 'erro' in lower or 'falh' in lower or 'interromp' in lower:
                emoji = '❌'
            elif 'cancel' in lower or 'parar' in lower:
                emoji = '⏹️'

            self.status_label.setText(f"{emoji} {text}")
        except Exception:
            try:
                self.status_label.setText(text)
            except Exception:
                pass
    
    def add_server(self):
        """Adiciona um novo servidor - CORRIGIDO"""
        existing_names = [s.name for s in self.config_manager.servers]
        dialog = ServerDialog(self, existing_names=existing_names)
        
        if dialog.exec():
            server = dialog.get_server()
            if server.name and server.ip_address:
                # Salva o servidor
                if self.config_manager.add_server(server):
                    print(f"Servidor '{server.name}' adicionado e salvo")
                    
                    # Atualiza a interface
                    self.update_server_display()
                    
                    QMessageBox.information(self, "Sucesso", "Servidor adicionado com sucesso!")
                else:
                    QMessageBox.warning(self, "Erro", "Não foi possível salvar o servidor")
    
    def edit_server(self):
        """Edita servidor selecionado"""
        current_row = self.server_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um servidor para editar")
            return
        
        server = self.config_manager.servers[current_row]
        existing_names = [s.name for s in self.config_manager.servers if s.name != server.name]
        dialog = ServerDialog(self, server, existing_names)
        
        if dialog.exec():
            updated_server = dialog.get_server()
            # Atualiza o servidor na lista
            self.config_manager.servers[current_row] = updated_server
            if self.config_manager.save():
                # Atualiza a interface mantendo a seleção
                self.update_server_display()
                QMessageBox.information(self, "Sucesso", "Servidor atualizado com sucesso!")
            else:
                QMessageBox.warning(self, "Erro", "Não foi possível salvar as alterações")
    
    def remove_server(self):
        """Remove servidor selecionado - CORRIGIDO"""
        current_row = self.server_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um servidor para remover")
            return
        
        server_name = self.config_manager.servers[current_row].name
        reply = QMessageBox.question(
            self, "Confirmar",
            f"Tem certeza que deseja remover o servidor '{server_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Remove usando o método do ConfigManager
            if self.config_manager.remove_server(server_name):
                print(f"Servidor '{server_name}' removido e salvo")
                # Atualiza a interface
                self.update_server_display()
                QMessageBox.information(self, "Sucesso", "Servidor removido com sucesso!")
            else:
                QMessageBox.warning(self, "Erro", "Não foi possível remover o servidor")
    
    def check_selected_server(self):
        """Verifica status do servidor selecionado"""
        current_row = self.server_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um servidor para verificar")
            return
        
        server = self.config_manager.servers[current_row]
        self.check_server_status(server)
    
    def check_all_servers(self):
        """Verifica status de todos os servidores"""
        if not self.config_manager.servers:
            QMessageBox.warning(self, "Aviso", "Nenhum servidor configurado para verificar")
            return
        self.check_all_btn.setEnabled(False)
        self.check_all_btn.setText("Verificando...")

        # Prepare sequential checking: one server at a time
        self.verification_count = len(self.config_manager.servers)
        self.completed_verifications = 0
        self._sequential_checking = True
        self._checking_all_index = 0

        self._check_next_server()

    def _check_next_server(self):
        """Inicia verificação do próximo servidor na lista (sequencial)."""
        try:
            idx = getattr(self, '_checking_all_index', 0)
            if idx < len(self.config_manager.servers):
                server = self.config_manager.servers[idx]
                # Run check (will emit server_checked when done)
                self.check_server_status(server)
            else:
                # Finished all
                self._sequential_checking = False
                self.restore_check_button()
        except Exception:
            self._sequential_checking = False
            self.restore_check_button()

    def restore_check_button(self):
        """Restaura o botão de verificação após todas as verificações"""
        self.check_all_btn.setEnabled(True)
        self.check_all_btn.setText("🔍 Verificar Todos")
    
    def check_all_servers_background(self):
        """Verifica status em background (para timer)"""
        for server in self.config_manager.servers:
            self.check_server_status(server, background=True)
    
    def check_server_status(self, server: ServerConfig, background: bool = False):
        """Verifica status de um servidor específico"""
        def check_thread():
            result = NetworkUtils.check_server_status(server)
            
            # Atualiza status do servidor
            status_text = "Online" if result['status'] == 'Online' else "Offline"
            self.config_manager.update_server_status(server.name, status_text)
            
            # Emite sinal para atualizar interface na thread principal
            try:
                self.server_checked.emit()
            except Exception:
                QTimer.singleShot(0, lambda: self.update_server_display())
            
            if not background:
                message = (f"{server.name}: {status_text}\n"
                          f"Ping: {'✅' if result['ping'] else '❌'}, "
                          f"Porta: {'✅' if result['port_open'] else '❌'}, "
                          f"HTTP: {result['http_service']['message']}")
                QTimer.singleShot(0, lambda: self.show_status_message(message, result['status'] == 'Online'))
        
        threading.Thread(target=check_thread, daemon=True).start()
    
    def update_server_display(self):
        """Atualiza exibição dos servidores e o status do selecionado"""
        # Salva a linha selecionada atual
        current_row = self.server_list.currentRow()
        
        # Recarrega os servidores
        self.load_servers()
        
        # Restaura a seleção se houver uma seleção anterior
        if current_row >= 0 and current_row < len(self.config_manager.servers):
            self.server_list.setCurrentRow(current_row)
        elif self.server_list.count() > 0:
            # Se não havia seleção anterior, seleciona o primeiro
            self.server_list.setCurrentRow(0)
        
        # Atualiza o status do servidor selecionado
        self.on_server_selected(self.server_list.currentRow())

    def _on_server_checked(self):
        """Slot chamado a cada verificação de servidor concluída: atualiza UI e restaura botão quando pronto."""
        try:
            # Atualiza lista
            self.update_server_display()
        except Exception:
            pass
        # Mantém contagem de verificações para restaurar botão
        try:
            if hasattr(self, 'verification_count'):
                self.completed_verifications = getattr(self, 'completed_verifications', 0) + 1
                # If in sequential mode, advance to next server
                if getattr(self, '_sequential_checking', False):
                    try:
                        self._checking_all_index = getattr(self, '_checking_all_index', 0) + 1
                    except Exception:
                        self._checking_all_index = getattr(self, '_checking_all_index', 0) + 1
                    self._check_next_server()

                if self.completed_verifications >= self.verification_count:
                    self.restore_check_button()
        except Exception:
            pass
    
    def show_status_message(self, message: str, is_online: bool):
        """Mostra mensagem de status"""
        if is_online:
            QMessageBox.information(self, "✅ Servidor Online", message)
        else:
            QMessageBox.warning(self, "❌ Servidor Offline", message)
    
    def start_backup(self):
        """Inicia backup manual de forma thread-safe"""
        if self.backup_worker and self.backup_worker.is_running:
            QMessageBox.warning(self, "Aviso", "Já há um backup em execução")
            return
        
        server_name = self.server_combo.currentText()
        if not server_name:
            QMessageBox.warning(self, "Aviso", "Selecione um servidor")
            return
        
        server = self.config_manager.get_server(server_name)
        if not server:
            QMessageBox.critical(self, "Erro", "Servidor não encontrado")
            return
        
        # Verifica status sem popup para não bloquear a UI durante o backup manual
        self.check_server_status(server, background=True)
        
        # Cria worker e thread
        self.backup_worker = BackupWorker(self.config_manager)
        self.backup_thread = QThread()
        
        # Move worker para thread
        self.backup_worker.moveToThread(self.backup_thread)
        self.backup_worker.configure(server, self.config_manager.settings)
        
        # Conecta sinais
        self.backup_worker.signals.status.connect(self._on_status_text)
        # Route progress through handler to update both label and bar
        self.backup_worker.signals.progress.connect(self._on_backup_progress)
        self.backup_worker.signals.speed.connect(self.speed_label.setText)
        self.backup_worker.signals.speed.connect(self._on_speed_text)
        self.backup_worker.signals.complete.connect(self.on_backup_complete)
        self.backup_worker.signals.error.connect(self.on_backup_error)
        self.backup_worker.signals.backup_started.connect(self.on_backup_started)
        self.backup_worker.signals.backup_finished.connect(self.on_backup_finished)
        
        # Conecta execução do backup no thread do worker
        self.backup_thread.started.connect(self.backup_worker.run)
        
        # Inicia thread
        self.backup_thread.start()

    def toggle_pause_backup(self):
        """Alterna entre pausar e retomar o backup"""
        if not self.backup_worker:
            return

        # If currently paused (button shows '▶️ Retomar'), resume
        if self.pause_btn.text().startswith('▶'):
            # resume
            try:
                self.backup_worker.resume()
            except Exception:
                pass
            self.pause_btn.setText('⏸️ Pausar')
            self._on_status_text('Retomando...')
        else:
            # pause
            try:
                self.backup_worker.pause()
            except Exception:
                pass
            self.pause_btn.setText('▶️ Retomar')
            self._on_status_text('Pausado')

    def stop_backup(self):
        """Solicita parada do backup em execução"""
        if not self.backup_worker:
            return

        try:
            self.backup_worker.stop()
        except Exception:
            pass
        # Update UI
        self.pause_btn.setEnabled(False)
        self.stop_btn.setEnabled(False)
        self.backup_btn.setEnabled(True)
        self.backup_btn.setText('🚀 Iniciar')
        self._on_status_text('Backup interrompido pelo usuário')
        try:
            self.speed_bar.setValue(0)
            self.speed_label.setText('Velocidade: -- KB/s')
        except Exception:
            pass
    
    def on_backup_started(self):
        """Chamado quando o backup inicia"""
        self.backup_btn.setEnabled(False)
        self.backup_btn.setText("🔄")
        # Enable pause/stop
        try:
            self.pause_btn.setEnabled(True)
            self.pause_btn.setText('⏸️ Pausar')
            self.stop_btn.setEnabled(True)
        except Exception:
            pass
        self.statusBar().showMessage("Backup em andamento...")
    
    def on_backup_complete(self, filepath):
        """Chamado quando o backup é completado com sucesso"""
        QMessageBox.information(self, "Sucesso", f"Backup salvo em:\n{filepath}")
    
    def on_backup_error(self, error_msg):
        """Chamado quando ocorre erro no backup"""
        QMessageBox.critical(self, "Erro", f"Falha no backup:\n{error_msg}")
    
    def on_backup_finished(self, success):
        """Chamado quando o backup finaliza (sucesso ou erro)"""
        self.backup_btn.setEnabled(True)
        self.backup_btn.setText("🚀 Iniciar")
        
        if self.backup_thread:
            self.backup_thread.quit()
            self.backup_thread.wait()
            self.backup_thread = None
            self.backup_worker = None
        
        if success:
            self._on_status_text("Backup concluído com sucesso!")
            # Envia email se configurado
            try:
                subject = f"✅ Backup MaxSAP - Sucesso em {datetime.now().strftime('%d/%m/%Y %H:%M')}"
                log_content = self._get_today_log_content()
                EmailUtils.send_backup_email(
                    self.config_manager.settings,
                    subject,
                    success=True,
                    log_content=log_content
                )
            except Exception as e:
                logger.error(f"Erro ao enviar email de sucesso: {e}")
        else:
            self._on_status_text("Falha no backup")
            # Envia email de erro se configurado
            try:
                subject = f"❌ Backup MaxSAP - Erro em {datetime.now().strftime('%d/%m/%Y %H:%M')}"
                log_content = self._get_today_log_content()
                EmailUtils.send_backup_email(
                    self.config_manager.settings,
                    subject,
                    success=False,
                    log_content=log_content
                )
            except Exception as e:
                logger.error(f"Erro ao enviar email de erro: {e}")
        
        try:
            self.speed_bar.setValue(0)
            self.speed_label.setText('Velocidade: -- KB/s')
        except Exception:
            pass
        # Reset pause/stop UI
        try:
            self.pause_btn.setEnabled(False)
            self.stop_btn.setEnabled(False)
            self.pause_btn.setText('⏸️ Pausar')
        except Exception:
            pass
        
        self.statusBar().showMessage("Pronto")
        # If we are in batch mode, handle next
        try:
            if getattr(self, '_backup_all_mode', False):
                # start next in list
                self._backup_all_index = getattr(self, '_backup_all_index', 0) + 1
                if self._backup_all_index < len(self.config_manager.servers):
                    QTimer.singleShot(300, self._start_next_backup_in_list)
                else:
                    # finished
                    self._backup_all_mode = False
                    self.backup_all_btn.setEnabled(True)
        except Exception:
            pass
    
    def _get_today_log_content(self) -> str:
        """Obtém o conteúdo do arquivo de log de hoje"""
        try:
            log_file = app_path("logs", f"backup_{datetime.now().strftime('%Y%m%d')}.log")
            
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8') as f:
                    # Obtém as últimas 100 linhas do log
                    lines = f.readlines()
                    last_lines = lines[-100:] if len(lines) > 100 else lines
                    return ''.join(last_lines)
        except Exception as e:
            logger.error(f"Erro ao ler log para email: {e}")
        
        return "Não foi possível obter o conteúdo do log"
    
    def on_scheduled_backup(self):
        """Executa backup agendado para todos os servidores em sequência"""
        print(f"[{datetime.now()}] Backup agendado acionado")
        
        if not self.config_manager.servers:
            print("Nenhum servidor configurado para backup agendado")
            return
        
        # Verifica se já há um backup em andamento
        if self.backup_worker and self.backup_worker.is_running:
            print("Já há um backup em execução, agendado ignorado")
            return
        
        print(f"Iniciando backup em sequência para {len(self.config_manager.servers)} servidor(s)")
        
        # Usa o método de backup sequencial (mesmo se a janela estiver oculta)
        self.backup_all_servers_background()

    def backup_all_servers(self):
        """Start backing up all configured servers sequentially."""
        if not self.config_manager.servers:
            QMessageBox.warning(self, "Aviso", "Nenhum servidor configurado para backup")
            return

        if self.backup_worker and self.backup_worker.is_running:
            QMessageBox.warning(self, "Aviso", "Já há um backup em execução")
            return

        # Initialize batch state
        self._backup_all_mode = True
        self._backup_all_index = 0
        self.backup_all_btn.setEnabled(False)

        # Start first
        self._start_next_backup_in_list()

    def _start_next_backup_in_list(self):
        idx = getattr(self, '_backup_all_index', 0)
        if idx < 0 or idx >= len(self.config_manager.servers):
            # nothing to do
            self._backup_all_mode = False
            try:
                self.backup_all_btn.setEnabled(True)
            except Exception:
                pass
            return

        server = self.config_manager.servers[idx]
        # Select server in UI
        try:
            self.server_combo.setCurrentText(server.name)
        except Exception:
            pass

        # Start backup for this server
        self.start_backup()

    def backup_all_servers_background(self):
        """Start backing up all servers sequentially (can run in background)."""
        if not self.config_manager.servers:
            return

        if self.backup_worker and self.backup_worker.is_running:
            return

        # Initialize batch state
        self._backup_all_mode = True
        self._backup_all_index = 0
        try:
            self.backup_all_btn.setEnabled(False)
        except Exception:
            pass

        # Start first
        self._start_next_backup_in_list()

    
    def execute_background_backup(self, server):
        """Executa backup em background (sem interface)"""
        def background_task():
            try:
                print(f"Iniciando backup em background para {server.name}")
                
                url = f"{server.protocol}://{server.ip_address}:{server.port}{server.backup_path}"
                backup_folder = self.config_manager.settings.backup_folder
                os.makedirs(backup_folder, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                extension = ".gz" if self.config_manager.settings.compression == CompressionType.GZ else ".zip"
                final_filename = f"backup_{server.name}_{timestamp}{extension}"
                final_path = os.path.join(backup_folder, final_filename)
                
                response = requests.get(url, stream=True, timeout=300)
                response.raise_for_status()
                
                with open(final_path, 'wb') as file:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            file.write(chunk)
                
                print(f"Backup concluído: {final_path}")
                
            except Exception as e:
                print(f"Erro no backup em background: {e}")
        
        threading.Thread(target=background_task, daemon=True).start()
    
    def configure_schedule(self):
        """Configura agendamento manualmente - ATUALIZADO"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Configurar Agendamento")
        layout = QVBoxLayout(dialog)
        
        # Adicione este checkbox
        enabled_check = QCheckBox("Agendamento habilitado")
        enabled_check.setChecked(self.config_manager.schedule.enabled)
        layout.addWidget(enabled_check)
        
        # Hora com slider
        hour_label = QLabel("Hora:")
        hour_spin = QSpinBox()
        hour_spin.setRange(0, 23)
        hour_spin.setValue(self.config_manager.schedule.hour)
        
        hour_slider = QSlider(Qt.Orientation.Horizontal)
        hour_slider.setRange(0, 23)
        hour_slider.setValue(self.config_manager.schedule.hour)
        hour_slider.setSingleStep(1)
        hour_label_value = QLabel(f"{self.config_manager.schedule.hour:02d}h")
        
        hour_slider.valueChanged.connect(lambda v: (hour_spin.blockSignals(True), hour_spin.setValue(v), hour_spin.blockSignals(False), hour_label_value.setText(f"{v:02d}h")))
        hour_spin.valueChanged.connect(lambda v: (hour_slider.blockSignals(True), hour_slider.setValue(v), hour_slider.blockSignals(False)))
        
        hour_container = QWidget()
        hour_layout = QVBoxLayout(hour_container)
        hour_h = QHBoxLayout()
        hour_h.addWidget(hour_label)
        hour_h.addWidget(hour_spin)
        hour_h.addWidget(hour_label_value)
        hour_layout.addLayout(hour_h)
        hour_layout.addWidget(hour_slider)
        layout.addWidget(hour_container)
        
        # Minuto com slider
        minute_label = QLabel("Minuto:")
        minute_spin = QSpinBox()
        minute_spin.setRange(0, 59)
        minute_spin.setValue(self.config_manager.schedule.minute)
        
        minute_slider = QSlider(Qt.Orientation.Horizontal)
        minute_slider.setRange(0, 59)
        minute_slider.setValue(self.config_manager.schedule.minute)
        minute_slider.setSingleStep(1)
        minute_label_value = QLabel(f"{self.config_manager.schedule.minute:02d}m")
        
        minute_slider.valueChanged.connect(lambda v: (minute_spin.blockSignals(True), minute_spin.setValue(v), minute_spin.blockSignals(False), minute_label_value.setText(f"{v:02d}m")))
        minute_spin.valueChanged.connect(lambda v: (minute_slider.blockSignals(True), minute_slider.setValue(v), minute_slider.blockSignals(False)))
        
        minute_container = QWidget()
        minute_layout = QVBoxLayout(minute_container)
        minute_h = QHBoxLayout()
        minute_h.addWidget(minute_label)
        minute_h.addWidget(minute_spin)
        minute_h.addWidget(minute_label_value)
        minute_layout.addLayout(minute_h)
        minute_layout.addWidget(minute_slider)
        layout.addWidget(minute_container)
        
        days_group = QGroupBox("Dias da Semana")
        days_layout = QVBoxLayout()
        
        days_checkboxes = {}
        days_list = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        
        for i, day in enumerate(days_list):
            check = QCheckBox(day)
            check.setChecked(DayOfWeek(i) in self.config_manager.schedule.days)
            days_checkboxes[DayOfWeek(i)] = check
            days_layout.addWidget(check)
        
        days_group.setLayout(days_layout)
        layout.addWidget(days_group)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        
        layout.addWidget(buttons)
        
        if dialog.exec():
            selected_days = []
            for day, check in days_checkboxes.items():
                if check.isChecked():
                    selected_days.append(day)
            
            # Atualiza todas as configurações
            self.config_manager.schedule.enabled = enabled_check.isChecked()
            self.config_manager.schedule.hour = hour_spin.value()
            self.config_manager.schedule.minute = minute_spin.value()
            self.config_manager.schedule.days = selected_days
            
            if self.config_manager.save():
                # Reinicia o agendador com as novas configurações
                self.task_scheduler.stop()
                self.task_scheduler.start(self.config_manager.schedule)
                
                # Atualiza label na interface
                if self.config_manager.schedule.enabled:
                    days_str = ", ".join([ABBR_DAY_NAMES.get(d, d.name.title()) for d in selected_days])
                    time_str = f"{hour_spin.value():02d}:{minute_spin.value():02d}"
                    self.schedule_label.setText(f"Agendado para {time_str} ({days_str})")
                else:
                    self.schedule_label.setText("Agendamento desabilitado")
                
                QMessageBox.information(self, "Sucesso", "Agendamento atualizado!")
            else:
                QMessageBox.warning(self, "Erro", "Não foi possível salvar o agendamento")
    
    def open_settings(self):
        if not self.settings_dialog:
            self.settings_dialog = SettingsDialog(self, self.config_manager)
        self.settings_dialog.exec()
        
        # Reinicia monitor de status se necessário
        self.status_check_timer.stop()
        self.start_status_monitor()
    
    def setup_tray(self):
        """Configura ícone na bandeja do sistema"""
        try:
            from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
            
            # Create tray icon
            self.tray_icon = QSystemTrayIcon(self)
            self.tray_icon.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_FileDialogDetailedView))
            
            # Create tray menu
            self.tray_menu = QMenu()
            
            show_action = self.tray_menu.addAction("Mostrar")
            show_action.triggered.connect(self.show_normal)
            
            self.tray_menu.addSeparator()
            
            exit_action = self.tray_menu.addAction("Sair")
            exit_action.triggered.connect(self.exit_app)
            
            self.tray_icon.setContextMenu(self.tray_menu)
            self.tray_icon.show()
            
            # Connect double-click to show
            self.tray_icon.activated.connect(self.on_tray_icon_activated)
        except Exception as e:
            print(f"Erro ao configurar tray: {e}")

    def on_tray_icon_activated(self, reason):
        """Ativa janela ao clicar no ícone da bandeja"""
        try:
            from PyQt6.QtWidgets import QSystemTrayIcon
            if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
                self.show_normal()
        except Exception:
            pass

    def show_normal(self):
        """Mostra a janela e traz para frente"""
        try:
            self.showNormal()
            self.activateWindow()
        except Exception:
            pass

    def exit_app(self):
        """Encerra a aplicação"""
        try:
            self.task_scheduler.stop()
            self.status_check_timer.stop()
            if self.backup_thread and self.backup_thread.isRunning():
                self.backup_thread.quit()
                self.backup_thread.wait()
        except Exception:
            pass
        QApplication.quit()

    def closeEvent(self, event):
        """Lida com fechamento da janela - mostra diálogo com opções"""
        # Se tray está habilitado e visível, oferece opção
        if self.config_manager.settings.minimize_to_tray and self.tray_icon and self.tray_icon.isVisible():
            # Cria diálogo customizado
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Fechar Aplicação")
            msg_box.setText("O que deseja fazer?")
            msg_box.setInformativeText("Você pode fechar a aplicação completamente ou minimizá-la para a bandeja do sistema.")
            msg_box.setStyleSheet("""
                QMessageBox {
                    background-color: #2b2f33;
                }
                QMessageBox QLabel {
                    color: #ffffff;
                }
                QMessageBox QDialogButtonBox {
                    button-layout: 0;
                }
            """)
            
            # Botões
            btn_exit = msg_box.addButton("❌ Sair Completamente", QMessageBox.ButtonRole.DestructiveRole)
            btn_tray = msg_box.addButton("📦 Minimizar para Bandeja", QMessageBox.ButtonRole.AcceptRole)
            btn_cancel = msg_box.addButton("❌ Cancelar", QMessageBox.ButtonRole.RejectRole)
            
            msg_box.setDefaultButton(btn_tray)
            msg_box.exec()
            
            clicked_button = msg_box.clickedButton()
            if clicked_button == btn_exit:
                # Sair completamente
                self.exit_app()
                event.accept()
            elif clicked_button == btn_tray:
                # Minimizar para bandeja
                self.hide()
                event.ignore()
            else:
                # Cancelar
                event.ignore()
        else:
            # Se tray não está habilitado, sair normalmente
            self.exit_app()
            event.accept()

# ============================================================================
# CLASSE BACKUPWORKER
# ============================================================================

class BackupWorker(QObject):
    """Worker thread-safe para operações de backup"""
    
    def __init__(self, config_manager):
        super().__init__()
        self.config_manager = config_manager
        self.is_running = False
        self.signals = BackupSignals()
        self._pause_event = threading.Event()
        self._pause_event.set()
        self._stop_requested = False
        self._server: Optional[ServerConfig] = None
        self._settings: Optional[BackupSettings] = None

    def configure(self, server: ServerConfig, settings: BackupSettings):
        """Define contexto do próximo backup antes de iniciar a thread."""
        self._server = server
        self._settings = settings

    @pyqtSlot()
    def run(self):
        """Entrada do worker no QThread."""
        if not self._server or not self._settings:
            self.signals.error.emit("Configuração de backup inválida")
            self.signals.backup_finished.emit(False)
            return
        self.perform_backup(self._server, self._settings)
    
    def rotate_backups(self, backup_folder: str, max_files: int):
        """Rotaciona backups antigos, mantendo apenas os X mais recentes"""
        try:
            backup_files = []
            for file in os.listdir(backup_folder):
                if file.startswith("backup"):
                    file_path = os.path.join(backup_folder, file)
                    if os.path.isfile(file_path):
                        backup_files.append((file_path, os.path.getmtime(file_path)))
            
            # Ordena por data de modificação (mais antigos primeiro)
            backup_files.sort(key=lambda x: x[1])
            
            # Remove backups antigos se ultrapassar o limite
            files_to_delete = max(0, len(backup_files) - max_files)
            if files_to_delete > 0:
                logger.info(
                    f"Rotacao de backups: total={len(backup_files)}, "
                    f"limite={max_files}, removendo={files_to_delete}"
                )
            for i in range(files_to_delete):
                try:
                    oldest_file = backup_files[i]
                    os.remove(oldest_file[0])
                    logger.info(f"Backup antigo removido: {os.path.basename(oldest_file[0])}")
                except Exception as e:
                    logger.error(f"Erro ao remover backup antigo: {e}")
                
        except Exception as e:
            logger.error(f"Erro na rotação de backups: {e}")
    
    def verify_backup_integrity(self, file_path: str) -> bool:
        """Verifica integridade do arquivo de backup (ZIP ou GZ)"""
        try:
            if file_path.endswith('.zip'):
                import zipfile
                with zipfile.ZipFile(file_path, 'r') as zip_file:
                    result = zip_file.testzip()
                    if result is None:
                        logger.info(f"✅ Integridade verificada (ZIP): {os.path.basename(file_path)}")
                        return True
                    else:
                        logger.error(f"❌ Arquivo corrompido (ZIP): {result}")
                        return False
            elif file_path.endswith('.gz'):
                import gzip
                try:
                    with gzip.open(file_path, 'rb') as gz_file:
                        # Tenta ler o arquivo
                        while True:
                            chunk = gz_file.read(8192)
                            if not chunk:
                                break
                    logger.info(f"✅ Integridade verificada (GZ): {os.path.basename(file_path)}")
                    return True
                except Exception as e:
                    logger.error(f"❌ Arquivo corrompido (GZ): {e}")
                    return False
            else:
                # Arquivo sem compressão ou formato desconhecido
                logger.warning(f"⚠️ Arquivo sem compressão: {os.path.basename(file_path)}")
                return True
        except Exception as e:
            logger.error(f"Erro ao verificar integridade: {e}")
            return False
    
    def download_with_speed_limit(
        self,
        url: str,
        output_path: str,
        max_speed_kbps: Optional[int] = None,
        get_max_speed_kbps: Optional[Callable[[], Optional[int]]] = None
    ):
        """Download com controle de velocidade"""
        import time
        
        class SpeedLimiter:
            def __init__(self, max_speed_kbps=None):
                self.max_speed_kbps = max_speed_kbps
                self.start_time = None
                self.downloaded_bytes = 0
                self._last_limit = max_speed_kbps

            def update_limit(self, new_limit):
                self.max_speed_kbps = new_limit
                if self._last_limit != new_limit:
                    # Reinicia janela de cálculo para evitar "burst" ao alterar limite
                    self.start_time = time.time()
                    self.downloaded_bytes = 0
                    self._last_limit = new_limit
            
            def limit_speed(self, chunk_size):
                if self.max_speed_kbps is None:
                    return
                
                if self.start_time is None:
                    self.start_time = time.time()
                
                self.downloaded_bytes += chunk_size
                expected_time = self.downloaded_bytes / (self.max_speed_kbps * 1024)
                actual_time = time.time() - self.start_time
                
                if actual_time < expected_time:
                    time.sleep(expected_time - actual_time)
        
        speed_limiter = SpeedLimiter(max_speed_kbps)
        
        try:
            response = requests.get(url, stream=True, timeout=300)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            start_time = time.time()
            
            with open(output_path, 'wb') as file:
                for chunk in response.iter_content(chunk_size=8192):
                    if not chunk:
                        continue

                    # Handle stop request
                    if self._stop_requested:
                        self.signals.error.emit('Backup interrompido pelo usuário')
                        return False

                    # Pause handling
                    while not self._pause_event.is_set():
                        time.sleep(0.15)
                        if self._stop_requested:
                            self.signals.error.emit('Backup interrompido pelo usuário')
                            return False

                    file.write(chunk)
                    downloaded += len(chunk)

                    # Atualiza limite dinamicamente se houver getter (ex.: alterado na UI)
                    current_limit = max_speed_kbps
                    if get_max_speed_kbps is not None:
                        try:
                            current_limit = get_max_speed_kbps()
                        except Exception:
                            current_limit = max_speed_kbps
                    speed_limiter.update_limit(current_limit)

                    # Aplica limite de velocidade
                    speed_limiter.limit_speed(len(chunk))

                    # Emite progresso
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        self.signals.progress.emit(int(progress))

                        # Emite velocidade a cada 5%
                        if int(progress) % 5 == 0:
                            elapsed = time.time() - start_time
                            speed_kbps = (downloaded / 1024) / elapsed if elapsed > 0 else 0
                            if current_limit is None:
                                limit_txt = "Ilimitada"
                            else:
                                limit_txt = f"{int(current_limit)} KB/s"
                            self.signals.speed.emit(
                                f"Velocidade: {speed_kbps:.1f} KB/s (Limite: {limit_txt})"
                            )
            
            return True
            
        except Exception as e:
            print(f"Erro no download: {e}")
            self.signals.error.emit(f"Erro no download: {str(e)}")
            return False

    @pyqtSlot()
    def pause(self):
        """Pausa o backup em andamento"""
        self._pause_event.clear()
        try:
            self.signals.status.emit("Backup pausado")
        except Exception:
            pass

    @pyqtSlot()
    def resume(self):
        """Retoma o backup pausado"""
        self._pause_event.set()
        try:
            self.signals.status.emit("Retomando backup...")
        except Exception:
            pass

    @pyqtSlot()
    def stop(self):
        """Solicita o cancelamento do backup"""
        self._stop_requested = True
        self._pause_event.set()
        try:
            self.signals.status.emit("Cancelando backup...")
        except Exception:
            pass
    
    def perform_backup(self, server: ServerConfig, settings: BackupSettings):
        """Executa um backup completo de forma thread-safe"""
        try:
            self.is_running = True
            logger.info(f"Iniciando backup do servidor: {server.name} ({server.ip_address}:{server.port})")
            self.signals.backup_started.emit()
            self.signals.status.emit(f"Iniciando backup do servidor {server.name}")
            
            # Cria URL
            url = f"{server.protocol}://{server.ip_address}:{server.port}{server.backup_path}"
            
            # Cria pasta de backup
            backup_folder = settings.backup_folder
            os.makedirs(backup_folder, exist_ok=True)
            
            # Nome do arquivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            extension = ".gz" if settings.compression == CompressionType.GZ else ".zip"
            final_filename = f"backup_{server.name}_{timestamp}{extension}"
            final_path = os.path.join(backup_folder, final_filename)
            
            # Download
            self.signals.status.emit("Fazendo download do backup...")
            
            if self.download_with_speed_limit(
                url,
                final_path,
                settings.network_speed_limit,
                get_max_speed_kbps=lambda: self.config_manager.settings.network_speed_limit
            ):
                # Verifica integridade do backup se habilitado
                if settings.verify_integrity:
                    self.signals.status.emit("Verificando integridade do arquivo...")
                    if not self.verify_backup_integrity(final_path):
                        error_msg = f"❌ Falha na verificação de integridade do backup!"
                        self.signals.error.emit(error_msg)
                        self.signals.history.emit(error_msg)
                        # Tenta remover arquivo corrompido
                        try:
                            os.remove(final_path)
                            print(f"Arquivo corrompido removido: {final_filename}")
                        except:
                            pass
                        self.signals.backup_finished.emit(False)
                        return False
                
                # Rotaciona backups (mantém apenas os X mais recentes)
                if settings.delete_old_backups:
                    self.signals.status.emit(f"Limpando backups antigos (mantendo {settings.max_backup_files}...)...")
                    self.rotate_backups(backup_folder, settings.max_backup_files)
                
                self.signals.progress.emit(100)
                success_msg = f"✅ Backup concluído com sucesso: {final_filename}"
                logger.info(success_msg)
                self.signals.status.emit(success_msg)
                self.signals.complete.emit(final_path)
                self.signals.history.emit(success_msg)
                self.signals.backup_finished.emit(True)
                return True
            else:
                error_msg = "Falha no download do backup"
                logger.error(error_msg)
                self.signals.backup_finished.emit(False)
                return False
                
        except Exception as e:
            error_msg = f"Erro no backup: {str(e)}"
            logger.error(error_msg)
            self.signals.error.emit(error_msg)
            self.signals.history.emit(f"❌ Erro: {str(e)}")
            self.signals.backup_finished.emit(False)
            return False
        finally:
            self.is_running = False


# ============================================================================
# FUNÇÃO PRINCIPAL
# ============================================================================

def main():
    app = QApplication(sys.argv)
    
    app.setApplicationName("Backup MaxSAP")
    app.setOrganizationName("Empresa")
    # Embutir tema cinza-profissional diretamente (sem arquivos externos)
    dark_theme_css = """
    /* Tema cinza-profissional embutido */
    QWidget, QMainWindow {
        background-color: #2b2f33;
        color: #ffffff;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 11pt;
    }
    QPushButton {
        background-color: transparent;
        color: #ffffff;
        border: 1px solid #45494d;
        padding: 8px 12px;
        border-radius: 6px;
    }
    QPushButton:hover { background-color: rgba(58,160,255,0.12); }
    QPushButton:pressed { background-color: rgba(58,160,255,0.18); }

    /* Small fixed buttons (used for start/pause/stop) */
    QPushButton[small="true"] {
        min-width: 120px;
        max-width: 120px;
        min-height: 34px;
        max-height: 34px;
        padding: 4px 8px;
    }
    QPushButton#primaryButton {
        background-color: #3aa0ff;
        color: #04121a;
        border: none;
        font-weight: 600;
        padding: 6px 10px;
    }

    QPushButton#primaryButton[small="true"] {
        background-color: #3aa0ff;
        color: #04121a;
        border: none;
        font-weight: 600;
        min-width: 120px;
        max-width: 120px;
        min-height: 34px;
        max-height: 34px;
        padding: 4px 8px;
    }
    QPushButton#primaryButton:hover { background-color: #2b8ee6; }
    QPushButton:disabled { background-color: #3a3f44; color: #8c9499; border-color: #3a3f44; }
    QLineEdit, QSpinBox, QComboBox, QTimeEdit {
        background-color: #33373b;
        border: 1px solid #45494d;
        border-radius: 4px;
        padding: 6px;
        color: #ffffff;
    }
    /* Ensure QSpinBox buttons have clickable area and don't get overlapped by padding */
    QSpinBox {
        padding-right: 28px;
        min-height: 28px;
    }

    QSpinBox::up-button {
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 20px;
        border: none;
        background: transparent;
    }

    QSpinBox::down-button {
        subcontrol-origin: padding;
        subcontrol-position: bottom right;
        width: 20px;
        border: none;
        background: transparent;
    }

    QSpinBox::up-button:hover, QSpinBox::down-button:hover {
        background-color: rgba(255,255,255,0.03);
    }

    QSpinBox::up-arrow, QSpinBox::down-arrow {
        width: 10px;
        height: 10px;
    }
    QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QTimeEdit:focus { border: 1px solid #3aa0ff; }
    QListWidget { background-color: #33373b; border: 1px solid #3a3f44; border-radius: 4px; }
    QListWidget::item { padding: 8px; }
    QListWidget::item:selected { background-color: rgba(58,160,255,0.15); color: #ffffff; }
    QGroupBox { border: 1px solid #3a3f44; border-radius: 6px; margin-top: 10px; padding-top: 10px; color: #ffffff; }
    QGroupBox::title { color: #c7d0d8; left: 10px; }
    QProgressBar { border: 1px solid #3a3f44; border-radius: 4px; background-color: #33373b; color: #ffffff; min-height: 18px; }
    QProgressBar::chunk { background-color: #3aa0ff; }
    /* Per-widget colors: speed = laranja, download progress = verde */
    QProgressBar#speedBar::chunk { background-color: #ff8c42; }
    QProgressBar#downloadProgressBar::chunk { background-color: #27ae60; }
    QTabWidget::pane { background-color: #2f3336; border: 1px solid #3a3f44; }
    QTabBar::tab { background-color: transparent; color: #cfe7ff; padding: 10px 16px; min-width: 120px; }
    QTabBar::tab:selected { background-color: rgba(58,160,255,0.12); color: #ffffff; }
    QScrollBar:vertical { background-color: #2b2f33; width: 12px; }
    QScrollBar::handle:vertical { background-color: #42474b; border-radius: 6px; }
    QScrollBar::handle:vertical:hover { background-color: #4f565b; }
    QMenu { background-color: #2b2f33; border: 1px solid #3a3f44; color: #ffffff; }
    QMenu::item:selected { background-color: rgba(58,160,255,0.12); }
    QToolTip { background-color: #3aa0ff; color: #04121a; border: none; padding: 5px; }
    
    /* App title style */
    QLabel#appTitle {
        font-size: 20pt;
        font-weight: 700;
        color: #ffffff;
        background-color: rgba(255,255,255,0.04);
        padding: 10px 14px;
        border-radius: 8px;
        margin: 4px 0 12px 0;
    }
    """

    try:
        app.setStyleSheet(dark_theme_css)
    except Exception as e:
        print(f"Erro ao aplicar stylesheet embutida: {e}")

    for directory in [app_path("backups"), app_path("logs"), app_path("configs")]:
        os.makedirs(directory, exist_ok=True)

    window = MainWindow()
    
    # Check for --minimized command line argument
    if "--minimized" in sys.argv:
        print("Iniciando minimizado")
        if window.config_manager.settings.minimize_to_tray:
            window.hide()
    else:
        window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
