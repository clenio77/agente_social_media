"""
Gerenciador de estatísticas e relatórios.
"""

import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
from paths import Paths
from logger import get_logger

logger = get_logger()


class StatisticsManager:
    """
    Gerenciador de estatísticas e relatórios.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de estatísticas."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.stats_file = os.path.join(self.data_dir, 'statistics.json')
        self.load_statistics()
    
    def load_statistics(self):
        """Carrega estatísticas do arquivo JSON."""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    self.stats = json.load(f)
            except Exception as e:
                logger.error("Erro ao carregar estatísticas", error=str(e))
                self.stats = {
                    'events': {'created': 0, 'completed': 0, 'deleted': 0},
                    'contacts': {'added': 0, 'deleted': 0, 'total': 0},
                    'emails': {'sent': 0},
                    'instagram': {'posts': 0, 'stories': 0},
                    'notes': {'created': 0, 'deleted': 0},
                    'tasks': {'created': 0, 'completed': 0, 'deleted': 0},
                    'activity_by_date': {}
                }
        else:
            self.stats = {
                'events': {'created': 0, 'completed': 0, 'deleted': 0},
                'contacts': {'added': 0, 'deleted': 0, 'total': 0},
                'emails': {'sent': 0},
                'instagram': {'posts': 0, 'stories': 0},
                'notes': {'created': 0, 'deleted': 0},
                'tasks': {'created': 0, 'completed': 0, 'deleted': 0},
                'activity_by_date': {}
            }
    
    def save_statistics(self):
        """Salva estatísticas no arquivo JSON."""
        try:
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar estatísticas", error=str(e))
    
    def record_event_created(self):
        """Registra criação de evento."""
        self.stats['events']['created'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_event_completed(self):
        """Registra conclusão de evento."""
        self.stats['events']['completed'] += 1
        self.save_statistics()
    
    def record_event_deleted(self):
        """Registra exclusão de evento."""
        self.stats['events']['deleted'] += 1
        self.save_statistics()
    
    def record_contact_added(self):
        """Registra adição de contato."""
        self.stats['contacts']['added'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_contact_deleted(self):
        """Registra exclusão de contato."""
        self.stats['contacts']['deleted'] += 1
        self.save_statistics()
    
    def update_contacts_total(self, total):
        """Atualiza total de contatos."""
        self.stats['contacts']['total'] = total
        self.save_statistics()
    
    def record_email_sent(self):
        """Registra envio de email."""
        self.stats['emails']['sent'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_instagram_post(self):
        """Registra post no Instagram."""
        self.stats['instagram']['posts'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_instagram_story(self):
        """Registra story no Instagram."""
        self.stats['instagram']['stories'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_note_created(self):
        """Registra criação de nota."""
        self.stats['notes']['created'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_note_deleted(self):
        """Registra exclusão de nota."""
        self.stats['notes']['deleted'] += 1
        self.save_statistics()
    
    def record_task_created(self):
        """Registra criação de tarefa."""
        self.stats['tasks']['created'] += 1
        self._record_activity()
        self.save_statistics()
    
    def record_task_completed(self):
        """Registra conclusão de tarefa."""
        self.stats['tasks']['completed'] += 1
        self.save_statistics()
    
    def record_task_deleted(self):
        """Registra exclusão de tarefa."""
        self.stats['tasks']['deleted'] += 1
        self.save_statistics()
    
    def _record_activity(self):
        """Registra atividade do dia."""
        today = datetime.now().strftime('%Y-%m-%d')
        if today not in self.stats['activity_by_date']:
            self.stats['activity_by_date'][today] = 0
        self.stats['activity_by_date'][today] += 1
    
    def get_general_statistics(self):
        """Retorna estatísticas gerais."""
        return {
            'events': self.stats['events'].copy(),
            'contacts': self.stats['contacts'].copy(),
            'emails': self.stats['emails'].copy(),
            'instagram': self.stats['instagram'].copy(),
            'notes': self.stats['notes'].copy(),
            'tasks': self.stats['tasks'].copy(),
            'total_activity': sum(self.stats['activity_by_date'].values())
        }
    
    def get_all_statistics(self):
        """Retorna todas as estatísticas incluindo atividade por data."""
        return {
            'events': self.stats['events'].copy(),
            'contacts': self.stats['contacts'].copy(),
            'emails': self.stats['emails'].copy(),
            'instagram': self.stats['instagram'].copy(),
            'notes': self.stats['notes'].copy(),
            'tasks': self.stats['tasks'].copy(),
            'activity_by_date': self.stats['activity_by_date'].copy(),
            'total_activity': sum(self.stats['activity_by_date'].values())
        }
    
    def get_weekly_report(self):
        """Retorna relatório semanal."""
        today = datetime.now()
        week_ago = today - timedelta(days=7)
        
        # Filtra atividades da última semana
        week_activities = {
            date: count for date, count in self.stats['activity_by_date'].items()
            if datetime.strptime(date, '%Y-%m-%d') >= week_ago
        }
        
        return {
            'period': f"{week_ago.strftime('%d/%m/%Y')} a {today.strftime('%d/%m/%Y')}",
            'total_activities': sum(week_activities.values()),
            'activities_by_day': week_activities,
            'events_created': self.stats['events']['created'],
            'contacts_added': self.stats['contacts']['added'],
            'emails_sent': self.stats['emails']['sent'],
            'instagram_posts': self.stats['instagram']['posts'],
            'tasks_completed': self.stats['tasks']['completed']
        }
    
    def get_monthly_report(self):
        """Retorna relatório mensal."""
        today = datetime.now()
        month_ago = today - timedelta(days=30)
        
        # Filtra atividades do último mês
        month_activities = {
            date: count for date, count in self.stats['activity_by_date'].items()
            if datetime.strptime(date, '%Y-%m-%d') >= month_ago
        }
        
        return {
            'period': f"{month_ago.strftime('%d/%m/%Y')} a {today.strftime('%d/%m/%Y')}",
            'total_activities': sum(month_activities.values()),
            'activities_by_day': month_activities,
            'events_created': self.stats['events']['created'],
            'contacts_added': self.stats['contacts']['added'],
            'emails_sent': self.stats['emails']['sent'],
            'instagram_posts': self.stats['instagram']['posts'],
            'tasks_completed': self.stats['tasks']['completed'],
            'average_daily_activity': sum(month_activities.values()) / 30 if month_activities else 0
        }
    
    def format_statistics(self, stats):
        """Formata estatísticas para exibição."""
        mensagem = "📊 *Estatísticas Gerais*\n\n"
        
        mensagem += "*📅 Eventos:*\n"
        mensagem += f"• Criados: {stats['events']['created']}\n"
        mensagem += f"• Concluídos: {stats['events']['completed']}\n"
        mensagem += f"• Removidos: {stats['events']['deleted']}\n\n"
        
        mensagem += "*📞 Contatos:*\n"
        mensagem += f"• Total: {stats['contacts']['total']}\n"
        mensagem += f"• Adicionados: {stats['contacts']['added']}\n"
        mensagem += f"• Removidos: {stats['contacts']['deleted']}\n\n"
        
        mensagem += "*📧 Emails:*\n"
        mensagem += f"• Enviados: {stats['emails']['sent']}\n\n"
        
        mensagem += "*📸 Instagram:*\n"
        mensagem += f"• Posts: {stats['instagram']['posts']}\n"
        mensagem += f"• Stories: {stats['instagram']['stories']}\n\n"
        
        mensagem += "*📝 Notas:*\n"
        mensagem += f"• Criadas: {stats['notes']['created']}\n"
        mensagem += f"• Removidas: {stats['notes']['deleted']}\n\n"
        
        mensagem += "*✅ Tarefas:*\n"
        mensagem += f"• Criadas: {stats['tasks']['created']}\n"
        mensagem += f"• Concluídas: {stats['tasks']['completed']}\n"
        mensagem += f"• Removidas: {stats['tasks']['deleted']}\n\n"
        
        mensagem += f"*🎯 Total de Atividades:* {stats['total_activity']}"
        
        return mensagem
    
    def format_weekly_report(self, report):
        """Formata relatório semanal para exibição."""
        mensagem = f"📅 *Relatório Semanal*\n\n"
        mensagem += f"*Período:* {report['period']}\n\n"
        
        mensagem += f"*📊 Total de Atividades:* {report['total_activities']}\n\n"
        
        if report['activities_by_day']:
            mensagem += "*Atividades por Dia:*\n"
            for date, count in sorted(report['activities_by_day'].items()):
                date_obj = datetime.strptime(date, '%Y-%m-%d')
                mensagem += f"• {date_obj.strftime('%d/%m')}: {count} atividade(s)\n"
            mensagem += "\n"
        
        mensagem += "*Resumo:*\n"
        mensagem += f"• Eventos criados: {report['events_created']}\n"
        mensagem += f"• Contatos adicionados: {report['contacts_added']}\n"
        mensagem += f"• Emails enviados: {report['emails_sent']}\n"
        mensagem += f"• Posts Instagram: {report['instagram_posts']}\n"
        mensagem += f"• Tarefas concluídas: {report['tasks_completed']}\n"
        
        return mensagem
    
    def format_monthly_report(self, report):
        """Formata relatório mensal para exibição."""
        mensagem = f"📅 *Relatório Mensal*\n\n"
        mensagem += f"*Período:* {report['period']}\n\n"
        
        mensagem += f"*📊 Total de Atividades:* {report['total_activities']}\n"
        mensagem += f"*📈 Média Diária:* {report['average_daily_activity']:.1f} atividade(s)\n\n"
        
        if report['activities_by_day']:
            # Agrupa por semana para melhor visualização
            semanas = defaultdict(int)
            for date, count in report['activities_by_day'].items():
                date_obj = datetime.strptime(date, '%Y-%m-%d')
                semana = f"Semana {date_obj.isocalendar()[1]}"
                semanas[semana] += count
            
            mensagem += "*Atividades por Semana:*\n"
            for semana, count in sorted(semanas.items()):
                mensagem += f"• {semana}: {count} atividade(s)\n"
            mensagem += "\n"
        
        mensagem += "*Resumo:*\n"
        mensagem += f"• Eventos criados: {report['events_created']}\n"
        mensagem += f"• Contatos adicionados: {report['contacts_added']}\n"
        mensagem += f"• Emails enviados: {report['emails_sent']}\n"
        mensagem += f"• Posts Instagram: {report['instagram_posts']}\n"
        mensagem += f"• Tarefas concluídas: {report['tasks_completed']}\n"
        
        return mensagem

