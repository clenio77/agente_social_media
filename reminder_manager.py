"""
Gerenciador de lembretes inteligentes.
"""

import json
import os
from datetime import datetime, timedelta
from paths import Paths
from logger import get_logger

logger = get_logger()


class ReminderManager:
    """
    Gerenciador de lembretes inteligentes.
    """
    
    RECURRENCE_NONE = "none"
    RECURRENCE_DAILY = "daily"
    RECURRENCE_WEEKLY = "weekly"
    RECURRENCE_MONTHLY = "monthly"
    
    def __init__(self):
        """Inicializa o gerenciador de lembretes."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.reminders_file = os.path.join(self.data_dir, 'reminders.json')
        self.load_reminders()
    
    def load_reminders(self):
        """Carrega lembretes do arquivo JSON."""
        if os.path.exists(self.reminders_file):
            try:
                with open(self.reminders_file, 'r', encoding='utf-8') as f:
                    self.reminders = json.load(f)
            except Exception as e:
                logger.error("Erro ao carregar lembretes", error=str(e))
                self.reminders = []
        else:
            self.reminders = []
    
    def save_reminders(self):
        """Salva lembretes no arquivo JSON."""
        try:
            with open(self.reminders_file, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar lembretes", error=str(e))
    
    def add_reminder(self, texto, data_hora, recorrencia=RECURRENCE_NONE, ativo=True):
        """
        Adiciona um lembrete.
        
        Args:
            texto (str): Texto do lembrete
            data_hora (str): Data e hora no formato "YYYY-MM-DD HH:MM"
            recorrencia (str): Tipo de recorrência (none, daily, weekly, monthly)
            ativo (bool): Se o lembrete está ativo
            
        Returns:
            dict: Lembrete criado
        """
        try:
            dt = datetime.strptime(data_hora, "%Y-%m-%d %H:%M")
        except ValueError:
            raise ValueError("Formato de data/hora inválido. Use: YYYY-MM-DD HH:MM")
        
        reminder = {
            'id': len(self.reminders) + 1,
            'texto': texto,
            'data_hora': data_hora,
            'recorrencia': recorrencia,
            'ativo': ativo,
            'criado_em': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'ultima_notificacao': None,
            'proxima_execucao': data_hora
        }
        
        self.reminders.append(reminder)
        self.save_reminders()
        logger.info("Lembrete criado", reminder_id=reminder['id'], texto=texto)
        return reminder
    
    def get_all_reminders(self, apenas_ativos=False):
        """
        Retorna todos os lembretes.
        
        Args:
            apenas_ativos (bool): Se True, retorna apenas lembretes ativos
            
        Returns:
            list: Lista de lembretes
        """
        if apenas_ativos:
            return [r for r in self.reminders if r.get('ativo', True)]
        return self.reminders.copy()
    
    def get_pending_reminders(self):
        """
        Retorna lembretes pendentes (que ainda não foram notificados).
        
        Returns:
            list: Lista de lembretes pendentes
        """
        now = datetime.now()
        pending = []
        
        for reminder in self.reminders:
            if not reminder.get('ativo', True):
                continue
            
            try:
                next_exec = datetime.strptime(reminder['proxima_execucao'], "%Y-%m-%d %H:%M")
                if next_exec <= now:
                    pending.append(reminder)
            except (ValueError, KeyError):
                continue
        
        return sorted(pending, key=lambda x: x['proxima_execucao'])
    
    def get_upcoming_reminders(self, days=7):
        """
        Retorna lembretes dos próximos N dias.
        
        Args:
            days (int): Número de dias
            
        Returns:
            list: Lista de lembretes
        """
        now = datetime.now()
        end_date = now + timedelta(days=days)
        upcoming = []
        
        for reminder in self.reminders:
            if not reminder.get('ativo', True):
                continue
            
            try:
                next_exec = datetime.strptime(reminder['proxima_execucao'], "%Y-%m-%d %H:%M")
                if now <= next_exec <= end_date:
                    upcoming.append(reminder)
            except (ValueError, KeyError):
                continue
        
        return sorted(upcoming, key=lambda x: x['proxima_execucao'])
    
    def mark_notified(self, reminder_id):
        """
        Marca um lembrete como notificado e calcula próxima execução.
        
        Args:
            reminder_id (int): ID do lembrete
        """
        for reminder in self.reminders:
            if reminder['id'] == reminder_id:
                reminder['ultima_notificacao'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Calcula próxima execução se for recorrente
                if reminder['recorrencia'] != self.RECURRENCE_NONE:
                    current = datetime.strptime(reminder['proxima_execucao'], "%Y-%m-%d %H:%M")
                    
                    if reminder['recorrencia'] == self.RECURRENCE_DAILY:
                        next_exec = current + timedelta(days=1)
                    elif reminder['recorrencia'] == self.RECURRENCE_WEEKLY:
                        next_exec = current + timedelta(weeks=1)
                    elif reminder['recorrencia'] == self.RECURRENCE_MONTHLY:
                        next_exec = current + timedelta(days=30)
                    else:
                        next_exec = current
                    
                    reminder['proxima_execucao'] = next_exec.strftime("%Y-%m-%d %H:%M")
                else:
                    # Se não é recorrente, desativa após notificação
                    reminder['ativo'] = False
                
                self.save_reminders()
                logger.info("Lembrete marcado como notificado", reminder_id=reminder_id)
                return
        
        logger.warning("Lembrete não encontrado", reminder_id=reminder_id)
    
    def delete_reminder(self, reminder_id):
        """
        Remove um lembrete.
        
        Args:
            reminder_id (int): ID do lembrete
            
        Returns:
            bool: True se removido, False se não encontrado
        """
        original_count = len(self.reminders)
        self.reminders = [r for r in self.reminders if r['id'] != reminder_id]
        
        if len(self.reminders) < original_count:
            self.save_reminders()
            logger.info("Lembrete removido", reminder_id=reminder_id)
            return True
        
        logger.warning("Lembrete não encontrado para remoção", reminder_id=reminder_id)
        return False
    
    def toggle_reminder(self, reminder_id):
        """
        Ativa/desativa um lembrete.
        
        Args:
            reminder_id (int): ID do lembrete
            
        Returns:
            bool: True se alterado, False se não encontrado
        """
        for reminder in self.reminders:
            if reminder['id'] == reminder_id:
                reminder['ativo'] = not reminder.get('ativo', True)
                self.save_reminders()
                logger.info("Status do lembrete alterado", reminder_id=reminder_id, ativo=reminder['ativo'])
                return True
        
        logger.warning("Lembrete não encontrado", reminder_id=reminder_id)
        return False
    
    def format_reminders_list(self, reminders):
        """
        Formata lista de lembretes para exibição.
        
        Args:
            reminders (list): Lista de lembretes
            
        Returns:
            str: Lista formatada
        """
        if not reminders:
            return "📝 Nenhum lembrete encontrado."
        
        mensagem = f"📝 *Lembretes ({len(reminders)})*\n\n"
        
        for reminder in reminders:
            status = "✅" if reminder.get('ativo', True) else "❌"
            rec = reminder.get('recorrencia', 'none')
            rec_text = {
                'none': '',
                'daily': ' (Diário)',
                'weekly': ' (Semanal)',
                'monthly': ' (Mensal)'
            }.get(rec, '')
            
            try:
                dt = datetime.strptime(reminder['proxima_execucao'], "%Y-%m-%d %H:%M")
                data_str = dt.strftime("%d/%m/%Y às %H:%M")
            except:
                data_str = reminder.get('proxima_execucao', 'Data inválida')
            
            mensagem += f"{status} *ID {reminder['id']}*{rec_text}\n"
            mensagem += f"📌 {reminder['texto']}\n"
            mensagem += f"🕐 {data_str}\n\n"
        
        return mensagem

