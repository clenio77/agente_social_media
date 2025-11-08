# 🤖 Agent Social Media - Assistente Pessoal Bot

Bot completo do Telegram que funciona como assistente pessoal, gerenciando agenda, contatos, tarefas, projetos e postagens automáticas no Instagram com IA.

## 📋 Funcionalidades Principais

### 📅 **Gerenciamento de Agenda**
- ✅ Criar, listar e remover eventos
- ✅ Visualizar eventos por período
- ✅ Notificações automáticas (1h e 15min antes)
- ✅ Formatação flexível de datas

### 📞 **Gerenciamento de Contatos**
- ✅ CRUD completo de contatos
- ✅ Busca por nome ou telefone
- ✅ Exportação/Importação vCard
- ✅ Integração com email

### ✅ **Tarefas e Projetos**
- ✅ Sistema completo de tarefas com prioridades
- ✅ Gerenciamento de projetos
- ✅ Filtros por status e prioridade
- ✅ Tarefas vencidas e próximas
- ✅ Estatísticas de conclusão

### 📝 **Notas e Lembretes**
- ✅ Sistema de notas com tags
- ✅ Busca em notas
- ✅ Lembretes com data/hora
- ✅ Listagem de lembretes pendentes

### 📧 **Email**
- ✅ Envio de emails
- ✅ Envio para contatos salvos
- ✅ Histórico de emails
- ✅ Suporte HTML/Markdown

### 📸 **Instagram (Opcional)**
- ✅ Postagem automática no Feed
- ✅ Stories no Instagram
- ✅ Processamento de imagens (15 filtros)
- ✅ Molduras personalizadas
- ✅ Geração de legendas com IA (CrewAI + GPT-4o-mini)
- ✅ Preview antes de publicar
- ✅ Agendamento de posts

### 🔍 **Busca Inteligente**
- ✅ Busca unificada em eventos, contatos e notas
- ✅ Resultados categorizados
- ✅ Busca fuzzy (tolerante a erros)

### 📊 **Estatísticas e Relatórios**
- ✅ Estatísticas de uso
- ✅ Relatórios semanais e mensais
- ✅ Contadores de atividades

### 💾 **Backup e Restauração**
- ✅ Sistema de backup automático
- ✅ Restauração de backups
- ✅ Listagem de backups disponíveis

---

## 🚀 Instalação Rápida

### 1. Clone o repositório

```bash
git clone <seu-repositorio>
cd agent_social_media
```

### 2. Crie um ambiente virtual

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

Copie o arquivo `env.example` para `.env`:

```bash
cp env.example .env
```

Edite o `.env` e preencha com suas credenciais:

**Mínimo necessário:**
```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
```

**Para funcionalidades completas:**
```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
TELEGRAM_WEBHOOK_SECRET_TOKEN=token_secreto_opcional
TELEGRAM_ALLOWED_CHAT_ID=id_do_chat_opcional

# Para Instagram (opcional)
OPENAI_API_KEY=sua_chave_openai
INSTAGRAM_ACCOUNT_ID=id_da_conta
INSTAGRAM_API_KEY=token_instagram
IMGUR_CLIENT_ID=client_id_imgur
IMGUR_CLIENT_SECRET=client_secret_imgur

# Para Email (opcional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=seu_email@gmail.com
SMTP_PASSWORD=sua_senha_app
```

### 5. Execute o bot

```bash
python app.py
```

---

## 🎯 Como Usar

### Comandos Básicos

```
/start - Mensagem de boas-vindas
/help - Ver todos os comandos disponíveis
/menu - Menu principal
/status - Ver status das configurações
```

### 📅 Agenda

```
/agenda - Ver eventos de hoje
/agenda 7 - Ver eventos dos próximos 7 dias
/adicionar_evento [título] [data] [hora]
/remover_evento [id]
```

**Exemplo:**
```
/adicionar_evento Reunião importante 15/01/2025 14:00
```

### 📞 Contatos

```
/contatos - Listar todos os contatos
/buscar [nome] - Buscar contato
/adicionar_contato [nome] [telefone]
/remover_contato [id]
/exportar_contatos - Exportar em formato vCard
```

### ✅ Tarefas e Projetos

```
/criar_tarefa [título] [prazo] [prioridade] [projeto_id]
/tarefas - Listar todas as tarefas
/tarefas pendente - Filtrar por status
/tarefas alta - Filtrar por prioridade
/concluir_tarefa [id]
/atualizar_tarefa [id] [status]
/remover_tarefa [id]
/tarefas_vencidas - Ver tarefas vencidas
/tarefas_proximas [dias] - Ver próximas tarefas

/criar_projeto [nome] [descrição]
/projetos - Listar projetos
/projeto [id] - Ver detalhes
/remover_projeto [id]
```

### 📝 Notas e Lembretes

```
/anotar [texto] - Criar nota (use #tag para tags)
/notas - Listar todas as notas
/buscar_nota [termo] - Buscar em notas
/deletar_nota [id]

/lembrete [texto] [data] [hora] - Criar lembrete
/lembretes - Ver lembretes pendentes
/remover_lembrete [id]
```

### 📧 Email

```
/enviar_email [email] [assunto] [mensagem]
/enviar_email_contato [id] [assunto] [mensagem]
/historico_email - Ver histórico
```

### 📸 Instagram

```
/postar - Postar foto no Feed (envie a foto junto)
/stories - Postar Story (envie a foto junto)
/preview - Preview antes de publicar
/publicar - Confirmar publicação após preview
/agendar_post [data] [hora] - Agendar post
/posts_agendados - Ver posts agendados
```

### 🎨 Design de Imagens

```
/filtros - Listar filtros disponíveis
/filtro [nome] - Escolher filtro
/moldura [nome] - Escolher moldura
/brilho [valor] - Ajustar brilho (0.0-2.0)
/contraste [valor] - Ajustar contraste
/saturacao [valor] - Ajustar saturação
/ajustes - Ver ajustes atuais
```

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.x** - Linguagem principal
- **Flask** - Servidor web e webhooks
- **Telegram Bot API** - Integração com Telegram
- **CrewAI** - Framework de agentes de IA
- **OpenAI GPT-4o-mini** - Geração de conteúdo e descrição de imagens
- **Instagram Graph API** - Publicação no Instagram
- **Imgur API** - Hospedagem temporária de imagens
- **PIL/Pillow** - Processamento de imagens
- **Pilgram** - Filtros Instagram-like

---

## 📁 Estrutura do Projeto

```
agent_social_media/
├── app.py                      # Servidor Flask principal
├── telegram_bot.py             # Cliente Telegram Bot API
├── message_telegram.py         # Processamento de mensagens
│
├── agenda_manager.py           # Gerenciamento de agenda
├── contatos_manager.py         # Gerenciamento de contatos
├── task_manager.py             # Gerenciamento de tarefas e projetos
├── notes_manager.py            # Gerenciamento de notas
├── reminder_manager.py         # Gerenciamento de lembretes
├── email_manager.py            # Gerenciamento de emails
├── statistics_manager.py       # Estatísticas e relatórios
├── unified_search.py           # Busca unificada
├── backup_manager.py           # Sistema de backup
│
├── instagram_send.py           # Orquestração Instagram
├── instagram_post_service.py   # Serviço de publicação Feed
├── instagram_stories_service.py # Serviço de Stories
├── crew_post_instagram.py      # Agente CrewAI para legendas
├── describe_image_tool.py      # Descrição de imagens com IA
├── image_uploader.py           # Upload para Imgur
│
├── filter.py                   # Aplicação de filtros
├── border.py                   # Adição de molduras
├── image_resizer.py            # Redimensionamento de imagens
├── image_validator.py          # Validação de imagens
├── design_config.py            # Configuração de design
│
├── retry_utils.py              # Retry logic com backoff
├── logger.py                   # Sistema de logging
├── paths.py                    # Caminhos do projeto
├── temp_cleaner.py             # Limpeza de arquivos temporários
│
├── requirements.txt            # Dependências completas
├── requirements-basic.txt      # Dependências básicas
├── env.example                 # Exemplo de variáveis de ambiente
├── README.md                   # Este arquivo
│
└── docs/                       # Documentação adicional
    ├── ANALISE_COMPLETA_BOT.md
    ├── MELHORIAS_IMPLEMENTADAS_RETRY.md
    └── ...
```

---

## 🔒 Segurança

- ✅ Variáveis sensíveis em `.env` (não commitado)
- ✅ Validação de webhook com token secreto
- ✅ Restrição de chat_id permitido
- ✅ Validação de entrada em comandos
- ✅ Tratamento seguro de erros

**⚠️ IMPORTANTE:** Nunca commite o arquivo `.env` no Git!

---

## 🚀 Deploy

### Render.com

O projeto inclui `render.yaml` e `Procfile` para deploy fácil no Render.

1. Conecte seu repositório ao Render
2. Configure as variáveis de ambiente
3. Deploy automático!

### Outros Serviços

O bot funciona em qualquer serviço que suporte Python e Flask:
- Heroku
- Railway
- DigitalOcean
- AWS
- Google Cloud

---

## 🐛 Troubleshooting

### Bot não responde
- Verifique se o webhook está configurado
- Confirme que o bot está no grupo/chat
- Verifique os logs em `logs/app.log`

### Erro ao processar imagem
- Verifique `TELEGRAM_BOT_TOKEN`
- Confirme permissões do bot
- Verifique espaço em disco

### Erro ao publicar no Instagram
- Verifique credenciais do Instagram Graph API
- Confirme permissões de publicação
- Verifique rate limits

### Erro ao enviar email
- Verifique configurações SMTP
- Use senha de app (não senha normal)
- Verifique firewall/proxy

---

## 📊 Funcionalidades por Status

### ✅ Totalmente Implementado
- Agenda e eventos
- Contatos
- Tarefas e projetos
- Notas e lembretes
- Email
- Busca unificada
- Instagram Feed e Stories
- Processamento de imagens
- Estatísticas
- Backup

### 🔄 Em Melhoria Contínua
- Retry logic (implementado, sempre melhorando)
- Performance
- Documentação

---

## 📚 Documentação Adicional

- `ANALISE_COMPLETA_BOT.md` - Análise completa do projeto
- `MELHORIAS_IMPLEMENTADAS_RETRY.md` - Melhorias de robustez
- `GUIA_RAPIDO.md` - Guia rápido de uso
- `PROXIMOS_PASSOS.md` - Roadmap de melhorias

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para:

1. Abrir issues reportando bugs
2. Sugerir novas funcionalidades
3. Enviar pull requests
4. Melhorar documentação

---

## 📄 Licença

Este projeto é um exemplo educacional. Sinta-se livre para usar e modificar.

---

## 🙏 Agradecimentos

- Telegram Bot API
- OpenAI
- Instagram Graph API
- CrewAI
- Comunidade Python

---

**Desenvolvido com ❤️ usando Python e Flask**
