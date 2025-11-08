# 🎉 Novas Funcionalidades Implementadas

## ✅ Funcionalidades Adicionadas

### 1. 🔔 **Notificações Automáticas de Eventos**

O bot agora envia notificações automáticas antes dos eventos da agenda:

- **1 hora antes** do evento
- **15 minutos antes** do evento  
- **Quando o evento começar**

**Como funciona:**
- Ativado automaticamente quando você adiciona eventos
- Verifica eventos a cada minuto
- Envia mensagens no Telegram

**Exemplo:**
```
Você: /adicionar_evento Reunião 15/01/2025 14:00
Bot: ✅ Evento adicionado!

[1 hora antes]
Bot: ⏰ Lembrete: Evento em 1 hora
     📅 Reunião
     🕐 15/01/2025 às 14:00

[15 minutos antes]
Bot: ⏰ Lembrete: Evento em 15 minutos
     📅 Reunião
     🕐 15/01/2025 às 14:00
```

---

### 2. 📞 **Exportar Contatos em vCard**

Exporte sua lista telefônica em formato vCard (.vcf) para importar em outros dispositivos.

**Comando:**
```
/exportar_contatos
```

**O que faz:**
- Cria arquivo .vcf com todos os contatos
- Inclui: nome, telefone, email, empresa, notas
- Envia o arquivo via Telegram
- Compatível com Google Contacts, iPhone, etc.

**Exemplo:**
```
Você: /exportar_contatos
Bot: 📞 Seus contatos exportados em formato vCard
     ✅ Exportação concluída!
     📊 Total de contatos: 25
     📧 Com email: 15
     🏢 Com empresa: 10
```

---

### 3. 📅 **Agendamento de Posts no Instagram**

Agende posts para serem publicados automaticamente em data/hora específica.

**Comandos:**
```
/agendar_post [data] [hora] - Agendar post
/posts_agendados - Ver posts agendados
/cancelar_post [id] - Cancelar post agendado
```

**Como usar:**
1. Envie uma foto (com ou sem legenda)
2. Use o comando: `/agendar_post 20/01/2025 18:00`
3. O bot agendará e publicará automaticamente

**Exemplo:**
```
Você: [Envia foto com legenda "Dia lindo!"]
Você: /agendar_post 20/01/2025 18:00
Bot: ✅ Post agendado!
     ⏰ Post #1
     📅 20/01/2025 às 18:00
     📝 Legenda: Dia lindo!
     📊 Status: agendado

[Na data/hora agendada]
Bot: 📸 Publicando post agendado 1...
     ✅ Post agendado 1 publicado com sucesso!
```

**Recursos:**
- Verifica posts agendados a cada minuto
- Publica automaticamente na data/hora
- Notifica quando publicar
- Pode cancelar antes de publicar

---

### 4. 💾 **Sistema de Backup Automático**

Crie backups dos seus dados e restaure quando necessário.

**Comandos:**
```
/backup - Criar backup (apenas dados)
/backup imagens - Criar backup (com imagens)
/backups - Listar backups disponíveis
/restaurar_backup [nome] - Restaurar backup
```

**O que é salvo no backup:**
- `agenda.json` - Todos os eventos
- `contatos.json` - Lista telefônica
- `posts_agendados.json` - Posts agendados
- `images/` - Imagens temporárias (opcional)

**Exemplo:**
```
Você: /backup
Bot: 💾 Criando backup...
     ✅ Backup criado com sucesso!
     📁 backups/backup_20250107_143022
     📄 Apenas dados

Você: /backups
Bot: 📦 Backups disponíveis (5):
     1. 📦 backup_20250107_143022
        📅 07/01/2025 14:30
     2. 📦 backup_20250106_120000
        📅 06/01/2025 12:00
     ...

Você: /restaurar_backup backup_20250107_143022
Bot: 🔄 Restaurando backup...
     ✅ Backup restaurado com sucesso!
     ⚠️ Reinicie o bot para carregar os dados restaurados.
```

**Recursos:**
- Backups automáticos com timestamp
- Metadados de cada backup
- Restauração completa de dados
- Opção de incluir imagens

---

## 📋 Resumo dos Novos Comandos

### Notificações
- ✅ Automáticas (não precisa de comando)
- Envia lembretes 1h e 15min antes dos eventos

### Exportação
- `/exportar_contatos` - Exportar contatos em vCard

### Agendamento
- `/agendar_post [data] [hora]` - Agendar post no Instagram
- `/posts_agendados` - Ver posts agendados
- `/cancelar_post [id]` - Cancelar post

### Backup
- `/backup` - Criar backup
- `/backups` - Listar backups
- `/restaurar_backup [nome]` - Restaurar backup

---

## 🎯 Casos de Uso

### Caso 1: Não esquecer compromissos
```
/adicionar_evento Dentista 15/01/2025 10:00
→ Bot notifica 1h antes e 15min antes automaticamente
```

### Caso 2: Migrar contatos para novo celular
```
/exportar_contatos
→ Baixa arquivo .vcf
→ Importa no novo celular
```

### Caso 3: Postar no melhor horário
```
[Envia foto às 10h]
/agendar_post 15/01/2025 18:00
→ Post será publicado às 18h automaticamente
```

### Caso 4: Proteger dados importantes
```
/backup imagens
→ Cria backup completo
→ Restaura quando necessário: /restaurar_backup backup_20250107_143022
```

---

## 🔧 Detalhes Técnicos

### Notificações
- Thread em background verifica eventos a cada minuto
- Notificações enviadas via Telegram Bot API
- Limpa eventos passados automaticamente

### Exportação vCard
- Formato padrão vCard 3.0
- Compatível com todos os sistemas
- Inclui metadados do assistente

### Agendamento
- Thread em background verifica posts a cada minuto
- Publica automaticamente na data/hora
- Mantém histórico de posts publicados

### Backup
- Estrutura de pastas organizada
- Metadados JSON em cada backup
- Limpeza automática de backups antigos (opcional)

---

## 📁 Estrutura de Arquivos

```
data/
├── agenda.json
├── contatos.json
└── posts_agendados.json

backups/
├── backup_20250107_143022/
│   ├── agenda.json
│   ├── contatos.json
│   ├── posts_agendados.json
│   ├── images/ (opcional)
│   └── metadata.json
└── ...
```

---

## ⚠️ Notas Importantes

1. **Notificações**: Funcionam apenas enquanto o bot estiver rodando
2. **Agendamento**: Posts são publicados automaticamente, certifique-se de que o bot está online
3. **Backup**: Faça backups regulares para proteger seus dados
4. **Exportação**: Arquivos vCard podem ser grandes se tiver muitos contatos

---

**Versão**: 2.1 - Com Novas Funcionalidades
**Data**: 2025-01-07

