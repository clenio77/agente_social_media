# app.py - Assistente Pessoal Bot

import os
import re
from datetime import datetime
from message_telegram import MessageTelegram
from image_telegram_saver import ImageTelegramSaver
from telegram_bot import TelegramBot
from agenda_manager import AgendaManager
from contatos_manager import ContatosManager
from notificacoes_manager import get_notificacoes_manager
from vcard_exporter import VCardExporter
from backup_manager import BackupManager
from photo_cache import save_photo, get_photo, clear_photo
from config_checker import ConfigChecker
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from logger import get_logger
from image_validator import ImageValidator, ImageValidationError
from temp_cleaner import get_temp_cleaner
from vcard_importer import VCardImporter
from design_config import get_design_config
from notes_manager import NotesManager
from email_manager import EmailManager
from unified_search import UnifiedSearch
from statistics_manager import StatisticsManager
from reminder_manager import ReminderManager
from task_manager import TaskManager, ProjectManager

# Inicializa logger
logger = get_logger()

# Imports condicionais para funcionalidades do Instagram
InstagramSend = None
get_scheduler = None

try:
    from instagram_send import InstagramSend
    from post_scheduler import get_scheduler
except ImportError as e:
    logger.warning(
        "Funcionalidades do Instagram não disponíveis",
        error=str(e),
        info="Instale as dependências com: pip install -r requirements.txt"
    )

load_dotenv()

app = Flask(__name__)

# Token secreto para validação do webhook (opcional mas recomendado)
WEBHOOK_SECRET_TOKEN = os.getenv("TELEGRAM_WEBHOOK_SECRET_TOKEN")

# Inicializa os gerenciadores
agenda = AgendaManager()
contatos = ContatosManager()
notes = NotesManager()
email_mgr = EmailManager()
unified_search = UnifiedSearch()
backup_mgr = BackupManager()
vcard_exporter = VCardExporter()
vcard_importer = VCardImporter()
stats_mgr = StatisticsManager()
reminder_mgr = ReminderManager()
task_mgr = TaskManager()
project_mgr = ProjectManager(task_mgr)

# Inicializa limpeza automática de arquivos temporários
temp_cleaner = get_temp_cleaner(temp_dir='temp', max_age_hours=24)

# Limpa arquivos antigos na inicialização
temp_cleaner.clean_old_files()


def normalize_voice_command(texto):
    """
    Normaliza comandos de voz para o formato esperado.
    
    Args:
        texto (str): Texto transcrito da voz
        
    Returns:
        str: Texto normalizado com comando formatado
    """
    texto = texto.strip().lower()
    
    # Mapeamento de comandos falados para comandos reais
    # Ordem importa: comandos mais específicos primeiro
    voice_to_command = {
        # Comandos compostos (mais específicos primeiro)
        'adicionar evento': '/adicionar_evento',
        'adicionar contato': '/adicionar_contato',
        'remover evento': '/remover_evento',
        'remover contato': '/remover_contato',
        'deletar evento': '/remover_evento',
        'deletar contato': '/remover_contato',
        'buscar contato': '/buscar_contato',
        'exportar contatos': '/exportar_contatos',
        'criar backup': '/backup',
        'listar backups': '/backups',
        'restaurar backup': '/restaurar_backup',
        'config design': '/design',
        'buscar tudo': '/buscar_tudo',
        'lista de contatos': '/contatos',
        
        # Comandos simples
        'agenda': '/agenda',
        'eventos': '/agenda',
        'evento': '/agenda',
        'add evento': '/add_evento',
        'del evento': '/del_evento',
        'contatos': '/contatos',
        'lista': '/contatos',
        'add contato': '/add_contato',
        'del contato': '/del_contato',
        'buscar': '/buscar',
        'ajuda': '/help',
        'help': '/help',
        'menu': '/menu',
        'instagram': '/instagram',
        'post': '/instagram',
        'postar': '/postar',
        'stories': '/stories',
        'story': '/stories',
        'status': '/status',
        'config': '/status',
        'exportar': '/exportar_contatos',
        'backup': '/backup',
        'backups': '/backups',
        'restaurar': '/restaurar_backup',
        'filtros': '/filtros',
        'filtro': '/filtro',
        'design': '/design',
        'preview': '/preview',
        'busca': '/buscar_tudo',
    }
    
    # Se já começa com /, retorna como está
    if texto.startswith('/'):
        return texto
    
    # Divide em palavras para processamento
    palavras = texto.split()
    if not palavras:
        return texto
    
    # Tenta encontrar correspondência exata primeiro (comando completo)
    if texto in voice_to_command:
        return voice_to_command[texto]
    
    # Tenta encontrar correspondência com primeiras palavras (comandos compostos)
    # Ex: "adicionar evento reunião amanhã" -> "/adicionar_evento reunião amanhã"
    for i in range(len(palavras), 0, -1):
        comando_teste = ' '.join(palavras[:i])
        if comando_teste in voice_to_command:
            comando_base = voice_to_command[comando_teste]
            resto = ' '.join(palavras[i:]) if i < len(palavras) else ''
            if resto:
                return f"{comando_base} {resto}"
            return comando_base
    
    # Tenta encontrar correspondência com primeira palavra apenas
    primeira_palavra = palavras[0]
    if primeira_palavra in voice_to_command:
        comando_base = voice_to_command[primeira_palavra]
        resto = ' '.join(palavras[1:]) if len(palavras) > 1 else ''
        if resto:
            return f"{comando_base} {resto}"
        return comando_base
    
    # Se não encontrou correspondência, adiciona / na primeira palavra
    # e assume que é um comando (fallback)
    return f"/{primeira_palavra} {' '.join(palavras[1:])}".strip()


def process_command(msg: MessageTelegram, bot: TelegramBot):
    """
    Processa comandos do usuário.
    
    Args:
        msg: Objeto MessageTelegram
        bot: Instância do TelegramBot
    """
    # Log de debug para verificar tipo de mensagem recebida
    logger.debug(
        "Processando mensagem",
        message_type=msg.message_type,
        chat_id=msg.chat_id,
        has_voice=hasattr(msg, 'voice_file_id')
    )
    
    # Processa notas de voz primeiro
    is_voice_command = False
    if msg.message_type == MessageTelegram.TYPE_VOICE:
        logger.info("Iniciando processamento de nota de voz", chat_id=msg.chat_id)
        bot.send_message(msg.chat_id, "🎤 Transcrevendo sua mensagem de voz...")
        texto_original = msg.get_text().strip()
        
        logger.debug(
            "Texto transcrito da voz",
            chat_id=msg.chat_id,
            texto=texto_original,
            texto_length=len(texto_original) if texto_original else 0
        )
        
        if not texto_original:
            logger.warning("Não foi possível transcrever mensagem de voz", chat_id=msg.chat_id)
            bot.send_message(
                msg.chat_id,
                "❌ Não foi possível transcrever a mensagem de voz. "
                "Tente falar mais claramente ou use texto."
            )
            return
        
        # Normaliza o comando de voz
        texto = normalize_voice_command(texto_original)
        is_voice_command = True
        
        # Mostra o texto transcrito e normalizado ao usuário
        if texto != texto_original:
            bot.send_message(
                msg.chat_id,
                f"📝 Transcrito: {texto_original}\n"
                f"✅ Interpretado como: {texto}"
            )
        else:
            bot.send_message(msg.chat_id, f"📝 Transcrito: {texto_original}")
        
        # Atualiza o texto da mensagem para o processamento
        # (cria uma versão modificada temporariamente)
        msg._texto_processado = texto
    else:
        texto = msg.get_text().strip()
    
    # Se é comando de voz normalizado, usa o texto processado
    if is_voice_command and hasattr(msg, '_texto_processado'):
        texto = msg._texto_processado
    
    if not texto.startswith('/'):
        # Se não é comando, verifica o tipo de mensagem
        if msg.message_type == MessageTelegram.TYPE_PHOTO:
            # Foto para Instagram
            image_path = ImageTelegramSaver.process(msg)
            if image_path:
                save_photo(msg.chat_id, image_path, texto)
            process_instagram_post(msg, bot)
        elif msg.message_type == MessageTelegram.TYPE_DOCUMENT:
            # Verifica se é arquivo vCard (.vcf)
            if msg.document_file_name and msg.document_file_name.lower().endswith('.vcf'):
                process_vcard_import(msg, bot)
        return
    
    # Extrai comando e argumentos
    parts = texto.split(' ', 1)
    command = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""
    
    logger.log_command(command, msg.chat_id, success=True)
    
    # Comandos básicos
    if command == '/start':
        send_welcome(bot, msg.chat_id)
    
    elif command == '/help' or command == '/ajuda':
        send_help(bot, msg.chat_id)
    
    elif command == '/menu':
        send_menu(bot, msg.chat_id)
    
    # Comandos de Agenda
    elif command == '/agenda' or command == '/eventos':
        if not args:
            send_today_events(bot, msg.chat_id)
        else:
            send_events(bot, msg.chat_id, args)
    
    elif command == '/adicionar_evento' or command == '/add_evento':
        add_event_command(bot, msg.chat_id, args)
    
    elif command == '/remover_evento' or command == '/del_evento':
        delete_event_command(bot, msg.chat_id, args)
    
    # Comandos de Contatos
    elif command == '/contatos' or command == '/lista':
        if not args:
            send_all_contacts(bot, msg.chat_id)
        else:
            search_contacts_command(bot, msg.chat_id, args)
    
    elif command == '/adicionar_contato' or command == '/add_contato':
        add_contact_command(bot, msg.chat_id, args)
    
    elif command == '/remover_contato' or command == '/del_contato':
        delete_contact_command(bot, msg.chat_id, args)
    
    elif command == '/buscar' or command == '/buscar_contato':
        search_contacts_command(bot, msg.chat_id, args)
    
    # Comandos de Instagram
    elif command == '/instagram' or command == '/post':
        send_instagram_help(bot, msg.chat_id)
    
    elif command == '/status' or command == '/config':
        send_config_status(bot, msg.chat_id)
    
    elif command == '/postar':
        checker = ConfigChecker()
        if not checker.can_use_instagram():
            missing = checker.get_missing_configs()
            mensagem = "❌ *Funcionalidade do Instagram não disponível*\n\n"
            mensagem += "As seguintes configurações estão faltando:\n"
            for config in missing:
                mensagem += f"• {config}\n"
            mensagem += "\nConsulte GUIA_CONFIGURACAO.md para configurar."
            bot.send_message(msg.chat_id, mensagem, parse_mode="Markdown")
            return
        
        if msg.message_type == MessageTelegram.TYPE_PHOTO:
            process_instagram_post(msg, bot)
        else:
            bot.send_message(msg.chat_id, "❌ Envie uma foto para postar no Instagram!")
    
    elif command == '/stories' or command == '/postar_story':
        checker = ConfigChecker()
        if not checker.can_use_instagram():
            missing = checker.get_missing_configs()
            mensagem = "❌ *Funcionalidade do Instagram não disponível*\n\n"
            mensagem += "As seguintes configurações estão faltando:\n"
            for config in missing:
                mensagem += f"• {config}\n"
            mensagem += "\nConsulte GUIA_CONFIGURACAO.md para configurar."
            bot.send_message(msg.chat_id, mensagem, parse_mode="Markdown")
            return
        
        if msg.message_type == MessageTelegram.TYPE_PHOTO:
            process_instagram_story(msg, bot)
        else:
            bot.send_message(msg.chat_id, "❌ Envie uma foto para postar no Stories!")
    
    elif command == '/preview_story':
        preview_story_command(bot, msg.chat_id, msg)
    
    elif command == '/publicar_story' or command == '/confirmar_story':
        confirm_story_publish_command(bot, msg.chat_id)
    
    # Comandos de Agendamento de Posts
    elif command == '/agendar_post' or command == '/agendar':
        checker = ConfigChecker()
        if not checker.can_use_instagram():
            missing = checker.get_missing_configs()
            mensagem = "❌ *Funcionalidade do Instagram não disponível*\n\n"
            mensagem += "As seguintes configurações estão faltando:\n"
            for config in missing:
                mensagem += f"• {config}\n"
            mensagem += "\nConsulte GUIA_CONFIGURACAO.md para configurar."
            bot.send_message(msg.chat_id, mensagem, parse_mode="Markdown")
            return
        schedule_post_command(bot, msg.chat_id, args, msg)
    
    elif command == '/posts_agendados' or command == '/agendamentos':
        list_scheduled_posts_command(bot, msg.chat_id)
    
    elif command == '/cancelar_post' or command == '/cancelar_agendamento':
        cancel_post_command(bot, msg.chat_id, args)
    
    # Comandos de Exportação
    elif command == '/exportar_contatos' or command == '/exportar':
        export_contacts_command(bot, msg.chat_id)
    
    # Comandos de Backup
    elif command == '/backup' or command == '/criar_backup':
        create_backup_command(bot, msg.chat_id, args)
    
    elif command == '/backups' or command == '/listar_backups':
        list_backups_command(bot, msg.chat_id)
    
    elif command == '/restaurar_backup' or command == '/restaurar':
        restore_backup_command(bot, msg.chat_id, args)
    
    # Comandos de Design de Imagens
    elif command == '/filtros':
        list_filters_command(bot, msg.chat_id)
    
    elif command == '/filtro':
        set_filter_command(bot, msg.chat_id, args)
    
    elif command == '/filtro_atual':
        show_current_filter_command(bot, msg.chat_id)
    
    elif command == '/moldura' or command == '/moldura_atual':
        if args:
            set_border_command(bot, msg.chat_id, args)
        else:
            show_current_border_command(bot, msg.chat_id)
    
    elif command == '/molduras':
        list_borders_command(bot, msg.chat_id)
    
    elif command == '/design' or command == '/config_design':
        show_design_config_command(bot, msg.chat_id)
    
    # Comandos de Ajustes de Imagem
    elif command == '/brilho':
        set_brightness_command(bot, msg.chat_id, args)
    
    elif command == '/contraste':
        set_contrast_command(bot, msg.chat_id, args)
    
    elif command == '/saturacao' or command == '/saturação':
        set_saturation_command(bot, msg.chat_id, args)
    
    elif command == '/ajustes' or command == '/ajustes_atual':
        show_adjustments_command(bot, msg.chat_id)
    
    elif command == '/reset_ajustes' or command == '/resetar_ajustes':
        reset_adjustments_command(bot, msg.chat_id)
    
    elif command == '/estatisticas' or command == '/stats':
        show_statistics_command(bot, msg.chat_id)
    
    # Comando de Preview
    elif command == '/preview':
        preview_image_command(bot, msg.chat_id, msg)
    
    # Comando de Confirmação de Publicação
    elif command == '/publicar' or command == '/confirmar':
        confirm_publish_command(bot, msg.chat_id)
    
    # Comandos de Notas e Lembretes
    elif command == '/anotar' or command == '/nota':
        add_note_command(bot, msg.chat_id, args)
    
    elif command == '/notas':
        list_notes_command(bot, msg.chat_id)
    
    elif command == '/buscar_nota' or command == '/buscar_notas':
        search_notes_command(bot, msg.chat_id, args)
    
    elif command == '/deletar_nota' or command == '/remover_nota':
        delete_note_command(bot, msg.chat_id, args)
    
    elif command == '/lembrete' or command == '/lembrar':
        add_reminder_command(bot, msg.chat_id, args)
    
    elif command == '/lembretes':
        list_reminders_command(bot, msg.chat_id)
    
    elif command == '/remover_lembrete' or command == '/deletar_lembrete':
        delete_reminder_command(bot, msg.chat_id, args)
    
    # Comandos de Email
    elif command == '/enviar_email':
        send_email_command(bot, msg.chat_id, args)
    
    elif command == '/enviar_email_contato':
        send_email_contact_command(bot, msg.chat_id, args)
    
    elif command == '/historico_email' or command == '/emails':
        email_history_command(bot, msg.chat_id)
    
    # Comando de Busca Inteligente Unificada
    elif command == '/buscar_tudo' or command == '/buscar_unificado':
        unified_search_command(bot, msg.chat_id, args)
    
    # Comandos de Estatísticas e Relatórios
    elif command == '/estatisticas' or command == '/stats':
        statistics_command(bot, msg.chat_id)
    
    elif command == '/relatorio_semanal' or command == '/relatorio_semana':
        weekly_report_command(bot, msg.chat_id)
    
    elif command == '/relatorio_mensal' or command == '/relatorio_mes':
        monthly_report_command(bot, msg.chat_id)
    
    # Comandos de Tarefas
    elif command == '/criar_tarefa' or command == '/add_tarefa':
        create_task_command(bot, msg.chat_id, args)
    
    elif command == '/tarefas':
        list_tasks_command(bot, msg.chat_id, args)
    
    elif command == '/concluir_tarefa' or command == '/completar_tarefa':
        complete_task_command(bot, msg.chat_id, args)
    
    elif command == '/atualizar_tarefa' or command == '/editar_tarefa':
        update_task_status_command(bot, msg.chat_id, args)
    
    elif command == '/remover_tarefa' or command == '/deletar_tarefa':
        delete_task_command(bot, msg.chat_id, args)
    
    elif command == '/tarefas_vencidas' or command == '/tarefas_atrasadas':
        overdue_tasks_command(bot, msg.chat_id)
    
    elif command == '/tarefas_proximas':
        upcoming_tasks_command(bot, msg.chat_id, args)
    
    # Comandos de Projetos
    elif command == '/criar_projeto' or command == '/add_projeto':
        create_project_command(bot, msg.chat_id, args)
    
    elif command == '/projetos':
        list_projects_command(bot, msg.chat_id)
    
    elif command == '/projeto' or command == '/ver_projeto':
        view_project_command(bot, msg.chat_id, args)
    
    elif command == '/remover_projeto' or command == '/deletar_projeto':
        delete_project_command(bot, msg.chat_id, args)
    
    # Comando desconhecido
    else:
        bot.send_message(
            msg.chat_id,
            f"❓ Comando desconhecido: {command}\n\n"
            "Use /help para ver todos os comandos disponíveis."
        )


def send_welcome(bot: TelegramBot, chat_id):
    """Envia mensagem de boas-vindas."""
    mensagem = """👋 *Bem-vindo ao Assistente Pessoal Bot!*

Eu sou seu assistente pessoal e posso ajudar com:

📅 *Agenda* - Gerencie seus eventos e compromissos
📞 *Contatos* - Mantenha sua lista telefônica organizada
📸 *Instagram* - Publique imagens automaticamente

Use /menu para ver o menu principal ou /help para ajuda detalhada.

*Como usar:*
• Envie comandos começando com /
• Envie uma foto para postar no Instagram
• Use /help para ver todos os comandos

Vamos começar! 🚀"""
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def send_help(bot: TelegramBot, chat_id):
    """Envia ajuda detalhada."""
    mensagem = """📚 *Ajuda - Comandos Disponíveis*

*📅 AGENDA:*
/agenda - Ver eventos de hoje
/agenda 7 - Ver eventos dos próximos 7 dias
/adicionar_evento [título] [data] [hora] - Adicionar evento
Exemplo: /adicionar_evento Reunião 15/01/2025 14:00
/remover_evento [id] - Remover evento
🔔 Notificações automáticas 1h e 15min antes dos eventos

*📞 CONTATOS:*
/contatos - Listar todos os contatos
/buscar [nome] - Buscar contato
/adicionar_contato [nome] [telefone] - Adicionar contato
Exemplo: /adicionar_contato João 11999999999
/remover_contato [id] - Remover contato
/exportar_contatos - Exportar contatos em formato vCard

*📝 NOTAS E LEMBRETES:*
/anotar [texto] - Criar nota rápida (use #tag para tags)
/notas - Listar todas as notas
/buscar_nota [termo] - Buscar em notas
/deletar_nota [id] - Remover nota
/lembrete [texto] [data] [hora] - Criar lembrete
Exemplo: /lembrete Reunião 15/01/2025 14:00
/lembretes - Ver lembretes pendentes
/remover_lembrete [id] - Remover lembrete

*📧 EMAIL:*
/enviar_email [email] [assunto] [mensagem] - Enviar email
/enviar_email_contato [id] [assunto] [mensagem] - Enviar para contato
/historico_email - Ver histórico de emails enviados

*🔍 BUSCA INTELIGENTE:*
/buscar_tudo [termo] - Buscar em eventos, contatos e notas

*✅ TAREFAS E PROJETOS:*
/criar_tarefa [título] [prazo] [prioridade] [projeto_id] - Criar tarefa
Exemplo: /criar_tarefa Revisar código 2025-01-15 18:00 alta
/tarefas - Listar todas as tarefas
/tarefas pendente - Filtrar por status (pendente/em_andamento/concluida)
/tarefas alta - Filtrar por prioridade (alta/media/baixa)
/concluir_tarefa [id] - Marcar tarefa como concluída
/atualizar_tarefa [id] [status] - Atualizar status (pendente/em_andamento/concluida/cancelada)
/remover_tarefa [id] - Remover tarefa
/tarefas_vencidas - Ver tarefas com prazo vencido
/tarefas_proximas [dias] - Ver tarefas dos próximos dias (padrão: 7)
/criar_projeto [nome] [descrição] - Criar projeto
/projetos - Listar todos os projetos
/projeto [id] - Ver detalhes de um projeto
/remover_projeto [id] - Remover projeto

*📸 INSTAGRAM:*
/postar - Postar foto no Instagram Feed (envie a foto junto)
/stories ou /postar_story - Postar Story no Instagram (envie a foto junto)
/agendar_post [data] [hora] - Agendar post (envie foto + comando)
Exemplo: /agendar_post 20/01/2025 18:00
/posts_agendados - Ver posts agendados
/cancelar_post [id] - Cancelar post agendado
/instagram - Ajuda sobre Instagram

*🎨 DESIGN DE IMAGENS:*
/filtros - Listar todos os filtros disponíveis
/filtro [nome] - Escolher filtro (ex: /filtro clarendon)
/filtro nenhum - Desativar filtros
/filtro_atual - Ver filtro atual
/moldura [nome] - Escolher moldura (azul/vermelha/verde/dourada/preta/branca/nenhuma)
/molduras - Listar todas as molduras disponíveis
/moldura_atual - Ver moldura atual
/brilho [valor] - Ajustar brilho (0.0-2.0, padrão: 1.0)
/contraste [valor] - Ajustar contraste (0.0-2.0, padrão: 1.0)
/saturacao [valor] - Ajustar saturação (0.0-2.0, padrão: 1.0)
/ajustes - Ver ajustes atuais (brilho, contraste, saturação)
/design - Ver configuração completa de design

*👀 PREVIEW:*
/preview - Ver preview da imagem do Feed antes de publicar
/publicar - Confirmar e publicar Feed após preview
/preview_story - Ver preview da Story antes de publicar
/publicar_story - Confirmar e publicar Story após preview

*💾 BACKUP:*
/backup - Criar backup dos dados
/backups - Listar backups disponíveis
/restaurar_backup [nome] - Restaurar backup

*🔧 OUTROS:*
/start - Mensagem de boas-vindas
/help - Esta ajuda
/menu - Menu principal
/status - Ver status das configurações

*💡 Dica:* Você também pode enviar uma foto diretamente para postar no Instagram!"""
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def send_menu(bot: TelegramBot, chat_id):
    """Envia menu principal."""
    mensagem = """📋 *Menu Principal*

Escolha uma opção:

📅 *AGENDA*
/agenda - Ver eventos
/adicionar_evento - Adicionar evento

📞 *CONTATOS*
/contatos - Ver contatos
/buscar - Buscar contato
/adicionar_contato - Adicionar contato

📸 *INSTAGRAM*
/postar - Postar foto (envie a foto)
/instagram - Ajuda Instagram

❓ *AJUDA*
/help - Ver todos os comandos"""
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


# Funções de Agenda
def send_today_events(bot: TelegramBot, chat_id):
    """Envia eventos de hoje."""
    eventos = agenda.get_today_events()
    if eventos:
        mensagem = "📅 *Eventos de Hoje:*\n\n"
        for evento in eventos:
            mensagem += agenda.format_event(evento) + "\n\n"
    else:
        mensagem = "📅 Nenhum evento para hoje!"
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def send_events(bot: TelegramBot, chat_id, args):
    """Envia eventos dos próximos N dias."""
    try:
        dias = int(args.strip())
        eventos = agenda.get_events(dias)
        mensagem = agenda.format_events_list(eventos)
    except ValueError:
        mensagem = "❌ Formato inválido. Use: /agenda [número de dias]"
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def add_event_command(bot: TelegramBot, chat_id, args):
    """Processa comando para adicionar evento."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Formato: /adicionar_evento [título] [data] [hora]\n\n"
            "Exemplo: /adicionar_evento Reunião 15/01/2025 14:00"
        )
        return
    
    # Tenta parsear: título data hora
    # Formato esperado: "Título DD/MM/YYYY HH:MM" ou "Título YYYY-MM-DD HH:MM"
    pattern1 = r'(.+?)\s+(\d{2}/\d{2}/\d{4})\s+(\d{2}:\d{2})'
    pattern2 = r'(.+?)\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})'
    
    match = re.match(pattern1, args) or re.match(pattern2, args)
    
    if match:
        titulo = match.group(1).strip()
        data_str = match.group(2)
        hora_str = match.group(3)
        data_hora = f"{data_str} {hora_str}"
        
        evento = agenda.add_event(titulo, data_hora)
        stats_mgr.record_event_created()
        if evento:
            mensagem = "✅ *Evento adicionado!*\n\n" + agenda.format_event(evento)
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "❌ Erro ao adicionar evento. Verifique o formato da data.")
    else:
        bot.send_message(
            chat_id,
            "❌ Formato inválido.\n\n"
            "Use: /adicionar_evento [título] [data] [hora]\n"
            "Exemplo: /adicionar_evento Reunião 15/01/2025 14:00"
        )


def delete_event_command(bot: TelegramBot, chat_id, args):
    """Processa comando para remover evento."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /remover_evento [id]")
        return
    
    try:
        event_id = int(args.strip())
        if agenda.delete_event(event_id):
            bot.send_message(chat_id, f"✅ Evento {event_id} removido com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Evento {event_id} não encontrado.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")


# Funções de Contatos
def send_all_contacts(bot: TelegramBot, chat_id):
    """Envia todos os contatos."""
    todos_contatos = contatos.get_all_contacts()
    if todos_contatos:
        mensagem = contatos.format_contacts_list(todos_contatos)
        # Telegram tem limite de 4096 caracteres por mensagem
        if len(mensagem) > 4000:
            # Divide em múltiplas mensagens se necessário
            partes = mensagem.split("\n\n")
            mensagem_atual = ""
            for parte in partes:
                if len(mensagem_atual) + len(parte) + 2 > 4000:
                    if mensagem_atual:
                        bot.send_message(chat_id, mensagem_atual, parse_mode="Markdown")
                    mensagem_atual = parte + "\n\n"
                else:
                    mensagem_atual += parte + "\n\n"
            if mensagem_atual:
                bot.send_message(chat_id, mensagem_atual.strip(), parse_mode="Markdown")
        else:
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    else:
        mensagem = "📞 Nenhum contato cadastrado ainda.\n\nUse /adicionar_contato para adicionar."
        bot.send_message(chat_id, mensagem)


def search_contacts_command(bot: TelegramBot, chat_id, args):
    """Processa busca de contatos."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /buscar [nome ou telefone]")
        return
    
    resultados = contatos.search_contact(args)
    if resultados:
        mensagem = contatos.format_contacts_list(resultados)
    else:
        mensagem = f"❌ Nenhum contato encontrado para '{args}'"
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def add_contact_command(bot: TelegramBot, chat_id, args):
    """Processa comando para adicionar contato."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Formato: /adicionar_contato [nome] [telefone]\n\n"
            "Exemplo: /adicionar_contato João Silva 11999999999"
        )
        return
    
    # Parse simples: nome telefone
    parts = args.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(
            chat_id,
            "❌ Formato inválido.\n\n"
            "Use: /adicionar_contato [nome] [telefone]\n"
            "Exemplo: /adicionar_contato João Silva 11999999999"
        )
        return
    
    nome = parts[0]
    telefone = parts[1]
    
    contato = contatos.add_contact(nome, telefone)
    stats_mgr.record_contact_added()
    stats_mgr.update_contacts_total(len(contatos.get_all_contacts()))
    if contato:
        mensagem = "✅ *Contato adicionado!*\n\n" + contatos.format_contact(contato)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    else:
        bot.send_message(chat_id, "❌ Erro ao adicionar contato.")


def delete_contact_command(bot: TelegramBot, chat_id, args):
    """Processa comando para remover contato."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /remover_contato [id]")
        return
    
    try:
        contact_id = int(args.strip())
        if contatos.delete_contact(contact_id):
            bot.send_message(chat_id, f"✅ Contato {contact_id} removido com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Contato {contact_id} não encontrado.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")


# Funções de Instagram
def send_instagram_help(bot: TelegramBot, chat_id):
    """Envia ajuda sobre Instagram."""
    checker = ConfigChecker()
    
    mensagem = """📸 *Instagram - Ajuda*

*📱 FEED (Post Normal):*
1. Envie uma foto (com ou sem legenda)
2. Use o comando /postar
3. Ou simplesmente envie a foto diretamente

*O que acontece:*
✅ Aplicação de filtro profissional
✅ Adição de moldura personalizada
✅ Geração automática de legenda com IA
✅ Publicação no Feed do Instagram
✅ Formato: 1080x1080 (quadrado)

*📱 STORIES:*
1. Envie uma foto (com ou sem legenda)
2. Use o comando /stories ou /postar_story
3. Ou envie foto + comando /stories

*O que acontece:*
✅ Redimensionamento para formato Stories (1080x1920)
✅ Aplicação de filtro profissional
✅ Publicação no Stories do Instagram
✅ Formato: 1080x1920 (vertical)
⚠️ Stories não usa moldura

*👀 PREVIEW:*
• /preview - Ver preview do Feed antes de publicar
• /preview_story - Ver preview da Story antes de publicar
• /publicar - Confirmar publicação do Feed
• /publicar_story - Confirmar publicação da Story

*Dica:* Adicione uma legenda na foto para personalizar o conteúdo!"""
    
    if not checker.can_use_instagram():
        mensagem += "\n\n⚠️ *Status:* Funcionalidade não disponível"
        mensagem += "\nUse /status para ver quais configurações faltam."
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def send_config_status(bot: TelegramBot, chat_id):
    """Envia status das configurações."""
    checker = ConfigChecker()
    
    mensagem = "📊 *Status das Configurações*\n\n"
    mensagem += checker.get_status_summary()
    mensagem += "\n\n"
    
    if checker.can_use_basic_features():
        mensagem += "✅ *Funcionalidades disponíveis:*\n"
        mensagem += "• Agenda\n"
        mensagem += "• Contatos\n"
        mensagem += "• Notificações\n"
        mensagem += "• Backup\n"
        mensagem += "• Exportar contatos\n"
    
    if checker.can_use_instagram():
        mensagem += "\n✅ *Instagram disponível:*\n"
        mensagem += "• Postar no Instagram\n"
        mensagem += "• Agendar posts\n"
        mensagem += "• Gerar legendas com IA\n"
    else:
        mensagem += "\n❌ *Instagram não disponível*\n"
        missing = checker.get_missing_configs()
        if missing:
            mensagem += "\n*Configurações faltando:*\n"
            for config in missing:
                mensagem += f"• {config}\n"
            mensagem += "\nConsulte GUIA_CONFIGURACAO.md para configurar."
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def process_instagram_post(msg: MessageTelegram, bot: TelegramBot):
    """Processa postagem no Instagram."""
    if InstagramSend is None:
        logger.warning(
            "Tentativa de usar Instagram sem dependências",
            chat_id=msg.chat_id
        )
        bot.send_message(
            msg.chat_id,
            "❌ Funcionalidade do Instagram não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt\n\n"
            "Ou configure as APIs conforme GUIA_CONFIGURACAO.md"
        )
        return
    
    texto = msg.get_text()  # Caption da foto
    
    logger.info("Iniciando processamento de post no Instagram", chat_id=msg.chat_id)
    
    # Obtém configurações de design para mostrar informações
    design_config = get_design_config(msg.chat_id)
    filter_info = design_config.get_filter_info()
    border_info = design_config.get_border_info()
    
    mensagem_inicial = "📸 *Processando imagem e preparando postagem no Instagram...*\n\n"
    mensagem_inicial += f"✨ Filtro: {filter_info['name']}\n"
    mensagem_inicial += f"🖼️ Moldura: {border_info['name']}\n"
    mensagem_inicial += "📐 Formato: 1080x1080"
    
    bot.send_message(msg.chat_id, mensagem_inicial, parse_mode="Markdown")
    
    # Baixa e salva a imagem
    image_path = ImageTelegramSaver.process(msg)
    
    if image_path:
        try:
            # Valida a imagem antes de processar
            ImageValidator.validate_image(image_path)
            logger.log_image_processing("validação", image_path, success=True)
            
            # Salva no cache para possível agendamento futuro
            save_photo(msg.chat_id, image_path, texto)
            
            # Função callback para enviar mensagens de progresso
            progress_messages = []
            def progress_callback(message):
                progress_messages.append(message)
                bot.send_message(msg.chat_id, message)
            
            # Publica no Instagram com progresso
            InstagramSend.send_instagram(image_path, texto, chat_id=msg.chat_id, progress_callback=progress_callback)
            
            # Registra estatística
            stats_mgr.record_instagram_post()
            
            logger.info(
                "Post publicado no Instagram com sucesso",
                chat_id=msg.chat_id,
                image_path=image_path
            )
            
            bot.send_message(
                msg.chat_id,
                "✅ Postagem publicada com sucesso no Instagram!"
            )
            
            # Limpa arquivo temporário após sucesso
            temp_cleaner.clean_file(image_path)
            
        except ImageValidationError as e:
            logger.log_image_processing("validação", image_path, success=False, error=str(e))
            bot.send_message(
                msg.chat_id,
                f"❌ Erro ao validar imagem: {str(e)}"
            )
            # Remove arquivo inválido
            temp_cleaner.clean_file(image_path)
            
        except Exception as e:
            logger.error(
                "Erro ao publicar no Instagram",
                exc_info=True,
                chat_id=msg.chat_id,
                image_path=image_path,
                error=str(e)
            )
            bot.send_message(
                msg.chat_id,
                f"❌ Erro ao publicar no Instagram: {str(e)}"
            )
            # Limpa arquivo temporário mesmo em caso de erro
            temp_cleaner.clean_file(image_path)
    else:
        logger.error(
            "Erro ao processar imagem do Telegram",
            chat_id=msg.chat_id
        )
        bot.send_message(
            msg.chat_id,
            "❌ Erro ao processar a imagem. Tente novamente."
        )


# Funções de Agendamento de Posts
def schedule_post_command(bot: TelegramBot, chat_id, args, msg: MessageTelegram):
    """Processa comando para agendar post."""
    if get_scheduler is None or InstagramSend is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade de agendamento não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    # Tenta obter foto do cache ou da mensagem atual
    photo_data = None
    
    if msg.message_type == MessageTelegram.TYPE_PHOTO:
        # Se a mensagem atual é uma foto, processa
        image_path = ImageTelegramSaver.process(msg)
        if image_path:
            caption = msg.get_text() or ""
            save_photo(chat_id, image_path, caption)
            photo_data = {"image_path": image_path, "caption": caption}
    else:
        # Tenta obter do cache
        photo_data = get_photo(chat_id)
    
    if not photo_data:
        bot.send_message(
            chat_id,
            "❌ Nenhuma foto encontrada!\n\n"
            "Envie uma foto primeiro, depois use:\n"
            "/agendar_post [data] [hora]\n\n"
            "Exemplo: /agendar_post 20/01/2025 18:00"
        )
        return
    
    if not args:
        bot.send_message(
            chat_id,
            "❌ Formato: /agendar_post [data] [hora]\n\n"
            "Exemplo: /agendar_post 20/01/2025 18:00"
        )
        return
    
    # Parse data e hora
    pattern1 = r'(\d{2}/\d{2}/\d{4})\s+(\d{2}:\d{2})'
    pattern2 = r'(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})'
    
    match = re.match(pattern1, args) or re.match(pattern2, args)
    
    if not match:
        bot.send_message(
            chat_id,
            "❌ Formato inválido.\n\n"
            "Use: /agendar_post [data] [hora]\n"
            "Exemplo: /agendar_post 20/01/2025 18:00"
        )
        return
    
    data_str = match.group(1)
    hora_str = match.group(2)
    data_hora_str = f"{data_str} {hora_str}"
    
    try:
        if '/' in data_str:
            dt = datetime.strptime(data_hora_str, "%d/%m/%Y %H:%M")
        else:
            dt = datetime.strptime(data_hora_str, "%Y-%m-%d %H:%M")
        
        if dt <= datetime.now():
            bot.send_message(chat_id, "❌ A data/hora deve ser no futuro!")
            return
        
        image_path = photo_data["image_path"]
        caption = photo_data["caption"]
        
        scheduler = get_scheduler()
        post = scheduler.schedule_post(image_path, caption, dt, chat_id)
        
        mensagem = "✅ *Post agendado!*\n\n"
        mensagem += scheduler.format_scheduled_post(post)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        
        # Limpa o cache após agendar
        clear_photo(chat_id)
        
    except ValueError:
        bot.send_message(chat_id, "❌ Formato de data/hora inválido.")


def list_scheduled_posts_command(bot: TelegramBot, chat_id):
    """Lista posts agendados."""
    if get_scheduler is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade de agendamento não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    scheduler = get_scheduler()
    posts = scheduler.get_scheduled_posts(status="agendado")
    
    if not posts:
        bot.send_message(chat_id, "📅 Nenhum post agendado.")
        return
    
    mensagem = f"📅 *Posts Agendados ({len(posts)}):*\n\n"
    for post in posts:
        mensagem += scheduler.format_scheduled_post(post) + "\n\n"
    
    bot.send_message(chat_id, mensagem, parse_mode="Markdown")


def cancel_post_command(bot: TelegramBot, chat_id, args):
    """Cancela um post agendado."""
    if get_scheduler is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade de agendamento não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    if not args:
        bot.send_message(chat_id, "❌ Use: /cancelar_post [id]")
        return
    
    try:
        post_id = int(args.strip())
        scheduler = get_scheduler()
        
        if scheduler.cancel_post(post_id):
            bot.send_message(chat_id, f"✅ Post {post_id} cancelado com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Post {post_id} não encontrado ou já foi publicado.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")


# Funções de Importação
def process_vcard_import(msg: MessageTelegram, bot: TelegramBot):
    """
    Processa importação de arquivo vCard recebido via Telegram.
    
    Args:
        msg: Objeto MessageTelegram
        bot: Instância do TelegramBot
    """
    if msg.message_type != MessageTelegram.TYPE_DOCUMENT:
        return
    
    if not msg.document_file_name or not msg.document_file_name.lower().endswith('.vcf'):
        return
    
    try:
        import tempfile
        import os
        
        # Cria arquivo temporário
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.vcf')
        temp_path = temp_file.name
        temp_file.close()
        
        try:
            # Baixa o arquivo
            bot.send_message(msg.chat_id, "📥 Baixando arquivo vCard...")
            file_content = msg.download_file(msg.document_file_id, save_path=temp_path)
            
            if not file_content:
                bot.send_message(msg.chat_id, "❌ Erro ao baixar arquivo vCard.")
                return
            
            # Importa contatos
            bot.send_message(msg.chat_id, "📞 Importando contatos...")
            result = vcard_importer.import_from_file(temp_path)
            
            if result['success']:
                mensagem = (
                    f"✅ Importação concluída!\n\n"
                    f"📊 Contatos importados: {result['imported']}\n"
                    f"⏭️ Contatos ignorados: {result['skipped']}"
                )
                
                if result.get('errors'):
                    mensagem += f"\n\n⚠️ Erros: {len(result['errors'])}"
                
                bot.send_message(msg.chat_id, mensagem)
                logger.info(
                    "vCard importado com sucesso",
                    chat_id=msg.chat_id,
                    imported=result['imported'],
                    skipped=result['skipped']
                )
            else:
                bot.send_message(
                    msg.chat_id,
                    f"❌ Erro ao importar contatos: {', '.join(result.get('errors', ['Erro desconhecido']))}"
                )
                logger.error(
                    "Erro ao importar vCard",
                    chat_id=msg.chat_id,
                    errors=result.get('errors', [])
                )
        finally:
            # Limpa arquivo temporário
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except Exception:
                pass
                
    except Exception as e:
        logger.error("Erro ao processar vCard", exc_info=True, chat_id=msg.chat_id, error=str(e))
        bot.send_message(msg.chat_id, f"❌ Erro ao processar arquivo vCard: {str(e)}")


# Funções de Exportação
def export_contacts_command(bot: TelegramBot, chat_id):
    """Exporta contatos em formato vCard."""
    try:
        filepath = vcard_exporter.export_all()
        
        if os.path.exists(filepath):
            bot.send_document(chat_id, filepath, caption="📞 Seus contatos exportados em formato vCard")
            info = vcard_exporter.get_export_info()
            bot.send_message(
                chat_id,
                f"✅ Exportação concluída!\n\n"
                f"📊 Total de contatos: {info['total_contatos']}\n"
                f"📧 Com email: {info['com_email']}\n"
                f"🏢 Com empresa: {info['com_empresa']}"
            )
        else:
            bot.send_message(chat_id, "❌ Erro ao criar arquivo de exportação.")
    except Exception as e:
        logger.error("Erro ao exportar contatos", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao exportar contatos: {str(e)}")


# Funções de Backup
def create_backup_command(bot: TelegramBot, chat_id, args):
    """Cria backup dos dados."""
    include_images = "imagens" in args.lower() or "images" in args.lower()
    
    try:
        bot.send_message(chat_id, "💾 Criando backup...")
        backup_path = backup_mgr.create_backup(include_images=include_images)
        
        mensagem = "✅ *Backup criado com sucesso!*\n\n"
        mensagem += f"📁 {backup_path}\n"
        if include_images:
            mensagem += "📸 Inclui imagens"
        else:
            mensagem += "📄 Apenas dados (use 'imagens' no comando para incluir)"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao criar backup", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao criar backup: {str(e)}")


def list_backups_command(bot: TelegramBot, chat_id):
    """Lista backups disponíveis."""
    try:
        backups = backup_mgr.list_backups()
        mensagem = backup_mgr.format_backup_list(backups)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar backups", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao listar backups: {str(e)}")


def restore_backup_command(bot: TelegramBot, chat_id, args):
    """Restaura um backup."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /restaurar_backup [nome_do_backup]")
        return
    
    try:
        backup_name = args.strip()
        bot.send_message(chat_id, f"🔄 Restaurando backup: {backup_name}...")
        
        if backup_mgr.restore_backup(backup_name):
            bot.send_message(
                chat_id,
                f"✅ Backup '{backup_name}' restaurado com sucesso!\n\n"
                "⚠️ Reinicie o bot para carregar os dados restaurados."
            )
        else:
            bot.send_message(chat_id, f"❌ Backup '{backup_name}' não encontrado.")
    except Exception as e:
        logger.error("Erro ao restaurar backup", exc_info=True, chat_id=chat_id, backup_name=backup_name, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao restaurar backup: {str(e)}")


# Funções de Design de Imagens
def list_filters_command(bot: TelegramBot, chat_id):
    """Lista todos os filtros disponíveis."""
    try:
        design_config = get_design_config(chat_id)
        mensagem = design_config.format_filters_list()
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar filtros", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao listar filtros: {str(e)}")


def set_filter_command(bot: TelegramBot, chat_id, args):
    """Define o filtro a ser usado."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /filtro [nome]\n\n"
            "Exemplos:\n"
            "• /filtro mayfair\n"
            "• /filtro clarendon\n"
            "• /filtro nenhum\n\n"
            "Use /filtros para ver todos os filtros disponíveis."
        )
        return
    
    try:
        design_config = get_design_config(chat_id)
        filter_name = args.strip().lower()
        
        if design_config.set_filter(filter_name):
            filter_info = design_config.get_filter_info()
            mensagem = "✅ *Filtro alterado!*\n\n"
            mensagem += f"🎨 Filtro atual: *{filter_info['name']}*\n"
            mensagem += f"_{filter_info['description']}_\n\n"
            
            if filter_info['enabled']:
                mensagem += "📸 Próximas fotos usarão este filtro."
            else:
                mensagem += "⚠️ Filtros desativados. Próximas fotos serão publicadas sem filtro."
            
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        else:
            bot.send_message(
                chat_id,
                f"❌ Filtro '{args}' não encontrado.\n\n"
                "Use /filtros para ver todos os filtros disponíveis."
            )
    except Exception as e:
        logger.error("Erro ao definir filtro", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao definir filtro: {str(e)}")


def show_current_filter_command(bot: TelegramBot, chat_id):
    """Mostra o filtro atual."""
    try:
        design_config = get_design_config(chat_id)
        filter_info = design_config.get_filter_info()
        
        mensagem = "🎨 *Filtro Atual*\n\n"
        mensagem += f"*{filter_info['name']}*\n"
        mensagem += f"_{filter_info['description']}_\n\n"
        
        if filter_info['enabled']:
            mensagem += "✅ Filtro ativado\n"
            mensagem += "📸 Será aplicado nas próximas fotos"
        else:
            mensagem += "⚠️ Filtro desativado\n"
            mensagem += "📸 Próximas fotos serão publicadas sem filtro"
        
        mensagem += "\n\n💡 Use /filtro [nome] para alterar"
        mensagem += "\n💡 Use /filtros para ver todas as opções"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao mostrar filtro atual", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def set_border_command(bot: TelegramBot, chat_id, args):
    """Define a moldura a ser usada."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /moldura [nome]\n\n"
            "Exemplos:\n"
            "• /moldura azul\n"
            "• /moldura nenhuma\n\n"
            "Use /moldura_atual para ver a moldura atual."
        )
        return
    
    try:
        design_config = get_design_config(chat_id)
        border_name = args.strip().lower()
        
        if design_config.set_border(border_name):
            border_info = design_config.get_border_info()
            mensagem = "✅ *Moldura alterada!*\n\n"
            mensagem += f"🖼️ Moldura atual: *{border_info['name']}*\n"
            mensagem += f"_{border_info['description']}_\n\n"
            
            if border_info['enabled']:
                mensagem += "📸 Próximas fotos usarão esta moldura."
            else:
                mensagem += "⚠️ Molduras desativadas. Próximas fotos serão publicadas sem moldura."
            
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        else:
            bot.send_message(
                chat_id,
                f"❌ Moldura '{args}' não encontrada.\n\n"
                "Opções disponíveis:\n"
                "• azul - Moldura azul padrão\n"
                "• nenhuma - Sem moldura"
            )
    except Exception as e:
        logger.error("Erro ao definir moldura", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao definir moldura: {str(e)}")


def show_current_border_command(bot: TelegramBot, chat_id):
    """Mostra a moldura atual."""
    try:
        design_config = get_design_config(chat_id)
        border_info = design_config.get_border_info()
        
        mensagem = "🖼️ *Moldura Atual*\n\n"
        mensagem += f"*{border_info['name']}*\n"
        mensagem += f"_{border_info['description']}_\n\n"
        
        if border_info['enabled']:
            mensagem += "✅ Moldura ativada\n"
            mensagem += "📸 Será aplicada nas próximas fotos"
        else:
            mensagem += "⚠️ Moldura desativada\n"
            mensagem += "📸 Próximas fotos serão publicadas sem moldura"
        
        mensagem += "\n\n💡 Use /moldura [nome] para alterar"
        mensagem += "\n💡 Use /molduras para ver todas as opções"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao mostrar moldura atual", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def list_borders_command(bot: TelegramBot, chat_id):
    """Lista todas as molduras disponíveis."""
    try:
        design_config = get_design_config(chat_id)
        mensagem = design_config.format_borders_list()
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar molduras", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def show_design_config_command(bot: TelegramBot, chat_id):
    """Mostra configuração completa de design."""
    try:
        design_config = get_design_config(chat_id)
        filter_info = design_config.get_filter_info()
        border_info = design_config.get_border_info()
        
        mensagem = "🎨 *Configuração de Design*\n\n"
        
        mensagem += "*Filtro:*\n"
        mensagem += f"• {filter_info['name']}\n"
        mensagem += f"  _{filter_info['description']}_\n"
        mensagem += f"  Status: {'✅ Ativado' if filter_info['enabled'] else '⚠️ Desativado'}\n\n"
        
        mensagem += "*Moldura:*\n"
        mensagem += f"• {border_info['name']}\n"
        mensagem += f"  _{border_info['description']}_\n"
        mensagem += f"  Status: {'✅ Ativada' if border_info['enabled'] else '⚠️ Desativada'}\n\n"
        
        mensagem += "*Formato:*\n"
        mensagem += "• 1080x1080 (Instagram Feed)\n\n"
        
        mensagem += "*Comandos Úteis:*\n"
        mensagem += "• /filtros - Ver todos os filtros\n"
        mensagem += "• /filtro [nome] - Alterar filtro\n"
        mensagem += "• /moldura [nome] - Alterar moldura\n"
        mensagem += "• /molduras - Listar todas as molduras\n"
        mensagem += "• /filtro_atual - Ver filtro atual\n"
        mensagem += "• /moldura_atual - Ver moldura atual\n"
        mensagem += "• /brilho [valor] - Ajustar brilho\n"
        mensagem += "• /contraste [valor] - Ajustar contraste\n"
        mensagem += "• /saturacao [valor] - Ajustar saturação\n"
        mensagem += "• /ajustes - Ver ajustes atuais"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao mostrar configuração de design", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def set_brightness_command(bot: TelegramBot, chat_id, args):
    """Define o brilho da imagem."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /brilho [valor]\n\n"
            "Valor: 0.0 (muito escuro) a 2.0 (muito claro)\n"
            "Padrão: 1.0 (normal)\n\n"
            "Exemplos:\n"
            "• /brilho 1.2 - Aumentar brilho em 20%\n"
            "• /brilho 0.8 - Diminuir brilho em 20%\n"
            "• /brilho 1.0 - Resetar para padrão"
        )
        return
    
    try:
        design_config = get_design_config(chat_id)
        if design_config.set_brightness(args.strip()):
            brightness = design_config.brightness
            mensagem = "✅ *Brilho ajustado!*\n\n"
            mensagem += f"💡 Valor atual: *{brightness:.2f}*\n\n"
            mensagem += "📸 Este ajuste será aplicado nas próximas fotos."
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "❌ Valor inválido. Use um número entre 0.0 e 2.0.")
    except Exception as e:
        logger.error("Erro ao definir brilho", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def set_contrast_command(bot: TelegramBot, chat_id, args):
    """Define o contraste da imagem."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /contraste [valor]\n\n"
            "Valor: 0.0 (sem contraste) a 2.0 (muito contraste)\n"
            "Padrão: 1.0 (normal)\n\n"
            "Exemplos:\n"
            "• /contraste 1.3 - Aumentar contraste em 30%\n"
            "• /contraste 0.7 - Diminuir contraste em 30%\n"
            "• /contraste 1.0 - Resetar para padrão"
        )
        return
    
    try:
        design_config = get_design_config(chat_id)
        if design_config.set_contrast(args.strip()):
            contrast = design_config.contrast
            mensagem = "✅ *Contraste ajustado!*\n\n"
            mensagem += f"💡 Valor atual: *{contrast:.2f}*\n\n"
            mensagem += "📸 Este ajuste será aplicado nas próximas fotos."
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "❌ Valor inválido. Use um número entre 0.0 e 2.0.")
    except Exception as e:
        logger.error("Erro ao definir contraste", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def set_saturation_command(bot: TelegramBot, chat_id, args):
    """Define a saturação da imagem."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /saturacao [valor]\n\n"
            "Valor: 0.0 (preto e branco) a 2.0 (muito saturado)\n"
            "Padrão: 1.0 (normal)\n\n"
            "Exemplos:\n"
            "• /saturacao 1.5 - Aumentar saturação em 50%\n"
            "• /saturacao 0.5 - Diminuir saturação em 50%\n"
            "• /saturacao 0.0 - Preto e branco\n"
            "• /saturacao 1.0 - Resetar para padrão"
        )
        return
    
    try:
        design_config = get_design_config(chat_id)
        if design_config.set_saturation(args.strip()):
            saturation = design_config.saturation
            mensagem = "✅ *Saturação ajustada!*\n\n"
            mensagem += f"💡 Valor atual: *{saturation:.2f}*\n\n"
            mensagem += "📸 Este ajuste será aplicado nas próximas fotos."
            bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "❌ Valor inválido. Use um número entre 0.0 e 2.0.")
    except Exception as e:
        logger.error("Erro ao definir saturação", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def show_adjustments_command(bot: TelegramBot, chat_id):
    """Mostra os ajustes atuais."""
    try:
        design_config = get_design_config(chat_id)
        adjustments = design_config.get_adjustments_info()
        
        mensagem = "⚙️ *Ajustes de Imagem*\n\n"
        mensagem += f"💡 *Brilho:* {adjustments['brightness']:.2f}\n"
        mensagem += f"🎨 *Contraste:* {adjustments['contrast']:.2f}\n"
        mensagem += f"🌈 *Saturação:* {adjustments['saturation']:.2f}\n\n"
        mensagem += "💡 Use /brilho [valor], /contraste [valor] ou /saturacao [valor] para ajustar"
        mensagem += "\n💡 Valores: 0.0 a 2.0 (padrão: 1.0)"
        mensagem += "\n💡 Use /reset_ajustes para voltar aos valores padrão"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao mostrar ajustes", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def reset_adjustments_command(bot: TelegramBot, chat_id):
    """Reseta os ajustes para valores padrão."""
    try:
        design_config = get_design_config(chat_id)
        design_config.set_brightness(1.0)
        design_config.set_contrast(1.0)
        design_config.set_saturation(1.0)
        
        mensagem = "✅ *Ajustes resetados!*\n\n"
        mensagem += "💡 Todos os ajustes foram restaurados para valores padrão:\n"
        mensagem += "• Brilho: 1.0\n"
        mensagem += "• Contraste: 1.0\n"
        mensagem += "• Saturação: 1.0\n\n"
        mensagem += "📸 Próximas fotos usarão valores padrão."
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao resetar ajustes", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def show_statistics_command(bot: TelegramBot, chat_id):
    """Mostra estatísticas de uso."""
    try:
        stats = stats_mgr.get_all_statistics()
        
        mensagem = "📊 *Estatísticas de Uso*\n\n"
        
        # Eventos
        mensagem += "*📅 Eventos:*\n"
        mensagem += f"• Criados: {stats['events']['created']}\n"
        mensagem += f"• Concluídos: {stats['events']['completed']}\n"
        mensagem += f"• Removidos: {stats['events']['deleted']}\n\n"
        
        # Contatos
        mensagem += "*👥 Contatos:*\n"
        mensagem += f"• Adicionados: {stats['contacts']['added']}\n"
        mensagem += f"• Total atual: {stats['contacts']['total']}\n"
        mensagem += f"• Removidos: {stats['contacts']['deleted']}\n\n"
        
        # Instagram
        mensagem += "*📸 Instagram:*\n"
        mensagem += f"• Posts publicados: {stats['instagram']['posts']}\n"
        mensagem += f"• Stories publicadas: {stats['instagram']['stories']}\n\n"
        
        # Notas
        mensagem += "*📝 Notas:*\n"
        mensagem += f"• Criadas: {stats['notes']['created']}\n"
        mensagem += f"• Removidas: {stats['notes']['deleted']}\n\n"
        
        # Tarefas
        mensagem += "*✅ Tarefas:*\n"
        mensagem += f"• Criadas: {stats['tasks']['created']}\n"
        mensagem += f"• Concluídas: {stats['tasks']['completed']}\n"
        mensagem += f"• Removidas: {stats['tasks']['deleted']}\n\n"
        
        # Emails
        mensagem += "*📧 Emails:*\n"
        mensagem += f"• Enviados: {stats['emails']['sent']}\n\n"
        
        # Atividade recente
        if stats.get('activity_by_date'):
            mensagem += "*📈 Atividade Recente:*\n"
            recent_dates = sorted(stats['activity_by_date'].keys(), reverse=True)[:5]
            for date in recent_dates:
                count = stats['activity_by_date'][date]
                mensagem += f"• {date}: {count} ação(ões)\n"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao mostrar estatísticas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


# Funções de Preview de Imagens
def preview_image_command(bot: TelegramBot, chat_id, msg: MessageTelegram):
    """Processa e envia preview da imagem antes de publicar."""
    if InstagramSend is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade do Instagram não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    # Tenta obter foto do cache ou da mensagem atual
    image_path = None
    caption = ""
    
    if msg.message_type == MessageTelegram.TYPE_PHOTO:
        # Se a mensagem atual é uma foto, processa
        image_path = ImageTelegramSaver.process(msg)
        if image_path:
            caption = msg.get_text() or ""
            save_photo(chat_id, image_path, caption)
    else:
        # Tenta obter do cache
        photo_data = get_photo(chat_id)
        if photo_data:
            image_path = photo_data.get("image_path")
            caption = photo_data.get("caption", "")
    
    if not image_path or not os.path.exists(image_path):
        bot.send_message(
            chat_id,
            "❌ Nenhuma foto encontrada!\n\n"
            "Envie uma foto primeiro, depois use:\n"
            "/preview\n\n"
            "Ou envie a foto junto com o comando /preview"
        )
        return
    
    try:
        # Obtém configurações de design
        design_config = get_design_config(chat_id)
        filter_info = design_config.get_filter_info()
        border_info = design_config.get_border_info()
        
        mensagem = "🖼️ *Processando preview...*\n\n"
        mensagem += f"✨ Filtro: {filter_info['name']}\n"
        mensagem += f"🖼️ Moldura: {border_info['name']}\n"
        mensagem += "📐 Formato: 1080x1080"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        
        # Função callback para progresso
        def progress_callback(message):
            bot.send_message(chat_id, message)
        
        # Processa preview
        preview_path = InstagramSend.process_image_preview(
            image_path, 
            chat_id=chat_id, 
            progress_callback=progress_callback
        )
        
        if preview_path and os.path.exists(preview_path):
            # Envia preview
            preview_caption = "👀 *Preview da imagem processada*\n\n"
            preview_caption += f"✨ Filtro: {filter_info['name']}\n"
            preview_caption += f"🖼️ Moldura: {border_info['name']}\n\n"
            preview_caption += "💡 Use /publicar para confirmar publicação\n"
            preview_caption += "💡 Ou envie outra foto para cancelar"
            
            bot.send_photo(chat_id, preview_path, caption=preview_caption, parse_mode="Markdown")
            
            # Salva preview path no cache para possível publicação
            save_photo(chat_id, preview_path, caption)
            
            logger.info("Preview enviado com sucesso", chat_id=chat_id, preview_path=preview_path)
        else:
            bot.send_message(
                chat_id,
                "❌ Erro ao processar preview. Tente novamente."
            )
            
    except Exception as e:
        logger.error("Erro ao processar preview", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao processar preview: {str(e)}")


def confirm_publish_command(bot: TelegramBot, chat_id):
    """Confirma e publica a imagem após preview."""
    if InstagramSend is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade do Instagram não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    # Obtém foto do cache (deve ser a preview processada)
    photo_data = get_photo(chat_id)
    
    if not photo_data:
        bot.send_message(
            chat_id,
            "❌ Nenhuma imagem encontrada para publicar!\n\n"
            "Use /preview primeiro para processar uma imagem."
        )
        return
    
    image_path = photo_data.get("image_path")
    caption = photo_data.get("caption", "")
    
    if not image_path or not os.path.exists(image_path):
        bot.send_message(
            chat_id,
            "❌ Arquivo de imagem não encontrado!\n\n"
            "Use /preview novamente para processar uma nova imagem."
        )
        return
    
    try:
        bot.send_message(chat_id, "📱 Publicando no Instagram...")
        
        # Função callback para progresso
        progress_messages = []
        def progress_callback(message):
            progress_messages.append(message)
            bot.send_message(chat_id, message)
        
        # Publica no Instagram (imagem já processada do preview)
        InstagramSend.send_instagram(image_path, caption, chat_id=chat_id, progress_callback=progress_callback, already_processed=True)
        
        # Registra estatística
        stats_mgr.record_instagram_post()
        
        logger.info(
            "Post publicado no Instagram após preview",
            chat_id=chat_id,
            image_path=image_path
        )
        
        bot.send_message(
            chat_id,
            "✅ Postagem publicada com sucesso no Instagram!"
        )
        
        # Limpa cache após publicação
        clear_photo(chat_id)
        
        # Limpa arquivo temporário
        if os.path.exists(image_path):
            temp_cleaner.clean_file(image_path)
            
    except Exception as e:
        logger.error(
            "Erro ao publicar após preview",
            exc_info=True,
            chat_id=chat_id,
            image_path=image_path,
            error=str(e)
        )
        bot.send_message(
            chat_id,
            f"❌ Erro ao publicar no Instagram: {str(e)}"
        )


# Funções de Instagram Stories
def process_instagram_story(msg: MessageTelegram, bot: TelegramBot):
    """Processa e publica Story no Instagram."""
    if InstagramSend is None:
        logger.warning(
            "Tentativa de usar Instagram Stories sem dependências",
            chat_id=msg.chat_id
        )
        bot.send_message(
            msg.chat_id,
            "❌ Funcionalidade do Instagram não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt\n\n"
            "Ou configure as APIs conforme GUIA_CONFIGURACAO.md"
        )
        return
    
    texto = msg.get_text() or ""  # Caption da Story (opcional)
    
    logger.info("Iniciando processamento de Story no Instagram", chat_id=msg.chat_id)
    
    # Obtém configurações de design para mostrar informações
    design_config = get_design_config(msg.chat_id)
    filter_info = design_config.get_filter_info()
    
    mensagem_inicial = "📱 *Processando imagem para Instagram Stories...*\n\n"
    mensagem_inicial += f"✨ Filtro: {filter_info['name']}\n"
    mensagem_inicial += "📐 Formato: 1080x1920 (Stories)\n"
    mensagem_inicial += "⚠️ Nota: Stories não usa moldura"
    
    bot.send_message(msg.chat_id, mensagem_inicial, parse_mode="Markdown")
    
    # Baixa e salva a imagem
    image_path = ImageTelegramSaver.process(msg)
    
    if image_path:
        try:
            # Valida a imagem antes de processar
            ImageValidator.validate_image(image_path)
            logger.log_image_processing("validação", image_path, success=True)
            
            # Salva no cache para possível agendamento futuro
            save_photo(msg.chat_id, image_path, texto)
            
            # Função callback para enviar mensagens de progresso
            progress_messages = []
            def progress_callback(message):
                progress_messages.append(message)
                bot.send_message(msg.chat_id, message)
            
            # Publica Story no Instagram com progresso
            InstagramSend.send_instagram_story(image_path, texto, chat_id=msg.chat_id, progress_callback=progress_callback)
            
            # Registra estatística
            stats_mgr.record_instagram_story()
            
            logger.info(
                "Story publicada no Instagram com sucesso",
                chat_id=msg.chat_id,
                image_path=image_path
            )
            
            bot.send_message(
                msg.chat_id,
                "✅ Story publicada com sucesso no Instagram!"
            )
            
            # Limpa arquivo temporário após sucesso
            temp_cleaner.clean_file(image_path)
            
        except ImageValidationError as e:
            logger.log_image_processing("validação", image_path, success=False, error=str(e))
            bot.send_message(
                msg.chat_id,
                f"❌ Erro ao validar imagem: {str(e)}"
            )
            # Remove arquivo inválido
            temp_cleaner.clean_file(image_path)
            
        except Exception as e:
            logger.error(
                "Erro ao publicar Story no Instagram",
                exc_info=True,
                chat_id=msg.chat_id,
                image_path=image_path,
                error=str(e)
            )
            bot.send_message(
                msg.chat_id,
                f"❌ Erro ao publicar Story no Instagram: {str(e)}"
            )
            # Limpa arquivo temporário mesmo em caso de erro
            temp_cleaner.clean_file(image_path)
    else:
        logger.error(
            "Erro ao processar imagem do Telegram para Story",
            chat_id=msg.chat_id
        )
        bot.send_message(
            msg.chat_id,
            "❌ Erro ao processar a imagem. Tente novamente."
        )


def preview_story_command(bot: TelegramBot, chat_id, msg: MessageTelegram):
    """Processa e envia preview da Story antes de publicar."""
    if InstagramSend is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade do Instagram não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    # Tenta obter foto do cache ou da mensagem atual
    image_path = None
    caption = ""
    
    if msg.message_type == MessageTelegram.TYPE_PHOTO:
        # Se a mensagem atual é uma foto, processa
        image_path = ImageTelegramSaver.process(msg)
        if image_path:
            caption = msg.get_text() or ""
            save_photo(chat_id, image_path, caption)
    else:
        # Tenta obter do cache
        photo_data = get_photo(chat_id)
        if photo_data:
            image_path = photo_data.get("image_path")
            caption = photo_data.get("caption", "")
    
    if not image_path or not os.path.exists(image_path):
        bot.send_message(
            chat_id,
            "❌ Nenhuma foto encontrada!\n\n"
            "Envie uma foto primeiro, depois use:\n"
            "/preview_story\n\n"
            "Ou envie a foto junto com o comando /preview_story"
        )
        return
    
    try:
        # Obtém configurações de design
        design_config = get_design_config(chat_id)
        filter_info = design_config.get_filter_info()
        
        mensagem = "📱 *Processando preview de Story...*\n\n"
        mensagem += f"✨ Filtro: {filter_info['name']}\n"
        mensagem += "📐 Formato: 1080x1920 (Stories)\n"
        mensagem += "⚠️ Nota: Stories não usa moldura"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        
        # Função callback para progresso
        def progress_callback(message):
            bot.send_message(chat_id, message)
        
        # Processa preview
        preview_path = InstagramSend.process_story_preview(
            image_path, 
            chat_id=chat_id, 
            progress_callback=progress_callback
        )
        
        if preview_path and os.path.exists(preview_path):
            # Envia preview
            preview_caption = "👀 *Preview da Story processada*\n\n"
            preview_caption += f"✨ Filtro: {filter_info['name']}\n"
            preview_caption += "📐 Formato: 1080x1920 (Stories)\n\n"
            preview_caption += "💡 Use /publicar_story para confirmar publicação\n"
            preview_caption += "💡 Ou envie outra foto para cancelar"
            
            bot.send_photo(chat_id, preview_path, caption=preview_caption, parse_mode="Markdown")
            
            # Salva preview path no cache para possível publicação
            save_photo(chat_id, preview_path, caption)
            
            logger.info("Preview de Story enviado com sucesso", chat_id=chat_id, preview_path=preview_path)
        else:
            bot.send_message(
                chat_id,
                "❌ Erro ao processar preview. Tente novamente."
            )
            
    except Exception as e:
        logger.error("Erro ao processar preview de Story", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao processar preview: {str(e)}")


def confirm_story_publish_command(bot: TelegramBot, chat_id):
    """Confirma e publica a Story após preview."""
    if InstagramSend is None:
        bot.send_message(
            chat_id,
            "❌ Funcionalidade do Instagram não disponível.\n\n"
            "Instale as dependências:\n"
            "pip install -r requirements.txt"
        )
        return
    
    # Obtém foto do cache (deve ser a preview processada)
    photo_data = get_photo(chat_id)
    
    if not photo_data:
        bot.send_message(
            chat_id,
            "❌ Nenhuma imagem encontrada para publicar!\n\n"
            "Use /preview_story primeiro para processar uma imagem."
        )
        return
    
    image_path = photo_data.get("image_path")
    caption = photo_data.get("caption", "")
    
    if not image_path or not os.path.exists(image_path):
        bot.send_message(
            chat_id,
            "❌ Arquivo de imagem não encontrado!\n\n"
            "Use /preview_story novamente para processar uma nova imagem."
        )
        return
    
    try:
        bot.send_message(chat_id, "📱 Publicando Story no Instagram...")
        
        # Função callback para progresso
        progress_messages = []
        def progress_callback(message):
            progress_messages.append(message)
            bot.send_message(chat_id, message)
        
        # Publica Story no Instagram (imagem já processada do preview)
        InstagramSend.send_instagram_story(image_path, caption, chat_id=chat_id, progress_callback=progress_callback, already_processed=True)
        
        # Registra estatística
        stats_mgr.record_instagram_story()
        
        logger.info(
            "Story publicada no Instagram após preview",
            chat_id=chat_id,
            image_path=image_path
        )
        
        bot.send_message(
            chat_id,
            "✅ Story publicada com sucesso no Instagram!"
        )
        
        # Limpa cache após publicação
        clear_photo(chat_id)
        
        # Limpa arquivo temporário
        if os.path.exists(image_path):
            temp_cleaner.clean_file(image_path)
            
    except Exception as e:
        logger.error(
            "Erro ao publicar Story após preview",
            exc_info=True,
            chat_id=chat_id,
            image_path=image_path,
            error=str(e)
        )
        bot.send_message(
            chat_id,
            f"❌ Erro ao publicar Story: {str(e)}"
        )


# Funções de Notas e Lembretes
def add_note_command(bot: TelegramBot, chat_id, args):
    """Adiciona uma nota rápida."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /anotar [texto da nota]\n\n"
            "Exemplo: /anotar Lembrar de comprar leite\n\n"
            "Você também pode adicionar tags:\n"
            "/anotar #trabalho Reunião importante amanhã"
        )
        return
    
    try:
        # Extrai tags (palavras começando com #)
        import re
        tags = re.findall(r'#(\w+)', args)
        text = re.sub(r'#\w+\s*', '', args).strip()
        
        note = notes.add_note(text, tags=tags)
        stats_mgr.record_note_created()
        mensagem = "✅ *Nota adicionada!*\n\n" + notes.format_note(note)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao adicionar nota", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao adicionar nota: {str(e)}")


def list_notes_command(bot: TelegramBot, chat_id):
    """Lista todas as notas."""
    try:
        all_notes = notes.get_all_notes()
        mensagem = notes.format_notes_list(all_notes)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar notas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao listar notas: {str(e)}")


def search_notes_command(bot: TelegramBot, chat_id, args):
    """Busca notas por texto ou tags."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /buscar_nota [termo]")
        return
    
    try:
        results = notes.search_notes(args)
        mensagem = notes.format_notes_list(results)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao buscar notas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao buscar notas: {str(e)}")


def delete_note_command(bot: TelegramBot, chat_id, args):
    """Remove uma nota."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /deletar_nota [id]")
        return
    
    try:
        note_id = int(args.strip())
        if notes.delete_note(note_id):
            stats_mgr.record_note_deleted()
            bot.send_message(chat_id, f"✅ Nota #{note_id} removida com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Nota #{note_id} não encontrada.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao deletar nota", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def add_reminder_command(bot: TelegramBot, chat_id, args):
    """Adiciona um lembrete."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /lembrete [texto] [data] [hora] [recorrencia]\n\n"
            "Exemplo: /lembrete Reunião 2025-01-15 14:00\n"
            "Exemplo: /lembrete Exercício 2025-01-15 07:00 diario\n"
            "Recorrências: diario, semanal, mensal"
        )
        return
    
    try:
        # Parse: texto data hora [recorrencia]
        parts = args.split()
        if len(parts) < 3:
            raise ValueError("Formato inválido")
        
        # Tenta encontrar data e hora
        data_hora_str = None
        recorrencia = ReminderManager.RECURRENCE_NONE
        
        # Procura padrões de data/hora
        for i in range(len(parts) - 1):
            test_str = f"{parts[i]} {parts[i+1]}"
            try:
                # Tenta formatos: YYYY-MM-DD HH:MM ou DD/MM/YYYY HH:MM
                if '/' in test_str:
                    dt = datetime.strptime(test_str, "%d/%m/%Y %H:%M")
                else:
                    dt = datetime.strptime(test_str, "%Y-%m-%d %H:%M")
                data_hora_str = dt.strftime("%Y-%m-%d %H:%M")
                texto = ' '.join(parts[:i]).strip()
                if len(parts) > i + 2:
                    rec_str = parts[i+2].lower()
                    if rec_str in ['diario', 'daily']:
                        recorrencia = ReminderManager.RECURRENCE_DAILY
                    elif rec_str in ['semanal', 'weekly']:
                        recorrencia = ReminderManager.RECURRENCE_WEEKLY
                    elif rec_str in ['mensal', 'monthly']:
                        recorrencia = ReminderManager.RECURRENCE_MONTHLY
                break
            except ValueError:
                continue
        
        if not data_hora_str:
            raise ValueError("Data/hora não encontrada")
        
        reminder = reminder_mgr.add_reminder(texto, data_hora_str, recorrencia)
        mensagem = "✅ *Lembrete adicionado!*\n\n"
        mensagem += f"📌 {reminder['texto']}\n"
        mensagem += f"🕐 {datetime.strptime(reminder['data_hora'], '%Y-%m-%d %H:%M').strftime('%d/%m/%Y às %H:%M')}\n"
        if recorrencia != ReminderManager.RECURRENCE_NONE:
            rec_text = {'daily': 'Diário', 'weekly': 'Semanal', 'monthly': 'Mensal'}.get(recorrencia, '')
            mensagem += f"🔄 Recorrência: {rec_text}\n"
        mensagem += f"🆔 ID: {reminder['id']}"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
        stats_mgr.record_note_created()  # Lembretes contam como atividade
        
    except ValueError as e:
        bot.send_message(
            chat_id,
            f"❌ Formato inválido: {str(e)}\n\n"
            "Use: /lembrete [texto] [data] [hora] [recorrencia]\n"
            "Exemplo: /lembrete Reunião 2025-01-15 14:00\n"
            "Exemplo: /lembrete Exercício 2025-01-15 07:00 diario"
        )
    except Exception as e:
        logger.error("Erro ao adicionar lembrete", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao adicionar lembrete: {str(e)}")


def list_reminders_command(bot: TelegramBot, chat_id):
    """Lista lembretes pendentes."""
    try:
        pending = reminder_mgr.get_pending_reminders()
        if not pending:
            upcoming = reminder_mgr.get_upcoming_reminders(7)
            if upcoming:
                mensagem = "📝 *Nenhum lembrete pendente*\n\n"
                mensagem += "*Próximos lembretes (7 dias):*\n\n"
                mensagem += reminder_mgr.format_reminders_list(upcoming)
            else:
                mensagem = "📝 Nenhum lembrete encontrado."
        else:
            mensagem = "*📝 Lembretes Pendentes:*\n\n"
            mensagem += reminder_mgr.format_reminders_list(pending)
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar lembretes", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao listar lembretes: {str(e)}")


def delete_reminder_command(bot: TelegramBot, chat_id, args):
    """Remove um lembrete."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /remover_lembrete [id]")
        return
    
    try:
        reminder_id = int(args.strip())
        if reminder_mgr.delete_reminder(reminder_id):
            bot.send_message(chat_id, f"✅ Lembrete #{reminder_id} removido com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Lembrete #{reminder_id} não encontrado.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao deletar lembrete", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


# Funções de Email
def send_email_command(bot: TelegramBot, chat_id, args):
    """Envia um email."""
    if not email_mgr.is_configured():
        bot.send_message(
            chat_id,
            "❌ *Email não configurado*\n\n"
            "Configure as seguintes variáveis no .env:\n"
            "• SMTP_SERVER (padrão: smtp.gmail.com)\n"
            "• SMTP_PORT (padrão: 587)\n"
            "• SMTP_USER (seu email)\n"
            "• SMTP_PASSWORD (sua senha ou app password)\n"
            "• SMTP_FROM_EMAIL (opcional, usa SMTP_USER se não definido)"
        )
        return
    
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /enviar_email [email] [assunto] [mensagem]\n\n"
            "Exemplo: /enviar_email joao@email.com Reunião Lembrete: reunião amanhã às 14h"
        )
        return
    
    # Parse: email assunto mensagem
    parts = args.split(maxsplit=2)
    if len(parts) < 3:
        bot.send_message(
            chat_id,
            "❌ Formato inválido.\n\n"
            "Use: /enviar_email [email] [assunto] [mensagem]\n"
            "Exemplo: /enviar_email joao@email.com Reunião Lembrete: reunião amanhã às 14h"
        )
        return
    
    to_email = parts[0]
    subject = parts[1]
    body = parts[2]
    
    try:
        bot.send_message(chat_id, f"📧 Enviando email para {to_email}...")
        result = email_mgr.send_email(to_email, subject, body)
        if result.get('success'):
            stats_mgr.record_email_sent()
        
        if result['success']:
            bot.send_message(chat_id, f"✅ {result['message']}")
        else:
            bot.send_message(chat_id, f"❌ {result['message']}")
    except Exception as e:
        logger.error("Erro ao enviar email", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao enviar email: {str(e)}")


def send_email_contact_command(bot: TelegramBot, chat_id, args):
    """Envia email para um contato salvo."""
    if not email_mgr.is_configured():
        bot.send_message(
            chat_id,
            "❌ *Email não configurado*\n\n"
            "Configure SMTP_USER e SMTP_PASSWORD no .env"
        )
        return
    
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /enviar_email_contato [id_contato] [assunto] [mensagem]\n\n"
            "Exemplo: /enviar_email_contato 1 Reunião Lembrete: reunião amanhã"
        )
        return
    
    # Parse: id assunto mensagem
    parts = args.split(maxsplit=2)
    if len(parts) < 3:
        bot.send_message(
            chat_id,
            "❌ Formato inválido.\n\n"
            "Use: /enviar_email_contato [id] [assunto] [mensagem]"
        )
        return
    
    try:
        contact_id = int(parts[0])
        subject = parts[1]
        body = parts[2]
        
        contact = contatos.get_contact(contact_id)
        if not contact:
            bot.send_message(chat_id, f"❌ Contato {contact_id} não encontrado.")
            return
        
        bot.send_message(chat_id, f"📧 Enviando email para {contact.get('nome')}...")
        result = email_mgr.send_email_to_contact(contact_id, subject, body)
        
        if result['success']:
            bot.send_message(chat_id, f"✅ {result['message']}")
        else:
            bot.send_message(chat_id, f"❌ {result['message']}")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao enviar email para contato", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def email_history_command(bot: TelegramBot, chat_id):
    """Mostra histórico de emails."""
    try:
        history = email_mgr.get_email_history(10)
        mensagem = email_mgr.format_email_history(history)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao obter histórico de emails", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


# Função de Busca Inteligente
def unified_search_command(bot: TelegramBot, chat_id, args):
    """Busca unificada em todos os dados."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /buscar_tudo [termo]\n\n"
            "Busca em:\n"
            "• Eventos da agenda\n"
            "• Contatos\n"
            "• Notas\n\n"
            "Exemplo: /buscar_tudo reunião"
        )
        return
    
    try:
        results = unified_search.search(args)
        mensagem = unified_search.format_search_results(results)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro na busca unificada", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro na busca: {str(e)}")


# Funções de Estatísticas e Relatórios
def statistics_command(bot: TelegramBot, chat_id):
    """Mostra estatísticas gerais."""
    try:
        # Atualiza total de contatos
        all_contacts = contatos.get_all_contacts()
        stats_mgr.update_contacts_total(len(all_contacts))
        
        stats = stats_mgr.get_general_statistics()
        mensagem = stats_mgr.format_statistics(stats)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao obter estatísticas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao obter estatísticas: {str(e)}")


def weekly_report_command(bot: TelegramBot, chat_id):
    """Mostra relatório semanal."""
    try:
        report = stats_mgr.get_weekly_report()
        mensagem = stats_mgr.format_weekly_report(report)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao obter relatório semanal", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao obter relatório: {str(e)}")


def monthly_report_command(bot: TelegramBot, chat_id):
    """Mostra relatório mensal."""
    try:
        report = stats_mgr.get_monthly_report()
        mensagem = stats_mgr.format_monthly_report(report)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao obter relatório mensal", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao obter relatório: {str(e)}")


# Funções de Tarefas
def create_task_command(bot: TelegramBot, chat_id, args):
    """Cria uma tarefa."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /criar_tarefa [título] [prazo] [prioridade] [projeto_id]\n\n"
            "Exemplo: /criar_tarefa Revisar código 2025-01-15 18:00 alta\n"
            "Prioridades: alta, media, baixa\n"
            "Prazo opcional, formato: YYYY-MM-DD HH:MM"
        )
        return
    
    try:
        parts = args.split()
        if len(parts) < 1:
            raise ValueError("Título obrigatório")
        
        titulo = parts[0]
        prazo = None
        prioridade = TaskManager.PRIORITY_MEDIUM
        projeto_id = None
        descricao = None
        
        # Tenta encontrar prazo e prioridade
        for i in range(1, len(parts)):
            part = parts[i].lower()
            if part in ['alta', 'high']:
                prioridade = TaskManager.PRIORITY_HIGH
            elif part in ['baixa', 'low']:
                prioridade = TaskManager.PRIORITY_LOW
            elif part in ['media', 'medium']:
                prioridade = TaskManager.PRIORITY_MEDIUM
            elif part.isdigit():
                projeto_id = int(part)
            elif i < len(parts) - 1:
                # Tenta parsear como data/hora
                test_str = f"{parts[i]} {parts[i+1]}"
                try:
                    if '/' in test_str:
                        dt = datetime.strptime(test_str, "%d/%m/%Y %H:%M")
                    else:
                        dt = datetime.strptime(test_str, "%Y-%m-%d %H:%M")
                    prazo = dt.strftime("%Y-%m-%d %H:%M")
                    break
                except ValueError:
                    if not descricao:
                        descricao = ' '.join(parts[1:])
                    break
        
        if not descricao and len(parts) > 1:
            # Se não encontrou prazo, o resto é descrição
            desc_parts = []
            for i in range(1, len(parts)):
                if parts[i].lower() not in ['alta', 'high', 'baixa', 'low', 'media', 'medium']:
                    if not parts[i].isdigit():
                        desc_parts.append(parts[i])
            if desc_parts:
                descricao = ' '.join(desc_parts)
        
        task = task_mgr.add_task(titulo, prazo, prioridade, projeto_id, descricao)
        stats_mgr.record_task_created()
        
        mensagem = "✅ *Tarefa criada!*\n\n"
        mensagem += f"📌 {task['titulo']}\n"
        if task.get('descricao'):
            mensagem += f"📝 {task['descricao']}\n"
        if task.get('prazo'):
            prazo_dt = datetime.strptime(task['prazo'], "%Y-%m-%d %H:%M")
            mensagem += f"📅 Prazo: {prazo_dt.strftime('%d/%m/%Y às %H:%M')}\n"
        mensagem += f"⚡ Prioridade: {task['prioridade'].upper()}\n"
        mensagem += f"🆔 ID: {task['id']}"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except ValueError as e:
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")
    except Exception as e:
        logger.error("Erro ao criar tarefa", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao criar tarefa: {str(e)}")


def list_tasks_command(bot: TelegramBot, chat_id, args):
    """Lista tarefas."""
    try:
        filtro_status = None
        filtro_prioridade = None
        
        if args:
            args_lower = args.lower()
            if 'pendente' in args_lower or 'pending' in args_lower:
                filtro_status = TaskManager.STATUS_PENDING
            elif 'concluida' in args_lower or 'completed' in args_lower:
                filtro_status = TaskManager.STATUS_COMPLETED
            elif 'em_andamento' in args_lower or 'in_progress' in args_lower:
                filtro_status = TaskManager.STATUS_IN_PROGRESS
            
            if 'alta' in args_lower or 'high' in args_lower:
                filtro_prioridade = TaskManager.PRIORITY_HIGH
            elif 'baixa' in args_lower or 'low' in args_lower:
                filtro_prioridade = TaskManager.PRIORITY_LOW
            elif 'media' in args_lower or 'medium' in args_lower:
                filtro_prioridade = TaskManager.PRIORITY_MEDIUM
        
        tasks = task_mgr.get_all_tasks(filtro_status, filtro_prioridade)
        mensagem = task_mgr.format_tasks_list(tasks)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar tarefas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao listar tarefas: {str(e)}")


def complete_task_command(bot: TelegramBot, chat_id, args):
    """Marca uma tarefa como concluída."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /concluir_tarefa [id]")
        return
    
    try:
        task_id = int(args.strip())
        if task_mgr.complete_task(task_id):
            stats_mgr.record_task_completed()
            bot.send_message(chat_id, f"✅ Tarefa #{task_id} concluída com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Tarefa #{task_id} não encontrada.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao concluir tarefa", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def update_task_status_command(bot: TelegramBot, chat_id, args):
    """Atualiza o status de uma tarefa."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /atualizar_tarefa [id] [status]\n\n"
            "Status disponíveis:\n"
            "• pendente / pending\n"
            "• em_andamento / in_progress\n"
            "• concluida / completed\n"
            "• cancelada / cancelled\n\n"
            "Exemplos:\n"
            "• /atualizar_tarefa 1 em_andamento\n"
            "• /atualizar_tarefa 2 concluida\n"
            "• /atualizar_tarefa 3 cancelada"
        )
        return
    
    try:
        parts = args.split(maxsplit=1)
        if len(parts) < 2:
            bot.send_message(chat_id, "❌ Use: /atualizar_tarefa [id] [status]")
            return
        
        task_id = int(parts[0])
        status_input = parts[1].strip().lower()
        
        # Mapeia entrada do usuário para status válido
        status_map = {
            'pendente': TaskManager.STATUS_PENDING,
            'pending': TaskManager.STATUS_PENDING,
            'em_andamento': TaskManager.STATUS_IN_PROGRESS,
            'in_progress': TaskManager.STATUS_IN_PROGRESS,
            'concluida': TaskManager.STATUS_COMPLETED,
            'completed': TaskManager.STATUS_COMPLETED,
            'cancelada': TaskManager.STATUS_CANCELLED,
            'cancelled': TaskManager.STATUS_CANCELLED
        }
        
        status = status_map.get(status_input)
        if not status:
            bot.send_message(
                chat_id,
                f"❌ Status inválido: {status_input}\n\n"
                "Status disponíveis: pendente, em_andamento, concluida, cancelada"
            )
            return
        
        if task_mgr.update_task_status(task_id, status):
            status_names = {
                TaskManager.STATUS_PENDING: "Pendente",
                TaskManager.STATUS_IN_PROGRESS: "Em Andamento",
                TaskManager.STATUS_COMPLETED: "Concluída",
                TaskManager.STATUS_CANCELLED: "Cancelada"
            }
            status_name = status_names.get(status, status)
            bot.send_message(chat_id, f"✅ Tarefa #{task_id} atualizada para: {status_name}")
        else:
            bot.send_message(chat_id, f"❌ Tarefa #{task_id} não encontrada ou status inválido.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao atualizar tarefa", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def delete_task_command(bot: TelegramBot, chat_id, args):
    """Remove uma tarefa."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /remover_tarefa [id]")
        return
    
    try:
        task_id = int(args.strip())
        if task_mgr.delete_task(task_id):
            stats_mgr.record_task_deleted()
            bot.send_message(chat_id, f"✅ Tarefa #{task_id} removida com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Tarefa #{task_id} não encontrada.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao remover tarefa", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def overdue_tasks_command(bot: TelegramBot, chat_id):
    """Lista tarefas vencidas."""
    try:
        overdue = task_mgr.get_overdue_tasks()
        if overdue:
            mensagem = "⚠️ *Tarefas Vencidas:*\n\n"
            mensagem += task_mgr.format_tasks_list(overdue)
        else:
            mensagem = "✅ Nenhuma tarefa vencida!"
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar tarefas vencidas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def upcoming_tasks_command(bot: TelegramBot, chat_id, args):
    """Lista tarefas dos próximos dias."""
    try:
        days = 7
        if args:
            try:
                days = int(args.strip())
            except ValueError:
                pass
        
        upcoming = task_mgr.get_upcoming_tasks(days)
        if upcoming:
            mensagem = f"📅 *Tarefas dos Próximos {days} Dias:*\n\n"
            mensagem += task_mgr.format_tasks_list(upcoming)
        else:
            mensagem = f"✅ Nenhuma tarefa nos próximos {days} dias!"
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar tarefas próximas", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


# Funções de Projetos
def create_project_command(bot: TelegramBot, chat_id, args):
    """Cria um projeto."""
    if not args:
        bot.send_message(
            chat_id,
            "❌ Use: /criar_projeto [nome] [descrição]\n\n"
            "Exemplo: /criar_projeto Site Novo\n"
            "Exemplo: /criar_projeto App Mobile Desenvolvimento de app mobile"
        )
        return
    
    try:
        parts = args.split(maxsplit=1)
        nome = parts[0]
        descricao = parts[1] if len(parts) > 1 else None
        
        project = project_mgr.add_project(nome, descricao)
        
        mensagem = "✅ *Projeto criado!*\n\n"
        mensagem += f"📁 {project['nome']}\n"
        if project.get('descricao'):
            mensagem += f"📝 {project['descricao']}\n"
        mensagem += f"🆔 ID: {project['id']}"
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao criar projeto", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao criar projeto: {str(e)}")


def list_projects_command(bot: TelegramBot, chat_id):
    """Lista todos os projetos."""
    try:
        projects = project_mgr.get_all_projects(apenas_ativos=True)
        mensagem = project_mgr.format_projects_list(projects)
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except Exception as e:
        logger.error("Erro ao listar projetos", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro ao listar projetos: {str(e)}")


def view_project_command(bot: TelegramBot, chat_id, args):
    """Visualiza detalhes de um projeto."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /projeto [id]")
        return
    
    try:
        project_id = int(args.strip())
        project = project_mgr.get_project(project_id)
        
        if not project:
            bot.send_message(chat_id, f"❌ Projeto #{project_id} não encontrado.")
            return
        
        tasks = project_mgr.get_project_tasks(project_id)
        completed = len([t for t in tasks if t['status'] == TaskManager.STATUS_COMPLETED])
        
        mensagem = f"📁 *{project['nome']}*\n\n"
        if project.get('descricao'):
            mensagem += f"📝 {project['descricao']}\n\n"
        mensagem += f"✅ Tarefas: {completed}/{len(tasks)}\n\n"
        
        if tasks:
            mensagem += "*Tarefas do Projeto:*\n\n"
            mensagem += task_mgr.format_tasks_list(tasks)
        else:
            mensagem += "Nenhuma tarefa neste projeto."
        
        bot.send_message(chat_id, mensagem, parse_mode="Markdown")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao visualizar projeto", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


def delete_project_command(bot: TelegramBot, chat_id, args):
    """Remove um projeto."""
    if not args:
        bot.send_message(chat_id, "❌ Use: /remover_projeto [id]")
        return
    
    try:
        project_id = int(args.strip())
        if project_mgr.delete_project(project_id):
            bot.send_message(chat_id, f"✅ Projeto #{project_id} removido com sucesso!")
        else:
            bot.send_message(chat_id, f"❌ Projeto #{project_id} não encontrado.")
    except ValueError:
        bot.send_message(chat_id, "❌ ID inválido. Use um número.")
    except Exception as e:
        logger.error("Erro ao remover projeto", exc_info=True, chat_id=chat_id, error=str(e))
        bot.send_message(chat_id, f"❌ Erro: {str(e)}")


@app.route("/webhook", methods=['POST'])
def webhook():
    """
    Endpoint para receber webhooks do Telegram Bot API.
    """
    try:
        data = request.get_json()
        
        # Validação básica do webhook
        if WEBHOOK_SECRET_TOKEN:
            secret_token = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
            if secret_token != WEBHOOK_SECRET_TOKEN:
                logger.warning("Token secreto inválido no webhook", ip=request.remote_addr)
                return jsonify({"ok": False, "error": "Unauthorized"}), 401
        
        # Verifica se é um update válido
        if "message" not in data:
            return jsonify({"ok": True})
        
        update_id = data.get('update_id')
        message_data = data.get('message', {})
        chat_id = message_data.get('chat', {}).get('id')
        
        # Detecta tipo de mensagem de forma mais completa
        message_keys = list(message_data.keys())
        if 'text' in message_data:
            message_type = 'text'
        elif 'voice' in message_data:
            message_type = 'voice'
            logger.info("🎤 Webhook recebeu mensagem de VOZ", update_id=update_id, chat_id=chat_id)
        elif 'photo' in message_data:
            message_type = 'photo'
        elif 'document' in message_data:
            message_type = 'document'
        elif 'audio' in message_data:
            message_type = 'audio'
        elif 'video' in message_data:
            message_type = 'video'
        else:
            message_type = 'other'
            logger.debug("Tipo de mensagem desconhecido no webhook", message_keys=str(message_keys), update_id=update_id, chat_id=chat_id)
        
        logger.log_webhook(update_id, chat_id=chat_id, message_type=message_type)
        
        # Processa a mensagem
        msg = MessageTelegram(data)
        
        # Trabalha apenas com mensagens privadas (assistente pessoal)
        if msg.scope != MessageTelegram.SCOPE_PRIVATE:
            # Ignora mensagens de grupos
            logger.debug("Mensagem de grupo ignorada", chat_id=chat_id)
            return jsonify({"ok": True})
        
        # Inicializa o bot
        bot = TelegramBot()
        
        # Processa comandos ou ações
        process_command(msg, bot)
        
        # Inicia notificações se ainda não estiverem ativas
        get_notificacoes_manager(msg.chat_id)
        
        return jsonify({"ok": True})
        
    except Exception as e:
        logger.error("Erro no webhook", exc_info=True, error=str(e))
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/health", methods=['GET'])
def health():
    """Endpoint de health check."""
    # Limpa arquivos temporários antigos periodicamente
    try:
        removed = temp_cleaner.clean_old_files()
        temp_size = temp_cleaner.get_temp_size()
        file_count = temp_cleaner.get_file_count()
    except Exception as e:
        logger.error("Erro ao limpar arquivos temporários no health check", error=str(e))
        removed = 0
        temp_size = 0
        file_count = 0
    
    return jsonify({
        "status": "ok",
        "service": "assistente-pessoal",
        "temp_files": {
            "count": file_count,
            "size_mb": round(temp_size / 1024 / 1024, 2),
            "cleaned": removed
        }
    })


@app.route("/", methods=['GET'])
def index():
    """Endpoint raiz."""
    return jsonify({
        "service": "Assistente Pessoal Bot",
        "status": "running",
        "webhook": "/webhook",
        "features": ["agenda", "contatos", "instagram"]
    })


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
