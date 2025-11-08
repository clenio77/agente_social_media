# 🔧 Guia de Configuração - Informações Necessárias

## 📋 Resumo Rápido

Além do **token do bot do Telegram**, você precisa de:

### ✅ **OBRIGATÓRIAS** (para funcionalidades básicas)
1. **Telegram Bot Token** - Já tem ✅
2. **OpenAI API Key** - Para gerar legendas com IA
3. **Instagram Account ID** - Para publicar no Instagram
4. **Instagram API Key** - Token de acesso do Instagram

### ⚠️ **OPCIONAIS** (mas recomendadas)
5. **Imgur Client ID & Secret** - Para hospedar imagens temporariamente
6. **Telegram Webhook URL** - URL do seu servidor
7. **Telegram Webhook Secret Token** - Segurança do webhook

---

## 📝 Detalhamento de Cada Variável

### 1. 🔵 **TELEGRAM_BOT_TOKEN** ✅ (Você já tem)

**O que é:** Token único do seu bot no Telegram

**Como obter:**
1. Fale com [@BotFather](https://t.me/BotFather) no Telegram
2. Use `/newbot` para criar um bot
3. Escolha um nome e username
4. Copie o token fornecido

**Exemplo:** `8405568317:AAGMTnsEDQ3F4UCFwBzrGHCuqY2HcxcevNo`

**Status:** ✅ Você já tem isso!

---

### 2. 🔴 **OPENAI_API_KEY** (OBRIGATÓRIA para Instagram)

**O que é:** Chave da API da OpenAI para gerar descrições de imagens e legendas

**Para que serve:**
- Descrever imagens enviadas
- Gerar legendas inteligentes com CrewAI

**Como obter:**
1. Acesse [platform.openai.com](https://platform.openai.com)
2. Crie uma conta ou faça login
3. Vá em **API Keys**
4. Clique em **Create new secret key**
5. Copie a chave (ela só aparece uma vez!)

**Custo:** ~$0.01 por imagem (GPT-4o-mini é barato)

**Exemplo:** `sk-proj-abc123xyz...`

**Status:** ❌ **PRECISA OBTER**

---

### 3. 🔴 **INSTAGRAM_ACCOUNT_ID** (OBRIGATÓRIA para Instagram)

**O que é:** ID numérico da sua conta profissional do Instagram

**Para que serve:** Identificar sua conta no Instagram Graph API

**Como obter:**
1. Sua conta precisa ser **Conta Profissional** (Business ou Creator)
2. Conecte ao Facebook Business (se ainda não fez)
3. Acesse [developers.facebook.com](https://developers.facebook.com)
4. Crie um App ou use um existente
5. Vá em **Instagram** → **Basic Display** ou **Graph API**
6. O Account ID aparece no dashboard

**Alternativa rápida:**
- Use [graph.instagram.com/me?access_token=SEU_TOKEN](https://graph.instagram.com/me?access_token=SEU_TOKEN)
- O campo `id` é seu Account ID

**Exemplo:** `17841405309211845`

**Status:** ❌ **PRECISA OBTER**

---

### 4. 🔴 **INSTAGRAM_API_KEY** (OBRIGATÓRIA para Instagram)

**O que é:** Token de acesso de longa duração do Instagram Graph API

**Para que serve:** Autenticar e publicar posts no Instagram

**Como obter:**
1. No Facebook Developers:
   - Vá em **Tools** → **Graph API Explorer**
   - Selecione seu App
   - Gere um token de acesso
2. Ou use o fluxo OAuth:
   - Configure permissões: `instagram_basic`, `instagram_content_publish`, `pages_show_list`
   - Gere token de longa duração (60 dias)
   - Renove antes de expirar

**Permissões necessárias:**
- `instagram_basic`
- `instagram_content_publish`
- `pages_read_engagement` (se usar página)

**Exemplo:** `IGQWRN...` (token longo)

**Status:** ❌ **PRECISA OBTER**

**⚠️ Importante:** Token expira em 60 dias. Configure renovação automática ou renove manualmente.

---

### 5. 🟡 **IMGUR_CLIENT_ID** (OPCIONAL mas recomendada)

**O que é:** Client ID da API do Imgur

**Para que serve:** Fazer upload temporário de imagens (necessário para Instagram API)

**Como obter:**
1. Acesse [api.imgur.com/oauth2/addclient](https://api.imgur.com/oauth2/addclient)
2. Faça login no Imgur
3. Crie uma aplicação:
   - **Application name:** Seu bot
   - **Authorization type:** Anonymous usage without user authorization
   - **Authorization callback URL:** `https://localhost`
   - **Application website:** Seu site (opcional)
   - **Email:** Seu email
4. Copie o **Client ID** e **Client Secret**

**Custo:** Gratuito (até 1.250 uploads/dia)

**Exemplo Client ID:** `abc123def456`

**Status:** ⚠️ **RECOMENDADO** (sem isso, Instagram não funciona)

---

### 6. 🟡 **IMGUR_CLIENT_SECRET** (OPCIONAL mas recomendada)

**O que é:** Client Secret do Imgur (vem junto com Client ID)

**Como obter:** Mesmo processo acima, copie o **Client Secret**

**Exemplo:** `xyz789abc123...`

**Status:** ⚠️ **RECOMENDADO**

---

### 7. 🟢 **TELEGRAM_WEBHOOK_URL** (OPCIONAL)

**O que é:** URL pública do seu servidor onde o bot receberá mensagens

**Para que serve:** Configurar webhook do Telegram

**Como obter:**
- Se usar Render/Heroku: `https://seu-app.onrender.com/webhook`
- Se usar VPS: `https://seu-dominio.com/webhook`
- Se usar ngrok (desenvolvimento): `https://abc123.ngrok.io/webhook`

**Exemplo:** `https://meu-bot.onrender.com/webhook`

**Status:** ✅ **OPCIONAL** (pode usar polling em desenvolvimento)

---

### 8. 🟢 **TELEGRAM_WEBHOOK_SECRET_TOKEN** (OPCIONAL)

**O que é:** Token secreto para validar que webhooks vêm do Telegram

**Para que serve:** Segurança - evita que outros enviem webhooks falsos

**Como criar:** Gere uma string aleatória segura:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Exemplo:** `abc123xyz789...`

**Status:** ✅ **OPCIONAL** (mas recomendado para produção)

---

### 9. 🟢 **TELEGRAM_ALLOWED_CHAT_ID** (NÃO USADO MAIS)

**Status:** ❌ **REMOVIDO** - Bot agora funciona apenas em chat privado

---

### 10. 🟢 **PORT** (OPCIONAL)

**O que é:** Porta onde o servidor Flask rodará

**Padrão:** `5000`

**Quando mudar:** Se a porta 5000 estiver ocupada

**Exemplo:** `5000` ou `8000`

**Status:** ✅ **OPCIONAL**

---

### 11. 🟢 **FLASK_ENV** (OPCIONAL)

**O que é:** Ambiente de execução (development ou production)

**Valores:** `development` ou `production`

**Padrão:** `production`

**Status:** ✅ **OPCIONAL**

---

## 🎯 Configuração Mínima para Funcionar

### Para usar apenas Agenda e Contatos:
```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
```

### Para usar Instagram também:
```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
OPENAI_API_KEY=sua_chave_openai
INSTAGRAM_ACCOUNT_ID=seu_account_id
INSTAGRAM_API_KEY=seu_token_instagram
IMGUR_CLIENT_ID=seu_client_id
IMGUR_CLIENT_SECRET=seu_client_secret
```

---

## 📊 Tabela de Prioridades

| Variável | Prioridade | Para que serve | Custo |
|----------|-----------|----------------|-------|
| `TELEGRAM_BOT_TOKEN` | 🔴 Crítica | Bot funcionar | Grátis |
| `OPENAI_API_KEY` | 🔴 Crítica | Gerar legendas | ~$0.01/img |
| `INSTAGRAM_ACCOUNT_ID` | 🔴 Crítica | Publicar posts | Grátis |
| `INSTAGRAM_API_KEY` | 🔴 Crítica | Autenticar Instagram | Grátis |
| `IMGUR_CLIENT_ID` | 🟡 Importante | Hospedar imagens | Grátis |
| `IMGUR_CLIENT_SECRET` | 🟡 Importante | Hospedar imagens | Grátis |
| `TELEGRAM_WEBHOOK_URL` | 🟢 Opcional | Webhook (pode usar polling) | Grátis |
| `TELEGRAM_WEBHOOK_SECRET_TOKEN` | 🟢 Opcional | Segurança | Grátis |
| `PORT` | 🟢 Opcional | Porta do servidor | - |
| `FLASK_ENV` | 🟢 Opcional | Ambiente | - |

---

## 🚀 Passo a Passo Rápido

### 1. Telegram Bot Token ✅
- Já tem!

### 2. OpenAI API Key
1. [platform.openai.com](https://platform.openai.com) → API Keys → Create new key

### 3. Instagram Account ID & Token
1. Converta conta para Profissional
2. [developers.facebook.com](https://developers.facebook.com) → Criar App
3. Adicionar produto Instagram
4. Obter Account ID e gerar token

### 4. Imgur (opcional mas recomendado)
1. [api.imgur.com/oauth2/addclient](https://api.imgur.com/oauth2/addclient)
2. Criar aplicação anônima
3. Copiar Client ID e Secret

---

## ⚠️ Problemas Comuns

### "Erro ao publicar no Instagram"
- Verifique se `INSTAGRAM_API_KEY` está válido (não expirou)
- Confirme que a conta é Profissional
- Verifique permissões do token

### "Erro ao descrever imagem"
- Verifique se `OPENAI_API_KEY` está correto
- Confirme que tem créditos na conta OpenAI

### "Erro ao fazer upload no Imgur"
- Verifique `IMGUR_CLIENT_ID` e `IMGUR_CLIENT_SECRET`
- Confirme que não excedeu limite diário (1.250 uploads)

---

## 💡 Dicas

1. **Teste cada API separadamente** antes de integrar tudo
2. **Mantenha tokens seguros** - nunca commite no Git
3. **Renove tokens do Instagram** antes de expirar (60 dias)
4. **Use variáveis de ambiente** - nunca hardcode credenciais
5. **Faça backup** das credenciais em local seguro

---

**Última atualização:** 2025-01-07

