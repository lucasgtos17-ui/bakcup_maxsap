# 📚 Documentação Completa - Backup MaxSAP

## Índice
1. [Visão Geral](#visão-geral)
2. [Instalação](#instalação)
3. [Início Rápido](#início-rápido)
4. [Funcionalidades Principais](#funcionalidades-principais)
5. [Configuração Detalhada](#configuração-detalhada)
6. [Uso do Programa](#uso-do-programa)
7. [Agendamento Automático](#agendamento-automático)
8. [Emails e Notificações](#emails-e-notificações)
9. [Troubleshooting](#troubleshooting)
10. [FAQ](#faq)

---

## Visão Geral

**Backup MaxSAP** é uma aplicação desktop profissional para gerenciamento automático de backups em servidores MaxSAP. O programa oferece:

- ✅ Backup manual e automático de múltiplos servidores
- ✅ Monitoramento em tempo real das velocidades de transferência
- ✅ Verificação de integridade de arquivos
- ✅ Agendamento inteligente por dia da semana
- ✅ Notificações por email de sucesso/erro
- ✅ Histórico completo de backups realizados
- ✅ Log detalhado de todas as operações
- ✅ Interface gráfica intuitiva e moderna
- ✅ Compressão GZ e ZIP configurável

### Requisitos do Sistema

| Requisito | Especificação |
|-----------|---------------|
| **SO** | Windows 7, 8, 10, 11 (64-bit) |
| **Processador** | Intel/AMD 2.0 GHz ou superior |
| **RAM** | 512 MB mínimo (recomendado 2 GB) |
| **Espaço em Disco** | 100 MB para programa + espaço para backups |
| **Conexão de Rede** | Acesso HTTP/HTTPS aos servidores MaxSAP |

---

## Instalação

### Opção 1: Instalação Simples (Recomendada)

1. **Baixe o arquivo**: `BackupMaxSAP.exe`
2. **Clique duplo** para executar
3. **Pronto!** O programa iniciará automaticamente

### Opção 2: Executar a Partir de Pendrive

1. Copie `BackupMaxSAP.exe` para um pendrive
2. Execute em qualquer máquina Windows 64-bit
3. Nenhuma instalação é necessária

### Opção 3: Criar Atalho no Desktop

1. Clique com botão direito em `BackupMaxSAP.exe`
2. Selecione "Enviar para" → "Desktop (criar atalho)"
3. Clique no atalho sempre que quiser usar

### Primeiro Uso

Na primeira execução, o programa criará automaticamente:
```
📁 backup_maxsap/
  ├── 📁 backups/        (onde os arquivos serão salvos)
  ├── 📁 logs/           (log de todas as operações)
  ├── 📁 configs/        (configurações salvas)
  └── 📁 assets/         (recursos do programa)
```

---

## Início Rápido

### 1. Adicionar um Servidor

```
1. Clique em "➕ Adicionar Servidor"
2. Preencha os dados:
   - Nome: Identificação do servidor (ex: "SERVIDOR_PRODUÇAO")
   - IP Address: 192.168.1.100
   - Porta: 80 (padrão HTTP) ou 443 (HTTPS)
   - Protocolo: http ou https
   - Caminho de Backup: /backup.gz
   - Usuário: (opcional) seu_usuario
   - Senha: (opcional) sua_senha
3. Clique "Salvar"
```

### 2. Fazer um Backup Manual

```
1. Selecione o servidor na lista
2. Clique em "🚀 Iniciar"
3. Acompanhe o progresso na tela
4. Arquivo será salvo em: backups/
```

### 3. Configurar Backup Automático

```
1. Clique em "📅 Configurar Agendamento"
2. Ative "Agendamento habilitado"
3. Defina a hora (ex: 02:00 da manhã)
4. Selecione os dias da semana
5. Clique "Ok"
```

---

## Funcionalidades Principais

### 🚀 Iniciar Backup

Executa um backup imediato do servidor selecionado.

**O que acontece:**
- Conecta ao servidor via HTTP/HTTPS
- Faz download do arquivo de backup
- Verifica integridade (se habilitado)
- Salva em `backups/` com timestamp
- Limpa backups antigos (se configurado)

**Status Visual:**
- 🟢 Verde = Sucesso
- 🟡 Amarelo = Processando
- 🔴 Vermelho = Erro

### ⏸️ Pausar

Para momentaneamente o backup em execução.

**Nota:** Você pode clicar em "▶️ Retomar" para continuar

### ⏹️ Parar

Cancela completamente o backup em execução.

**Atenção:** Arquivo parcial será deletado

### 📦 Backup Todos

Executa backup em sequência para todos os servidores configurados.

**Comportamento:**
- Inicia o primeiro servidor
- Aguarda conclusão
- Inicia o próximo
- Envia email final (se configurado)

### ⏰ Agendamento

Executa backups automaticamente em dias e horários específicos.

**Exemplo de Agenda:**
```
Segunda  ✓
Terça    ✓
Quarta   ✓
Quinta   ✓
Sexta    ✓
Sábado   ✗
Domingo  ✗

Horário: 02:00 (madrugada)
```

### 📊 Status dos Servidores

Mostra em tempo real:
- Status de conexão (Online/Offline)
- Última verificação
- Velocidade atual
- Progresso da transferência

### 📜 Histórico de Backups

Lista todos os backups realizados com:
- Data e hora
- Arquivo de saída
- Tamanho do arquivo
- Status (sucesso/erro)
- Tempo decorrido

---

## Configuração Detalhada

### ⚙️ Configurações Gerais

Clique em "⚙️ Configurações Gerais" para acessar:

#### Aba: Geral

| Setting | Descrição | Padrão |
|---------|-----------|--------|
| **Pasta de Backup** | Onde salvar os backups | `backups/` |
| **Compressão** | Formato GZ ou ZIP | GZ |
| **Máximo de Backups** | Quantos arquivos manter | 10 |
| **Iniciar com Windows** | Executar ao ligar PC | Desativado |
| **Minimizar na Bandeja** | Esconder na barra de tarefas | Ativado |
| **Verificação Automática** | Testar status a cada X minutos | 5 min |

#### Aba: Desempenho

| Setting | Descrição | Padrão |
|---------|-----------|--------|
| **Limite de Velocidade** | KB/s máximo (0 = ilimitado) | 0 |
| **Timeout de Conexão** | Segundos até dar erro | 300 |
| **Verificar Integridade** | Validar arquivo após download | Ativado |

#### Aba: Notificações

| Setting | Descrição | Padrão |
|---------|-----------|--------|
| **Notificações Ativas** | Mostrar avisos na tela | Ativado |
| **Email em Sucesso** | Notificar quando backup OK | Desativado |
| **Email em Erro** | Notificar quando há falha | Ativado |
| **Enviar Log por Email** | Anexar log completo | Ativado |

#### Aba: Email (Email Settings)

Para receber notificações por email:

```
1. Ative "Enviar notificações por email"
2. Configure SMTP:
   - Servidor: smtp.gmail.com (para Gmail)
   - Porta: 587
   - Seu Email: seu_email@gmail.com
   - Senha: sua_senha_app
3. Email Destino: email_para_notificacoes@gmail.com
4. Clique "Testar Conexão"
5. Salve as configurações
```

**Configurações por Provedor:**

**Gmail:**
```
Servidor: smtp.gmail.com
Porta: 587
Email: seu_email@gmail.com
Senha: Gerar "Senha de App" em: 
  myaccount.google.com/apppasswords
```

**Outlook:**
```
Servidor: smtp-mail.outlook.com
Porta: 587
Email: seu_email@outlook.com
Senha: sua_senha_outlook
```

**Servidor Corporativo:**
```
Servidor: mail.seudominio.com
Porta: 587 ou 25
Email: usuario@empresa.com
Senha: sua_senha
```

---

## Uso do Programa

### Tela Principal

```
┌───────────────────────────────────┐
│  Backup MaxSAP v1.0              │
├───────────────────────────────────┤
│                                   │
│  [Lado Esquerdo]     [Lado Direito]
│                                   │
│  📋 Lista de          🚀 Iniciar  │
│     Servidores       ⏸️ Pausar   │
│                      ⏹️ Parar    │
│  Detalhes:           📦 Backup   │
│  - IP                  Todos     │
│  - Porta             📅 Agendar  │
│  - Status            ⚙️ Config.  │
│                      📜 Histórico│
│  [+] Adicionar       ❌ Remover  │
│                                   │
│  Progresso:                        │
│  [████████░░░] 65%                │
│                                   │
│  Status:                           │
│  ✅ Backup concluído              │
│  Velocidade: 5.2 MB/s             │
│                                   │
└───────────────────────────────────┘
```

### Adicionando Servidores

**Clique em "➕ Adicionar Servidor"**

```
┌─────────────────────────────────────┐
│ Adicionar Novo Servidor             │
├─────────────────────────────────────┤
│                                     │
│ Nome: [___________________]         │
│   Identificação única do servidor   │
│                                     │
│ IP Address: [___________________]   │
│   Ex: 192.168.1.100                 │
│                                     │
│ Porta: [____]                       │
│   HTTP: 80 | HTTPS: 443             │
│                                     │
│ Protocolo: [HTTP  ▼]                │
│   HTTP ou HTTPS                     │
│                                     │
│ Caminho de Backup: [____________]   │
│   Ex: /backup.gz ou /maxsap/backup  │
│                                     │
│ Usuário (opcional): [_____________] │
│                                     │
│ Senha (opcional): [________________]│
│                                     │
│          [✓ Salvar]  [✗ Cancelar]  │
│                                     │
└─────────────────────────────────────┘
```

**Campos Obrigatórios:**
- Nome
- IP Address
- Porta
- Protocolo
- Caminho de Backup

**Campos Opcionais:**
- Usuário (se servidor requer autenticação)
- Senha (se servidor requer autenticação)

### Editando um Servidor

1. Selecione o servidor na lista
2. Clique em "✏️ Editar" (botão surge quando selecionado)
3. Faça as alterações
4. Clique "Salvar"

### Removendo um Servidor

1. Selecione o servidor
2. Clique em "❌ Remover"
3. Confirme a exclusão
4. Servidor será deletado permanentemente

---

## Agendamento Automático

### Como Funciona

O agendamento permite que backups sejam executados automaticamente em horários específicos.

**Exemplo prático:**
```
Toda terça, quarta e quinta-feira
às 02:00 da manhã
→ Executa automaticamente backup de todos os servidores
→ Envia email se configurado
→ Registra tudo no log
```

### Configurando o Agendamento

**Clique em "📅 Configurar Agendamento"**

```
┌──────────────────────────────────┐
│ Configurar Agendamento           │
├──────────────────────────────────┤
│                                  │
│ ☑ Agendamento habilitado        │
│                                  │
│ Hora: [02] h                     │
│ [═════════════════════════════]  │
│ Minuto: [00] m                   │
│ [═════════════════════════════]  │
│                                  │
│ Dias da Semana:                  │
│  ☑ Segunda   ☑ Quinta            │
│  ☑ Terça     ☑ Sexta             │
│  ☑ Quarta    ☐ Sábado            │
│  ☐ Domingo                        │
│                                  │
│     [✓ Ok]  [✗ Cancelar]        │
│                                  │
└──────────────────────────────────┘
```

### Exibição do Agendamento

Na tela principal, você verá:

```
⏰ Agendamento:
Agendado para 02:00 (Seg,Ter,Qua,Qui,Sex,Sab,Dom)
```

Isto significa:
- Horário: 02:00 (2 da manhã)
- Dias: Segunda a Domingo (todos os dias)

---

## Emails e Notificações

### Configurando Email

**Pré-requisitos:**
- Conta de email ativa
- Conhecer servidor SMTP do seu provedor
- Senha da conta

**Passo a Passo:**

1. **Clique em "⚙️ Configurações Gerais"**
2. **Vá à aba "Email"**
3. **Preencha os dados:**

   ```
   SMTP Server: smtp.gmail.com
   SMTP Port: 587
   Email (From): seu_email@gmail.com
   Senha: sua_senha_app
   Email (To): notificacoes@empresa.com
   ```

4. **Clique "Testar Conexão"** (opcional mas recomendado)
5. **Ative as notificações** que deseja receber
6. **Salve**

### Tipos de Notificações

**✅ Sucesso:**
- Enviado quando backup é concluído com sucesso
- Inclui: arquivo, tamanho, tempo

**❌ Erro:**
- Enviado quando backup falha
- Inclui: motivo do erro, detalhes técnicos

**📊 Com Log:**
- Anexa arquivo de log completo do dia
- Útil para auditoria

### Exemplo de Email Recebido

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ BACKUP MAXSAP - SUCESSO

DataHora: 07/02/2026 02:15

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Servidor: SERVIDOR_PRODUCAO
IP: 192.168.1.100

Status: ✅ COMPLETADO COM SUCESSO
Arquivo: backup_SERVIDOR_PRODUCAO_20260207_021500.gz
Tamanho: 2.4 GB
Tempo: 8 minutos 45 segundos
Velocidade: 4.8 MB/s

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Log anexado: backup_20260207.log

```

---

## Troubleshooting

### ❌ Problema: Programa não abre

**Solução 1 - Windows Defender**
- Vá para Segurança do Windows
- Clique "Gerenciar & Configurações"
- Adicione `BackupMaxSAP.exe` à exceção

**Solução 2 - Antivírus**
- Desative temporariamente o antivírus
- Tente executar novamente
- Whitelist o programa se for falso positivo

**Solução 3 - Permissões**
- Clique direito em `BackupMaxSAP.exe`
- Selecione "Executar como administrador"

### ❌ Problema: "Servidor não encontrado"

**Causa:** IP ou nome do servidor está incorreto

**Solução:**
1. Verifique o IP da máquina:
   ```
   No servidor MaxSAP, abra CMD:
   ipconfig
   ```
2. Verifique se o servidor está online
3. Teste a conexão:
   ```
   ping 192.168.1.100
   ```

### ❌ Problema: "Timeout - Conexão expirou"

**Causa:** Servidor está muito lento ou offline

**Solução:**
1. Aumente o timeout em Configurações (padrão 300s)
2. Verifique carga do servidor
3. Verifique velocidade de internet
4. Verifique firewall

### ❌ Problema: "Falha na verificação de integridade"

**Causa:** Arquivo foi corrompido durante download

**Solução:**
1. Desative "Verificar integridade" temporariamente
2. Se erro persistir, o servidor pode estar problemático
3. Verifique espaço em disco

### ❌ Problema: Email não é enviado

**Causa:** Configuração SMTP incorreta

**Solução:**
1. Verifique servidor SMTP (procure no Google: "SMTP Gmail")
2. Verifique porta (geralmente 587 ou 25)
3. Para Gmail: gere "Senha de App" em myaccount.google.com
4. Desative 2FA temporariamente (não recomendado)
5. Clique "Testar Conexão" para validar

### ❌ Problema: Agendamento não executa

**Causa:** Programa não está rodando ou não tem permissões

**Solução:**
1. Ative "Iniciar com Windows" nas configurações
2. Verifique se programa está aberto
3. Verifique log em `logs/backup_YYYYMMDD.log`
4. Reinicie o PC se necessário

### ❌ Problema: Programa fica lento

**Causa:** Limite de velocidade está baixo ou muitos backups

**Solução:**
1. Aumente limite de velocidade em Configurações
2. Faça backup de menos servidores por vez
3. Use "📦 Backup Todos" em vez de individual

---

## FAQ

### P: Posso fazer backup de múltiplos servidores ao mesmo tempo?

**R:** Não, o programa executa em sequência para garantir integridade. Você pode usar "📦 Backup Todos" para automatizar.

### P: Onde ficam os arquivos de backup?

**R:** Na pasta `backups/` relativa ao programa. Você pode mudar em Configurações.

### P: Posso usar com HTTPS?

**R:** Sim! Selecione "https" ao adicionar servidor. Certificados auto-assinados são aceitos.

### P: O programa funciona com autenticação de usuário/senha?

**R:** Sim! Preencha "Usuário" e "Senha" ao adicionar servidor.

### P: Como não perco minha configuração se reinstalar?

**R:** Copie a pasta `configs/` antes de remover. Depois, copie de volta.

### P: Posso usar versão portátil (pendrive)?

**R:** Sim! O EXE é 100% portátil. Copie para pendrive e execute em qualquer máquina.

### P: Qual é o tamanho do backup criado?

**R:** Depende do servidor. O arquivo vem comprimido (GZ ou ZIP), reduzindo tamanho em ~70%.

### P: Posso excluir backups manualmente?

**R:** Sim! Vá em `backups/` e delete. O programa respeita arquivos manuais.

### P: Como aumentar limite de velocidade?

**R:** Em Configurações → Desempenho → Limite de Velocidade (em KB/s).

### P: O programa consome muita memória?

**R:** Não. Usa ~80-150 MB em repouso, até 500 MB durante backup.

### P: Posso fazer backup sem estar logado?

**R:** Não, o programa não roda em background sem a janela ou minimizado para bandeja.

### P: Como restaurar um backup?

**R:** O arquivo é um GZ ou ZIP padrão. Extraia com:
```
7-Zip → Clique direito → Extrair aqui
ou
WinRAR → Clique direito → Extrair
```

### P: Há limite de servidores que posso adicionar?

**R:** Não! Você pode adicionar quantos quiser.

### P: O programa funciona em Linux/Mac?

**R:** Não, versão atual é Windows apenas. Contacte suporte para outras plataformas.

---

## Referência Técnica

### Estrutura de Pastas

```
backup_maxsap/
├── BackupMaxSAP.exe          # Executável principal
├── README.md                 # Leitura rápida
├── DOCUMENTACAO.md           # Este arquivo
├── BUILD_GUIDE.md            # Guia de compilação
├── requirements.txt          # Dependências
├── build_spec.spec           # Config PyInstaller
│
├── backups/                  # 📦 BACKUPS SALVOS
│   ├── backup_SERVIDOR01_20260207.gz
│   ├── backup_SERVIDOR02_20260207.gz
│   └── ...
│
├── logs/                     # 📜 LOGS DE OPERAÇÃO
│   ├── backup_20260207.log
│   ├── backup_20260206.log
│   └── ...
│
├── configs/                  # ⚙️ CONFIGURAÇÕES
│   ├── config.json
│   └── ...
│
└── assets/                   # 🎨 RECURSOS
    ├── icone.png
    └── estilos/
```

### Arquivo de Configuração (config.json)

```json
{
  "servers": [
    {
      "name": "SERVIDOR_PRODUCAO",
      "ip_address": "192.168.1.100",
      "port": 80,
      "backup_path": "/backup.gz",
      "protocol": "http",
      "username": "admin",
      "password": "senha123",
      "active": true,
      "last_check": "2026-02-07T02:15:00"
    }
  ],
  "schedule": {
    "enabled": true,
    "hour": 2,
    "minute": 0,
    "days": [0, 1, 2, 3, 4, 5, 6],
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
    "email_enabled": true,
    "email_smtp_server": "smtp.gmail.com",
    "email_smtp_port": 587,
    "email_from": "seu_email@gmail.com",
    "email_to": "notificacoes@empresa.com"
  }
}
```

### Formato de Log

```
2026-02-07 02:15:30,123 - INFO - Backup MaxSAP iniciado
2026-02-07 02:15:35,456 - INFO - Conectando a SERVIDOR_PRODUCAO (192.168.1.100:80)
2026-02-07 02:15:40,789 - INFO - Download iniciado
2026-02-07 02:16:45,321 - INFO - ✅ Backup concluído com sucesso
2026-02-07 02:16:50,654 - INFO - Arquivo salvo: backup_SERVIDOR_PRODUCAO_20260207_021500.gz
2026-02-07 02:16:55,987 - INFO - Verificando integridade...
2026-02-07 02:16:58,123 - INFO - ✅ Integridade verificada
```

### Requisitos de Rede

| Tipo | Padrão | Alternativa |
|------|--------|-------------|
| Protocolo | HTTP | HTTPS |
| Porta HTTP | 80 | 8080, 3000 |
| Porta HTTPS | 443 | 8443 |
| Timeout | 300s | Configurável |
| Autenticação | Básica | NTLM (não suportado ainda) |

---

## Suporte e Feedback

### Reportar Problema

Se encontrar um bug:
1. Tente reproduzir o erro
2. Copie o conteúdo de `logs/backup_YYYYMMDD.log`
3. Descreva os passos que levaram ao erro
4. Envie para suporte

### Solicitar Funcionalidade

Ideias para melhorias:
- Compressão 7zip
- Suporte a FTP
- Dashboard web
- App mobile
- Backup incremental

---

## Histórico de Versões

### v1.0 (07/02/2026)
- ✅ Release inicial
- ✅ Backup manual e automático
- ✅ Compressão GZ/ZIP
- ✅ Notificações por email
- ✅ Interface moderna
- ✅ Agendamento avançado

---

## Licença e Termos

Este software é fornecido "como está", sem garantias de qualquer tipo. O usuário é responsável por manter backups de seus dados críticos.

**Importante:** Sempre teste o programa em ambiente de desenvolvimento antes de usar em produção.

---

**Desenvolvido com ❤️ | Backup MaxSAP v1.0 | 2026**
