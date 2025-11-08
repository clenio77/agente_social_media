# 📦 Preparação para Upload no Git

Este documento lista os passos para preparar o projeto para upload no Git.

## ✅ Checklist de Preparação

### 1. Arquivos de Configuração Git

- [x] `.gitignore` - Configurado para ignorar arquivos sensíveis
- [x] `.gitattributes` - Configurado para normalização de linha
- [x] `README.md` - Documentação completa atualizada
- [x] `LICENSE` - Licença MIT adicionada
- [x] `CONTRIBUTING.md` - Guia de contribuição criado

### 2. Segurança

- [x] `env.example` - Limpo, sem informações sensíveis
- [x] `.env` - No .gitignore (não será commitado)
- [x] Tokens e chaves removidos de arquivos de exemplo
- [x] Logs e dados de usuário no .gitignore

### 3. Limpeza

- [x] Arquivos `__pycache__` removidos
- [x] Arquivos `.pyc` removidos
- [x] Arquivos temporários no .gitignore

### 4. Documentação

- [x] README.md completo e atualizado
- [x] Documentação de instalação
- [x] Documentação de uso
- [x] Troubleshooting

## 🚀 Comandos para Upload no Git

### 1. Inicializar Repositório (se ainda não foi feito)

```bash
cd /home/clenio/Documentos/Meusagentes/agent_social_media
git init
```

### 2. Adicionar Arquivos

```bash
# Verificar o que será adicionado
git status

# Adicionar todos os arquivos (exceto os no .gitignore)
git add .
```

### 3. Verificar Arquivos Sensíveis

```bash
# Verificar se .env não está sendo adicionado
git status | grep .env

# Verificar se há tokens no código
grep -r "AAGMTnsEDQ3F4UCFwBzrGHCuqY2HcxcevNo" . --exclude-dir=.git
grep -r "AIzaSyBh0qoud2DOMabd-Ki_U5gt_nbTksXgNsA" . --exclude-dir=.git
```

### 4. Primeiro Commit

```bash
git commit -m "feat: versão inicial do Agent Social Media Bot

- Sistema completo de gerenciamento de agenda, contatos, tarefas e projetos
- Integração com Instagram (Feed e Stories)
- Processamento de imagens com filtros e molduras
- Geração de legendas com IA (CrewAI + OpenAI)
- Sistema de notas, lembretes e email
- Busca unificada e estatísticas
- Retry logic com tratamento de rate limits
- Sistema de backup e restauração"
```

### 5. Criar Repositório no GitHub/GitLab

1. Acesse GitHub/GitLab
2. Crie um novo repositório
3. **NÃO** inicialize com README (já temos um)

### 6. Conectar e Fazer Push

```bash
# Adicionar remote (substitua pela URL do seu repositório)
git remote add origin https://github.com/seu-usuario/agent_social_media.git

# Ou se usar SSH:
# git remote add origin git@github.com:seu-usuario/agent_social_media.git

# Verificar remote
git remote -v

# Fazer push
git branch -M main
git push -u origin main
```

## 🔒 Verificações de Segurança

### Antes de Fazer Push:

1. **Verificar se .env não está sendo commitado:**
   ```bash
   git ls-files | grep .env
   ```
   Não deve retornar nada!

2. **Verificar se há tokens no código:**
   ```bash
   # Procure por padrões de tokens
   git grep -E "(AAG[a-zA-Z0-9_-]+|AIza[a-zA-Z0-9_-]+)" -- ':!*.md' ':!env.example'
   ```

3. **Verificar arquivos que serão commitados:**
   ```bash
   git status
   ```

## 📋 Arquivos que NÃO Devem Ser Commitados

- `.env` - Variáveis de ambiente sensíveis
- `data/*.json` - Dados do usuário
- `backups/` - Backups de dados
- `logs/` - Arquivos de log
- `temp/` - Arquivos temporários
- `__pycache__/` - Cache Python
- `*.pyc` - Bytecode Python
- `venv/` - Ambiente virtual

## 🎯 Estrutura Final do Repositório

```
agent_social_media/
├── .gitignore
├── .gitattributes
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── requirements.txt
├── requirements-basic.txt
├── env.example
├── app.py
├── *.py (arquivos Python do projeto)
├── *.md (documentação)
└── .github/
    └── ISSUE_TEMPLATE/
        ├── bug_report.md
        └── feature_request.md
```

## ⚠️ Importante

1. **NUNCA** commite o arquivo `.env`
2. **NUNCA** commite tokens ou chaves de API
3. **SEMPRE** use `env.example` como template
4. **VERIFIQUE** antes de fazer push

## 🎉 Pronto!

Após seguir estes passos, seu projeto estará pronto para ser compartilhado no Git!

