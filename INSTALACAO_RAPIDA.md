# ⚡ Instalação Rápida

## 🚀 Passo a Passo

### 1. Crie um ambiente virtual (recomendado)

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### 2. Instale as dependências básicas

```bash
pip install flask python-dotenv requests
```

Ou usando o arquivo:
```bash
pip install -r requirements-basic.txt
```

**Alternativa (sem venv):**
```bash
pip install --user flask python-dotenv requests
```

### 2. Configure o .env

O arquivo `.env` já foi criado com o token do Telegram. Verifique:

```bash
grep TELEGRAM_BOT_TOKEN .env
```

### 3. Teste se funciona

```bash
python3 app.py
```

Você deve ver:
```
⚠️ Aviso: Funcionalidades do Instagram não disponíveis: No module named 'imgurpython'
   Instale as dependências com: pip install -r requirements.txt
   Ou use apenas funcionalidades básicas (agenda/contatos)
 * Running on http://0.0.0.0:5000
```

### 4. Configure o webhook (opcional)

```bash
python3 setup_webhook.py setup
```

---

## ✅ Funcionalidades Disponíveis Agora

Com apenas as dependências básicas instaladas:

- ✅ Agenda
- ✅ Contatos  
- ✅ Notificações
- ✅ Backup
- ✅ Exportar contatos

---

## 📦 Instalar Tudo (Incluindo Instagram)

Se quiser todas as funcionalidades:

```bash
pip install -r requirements.txt
```

Isso instalará:
- Flask, requests, python-dotenv (básico)
- Pillow, pilgram (processamento de imagens)
- crewai, openai (IA)
- imgurpython (Imgur)

---

## 🐛 Problemas Comuns

### "ModuleNotFoundError: No module named 'flask'"
```bash
pip install flask python-dotenv requests
```

### "ModuleNotFoundError: No module named 'imgurpython'"
- Isso é normal! O bot funciona sem isso
- Instale apenas se quiser usar Instagram: `pip install imgurpython`

### "python: command not found"
- Use `python3` em vez de `python`

---

## 💡 Dica

Você pode usar o bot **agora mesmo** apenas com:
```bash
pip install flask python-dotenv requests
python3 app.py
```

E configurar Instagram depois quando quiser! 🎉

