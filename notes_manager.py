"""
Gerenciador de notas e lembretes.
"""

import json
import os
from datetime import datetime, timedelta
from paths import Paths
from logger import get_logger

logger = get_logger()


class NotesManager:
    """
    Gerenciador de notas rápidas e lembretes.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de notas."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.notes_file = os.path.join(self.data_dir, 'notes.json')
        self.reminders_file = os.path.join(self.data_dir, 'reminders.json')
        self.load_notes()
        self.load_reminders()
    
    def load_notes(self):
        """Carrega as notas do arquivo JSON."""
        if os.path.exists(self.notes_file):
            try:
                with open(self.notes_file, 'r', encoding='utf-8') as f:
                    self.notes = json.load(f)
            except Exception as e:
                logger.error("Erro ao carregar notas", error=str(e))
                self.notes = []
        else:
            self.notes = []
    
    def save_notes(self):
        """Salva as notas no arquivo JSON."""
        try:
            with open(self.notes_file, 'w', encoding='utf-8') as f:
                json.dump(self.notes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar notas", error=str(e))
    
    def load_reminders(self):
        """Carrega os lembretes do arquivo JSON."""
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
        """Salva os lembretes no arquivo JSON."""
        try:
            with open(self.reminders_file, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar lembretes", error=str(e))
    
    def add_note(self, text, tags=None):
        """
        Adiciona uma nota rápida.
        
        Args:
            text (str): Texto da nota
            tags (list): Lista de tags (opcional)
            
        Returns:
            dict: Nota criada
        """
        note_id = len(self.notes) + 1
        note = {
            'id': note_id,
            'text': text,
            'tags': tags or [],
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        self.notes.append(note)
        self.save_notes()
        
        logger.info("Nota adicionada", note_id=note_id)
        return note
    
    def get_all_notes(self):
        """Retorna todas as notas."""
        return self.notes
    
    def get_note(self, note_id):
        """Retorna uma nota específica."""
        for note in self.notes:
            if note.get('id') == note_id:
                return note
        return None
    
    def search_notes(self, query):
        """
        Busca notas por texto ou tags.
        
        Args:
            query (str): Termo de busca
            
        Returns:
            list: Lista de notas encontradas
        """
        query_lower = query.lower()
        results = []
        
        for note in self.notes:
            text_match = query_lower in note.get('text', '').lower()
            tag_match = any(query_lower in tag.lower() for tag in note.get('tags', []))
            
            if text_match or tag_match:
                results.append(note)
        
        return results
    
    def delete_note(self, note_id):
        """
        Remove uma nota.
        
        Args:
            note_id (int): ID da nota
            
        Returns:
            bool: True se removida, False se não encontrada
        """
        for i, note in enumerate(self.notes):
            if note.get('id') == note_id:
                self.notes.pop(i)
                self.save_notes()
                logger.info("Nota removida", note_id=note_id)
                return True
        return False
    
    def format_note(self, note):
        """Formata uma nota para exibição."""
        created = datetime.fromisoformat(note.get('created_at', datetime.now().isoformat()))
        created_str = created.strftime("%d/%m/%Y %H:%M")
        
        texto = f"📝 *Nota #{note.get('id')}*\n\n"
        texto += f"{note.get('text', '')}\n\n"
        
        if note.get('tags'):
            texto += f"🏷️ Tags: {', '.join(note.get('tags'))}\n"
        
        texto += f"📅 Criada em: {created_str}"
        
        return texto
    
    def format_notes_list(self, notes):
        """Formata lista de notas para exibição."""
        if not notes:
            return "📝 Nenhuma nota encontrada."
        
        texto = f"📝 *Notas ({len(notes)}):*\n\n"
        
        for note in notes:
            note_text = note.get('text', '')[:60]
            if len(note.get('text', '')) > 60:
                note_text += "..."
            
            created = datetime.fromisoformat(note.get('created_at', datetime.now().isoformat()))
            created_str = created.strftime("%d/%m/%Y")
            
            texto += f"*#{note.get('id')}* - {note_text}\n"
            texto += f"📅 {created_str}\n\n"
        
        return texto
    
    def add_reminder(self, text, data_hora):
        """
        Adiciona um lembrete.
        
        Args:
            text (str): Texto do lembrete
            data_hora (str): Data e hora no formato "YYYY-MM-DD HH:MM" ou "DD/MM/YYYY HH:MM"
            
        Returns:
            dict: Lembrete criado ou None em caso de erro
        """
        try:
            # Tenta parsear ambos os formatos
            try:
                if '/' in data_hora:
                    dt = datetime.strptime(data_hora, "%d/%m/%Y %H:%M")
                else:
                    dt = datetime.strptime(data_hora, "%Y-%m-%d %H:%M")
            except ValueError:
                return None
            
            reminder_id = len(self.reminders) + 1
            reminder = {
                'id': reminder_id,
                'text': text,
                'data_hora': dt.isoformat(),
                'created_at': datetime.now().isoformat(),
                'notified': False
            }
            
            self.reminders.append(reminder)
            self.save_reminders()
            
            logger.info("Lembrete adicionado", reminder_id=reminder_id, data_hora=data_hora)
            return reminder
            
        except Exception as e:
            logger.error("Erro ao adicionar lembrete", error=str(e))
            return None
    
    def get_pending_reminders(self):
        """Retorna lembretes pendentes (não notificados e com data/hora no futuro)."""
        now = datetime.now()
        pending = []
        
        for reminder in self.reminders:
            if reminder.get('notified', False):
                continue
            
            try:
                reminder_dt = datetime.fromisoformat(reminder.get('data_hora'))
                if reminder_dt > now:
                    pending.append(reminder)
            except:
                continue
        
        return sorted(pending, key=lambda x: x.get('data_hora'))
    
    def get_due_reminders(self):
        """Retorna lembretes que estão vencidos (data/hora passou e não foram notificados)."""
        now = datetime.now()
        due = []
        
        for reminder in self.reminders:
            if reminder.get('notified', False):
                continue
            
            try:
                reminder_dt = datetime.fromisoformat(reminder.get('data_hora'))
                if reminder_dt <= now:
                    due.append(reminder)
            except:
                continue
        
        return sorted(due, key=lambda x: x.get('data_hora'))
    
    def mark_reminder_notified(self, reminder_id):
        """Marca um lembrete como notificado."""
        for reminder in self.reminders:
            if reminder.get('id') == reminder_id:
                reminder['notified'] = True
                self.save_reminders()
                return True
        return False
    
    def delete_reminder(self, reminder_id):
        """Remove um lembrete."""
        for i, reminder in enumerate(self.reminders):
            if reminder.get('id') == reminder_id:
                self.reminders.pop(i)
                self.save_reminders()
                logger.info("Lembrete removido", reminder_id=reminder_id)
                return True
        return False
    
    def format_reminder(self, reminder):
        """Formata um lembrete para exibição."""
        reminder_dt = datetime.fromisoformat(reminder.get('data_hora'))
        reminder_str = reminder_dt.strftime("%d/%m/%Y %H:%M")
        created = datetime.fromisoformat(reminder.get('created_at', datetime.now().isoformat()))
        created_str = created.strftime("%d/%m/%Y %H:%M")
        
        status = "✅ Notificado" if reminder.get('notified') else "⏰ Pendente"
        
        texto = f"⏰ *Lembrete #{reminder.get('id')}*\n\n"
        texto += f"{reminder.get('text', '')}\n\n"
        texto += f"📅 Data/Hora: {reminder_str}\n"
        texto += f"📝 Criado em: {created_str}\n"
        texto += f"Status: {status}"
        
        return texto
    
    def format_reminders_list(self, reminders):
        """Formata lista de lembretes para exibição."""
        if not reminders:
            return "⏰ Nenhum lembrete encontrado."
        
        texto = f"⏰ *Lembretes ({len(reminders)}):*\n\n"
        
        for reminder in reminders:
            reminder_dt = datetime.fromisoformat(reminder.get('data_hora'))
            reminder_str = reminder_dt.strftime("%d/%m/%Y %H:%M")
            
            status = "✅" if reminder.get('notified') else "⏰"
            reminder_text = reminder.get('text', '')[:50]
            if len(reminder.get('text', '')) > 50:
                reminder_text += "..."
            
            texto += f"{status} *#{reminder.get('id')}* - {reminder_text}\n"
            texto += f"📅 {reminder_str}\n\n"
        
        return texto
