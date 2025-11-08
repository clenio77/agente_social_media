# 🚀 Comandos Git - Guia Rápido

## 📋 Comandos para Upload no Git

### 1. Verificar Status

```bash
cd /home/clenio/Documentos/Meusagentes/agent_social_media
git status
```

### 2. Verificar Arquivos Sensíveis (IMPORTANTE!)

```bash
# Verificar se .env está sendo ignorado
git check-ignore .env

# Verificar se há tokens no código (não deve retornar nada)
git grep -E "(AAG[a-zA-Z0-9_-]{30,}|AIza[a-zA-Z0-9_-]{30,})" -- ':!*.md' ':!env.example' 2>/dev/null || echo "✅ Nenhum token encontrado no código"
```

### 3. Adicionar Arquivos

```bash
# Adicionar todos os arquivos (exceto os no .gitignore)
git add .

# Verificar o que será commitado
git status
```

### 4. Fazer Primeiro Commit

```bash
git commit -m "feat: versão inicial do Agent Social Media Bot

- Sistema completo de gerenciamento (agenda, contatos, tarefas, projetos)
- Integração com Instagram (Feed e Stories)
- Processamento de imagens com filtros e molduras
- Geração de legendas com IA (CrewAI + OpenAI)
- Sistema de notas, lembretes e email
- Busca unificada e estatísticas
- Retry logic com tratamento de rate limits
- Sistema de backup e restauração"
```

### 5. Criar Repositório no GitHub/GitLab

1. Acesse https://github.com/new (ou GitLab equivalente)
2. Nome: `agent_social_media` (ou o nome que preferir)
3. Descrição: "Bot completo do Telegram - Assistente Pessoal com integração Instagram"
4. **NÃO** marque "Add a README file" (já temos um)
5. **NÃO** adicione .gitignore ou license (já temos)
6. Clique em "Create repository"

### 6. Conectar ao Repositório Remoto

```bash
# Substitua pela URL do seu repositório
git remote add origin https://github.com/SEU_USUARIO/agent_social_media.git

# Ou se usar SSH:
# git remote add origin git@github.com:SEU_USUARIO/agent_social_media.git

# Verificar remote
git remote -v
```

### 7. Fazer Push

```bash
# Renomear branch para main (se necessário)
git branch -M main

# Fazer push
git push -u origin main
```

## 🔄 Comandos para Atualizações Futuras

### Adicionar Mudanças

```bash
git add .
git commit -m "tipo: descrição da mudança"
git push
```

### Ver Histórico

```bash
git log --oneline
```

### Ver Diferenças

```bash
git diff
```

## 📝 Tipos de Commit (Convenção)

- `feat:` - Nova funcionalidade
- `fix:` - Correção de bug
- `docs:` - Mudanças na documentação
- `style:` - Formatação, ponto e vírgula, etc
- `refactor:` - Refatoração de código
- `test:` - Adicionar testes
- `chore:` - Tarefas de manutenção

## ⚠️ Checklist Antes de Push

- [ ] `.env` não está sendo commitado
- [ ] Nenhum token/chave no código
- [ ] Arquivos temporários ignorados
- [ ] Logs ignorados
- [ ] Dados do usuário ignorados
- [ ] Mensagem de commit descritiva

## 🆘 Problemas Comuns

### Erro: "fatal: remote origin already exists"

```bash
git remote remove origin
git remote add origin NOVA_URL
```

### Desfazer Último Commit (antes do push)

```bash
git reset --soft HEAD~1
```

### Ver o que será commitado

```bash
git status
git diff --cached
```

---

**✅ Pronto para fazer upload!**

