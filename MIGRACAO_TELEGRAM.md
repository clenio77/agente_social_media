# 🔄 Migração: WhatsApp → Telegram

Este documento descreve as mudanças realizadas para migrar o projeto de WhatsApp (Evolution API) para Telegram Bot API.

## 📋 Mudanças Realizadas

### Arquivos Criados

1. **`message_telegram.py`**
   - Nova classe `MessageTelegram` para processar mensagens do Telegram
   - Substitui `MessageSandeco` (WhatsApp)
   - Suporta: texto, foto, documento, áudio, vídeo
   - Métodos para baixar arquivos do Telegram

2. **`telegram_bot.py`**
   - Classe `TelegramBot` para enviar mensagens
   - Substitui `SendSandeco` (Evolution API)
   - Métodos: enviar texto, foto, documento
   - Configuração de webhook

3. **`image_telegram_saver.py`**
   - Classe `ImageTelegramSaver` para baixar imagens
   - Substitui `ImageDecodeSaver` (que trabalhava com base64)
   - Baixa imagens diretamente do Telegram

4. **`setup_webhook.py`**
   - Script auxiliar para configurar webhook
   - Facilita a configuração inicial

### Arquivos Modificados

1. **`app.py`**
   - Rota alterada de `/messages-upsert` para `/webhook`
   - Agora processa updates do Telegram
   - Adicionado tratamento de erros melhorado
   - Endpoints de health check adicionados
   - Feedback em tempo real no Telegram

2. **`README.md`**
   - Documentação atualizada para Telegram
   - Instruções de configuração do bot
   - Guia de uso atualizado

### Arquivos Mantidos (Não Alterados)

- `instagram_send.py` - Continua funcionando igual
- `instagram_post_service.py` - Sem mudanças
- `crew_post_instagram.py` - Sem mudanças
- `describe_image_tool.py` - Sem mudanças
- `image_uploader.py` - Sem mudanças
- `filter.py` - Sem mudanças
- `border.py` - Sem mudanças
- `paths.py` - Sem mudanças

### Arquivos Obsoletos (Podem ser removidos)

- `message_sandeco.py` - Substituído por `message_telegram.py`
- `send_sandeco.py` - Substituído por `telegram_bot.py`
- `image_decode_save.py` - Substituído por `image_telegram_saver.py`

## 🔄 Diferenças Principais

### WhatsApp (Antigo)
- Usava Evolution API
- Mensagens em formato específico da Evolution API
- Imagens em base64
- Webhook em `/messages-upsert`
- Group ID hardcoded no código

### Telegram (Novo)
- Usa Telegram Bot API oficial
- Mensagens em formato padrão do Telegram
- Imagens baixadas via API do Telegram
- Webhook em `/webhook`
- Group ID configurável via variável de ambiente
- Validação de webhook com token secreto

## 📝 Variáveis de Ambiente

### Removidas (WhatsApp)
```env
EVO_API_TOKEN=
EVO_INSTANCE_NAME=
EVO_INSTANCE_TOKEN=
EVO_BASE_URL=
```

### Adicionadas (Telegram)
```env
TELEGRAM_BOT_TOKEN=
TELEGRAM_ALLOWED_CHAT_ID=
TELEGRAM_WEBHOOK_URL=
TELEGRAM_WEBHOOK_SECRET_TOKEN=
```

## 🚀 Como Migrar

### 1. Atualizar Dependências

Remover:
```bash
pip uninstall evolutionapi
```

Adicionar (se necessário):
```bash
pip install python-telegram-bot  # Opcional, estamos usando requests diretamente
```

### 2. Configurar Variáveis de Ambiente

Atualize seu `.env`:
- Remova variáveis do Evolution API
- Adicione variáveis do Telegram
- Configure `TELEGRAM_ALLOWED_CHAT_ID` com o ID do seu grupo

### 3. Criar Bot no Telegram

1. Fale com [@BotFather](https://t.me/BotFather)
2. Use `/newbot` para criar um bot
3. Copie o token fornecido
4. Adicione o bot ao grupo desejado

### 4. Obter ID do Chat

Envie uma mensagem no grupo e acesse:
```
https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
```

Procure o `chat.id` na resposta JSON.

### 5. Configurar Webhook

```bash
python setup_webhook.py setup
```

Ou manualmente:
```python
from telegram_bot import TelegramBot

bot = TelegramBot()
bot.set_webhook("https://seu-dominio.com/webhook", secret_token="seu_token")
```

### 6. Testar

1. Envie uma foto no grupo do Telegram
2. Verifique os logs do servidor
3. Confirme a publicação no Instagram

## ✅ Vantagens da Migração

1. **API Oficial**: Telegram Bot API é oficial e estável
2. **Mais Simples**: Menos dependências externas
3. **Melhor Documentação**: Telegram tem excelente documentação
4. **Mais Seguro**: Validação de webhook com token secreto
5. **Feedback**: Respostas em tempo real no Telegram
6. **Configurável**: Group ID via variável de ambiente

## ⚠️ Notas Importantes

- O código antigo do WhatsApp ainda está no repositório
- Você pode manter ambos se precisar de compatibilidade
- Arquivos obsoletos podem ser removidos quando não precisar mais

## 🔍 Verificação

Para verificar se tudo está funcionando:

```bash
# Testar conexão com o bot
python -c "from telegram_bot import TelegramBot; bot = TelegramBot(); print(bot.get_me())"

# Verificar webhook configurado
curl https://api.telegram.org/bot<SEU_TOKEN>/getWebhookInfo
```

## 📚 Referências

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Telegram Bot Tutorial](https://core.telegram.org/bots/tutorial)
- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) (biblioteca alternativa)

