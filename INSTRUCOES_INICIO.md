# 🚀 Instruções para Iniciar o Bot

## ⚠️ IMPORTANTE: Use o Ambiente Virtual!

O Python do sistema está protegido. **Sempre** use o ambiente virtual:

```bash
# 1. Ative o ambiente virtual PRIMEIRO
source venv/bin/activate

# 2. Depois execute o app
python3 app.py
```

---

## ✅ Forma Mais Fácil (Recomendada)

Use o script que faz tudo automaticamente:

```bash
./start.sh
```

---

## 📝 Passo a Passo Manual

### 1. Ative o ambiente virtual
```bash
source venv/bin/activate
```

Você deve ver `(venv)` no início da linha do terminal.

### 2. Verifique se Flask está instalado
```bash
python3 -c "import flask; print('✅ Flask OK')"
```

Se der erro, instale:
```bash
pip install flask python-dotenv requests
```

### 3. Inicie o servidor
```bash
python3 app.py
```

Você deve ver:
```
⚠️ Aviso: Funcionalidades do Instagram não disponíveis...
 * Running on http://0.0.0.0:5000
```

---

## 🔍 Verificar se Está Funcionando

Em outro terminal:
```bash
curl http://localhost:5000/health
```

Deve retornar:
```json
{"status":"ok","service":"assistente-pessoal"}
```

---

## 📱 Configurar Webhook (Para Produção)

Se você tem um servidor público:

1. Atualize o `.env`:
   ```env
   TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/webhook
   ```

2. Configure o webhook:
   ```bash
   source venv/bin/activate
   python3 setup_webhook.py setup
   ```

---

## 🐛 Erro: "ModuleNotFoundError: No module named 'flask'"

**Solução:** Você não está no ambiente virtual!

```bash
# Ative o venv primeiro
source venv/bin/activate

# Depois execute
python3 app.py
```

---

## 💡 Dica

Crie um alias no seu `.bashrc` ou `.zshrc`:

```bash
alias bot-start="cd /home/clenio/Documentos/Meusagentes/agent_social_media && source venv/bin/activate && python3 app.py"
```

Depois use apenas:
```bash
bot-start
```

---

**Lembre-se:** Sempre ative o `venv` antes de executar! 🎯

