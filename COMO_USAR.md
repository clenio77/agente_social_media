# 🚀 Como Usar o Bot - Guia Rápido

## ⚡ Início Rápido

### Opção 1: Usando o script (Mais fácil)

```bash
./start.sh
```

O script vai:
- ✅ Criar ambiente virtual se necessário
- ✅ Instalar dependências básicas
- ✅ Verificar configuração
- ✅ Iniciar o servidor

### Opção 2: Manual

```bash
# 1. Ative o ambiente virtual
source venv/bin/activate

# 2. Instale dependências (se ainda não instalou)
pip install flask python-dotenv requests

# 3. Inicie o servidor
python3 app.py
```

---

## 📱 Configurar Webhook do Telegram

Depois que o servidor estiver rodando:

```bash
# Configure o webhook (substitua pela URL do seu servidor)
python3 setup_webhook.py setup
```

Ou manualmente no `.env`:
```env
TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/webhook
```

---

## 🎯 Testar o Bot

1. **Inicie o servidor** (veja acima)

2. **No Telegram:**
   - Procure seu bot pelo username
   - Envie `/start`
   - Envie `/help` para ver comandos
   - Teste `/adicionar_evento Reunião 15/01/2025 14:00`

---

## ✅ Verificar se está funcionando

```bash
# Verificar servidor
curl http://localhost:5000/health

# Verificar configurações
python3 config_checker.py
```

---

## 🐛 Problemas?

### "ModuleNotFoundError: No module named 'flask'"
```bash
source venv/bin/activate
pip install flask python-dotenv requests
```

### "Port 5000 already in use"
```bash
# Mude a porta no .env
PORT=8000
```

### Bot não responde no Telegram
- Verifique se o servidor está rodando
- Verifique se o webhook está configurado
- Veja os logs do servidor

---

## 📚 Mais Informações

- `INSTALACAO_RAPIDA.md` - Instalação detalhada
- `GUIA_CONFIGURACAO.md` - Configurar APIs
- `README_ASSISTENTE.md` - Documentação completa

---

**Pronto para começar!** 🎉

