# 🛠️ Modo Desenvolvimento - Funcionar sem APIs Externas

## ✅ O que funciona SEM configurar APIs externas

O bot pode funcionar **parcialmente** apenas com o token do Telegram:

### Funcionalidades Disponíveis:
- ✅ **Agenda** - Adicionar, listar, remover eventos
- ✅ **Contatos** - Gerenciar lista telefônica
- ✅ **Notificações** - Lembretes de eventos
- ✅ **Backup** - Criar e restaurar backups
- ✅ **Exportar Contatos** - Gerar arquivo vCard

### Funcionalidades NÃO Disponíveis:
- ❌ **Instagram** - Postar no Instagram
- ❌ **IA para Legendas** - Gerar legendas automaticamente

---

## 🚀 Como Usar Agora (Sem Configurar APIs)

### 1. Configure apenas o Telegram

```bash
# Copie o env.example para .env
cp env.example .env

# Edite o .env e adicione apenas:
TELEGRAM_BOT_TOKEN=seu_token_aqui
```

### 2. Verifique o status

```bash
python config_checker.py
```

Ou no bot:
```
/status
```

### 3. Use as funcionalidades básicas

```
/start
/adicionar_evento Reunião 15/01/2025 14:00
/adicionar_contato João 11999999999
/agenda
/contatos
/backup
```

---

## 📋 Comandos Disponíveis Agora

### Agenda
- `/agenda` - Ver eventos de hoje
- `/agenda 7` - Ver próximos 7 dias
- `/adicionar_evento [título] [data] [hora]`
- `/remover_evento [id]`

### Contatos
- `/contatos` - Listar todos
- `/buscar [nome]` - Buscar contato
- `/adicionar_contato [nome] [telefone]`
- `/remover_contato [id]`
- `/exportar_contatos` - Exportar vCard

### Backup
- `/backup` - Criar backup
- `/backups` - Listar backups
- `/restaurar_backup [nome]` - Restaurar

### Outros
- `/start` - Boas-vindas
- `/help` - Ajuda completa
- `/menu` - Menu principal
- `/status` - Ver configurações

---

## ⚠️ O que acontece se tentar usar Instagram

Se você tentar usar `/postar` ou `/agendar_post` sem configurar as APIs:

```
Bot: ❌ Funcionalidade do Instagram não disponível

As seguintes configurações estão faltando:
• OPENAI_API_KEY
• INSTAGRAM_ACCOUNT_ID
• INSTAGRAM_API_KEY
• IMGUR_CLIENT_ID
• IMGUR_CLIENT_SECRET

Consulte GUIA_CONFIGURACAO.md para configurar.
```

---

## 🔄 Quando Quiser Configurar Instagram Depois

1. Configure as APIs conforme `GUIA_CONFIGURACAO.md`
2. Adicione as variáveis no `.env`
3. Reinicie o bot
4. Use `/status` para verificar
5. Pronto! Instagram funcionará

---

## 💡 Dica

Você pode usar o bot **agora mesmo** para:
- Gerenciar sua agenda pessoal
- Organizar seus contatos
- Receber notificações de eventos
- Fazer backups dos seus dados

E configurar Instagram depois quando quiser! 🎉

