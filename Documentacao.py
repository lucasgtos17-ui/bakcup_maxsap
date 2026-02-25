import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from datetime import datetime

def criar_documentacao_word():
    # Criar documento
    doc = Document()
    
    # Configurar propriedades do documento
    doc.core_properties.author = "LUCAS G TECH"
    doc.core_properties.title = "BACKUP MaxSAP v5.0 - Documentação Técnica"
    doc.core_properties.subject = "Documentação completa do sistema de backup automatizado"
    doc.core_properties.keywords = "backup, SAP, automação, Python, PyQt6"
    doc.core_properties.comments = "Documentação técnica e manual do usuário"
    
    # Adicionar capa
    titulo = doc.add_heading('BACKUP MaxSAP v5.0', 0)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitulo = doc.add_heading('Sistema de Backup Automatizado para Servidores SAP', 1)
    subtitulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    info = doc.add_paragraph()
    info.add_run('Versão: 5.0').bold = True
    info.add_run('\nData: ' + datetime.now().strftime('%d/%m/%Y'))
    info.add_run('\nDesenvolvedor: LUCAS G TECH')
    info.add_run('\nClassificação: Uso Corporativo')
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_page_break()
    
    # ÍNDICE
    titulo_indice = doc.add_heading('ÍNDICE', 0)
    titulo_indice.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 1. INTRODUÇÃO
    doc.add_heading('1. INTRODUÇÃO', 1)
    doc.add_heading('1.1 Visão Geral', 2)
    doc.add_paragraph(
        'O BACKUP MaxSAP v5.0 é uma solução robusta e completa para automatização '
        'de backups de servidores SAP. Desenvolvido em Python com interface gráfica '
        'PyQt6, o sistema oferece uma plataforma intuitiva e poderosa para gestão '
        'de backups corporativos.'
    )
    
    doc.add_heading('1.2 Objetivos do Sistema', 2)
    objetivos = [
        'Automatizar backups regulares de servidores SAP',
        'Fornecer interface intuitiva para gestão de múltiplos servidores',
        'Oferecer agendamento flexível e configuração detalhada',
        'Garantir confiabilidade através de verificação de integridade',
        'Prover sistema de notificações abrangente'
    ]
    for obj in objetivos:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(obj)
    
    doc.add_heading('1.3 Características Principais', 2)
    caracteristicas = [
        'Interface gráfica moderna com tema escuro profissional',
        'Suporte a múltiplos servidores simultâneos',
        'Agendamento flexível por dias e horários',
        'Controle de velocidade de download (0-100000 KB/s)',
        'Verificação de integridade de arquivos (GZ/ZIP)',
        'Sistema de logs detalhado com rotação diária',
        'Notificações por email com templates HTML',
        'Minimização para bandeja do sistema',
        'Execução automática com Windows',
        'Monitoramento em tempo real de status',
        'Rotação automática de backups',
        'Suporte a compressão GZ e ZIP',
        'Teste de conexão integrado',
        'Backup manual e automático',
        'Sistema de pausa/retomada durante backup'
    ]
    for carac in caracteristicas:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(carac)
    
    doc.add_page_break()
    
    # 2. REQUISITOS DO SISTEMA
    doc.add_heading('2. REQUISITOS DO SISTEMA', 1)
    
    doc.add_heading('2.1 Requisitos Mínimos de Hardware', 2)
    hardware = [
        'Processador: Dual Core 2.0 GHz ou superior',
        'Memória RAM: 2 GB mínimo (4 GB recomendado)',
        'Espaço em disco: 500 MB para instalação',
        'Espaço adicional para backups: Depende do volume de dados',
        'Rede: Conexão estável com servidores SAP'
    ]
    for item in hardware:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('2.2 Requisitos de Software', 2)
    software = [
        'Sistema Operacional: Windows 10/11 (64-bit)',
        'Python: 3.8 ou superior',
        '.NET Framework: 4.8 ou superior (para algumas funcionalidades)',
        'Acesso administrativo para instalação inicial'
    ]
    for item in software:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('2.3 Dependências Python', 2)
    dependencias = [
        'PyQt6>=6.4.0 - Interface gráfica',
        'requests>=2.28.0 - Comunicação HTTP',
        'schedule>=1.2.0 - Agendamento de tarefas',
        'python-docx>=0.8.11 - Geração de documentação'
    ]
    for dep in dependencias:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(dep)
    
    doc.add_heading('2.4 Estrutura de Diretórios', 2)
    p = doc.add_paragraph('Ao ser executado pela primeira vez, o sistema cria a seguinte estrutura:')
    estrutura = [
        'backup_maxsap/',
        '├── backups/          # Arquivos de backup salvos',
        '├── configs/          # Arquivos de configuração JSON',
        '├── logs/            # Arquivos de log diários',
        '└── backup_maxsap.py # Executável principal'
    ]
    for linha in estrutura:
        doc.add_paragraph(linha, style='Normal')
    
    doc.add_page_break()
    
    # 3. INSTALAÇÃO E CONFIGURAÇÃO
    doc.add_heading('3. INSTALAÇÃO E CONFIGURAÇÃO', 1)
    
    doc.add_heading('3.1 Pré-requisitos', 2)
    doc.add_paragraph(
        '1. Certifique-se de ter Python 3.8 ou superior instalado\n'
        '2. Verifique se o PATH do Python está configurado\n'
        '3. Tenha privilégios administrativos para instalação'
    )
    
    doc.add_heading('3.2 Instalação Rápida', 2)
    instalacao = [
        '1. Baixe o arquivo backup_maxsap.py',
        '2. Abra o terminal/CMD como administrador',
        '3. Navegue até a pasta do arquivo:',
        '   cd "C:\\caminho\\para\\pasta"',
        '4. Instale as dependências:',
        '   pip install PyQt6 requests schedule python-docx',
        '5. Execute o programa:',
        '   python backup_maxsap.py'
    ]
    for passo in instalacao:
        doc.add_paragraph(passo)
    
    doc.add_heading('3.3 Configuração Inicial', 2)
    config_inicial = [
        'Na primeira execução, o sistema criará:',
        '• Pasta "backups" para armazenar os arquivos de backup',
        '• Pasta "configs" com o arquivo settings.json',
        '• Pasta "logs" para registro de atividades',
        '• Servidor de exemplo (192.168.150.2)'
    ]
    for item in config_inicial:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('3.4 Primeira Execução', 2)
    doc.add_paragraph(
        '1. A interface principal será exibida\n'
        '2. Configure os servidores SAP reais\n'
        '3. Ajuste as configurações gerais\n'
        '4. Defina o agendamento de backups\n'
        '5. Teste o backup manualmente\n'
        '6. Ative as notificações por email (opcional)'
    )
    
    doc.add_page_break()
    
    # 4. ARQUITETURA DO SISTEMA
    doc.add_heading('4. ARQUITETURA DO SISTEMA', 1)
    
    doc.add_heading('4.1 Visão Geral da Arquitetura', 2)
    doc.add_paragraph(
        'O sistema segue uma arquitetura modular baseada em threads, '
        'permitindo operações simultâneas sem bloquear a interface gráfica.'
    )
    
    doc.add_heading('4.2 Diagrama de Componentes', 2)
    diagrama = [
        '┌─────────────────────────────────────────────────────────────┐',
        '│                    INTERFACE GRÁFICA (PyQt6)                │',
        '├─────────────────────────────────────────────────────────────┤',
        '│  • MainWindow (Janela Principal)                            │',
        '│  • ServerDialog (Configuração de Servidores)                │',
        '│  • SettingsDialog (Configurações Gerais)                    │',
        '│  • TaskScheduler (Agendador Thread-Safe)                    │',
        '├─────────────────────────────────────────────────────────────┤',
        '│                    GERENCIAMENTO DE CONFIG                  │',
        '├─────────────────────────────────────────────────────────────┤',
        '│  • ConfigManager (Carrega/Salva settings.json)              │',
        '│  • ServerConfig (Modelo de dados servidor)                  │',
        '│  • BackupSchedule (Modelo agendamento)                      │',
        '│  • BackupSettings (Configurações globais)                   │',
        '├─────────────────────────────────────────────────────────────┤',
        '│                    THREADS DE BACKGROUND                    │',
        '├─────────────────────────────────────────────────────────────┤',
        '│  • BackupWorker (Execução de backups)                       │',
        '│  • NetworkUtils (Verificação de rede)                       │',
        '│  • EmailUtils (Envio de notificações)                       │',
        '├─────────────────────────────────────────────────────────────┤',
        '│                    ARMAZENAMENTO                            │',
        '├─────────────────────────────────────────────────────────────┤',
        '│  • Arquivos JSON (Configurações)                            │',
        '│  • Arquivos de Log (Logs diários)                           │',
        '│  • Backups (Arquivos .gz/.zip)                              │',
        '└─────────────────────────────────────────────────────────────┘'
    ]
    for linha in diagrama:
        doc.add_paragraph(linha, style='Normal')
    
    doc.add_heading('4.3 Fluxo de Execução', 2)
    fluxo = [
        '1. Inicialização: Carrega configurações → cria diretórios → inicia agendador',
        '2. Monitoramento: Timer periódico verifica status dos servidores',
        '3. Backup Agendado: TaskScheduler aciona BackupWorker em thread separada',
        '4. Download: Download com controle de velocidade e verificação',
        '5. Pós-processamento: Verificação de integridade → rotação de backups → notificações'
    ]
    for passo in fluxo:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(passo)
    
    doc.add_heading('4.4 Threads e Processos', 2)
    threads = [
        'Thread Principal: Interface gráfica e resposta ao usuário',
        'Thread do Agendador: Verifica e executa backups agendados',
        'Threads de Trabalho: Executam downloads em background',
        'Threads de Monitoramento: Verificam status dos servidores'
    ]
    for thread in threads:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(thread)
    
    doc.add_page_break()
    
    # 5. INTERFACE DO USUÁRIO
    doc.add_heading('5. INTERFACE DO USUÁRIO', 1)
    
    doc.add_heading('5.1 Layout Principal', 2)
    layout = [
        '┌─────────────────────────────────────────────────────────────┐',
        '│ 🛡️ BACKUP MAXSAP v5.0                                       │',
        '├───────────────┬─────────────────────────────────────────────┤',
        '│ 📡 Servidores │ 📊 Controles e Status                        │',
        '│               │ • Seleção de servidor                      │',
        '│ • Lista com   │ • Botões: Iniciar/Pausar/Parar             │',
        '│   status      │ • Progresso e velocidade                   │',
        '│ • Ações:      │ • Agendamento                              │',
        '│   Add/Edit/   │ • Configurações gerais                     │',
        '│   Remove/Test │ • Status detalhado do servidor             │',
        '└───────────────┴─────────────────────────────────────────────┘'
    ]
    for linha in layout:
        doc.add_paragraph(linha, style='Normal')
    
    doc.add_heading('5.2 Painel de Servidores', 2)
    painel_servidores = [
        'Exibe todos os servidores configurados',
        'Ícones de status: 🟢 Online, 🔴 Offline, ⚪ Desconhecido',
        'Informações por servidor:',
        '  • Nome do servidor',
        '  • Endereço IP e porta',
        '  • Último status verificado',
        '  • Data/hora da última verificação',
        'Ações disponíveis:',
        '  • Adicionar novo servidor',
        '  • Editar servidor existente',
        '  • Remover servidor',
        '  • Testar conexão individual'
    ]
    for item in painel_servidores:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item.replace('• ', ''))
        else:
            doc.add_paragraph(item)
    
    doc.add_heading('5.3 Painel de Controle', 2)
    painel_controle = [
        'Seleção de Servidor: Dropdown para escolher servidor ativo',
        'Controles de Backup:',
        '  • 🚀 Iniciar - Inicia backup manual',
        '  • ⏸️ Pausar - Pausa backup em andamento',
        '  • ▶️ Retomar - Retoma backup pausado',
        '  • ⏹️ Parar - Cancela backup',
        '  • 📦 Backup Todos - Backup sequencial de todos servidores',
        'Indicadores:',
        '  • Barra de progresso do download',
        '  • Indicador de velocidade (KB/s)',
        '  • Status textual detalhado',
        'Agendamento:',
        '  • Exibe próximo agendamento',
        '  • Botão para configurar agendamento'
    ]
    for item in painel_controle:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item.replace('• ', ''))
        else:
            doc.add_paragraph(item)
    
    doc.add_heading('5.4 Sistema de Ícones', 2)
    icones = [
        '🟢 - Servidor online e operacional',
        '🔴 - Servidor offline ou inacessível',
        '⚪ - Status desconhecido (não verificado)',
        '🚀 - Iniciar backup',
        '⏸️ - Pausar backup',
        '▶️ - Retomar backup',
        '⏹️ - Parar/cancelar backup',
        '📦 - Backup de todos servidores',
        '🔍 - Testar conexão',
        '➕ - Adicionar servidor',
        '✏️ - Editar servidor',
        '🗑️ - Remover servidor',
        '📡 - Servidores',
        '📅 - Agendamento',
        '⚙️ - Configurações',
        '📊 - Status',
        '✅ - Operação bem-sucedida',
        '❌ - Erro ou falha',
        '⚠️ - Aviso ou atenção',
        '🔄 - Operação em andamento'
    ]
    for icone in icones:
        p = doc.add_paragraph()
        p.add_run(icone)
    
    doc.add_heading('5.5 Atalhos e Comportamentos', 2)
    atalhos = [
        'Fechar Janela: Oferece opção de minimizar para bandeja ou sair',
        'Duplo-clique no Tray: Restaura janela principal',
        'Enter nos campos: Avança para próximo campo',
        'ESC: Fecha diálogos',
        'Seleção por Tab: Navegação padrão entre elementos',
        'Clique com botão direito: Menus contextuais onde aplicável'
    ]
    for atalho in atalhos:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(atalho)
    
    doc.add_page_break()
    
    # 6. CONFIGURAÇÃO DE SERVIDORES
    doc.add_heading('6. CONFIGURAÇÃO DE SERVIDORES', 1)
    
    doc.add_heading('6.1 Parâmetros do Servidor', 2)
    parametros = [
        'Nome: Identificador amigável do servidor',
        'Endereço IP: IP do servidor SAP',
        'Porta: Porta HTTP/HTTPS (padrão: 80)',
        'Protocolo: HTTP ou HTTPS',
        'Caminho do Backup: Caminho do arquivo no servidor (ex: /backup.gz)',
        'Ativo: Habilita/desabilita servidor para backups',
        'Usuário/Senha: Credenciais se necessário (futuro)'
    ]
    for param in parametros:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(param)
    
    doc.add_heading('6.2 Teste de Conexão', 2)
    teste = [
        'Ping ICMP: Verifica conectividade básica de rede',
        'Porta TCP: Testa se a porta especificada está aberta',
        'Serviço HTTP: Valida resposta do endpoint de backup',
        'Tempo de Resposta: Mede latência total da conexão',
        'Status Consolidado: Online/Offline baseado em todos os testes'
    ]
    for test in teste:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(test)
    
    doc.add_heading('6.3 Status e Monitoramento', 2)
    status = [
        '🟢 Online: Todos os testes passaram',
        '🔴 Offline: Um ou mais testes falharam',
        '⚪ Desconhecido: Servidor nunca foi verificado',
        'Última Verificação: Data/hora do último teste',
        'Histórico: Mantém registro de mudanças de status',
        'Monitoramento Automático: Verificação periódica configurável'
    ]
    for stat in status:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(stat)
    
    doc.add_heading('6.4 Gestão de Múltiplos Servidores', 2)
    gestao = [
        'Adição Ilimitada: Suporte a quantos servidores necessário',
        'Organização por Nome: Ordenação alfabética automática',
        'Status Visual: Ícones coloridos para rápida identificação',
        'Backup Seletivo: Backup individual ou de todos servidores',
        'Ativação/Desativação: Controle por servidor',
        'Exportação/Importação: Através do arquivo settings.json'
    ]
    for item in gestao:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_page_break()
    
    # 7. SISTEMA DE BACKUPS
    doc.add_heading('7. SISTEMA DE BACKUPS', 1)
    
    doc.add_heading('7.1 Backup Manual', 2)
    manual = [
        'Seleção Individual: Escolha de servidor específico',
        'Início Imediato: Execução sob demanda',
        'Controle Total: Pausa, retomada e cancelamento',
        'Monitoramento: Progresso e velocidade em tempo real',
        'Resultado: Notificação imediata de sucesso/falha'
    ]
    for item in manual:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('7.2 Backup Automático', 2)
    automatico = [
        'Baseado em Agendamento: Execução nos horários configurados',
        'Execução em Background: Não requer interação do usuário',
        'Sequenciamento Automático: Processa servidores em ordem',
        'Tolerância a Falhas: Continua com próximo servidor em caso de erro',
        'Registro em Log: Detalhamento completo da execução'
    ]
    for item in automatico:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('7.3 Backup em Lote', 2)
    lote = [
        'Processamento Sequencial: Um servidor por vez',
        'Controle Individual: Respeita status ativo/inativo',
        'Relatório Consolidado: Status final de todos servidores',
        'Continuação Automática: Prossegue após conclusão de cada servidor',
        'Otimização: Intervalos configuráveis entre servidores'
    ]
    for item in lote:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('7.4 Tipos de Compressão', 2)
    compressao = [
        'GZ (.gz): Compressão GZip - Padrão do sistema',
        'ZIP (.zip): Arquivo ZIP - Compatibilidade ampla',
        'Sem Compressão: Arquivo bruto - Para transferências rápidas',
        'Recomendação: GZ para melhor relação tamanho/desempenho'
    ]
    for item in compressao:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('7.5 Rotação de Backups', 2)
    rotacao = [
        'Configurável: Número máximo de backups a manter (1-100)',
        'Base Temporal: Mantém os backups mais recentes',
        'Exclusão Segura: Remove apenas após sucesso do novo backup',
        'Nomeação Automática: Inclui data, hora e nome do servidor',
        'Exemplo: backup_Servidor_Principal_20231201_020530.gz'
    ]
    for item in rotacao:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_page_break()
    
    # 8. AGENDAMENTO DE TAREFAS
    doc.add_heading('8. AGENDAMENTO DE TAREFAS', 1)
    
    doc.add_heading('8.1 Configuração de Agendamento', 2)
    agendamento = [
        'Habilitado/Desabilitado: Controle global do agendamento',
        'Hora: 0-23 (formato 24 horas)',
        'Minuto: 0-59',
        'Dias da Semana: Seleção múltipla (Segunda a Domingo)',
        'Execução no Início: Opção para executar ao iniciar aplicação',
        'Execução em Background: Opera mesmo com janela minimizada'
    ]
    for item in agendamento:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('8.2 Dias e Horários', 2)
    horarios = [
        'Exemplo 1: Diário às 02:00',
        'Exemplo 2: Dias úteis (Seg-Sex) às 03:00',
        'Exemplo 3: Finais de semana (Sáb-Dom) às 04:00',
        'Exemplo 4: Dias específicos (Seg, Qua, Sex) às 01:00',
        'Flexibilidade: Qualquer combinação de dias e horários'
    ]
    for item in horarios:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('8.3 Execução em Background', 2)
    background = [
        'Thread Separada: Não bloqueia interface do usuário',
        'Verificação Periódica: Checa agendamentos a cada 60 segundos',
        'Tolerância: Suporta atrasos do sistema',
        'Recuperação: Tenta novamente em caso de falha temporária',
        'Logging: Registra todas as execuções agendadas'
    ]
    for item in background:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('8.4 Sistema de Agendador', 2)
    sistema_agendador = [
        'Thread-Safe: Operações seguras em ambiente multi-thread',
        'Baseado em Schedule: Utiliza biblioteca schedule',
        'Persistente: Mantém agendamento entre execuções',
        'Configurável Dinâmico: Alterações aplicadas em tempo real',
        'Robusto: Tratamento de exceções e recuperação'
    ]
    for item in sistema_agendador:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_page_break()
    
    # 9. CONFIGURAÇÕES AVANÇADAS
    doc.add_heading('9. CONFIGURAÇÕES AVANÇADAS', 1)
    
    doc.add_heading('9.1 Configurações de Rede', 2)
    rede = [
        'Limite de Velocidade: 0-100000 KB/s (0 = ilimitado)',
        'Timeout de Conexão: 300 segundos (5 minutos)',
        'Timeout de Leitura: 300 segundos',
        'Tentativas: Configurável (atualmente 1)',
        'Intervalo de Verificação: 60-3600 segundos',
        'Proxy: Suporte futuro'
    ]
    for item in rede:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('9.2 Configurações de Backup', 2)
    config_backup = [
        'Tipo de Compressão: GZ, ZIP ou nenhuma',
        'Máximo de Backups: 1-100 arquivos',
        'Pasta de Backup: Caminho personalizável',
        'Verificação de Integridade: Ativa/desativa',
        'Excluir Backups Antigos: Ativa/desativa rotação',
        'Verificação Periódica: Intervalo automático'
    ]
    for item in config_backup:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('9.3 Configurações de Sistema', 2)
    sistema = [
        'Iniciar com Windows: Adiciona/remove do registro',
        'Minimizar para Bandeja: Comportamento ao fechar',
        'Mostrar Notificações: Alertas do sistema',
        'Tema: Apenas tema escuro disponível',
        'Idioma: Português (suporte a outros no futuro)'
    ]
    for item in sistema:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('9.4 Configurações de Email', 2)
    email = [
        'Habilitado/Desabilitado: Controle global do email',
        'Email de Origem: Endereço do remetente',
        'Email de Destino: Endereço do destinatário',
        'Servidor SMTP: Ex: smtp.gmail.com',
        'Porta SMTP: Ex: 587 para TLS',
        'Senha/Token: Credencial de autenticação',
        'Incluir Log: Anexa log ao email',
        'Enviar no Sucesso: Notifica backups bem-sucedidos',
        'Enviar no Erro: Notifica falhas de backup'
    ]
    for item in email:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_page_break()
    
    # 10. SISTEMA DE LOGS
    doc.add_heading('10. SISTEMA DE LOGS', 1)
    
    doc.add_heading('10.1 Estrutura de Logs', 2)
    estrutura_logs = [
        'logs/backup_YYYYMMDD.log: Log diário',
        'Formato: backup_20231201.log para 01/12/2023',
        'Rotação Automática: Novo arquivo a cada dia',
        'Retenção: Sem limite (depende de espaço em disco)',
        'Localização: Pasta "logs" no diretório da aplicação'
    ]
    for item in estrutura_logs:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('10.2 Formato e Níveis', 2)
    formato_logs = [
        'Formato: TIMESTAMP - LEVEL - MESSAGE',
        'Exemplo: 2023-12-01 02:00:00,123 - INFO - Backup iniciado',
        'Níveis:',
        '  • INFO: Operações normais',
        '  • WARNING: Situações anormais',
        '  • ERROR: Falhas críticas',
        '  • DEBUG: Informações detalhadas (se habilitado)',
        'Codificação: UTF-8 para suporte a acentos'
    ]
    for item in formato_logs:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('10.3 Rotação de Logs', 2)
    rotacao_logs = [
        'Diária: Novo arquivo a cada meia-noite',
        'Nomeação: Inclui data no formato YYYYMMDD',
        'Backup: Logs antigos mantidos indefinidamente',
        'Performance: Escrita eficiente em arquivo',
        'Integridade: Flush automático após cada entrada'
    ]
    for item in rotacao_logs:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('10.4 Análise de Logs', 2)
    analise_logs = [
        'Localização: Pasta "logs" no diretório do aplicativo',
        'Ferramentas: Qualquer editor de texto ou IDE',
        'Padrões a Monitorar:',
        '  • "ERROR" - Para identificar falhas',
        '  • "WARNING" - Para possíveis problemas',
        '  • "Backup concluído" - Para confirmações',
        '  • "Velocidade" - Para performance',
        'Manutenção: Limpeza periódica recomendada'
    ]
    for item in analise_logs:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_page_break()
    
    # 11. SISTEMA DE NOTIFICAÇÕES
    doc.add_heading('11. SISTEMA DE NOTIFICAÇÕES', 1)
    
    doc.add_heading('11.1 Configuração SMTP', 2)
    smtp = [
        'Gmail (Recomendado):',
        '  • Servidor: smtp.gmail.com',
        '  • Porta: 587 (TLS)',
        '  • Autenticação: Email + App Password',
        'Outlook/Office 365:',
        '  • Servidor: smtp.office365.com',
        '  • Porta: 587',
        'Outros Servidores:',
        '  • Consulte documentação do provedor',
        'Segurança: TLS obrigatório para todas conexões'
    ]
    for item in smtp:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('11.2 Templates de Email', 2)
    templates = [
        'Formato: HTML com CSS inline',
        'Cores: Verde para sucesso, vermelho para erro',
        'Informações Incluídas:',
        '  • Status (✅ Sucesso / ❌ Erro)',
        '  • Data e hora',
        '  • Nome do servidor',
        '  • Endereço IP e porta',
        '  • Nome do arquivo de backup',
        '  • Log do backup (se configurado)',
        'Personalização: Templates fixos (personalizável no futuro)'
    ]
    for item in templates:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('11.3 Condições de Envio', 2)
    condicoes = [
        'Sucesso: Backup completado com sucesso',
        'Erro: Falha em qualquer etapa do backup',
        'Configurável: Pode desativar sucesso ou erro',
        'Log Incluso: Opção de incluir últimas linhas do log',
        'Limite: Sem limite de envios',
        'Frequência: A cada execução de backup'
    ]
    for item in condicoes:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('11.4 Segurança e Autenticação', 2)
    seguranca_email = [
        'Armazenamento: Senhas em texto no JSON (criptografia futura)',
        'Tokens: Recomendado usar "App Passwords" para Gmail',
        'Conexão: TLS obrigatório',
        'Autenticação: LOGIN ou PLAIN',
        'Portas Seguras: 587 (TLS) ou 465 (SSL)',
        'Firewall: Portas SMTP devem estar abertas'
    ]
    for item in seguranca_email:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_page_break()
    
    # 12. MONITORAMENTO EM TEMPO REAL
    doc.add_heading('12. MONITORAMENTO EM TEMPO REAL', 1)
    
    doc.add_heading('12.1 Status de Servidores', 2)
    status_tempo_real = [
        'Atualização Automática: Intervalo configurável',
        'Indicadores Visuais: Cores e ícones',
        'Informações Detalhadas:',
        '  • Status atual (Online/Offline)',
        '  • Última verificação',
        '  • Tempo de resposta',
        '  • Detalhes de ping/porta/HTTP',
        'Histórico: Mantém últimas verificações'
    ]
    for item in status_tempo_real:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('12.2 Progresso de Backups', 2)
    progresso = [
        'Barra de Progresso: Visualização gráfica',
        'Porcentagem: Atualizada em tempo real',
        'Estimativa: Baseada no tamanho total',
        'Atualização: A cada 5% de progresso',
        'Finalização: 100% ao completar',
        'Cancelamento: Reseta para 0%'
    ]
    for item in progresso:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('12.3 Velocidade de Download', 2)
    velocidade = [
        'Cálculo em Tempo Real: KB/s atual',
        'Gráfico: Barra de velocidade proporcional',
        'Limite Visual: Mostra relação com limite configurado',
        'Atualização: A cada bloco de dados',
        'Média: Não calculada (apenas instantânea)',
        'Máxima: Não registrada (futura implementação)'
    ]
    for item in velocidade:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('12.4 Indicadores Visuais', 2)
    indicadores = [
        'Cores:',
        '  • Verde: Operação normal',
        '  • Laranja: Atenção/limite',
        '  • Vermelho: Erro/crítico',
        '  • Cinza: Inativo/desabilitado',
        'Barras:',
        '  • Progresso: Verde (download)',
        '  • Velocidade: Laranja (limite)',
        'Ícones: Emojis para fácil identificação',
        'Textos: Descrições claras e concisas'
    ]
    for item in indicadores:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_page_break()
    
    # 13. GERENCIAMENTO DE CONFIGURAÇÕES
    doc.add_heading('13. GERENCIAMENTO DE CONFIGURAÇÕES', 1)
    
    doc.add_heading('13.1 Arquivo settings.json', 2)
    settings_json = [
        'Localização: configs/settings.json',
        'Formato: JSON com indentação 4 espaços',
        'Codificação: UTF-8',
        'Backup Automático: Não (recomenda-se backup manual)',
        'Validação: Checagem na carga',
        'Compatibilidade: Mantida entre versões menores'
    ]
    for item in settings_json:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('13.2 Estrutura de Dados', 2)
    doc.add_paragraph('Exemplo completo do arquivo settings.json:')
    
    json_exemplo = '''{
    "servers": [
        {
            "name": "Servidor Principal",
            "ip_address": "192.168.150.2",
            "port": 80,
            "backup_path": "/backup.gz",
            "protocol": "http",
            "username": null,
            "password": null,
            "active": true,
            "last_status": "Online",
            "last_check": "2023-12-01T02:00:00"
        }
    ],
    "schedule": {
        "enabled": true,
        "hour": 2,
        "minute": 0,
        "days": [0, 1, 2, 3, 4],
        "run_on_startup": false,
        "run_in_background": true
    },
    "settings": {
        "compression": "GZ",
        "max_backup_files": 10,
        "backup_folder": "backups",
        "network_speed_limit": null,
        "verify_integrity": true,
        "delete_old_backups": true,
        "notification_enabled": true,
        "start_with_windows": false,
        "minimize_to_tray": true,
        "auto_check_status": true,
        "check_interval": 300,
        "email_enabled": false,
        "email_from": "",
        "email_to": "",
        "email_smtp_server": "smtp.gmail.com",
        "email_smtp_port": 587,
        "email_password": "",
        "email_send_log": true,
        "email_send_on_success": true,
        "email_send_on_error": true
    },
    "selected_server": "Servidor Principal"
}'''
    
    doc.add_paragraph(json_exemplo, style='Normal')
    
    doc.add_heading('13.3 Backup de Configurações', 2)
    backup_config = [
        'Importância: Configurações não são versionadas automaticamente',
        'Frequência: Após cada alteração significativa',
        'Local: Diretório separado ou sistema de versionamento',
        'Nome: Incluir data no nome do arquivo',
        'Exemplo: settings_backup_20231201.json',
        'Restauração: Substituir arquivo settings.json'
    ]
    for item in backup_config:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('13.4 Migração entre Versões', 2)
    migracao = [
        'Compatibilidade: Versões menores mantêm compatibilidade',
        'Backup: Sempre fazer backup antes de atualizar',
        'Verificação: Checar se todas configurações foram mantidas',
        'Problemas Comuns:',
        '  • Campos novos podem faltar',
        '  • Valores padrão são aplicados automaticamente',
        '  • Servidores são preservados',
        'Teste: Verificar funcionamento após migração'
    ]
    for item in migracao:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_page_break()
    
    # 14. SISTEMA DE TRAY/NOTIFICAÇÃO
    doc.add_heading('14. SISTEMA DE TRAY/NOTIFICAÇÃO', 1)
    
    doc.add_heading('14.1 Ícone de Sistema', 2)
    icone_sistema = [
        'Localização: Bandeja do sistema (systray)',
        'Visibilidade: Sempre visível quando minimizado',
        'Ícone: Ícone padrão do PyQt6',
        'Tooltip: "BACKUP MaxSAP v5.0"',
        'Comportamento:',
        '  • Clique simples: Nenhuma ação',
        '  • Duplo-clique: Restaura janela',
        '  • Clique direito: Menu contextual'
    ]
    for item in icone_sistema:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('14.2 Menu de Contexto', 2)
    menu_contexto = [
        'Mostrar: Restaura a janela principal',
        'Separador: Linha divisória',
        'Sair: Encerra completamente a aplicação',
        'Acesso: Clique direito no ícone do tray',
        'Atualização: Estático (não muda dinamicamente)',
        'Expandibilidade: Pode ser estendido no futuro'
    ]
    for item in menu_contexto:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('14.3 Minimização para Tray', 2)
    minimizacao = [
        'Configurável: Ativa/desativa nas configurações',
        'Comportamento ao Fechar:',
        '  • Se ativo: Minimiza para tray',
        '  • Se inativo: Encerra aplicação',
        'Diálogo: Oferece escolha ao fechar janela',
        'Opções:',
        '  • Sair completamente',
        '  • Minimizar para bandeja',
        '  • Cancelar fechamento'
    ]
    for item in minimizacao:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('14.4 Notificações do Sistema', 2)
    notificacoes_sistema = [
        'Tipo: Balões de notificação do Windows',
        'Ocorrências:',
        '  • Início de backup',
        '  • Conclusão de backup',
        '  • Erro no backup',
        '  • Mudança de status do servidor',
        'Duração: Configuração padrão do sistema',
        'Som: Depende das configurações do Windows',
        'Configurável: Ativa/desativa nas configurações'
    ]
    for item in notificacoes_sistema:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_page_break()
    
    # 15. TROUBLESHOOTING
    doc.add_heading('15. TROUBLESHOOTING', 1)
    
    doc.add_heading('15.1 Problemas Comuns', 2)
    
    doc.add_heading('Problema: "Falha na conexão"', 3)
    solucao1 = [
        '1. Verificar se o servidor está online',
        '2. Confirmar porta e protocolo (HTTP/HTTPS)',
        '3. Verificar firewall/antivírus',
        '4. Testar manualmente no navegador:',
        '   http://IP:PORT/caminho',
        '5. Verificar logs do servidor SAP'
    ]
    for item in solucao1:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('Problema: "Timeout no download"', 3)
    solucao2 = [
        '1. Aumentar limite de velocidade ou definir como ilimitado',
        '2. Verificar estabilidade da rede',
        '3. Confirmar tamanho do arquivo no servidor',
        '4. Aumentar timeout nas configurações',
        '5. Considerar backup fora do horário comercial'
    ]
    for item in solucao2:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('Problema: "Arquivo corrompido"', 3)
    solucao3 = [
        '1. Ativar verificação de integridade',
        '2. Verificar espaço em disco',
        '3. Testar manualmente o arquivo .gz/.zip',
        '4. Verificar logs do servidor SAP',
        '5. Tentar download manual para comparar'
    ]
    for item in solucao3:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('15.2 Diagnóstico de Erros', 2)
    diagnostico = [
        'Logs: Sempre verificar arquivo de log do dia',
        'Console: Executar via terminal para ver erros',
        'Testes Incrementais:',
        '  • Primeiro teste de conexão',
        '  • Depois teste de download pequeno',
        '  • Finalmente backup completo',
        'Ferramentas Externas:',
        '  • ping, telnet, curl para testar conexão',
        '  • Process Explorer para ver threads'
    ]
    for item in diagnostico:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('15.3 Logs para Análise', 2)
    analise_erros = [
        'Localização: logs/backup_YYYYMMDD.log',
        'Comandos Úteis (Linux/Mac/Git Bash):',
        '  # Ver últimos erros:',
        '  grep -i "error" logs/backup_*.log | tail -20',
        '  # Ver backups recentes:',
        '  grep -i "backup concluído" logs/backup_*.log',
        '  # Ver tempo de execução:',
        '  grep -i "velocidade" logs/backup_*.log',
        'Windows PowerShell:',
        '  Select-String -Path logs\\*.log -Pattern "error"',
        '  Get-Content logs\\*.log | Select-String "concluído"'
    ]
    for item in analise_erros:
        doc.add_paragraph(item)
    
    doc.add_heading('15.4 Procedimentos de Recuperação', 2)
    recuperacao = [
        'Backup Falho:',
        '  • Verificar espaço em disco',
        '  • Testar conexão com servidor',
        '  • Tentar backup manual',
        '  • Verificar logs do servidor SAP',
        'Aplicação Travada:',
        '  • Fechar via Gerenciador de Tarefas',
        '  • Verificar se há processos Python pendentes',
        '  • Reiniciar aplicação',
        'Configuração Corrompida:',
        '  • Restaurar backup do settings.json',
        '  • Usar configuração padrão',
        '  • Recriar servidores manualmente'
    ]
    for item in recuperacao:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph()
            p.add_run(item).bold = True
    
    doc.add_page_break()
    
    # 16. SEGURANÇA
    doc.add_heading('16. SEGURANÇA', 1)
    
    doc.add_heading('16.1 Armazenamento de Credenciais', 2)
    credenciais = [
        'Formato: Texto plano no arquivo settings.json',
        'Riscos: Acesso ao arquivo = acesso às credenciais',
        'Recomendações:',
        '  • Restringir permissões do arquivo',
        '  • Usar App Passwords em vez de senhas principais',
        '  • Considerar criptografia futura',
        '  • Não usar credenciais de administrador',
        'Email: Token de aplicativo para serviços como Gmail'
    ]
    for item in credenciais:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('16.2 Comunicação de Rede', 2)
    seguranca_rede = [
        'Protocolos: HTTP e HTTPS suportados',
        'Recomendação: Sempre usar HTTPS quando disponível',
        'Validação SSL: Básica (sem validação de certificado customizada)',
        'Firewall:',
        '  • Portas de saída devem estar abertas',
        '  • Exceções para IPs dos servidores SAP',
        '  • Considerar VPN para acesso remoto',
        'Proxies: Não suportados atualmente'
    ]
    for item in seguranca_rede:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('16.3 Práticas Recomendadas', 2)
    praticas = [
        'Ambiente de Produção:',
        '  • Executar em servidor dedicado',
        '  • Usar conta de serviço com privilégios mínimos',
        '  • Monitorar logs regularmente',
        '  • Fazer backup das configurações',
        'Credenciais:',
        '  • Rotação periódica de senhas',
        '  • Uso de autenticação de dois fatores onde possível',
        '  • Armazenamento seguro do settings.json',
        'Rede:',
        '  • Segmentar rede de produção',
        '  • Usar VLANs para isolamento',
        '  • Monitorar tráfego de backup'
    ]
    for item in praticas:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph()
            p.add_run(item).bold = True
    
    doc.add_heading('16.4 Considerações de Firewall', 2)
    firewall = [
        'Portas de Saída Necessárias:',
        '  • HTTP: 80',
        '  • HTTPS: 443',
        '  • SMTP: 587 (TLS) ou 465 (SSL)',
        '  • ICMP: Para ping (opcional)',
        'Regras Recomendadas:',
        '  • Permitir apenas para IPs específicos dos servidores SAP',
        '  • Restringir por horário comercial se aplicável',
        '  • Logar tentativas de conexão rejeitadas',
        'Teste:',
        '  • Testar conexão com firewall ativo',
        '  • Verificar logs do firewall',
        '  • Ajustar regras conforme necessário'
    ]
    for item in firewall:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_page_break()
    
    # 17. API E INTEGRAÇÃO
    doc.add_heading('17. API E INTEGRAÇÃO', 1)
    
    doc.add_heading('17.1 Formato de Configuração JSON', 2)
    doc.add_paragraph('O arquivo settings.json pode ser modificado programaticamente:')
    
    exemplo_api = '''# Exemplo: Adicionar servidor via Python
import json

with open('configs/settings.json', 'r') as f:
    config = json.load(f)

# Adicionar novo servidor
novo_servidor = {
    "name": "Novo Servidor",
    "ip_address": "10.0.0.1",
    "port": 80,
    "backup_path": "/backup.gz",
    "protocol": "http",
    "username": null,
    "password": null,
    "active": true,
    "last_status": "Desconhecido",
    "last_check": null
}

config['servers'].append(novo_servidor)

# Salvar alterações
with open('configs/settings.json', 'w') as f:
    json.dump(config, f, indent=4)'''
    
    doc.add_paragraph(exemplo_api, style='Normal')
    
    doc.add_heading('17.2 Scripting e Automação', 2)
    scripting = [
        'Python: API natural através do arquivo JSON',
        'PowerShell: Manipulação via cmdlets JSON',
        'Bash: Ferramentas como jq para manipulação',
        'Exemplos de Casos:',
        '  • Provisionamento automático de servidores',
        '  • Backup de configurações programado',
        '  • Relatórios baseados em logs',
        '  • Integração com sistemas de monitoramento',
        'Limitações:',
        '  • Não há API REST interna',
        '  • Alterações requerem reinício da aplicação',
        '  • Validação mínima em alterações externas'
    ]
    for item in scripting:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('17.3 Linha de Comando', 2)
    cli = [
        'Iniciar minimizado:',
        '  python backup_maxsap.py --minimized',
        'Verificar dependências:',
        '  pip install -r requirements.txt',
        'Executar em modo diagnóstico:',
        '  python backup_maxsap.py --debug',
        'Exportar configurações:',
        '  cp configs/settings.json settings_backup.json',
        'Importar configurações:',
        '  cp settings_backup.json configs/settings.json'
    ]
    for item in cli:
        doc.add_paragraph(item)
    
    doc.add_heading('17.4 Integração com Sistemas Externos', 2)
    integracao = [
        'Sistemas de Monitoramento:',
        '  • Nagios/Zabbix: Monitorar via logs ou processos',
        '  • PRTG: Sensores personalizados',
        '  • Grafana: Dashboard baseado em logs',
        'Sistemas de Backup:',
        '  • Integração com backup do próprio backup',
        '  • Sincronização com storages em nuvem',
        '  • Versionamento de arquivos de backup',
        'Automação:',
        '  • Agendadores do SO (Task Scheduler/cron)',
        '  • Pipelines CI/CD',
        '  • Sistemas de orquestração'
    ]
    for item in integracao:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph()
            p.add_run(item).bold = True
    
    doc.add_page_break()
    
    # 18. MANUTENÇÃO
    doc.add_heading('18. MANUTENÇÃO', 1)
    
    doc.add_heading('18.1 Atualizações', 2)
    atualizacoes = [
        'Frequência: Conforme novas versões disponíveis',
        'Procedimento:',
        ' 1. Fazer backup do settings.json',
        ' 2. Fazer backup dos logs importantes',
        ' 3. Parar a aplicação',
        ' 4. Substituir arquivos',
        ' 5. Reiniciar aplicação',
        ' 6. Verificar funcionamento',
        'Teste:',
        ' • Testar backup manual',
        ' • Verificar agendamento',
        ' • Confirmar notificações',
        ' • Validar logs'
    ]
    for item in atualizacoes:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('18.2 Backup de Configurações', 2)
    manutencao_backup = [
        'Importância: Configurações não são auto-backupeadas',
        'Frequência: Semanal ou após cada alteração',
        'Local:',
        ' • Sistema de versionamento (Git)',
        ' • Storage em nuvem',
        ' • Servidor de arquivos',
        'Conteúdo:',
        ' • settings.json',
        ' • Logs importantes',
        ' • Scripts de configuração',
        'Retenção: 30-90 dias dependendo da política'
    ]
    for item in manutencao_backup:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('18.3 Limpeza de Arquivos', 2)
    limpeza = [
        'Backups Antigos:',
        ' • Automática via rotação configurada',
        ' • Manual quando necessário',
        'Logs:',
        ' • Rotação diária automática',
        ' • Limpeza manual periódica',
        ' • Considerar retenção legal',
        'Arquivos Temporários:',
        ' • Não utilizados pela aplicação',
        ' • Limpeza do SO responsável',
        'Recomendações:',
        ' • Monitorar espaço em disco',
        ' • Automatizar limpeza via scripts',
        ' • Manter histórico adequado'
    ]
    for item in limpeza:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('18.4 Monitoramento de Desempenho', 2)
    desempenho = [
        'Métricas a Monitorar:',
        ' • Uso de CPU durante backups',
        ' • Uso de memória',
        ' • Espaço em disco para backups',
        ' • Velocidade de download',
        ' • Tempo de execução dos backups',
        'Ferramentas:',
        ' • Monitor de Recursos do Windows',
        ' • Scripts de monitoramento customizados',
        ' • Sistemas de monitoramento corporativos',
        'Otimizações:',
        ' • Ajustar limite de velocidade',
        ' • Agendar fora do horário de pico',
        ' • Considerar compressão diferente',
        ' • Avaliar necessidade de mais recursos'
    ]
    for item in desempenho:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_page_break()
    
    # 19. FAQ - PERGUNTAS FREQUENTES
    doc.add_heading('19. FAQ - PERGUNTAS FREQUENTES', 1)
    
    doc.add_heading('19.1 Configuração', 2)
    
    doc.add_heading('P: Como adiciono um novo servidor?', 3)
    doc.add_paragraph('R: Clique em "➕ Adicionar" no painel de servidores, preencha os dados e clique em "Testar Conexão" antes de salvar.')
    
    doc.add_heading('P: Como configuro o agendamento?', 3)
    doc.add_paragraph('R: Clique em "📅 Configurar Agendamento", selecione dias, horário e ative o agendamento.')
    
    doc.add_heading('P: Onde são salvos os backups?', 3)
    doc.add_paragraph('R: Na pasta "backups" no mesmo diretório da aplicação, mas pode ser alterado nas configurações.')
    
    doc.add_heading('19.2 Operação', 2)
    
    doc.add_heading('P: Posso pausar um backup em andamento?', 3)
    doc.add_paragraph('R: Sim, use o botão "⏸️ Pausar" e "▶️ Retomar" para controlar o backup.')
    
    doc.add_heading('P: Como faço backup de todos os servidores?', 3)
    doc.add_paragraph('R: Use o botão "📦 Backup Todos" para processar todos os servidores em sequência.')
    
    doc.add_heading('P: O sistema funciona com janela minimizada?', 3)
    doc.add_paragraph('R: Sim, tanto o agendamento quanto os backups em andamento funcionam em background.')
    
    doc.add_heading('19.3 Problemas Técnicos', 2)
    
    doc.add_heading('P: O backup falha com timeout, o que fazer?', 3)
    doc.add_paragraph('R: Aumente o limite de velocidade ou defina como ilimitado nas configurações de rede.')
    
    doc.add_heading('P: Não recebo emails de notificação, por quê?', 3)
    doc.add_paragraph('R: Verifique: 1) Email habilitado nas configurações, 2) Credenciais corretas, 3) Firewall permite SMTP.')
    
    doc.add_heading('P: Como vejo os logs de erro?', 3)
    doc.add_paragraph('R: Acesse a pasta "logs" e abra o arquivo do dia atual com qualquer editor de texto.')
    
    doc.add_heading('19.4 Melhores Práticas', 2)
    
    doc.add_heading('P: Qual é o melhor horário para agendar backups?', 3)
    doc.add_paragraph('R: Fora do horário comercial, normalmente entre 02:00 e 06:00, quando há menos tráfego na rede.')
    
    doc.add_heading('P: Quantos backups devo manter?', 3)
    doc.add_paragraph('R: Recomenda-se 7-30 backups, dependendo do espaço em disco e política de retenção da empresa.')
    
    doc.add_heading('P: Devo usar HTTP ou HTTPS?', 3)
    doc.add_paragraph('R: Sempre HTTPS quando disponível, para segurança dos dados durante a transferência.')
    
    doc.add_page_break()
    
    # 20. SUPORTE E CONTATO
    doc.add_heading('20. SUPORTE E CONTATO', 1)
    
    doc.add_heading('20.1 Canais de Suporte', 2)
    suporte = [
        'Documentação: Este documento e comentários no código',
        'Issues: Sistema de tracking de problemas (se disponível)',
        'Email: Contato do desenvolvedor',
        'Comunidade: Fórum ou grupo de usuários (futuro)',
        'Escalação: Para problemas críticos em produção'
    ]
    for item in suporte:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    doc.add_heading('20.2 Política de Atualização', 2)
    politica = [
        'Versões:',
        ' • Maior: Mudanças significativas, pode quebrar compatibilidade',
        ' • Menor: Novas funcionalidades, compatível com versões anteriores',
        ' • Patch: Correções de bugs, altamente compatível',
        'Frequência:',
        ' • Atualizações de segurança: Imediatas',
        ' • Novas funcionalidades: Trimestral',
        ' • Correções de bugs: Conforme necessário',
        'Notificação:',
        ' • Changelog incluído na distribuição',
        ' • Email para usuários registrados (futuro)',
        ' • Notificação na aplicação (futuro)'
    ]
    for item in politica:
        if '•' in item:
            p = doc.add_paragraph(style='List Bullet 2')
            p.add_run(item.replace('• ', ''))
        else:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(item)
    
    doc.add_heading('20.3 Contribuições', 2)
    contribuicoes = [
        'Código: Pull requests são bem-vindos',
        'Documentação: Correções e melhorias',
        'Traduções: Suporte a novos idiomas',
        'Testes: Reporte de bugs e sugestões',
        'Doação: Manutenção do projeto (futuro)',
        'Licença: Software proprietário, contate o desenvolvedor'
    ]
    for item in contribuicoes:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(item)
    
    # Adicionar rodapé com informações finais
    doc.add_page_break()
    
    final = doc.add_heading('BACKUP MaxSAP v5.0', 0)
    final.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    info_final = [
        'Esta documentação foi gerada automaticamente em: ' + datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
        '',
        '© 2023 LUCAS G TECH. Todos os direitos reservados.',
        '',
        'Confidencial: Este documento é para uso interno da organização.',
        'Distribuição controlada: Não distribuir sem autorização.',
        '',
        'Versão do Documento: 1.0',
        'Correspondente à Versão do Software: 5.0'
    ]
    
    for linha in info_final:
        p = doc.add_paragraph(linha)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Salvar documento
    nome_arquivo = 'BACKUP_MaxSAP_Documentacao_Completa.docx'
    doc.save(nome_arquivo)
    
    print(f"✅ Documentação criada com sucesso: {nome_arquivo}")
    print(f"📄 Total de páginas: Aproximadamente {len(doc.element.xpath('//w:p')) // 50} páginas")
    print(f"📊 Seções incluídas: 20 seções principais")
    
    return nome_arquivo

if __name__ == "__main__":
    try:
        # Instalar a biblioteca python-docx se não estiver instalada
        try:
            from docx import Document
        except ImportError:
            print("Instalando python-docx...")
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
            from docx import Document
        
        arquivo = criar_documentacao_word()
        print(f"\n🎉 Documentação completa salva como: {arquivo}")
        print("\n📋 Resumo do conteúdo:")
        print("• 20 capítulos completos")
        print("• Instalação e configuração")
        print("• Guia do usuário detalhado")
        print("• Troubleshooting e FAQ")
        print("• Informações de suporte")
        
    except Exception as e:
        print(f"❌ Erro ao criar documentação: {e}")
        print("\n🔧 Solução alternativa:")
        print("1. Instale manualmente: pip install python-docx")
        print("2. Execute o script novamente")
        print("3. Ou copie o conteúdo desta conversa para um documento Word manualmente")