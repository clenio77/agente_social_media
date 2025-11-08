# 🤖 Assistente Pessoal Bot

Bot do Telegram que funciona como seu assistente pessoal, gerenciando agenda, contatos e postagens no Instagram.

## 🎯 Funcionalidades

### 📅 **Agenda**
- Adicionar eventos e compromissos
- Visualizar eventos de hoje
- Visualizar eventos dos próximos dias
- Remover eventos

### 📞 **Lista Telefônica**
- Adicionar contatos
- Buscar contatos por nome ou telefone
- Listar todos os contatos
- Remover contatos

### 📸 **Instagram**
- Postar imagens automaticamente
- Processamento automático (filtros + molduras)
- Geração de legendas com IA
- Publicação via Instagram Graph API

## 🚀 Como Usar

### Comandos Básicos

```
/start - Mensagem de boas-vindas
/help - Ver todos os comandos
/menu - Menu principal
```

### 📅 Comandos de Agenda

```
/agenda - Ver eventos de hoje
/agenda 7 - Ver eventos dos próximos 7 dias
/adicionar_evento [título] [data] [hora]
/remover_evento [id]
```

**Exemplos:**
```
/adicionar_evento Reunião 15/01/2025 14:00
/adicionar_evento Aniversário João 20/01/2025 19:00
/agenda 30 - Ver eventos dos próximos 30 dias
```

### 📞 Comandos de Contatos

```
/contatos - Listar todos os contatos
/buscar [nome] - Buscar contato
/adicionar_contato [nome] [telefone]
/remover_contato [id]
```

**Exemplos:**
```
/adicionar_contato João Silva 11999999999
/adicionar_contato Maria Santos 11888888888
/buscar João
/buscar 11999
```

### 📸 Comandos de Instagram

```
/postar - Postar foto no Instagram (envie a foto junto)
/instagram - Ajuda sobre Instagram
```

**Como postar:**
1. Envie uma foto (com ou sem legenda)
2. Use `/postar` ou simplesmente envie a foto diretamente
3. O bot processará e publicará automaticamente

## 📋 Exemplo de Uso Completo

```
Você: /start
Bot: 👋 Bem-vindo ao Assistente Pessoal Bot!...

Você: /adicionar_evento Reunião importante 15/01/2025 14:00
Bot: ✅ Evento adicionado!
     📅 Reunião importante
     🕐 15/01/2025 às 14:00
     🆔 ID: 1

Você: /agenda
Bot: 📅 Eventos de Hoje:
     📅 Reunião importante
     🕐 15/01/2025 às 14:00
     🆔 ID: 1

Você: /adicionar_contato João Silva 11999999999
Bot: ✅ Contato adicionado!
     👤 João Silva
     📞 11999999999
     🆔 ID: 1

Você: [Envia foto]
Bot: 📸 Processando imagem...
     ✅ Postagem publicada com sucesso no Instagram!
```

## 🗂️ Estrutura de Dados

Os dados são armazenados em arquivos JSON na pasta `data/`:

- `data/agenda.json` - Eventos e compromissos
- `data/contatos.json` - Lista telefônica

## 🔧 Configuração

### Variáveis de Ambiente

```env
# Telegram Bot API
TELEGRAM_BOT_TOKEN=seu_token_do_bot
TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/webhook
TELEGRAM_WEBHOOK_SECRET_TOKEN=token_secreto_opcional

# OpenAI API
OPENAI_API_KEY=sua_chave_openai

# Instagram Graph API
INSTAGRAM_ACCOUNT_ID=seu_instagram_account_id
INSTAGRAM_API_KEY=sua_chave_instagram

# Imgur API
IMGUR_CLIENT_ID=seu_client_id_imgur
IMGUR_CLIENT_SECRET=seu_client_secret_imgur

# Flask
PORT=5000
FLASK_ENV=production
```

## 📱 Configuração do Bot

1. Crie um bot com [@BotFather](https://t.me/BotFather)
2. Obtenha o token do bot
3. Configure o webhook:
   ```bash
   python setup_webhook.py setup
   ```
4. Comece a conversar com o bot no Telegram!

## 🔒 Segurança

- Bot funciona apenas em conversas privadas (não grupos)
- Validação de webhook com token secreto
- Dados armazenados localmente em JSON
- Não compartilha informações com terceiros

## 📊 Funcionalidades Futuras

- [ ] Notificações de eventos próximos
- [ ] Exportar contatos (vCard)
- [ ] Agendamento de posts no Instagram
- [ ] Múltiplos perfis do Instagram
- [ ] Estatísticas de posts
- [ ] Backup automático dos dados

## 🐛 Troubleshooting

### Bot não responde
- Verifique se o webhook está configurado
- Confirme que está conversando em chat privado
- Verifique os logs do servidor

### Erro ao adicionar evento
- Verifique o formato da data: `DD/MM/YYYY HH:MM`
- Exemplo correto: `15/01/2025 14:00`

### Erro ao postar no Instagram
- Verifique as credenciais do Instagram Graph API
- Confirme que o token tem permissões de publicação

## 📝 Notas

- O bot funciona apenas em conversas privadas
- Dados são armazenados localmente em JSON
- Fazer backup regular da pasta `data/`
- O bot processa uma mensagem por vez

## 🤝 Contribuições

Sugestões e melhorias são bem-vindas!

---

**Versão**: 2.0 - Assistente Pessoal
**Última atualização**: 2025-01-07

