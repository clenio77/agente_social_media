# 🚀 Guia Rápido - Assistente Pessoal Bot

## ⚡ Início Rápido

1. **Configure o bot:**
   ```bash
   cp env.example .env
   # Edite o .env com suas credenciais
   ```

2. **Configure o webhook:**
   ```bash
   python setup_webhook.py setup
   ```

3. **Inicie o servidor:**
   ```bash
   python app.py
   ```

4. **Converse com o bot no Telegram:**
   - Procure seu bot pelo username
   - Envie `/start` para começar

## 📋 Comandos Essenciais

### Começar
```
/start - Boas-vindas
/help - Ver todos os comandos
/menu - Menu principal
```

### Agenda
```
/agenda - Ver eventos de hoje
/adicionar_evento Reunião 15/01/2025 14:00
/remover_evento 1
```

### Contatos
```
/adicionar_contato João 11999999999
/buscar João
/contatos - Ver todos
```

### Instagram
```
[Envie uma foto] - Posta automaticamente
/postar - Posta foto enviada
```

## 💡 Dicas

- **Formato de data**: `DD/MM/YYYY HH:MM` ou `YYYY-MM-DD HH:MM`
- **Enviar foto**: Basta enviar a foto, o bot detecta automaticamente
- **Legenda Instagram**: Adicione legenda na foto antes de enviar
- **Busca**: Use `/buscar` para encontrar contatos rapidamente

## 🎯 Casos de Uso

### Gerenciar Compromissos
```
/adicionar_evento Dentista 20/01/2025 10:00
/agenda 7 - Ver semana
```

### Organizar Contatos
```
/adicionar_contato Cliente Importante 11987654321
/buscar Cliente
```

### Postar no Instagram
```
[Envia foto com legenda "Dia lindo na praia"]
Bot processa e publica automaticamente
```

## ⚠️ Importante

- Bot funciona **apenas em chat privado** (não grupos)
- Dados salvos em `data/agenda.json` e `data/contatos.json`
- Faça backup regular da pasta `data/`

