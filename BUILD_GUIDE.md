# Guia de Compilação - BackupMaxSAP

Este arquivo explica como recompilar o programa em caso de mudanças no código fonte.

## 🛠️ Pré-requisitos

- Python 3.10+ instalado
- Pasta `venv` com ambiente virtual configurado (já existe no projeto)

## 📦 Dependências para Compilação

As seguintes bibliotecas são necessárias **apenas** para compilação:

```
pyinstaller
pillow
```

O arquivo `requirements.txt` já contém todas as dependências do programa.

## 🔨 Passos para Recompilar

### 1. Ativar o Ambiente Virtual

```
cd C:\Script\backup_maxsap
.\venv\Scripts\activate
```

### 2. Atualizar Dependências (Opcional)

```
pip install -r requirements.txt
pip install pyinstaller pillow
```

### 3. Compilar o EXE

```
.\venv\Scripts\pyinstaller.exe build_spec.spec --distpath dist --workpath build --clean
```

### 4. Verificar o Resultado

O novo `BackupMaxSAP.exe` estará em:
```
C:\Script\backup_maxsap\dist\BackupMaxSAP.exe
```

## 📋 Arquivos Importantes para Compilação

- **main.py** - Código-fonte principal
- **build_spec.spec** - Configuração do PyInstaller
- **icone.png** - Ícone da aplicação
- **requirements.txt** - Dependências do programa
- **assets/** - Pasta com recursos (ícones, estilos)

## ⚙️ Configuração do PyInstaller (build_spec.spec)

Se precisar alterar:

- **Nome do EXE**: Edite `name='BackupMaxSAP'` no arquivo .spec
- **Ícone**: Edite `icon='icone.png'`
- **Arquivos inclusos**: Edite a seção `datas=[]`
- **Dependências ocultas**: Edite `hiddenimports=[]`

## 🔄 Reconstrução (Clean Build)

Se encontrar problemas, faça uma reconstrução completa:

```
.\venv\Scripts\pyinstaller.exe build_spec.spec --distpath dist --workpath build --clean --onefile
```

**Nota**: `--onefile` gera um único EXE maior, mas mais simples de distribuir.

## 📊 Tamanho do EXE

- Com binários: ~44 MB
- Com `--onefile`: ~50 MB (um arquivo único)

## ❌ Troubleshooting de Compilação

**Erro: ModuleNotFoundError**
```
pip install pyinstaller pillow
```

**O ícone não é reconhecido**
- Certifique-se que `icone.png` está no mesmo diretório que `main.py`
- Pillow deve estar instalado para converter PNG → ICO

**Arquivo grande demais**
- Use `--onefile` para um único arquivo
- Use otimização: `--noupx` se tiver problemas

## 🎯 Próximos Passos

Após compilar com sucesso:

1. Teste o EXE em uma máquina limpa (sem Python)
2. Verifique todas as funções (start, pause, stop)
3. Teste agendamento automático
4. Distribua o `BackupMaxSAP.exe` aos usuários finais

---

Criado em: 2026-02-07
