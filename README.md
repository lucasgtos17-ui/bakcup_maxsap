# Backup MaxSAP - Guia de Instalação e Uso

## 📦 Arquivo Compilado

O programa foi compilado para um executável standalone: **BackupMaxSAP.exe** (localizado em `dist/`)

Este EXE contém todas as dependências necessárias e não requer Python ou bibliotecas adicionais instaladas no sistema.

## 🚀 Como Usar

### Opção 1: Executar Diretamente
1. Navegue até a pasta `dist/`
2. Clique duas vezes em `BackupMaxSAP.exe`
3. O programa iniciará imediatamente

### Opção 2: Criar Atalho no Desktop
1. Clique com botão direito em `BackupMaxSAP.exe`
2. Selecione "Enviar para" → "Desktop (criar atalho)"
3. Clique no atalho para executar sempre que desejar

### Opção 3: Iniciar com Windows (Opcional)
Dentro do programa, vá em **⚙️ Configurações Gerais** e ative "Iniciar com Windows"

## 📋 Requisitos do Sistema

- **SO**: Windows 7 ou superior (64-bit)
- **Espaço em disco**: ~100 MB para o programa + espaço para backups
- **RAM**: 512 MB mínimo (recomendado 2 GB)
- **Conexão de rede**: Para fazer backup dos servidores

## 📁 Estrutura de Pastas Criadas

Ao executar o programa, as seguintes pastas serão criadas automaticamente:

```
backup_maxsap/
├── BackupMaxSAP.exe          # Executável principal
├── backups/                  # Local onde os backups serão armazenados
├── logs/                     # Arquivos de log do programa
├── configs/                  # Arquivo de configuração (config.json)
└── assets/                   # Ícone e estilos
```

## ⚙️ Primeiro Uso

1. **Adicionar Servidores**: Clique em "➕ Adicionar Servidor" para configurar
2. **Configurar Agendamento**: Clique em "📅 Configurar Agendamento" para agendar backups automáticos
3. **Testar**: Use "🚀 Iniciar" para fazer um backup manual imediatamente
4. **Monitorar**: Observe o progresso na interface em tempo real

## 🔧 Configurações Importantes

- **Hora de Agendamento**: Configure no botão "📅 Configurar Agendamento"
- **Dias da Semana**: Selecione os dias em que o backup deve rodar
- **Compressão**: Defina em "⚙️ Configurações Gerais" (GZ ou ZIP)
- **Email**: Configure notificações por email (opcional)

## 📊 Monitorar Backups

- **Status em Tempo Real**: Veja o progresso na coluna esquerda
- **Histórico de Logs**: Verifique em "📜 Histórico de Backups"
- **Arquivos de Log**: Localizados em `logs/` para diagnóstico avançado

## ⚠️ Troubleshooting

**O programa não abre?**
- Verifique se o Windows Defender ou antivírus não está bloqueando
- Tente executar como Administrador (clique direito → "Executar como administrador")

**Erro ao fazer backup?**
- Verifique a configuração do servidor (IP, porta, caminho)
- Certifique-se que o servidor está online
- Verifique as permissões de rede

**Agendamento não funciona?**
- Certifique-se que o programa está em execução ou configurado para iniciar com Windows
- Verifique os logs para erros específicos

## 📄 Mais Informações

- **Arquivo de Configuração**: `configs/config.json` (não edite manualmente)
- **Logs**: `logs/backup_YYYYMMDD.log` (para diagnóstico)
- **Version**: Backup MaxSAP v1.0

## 🎯 Tips & Tricks

- Use "📦 Backup Todos" para fazer backup de todos os servidores configurados
- O programa pode ser minimizado para a bandeja do sistema (configurável)
- Os limites de velocidade de rede ajudam a não sobrecarregar a rede

---

**Desenvolvido com ❤️ | Suporte e melhorias contínuas**
