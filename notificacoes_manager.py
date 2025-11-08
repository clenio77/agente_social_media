import os
import threading
import time
from datetime import datetime, timedelta
from agenda_manager import AgendaManager
from telegram_bot import TelegramBot
from dotenv import load_dotenv

load_dotenv()


class NotificacoesManager:
    """
    Gerenciador de notificações de eventos próximos.
    """
    
    def __init__(self, chat_id):
        """
        Inicializa o gerenciador de notificações.
        
        Args:
            chat_id: ID do chat do Telegram para enviar notificações
        """
        self.chat_id = chat_id
        self.agenda = AgendaManager()
        self.bot = TelegramBot()
        self.running = False
        self.thread = None
        self.notificados = set()  # IDs de eventos já notificados
    
    def start(self):
        """Inicia o serviço de notificações em background."""
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._check_loop, daemon=True)
        self.thread.start()
        print("🔔 Serviço de notificações iniciado")
    
    def stop(self):
        """Para o serviço de notificações."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        print("🔔 Serviço de notificações parado")
    
    def _check_loop(self):
        """Loop principal que verifica eventos próximos."""
        while self.running:
            try:
                self._check_upcoming_events()
                time.sleep(60)  # Verifica a cada minuto
            except Exception as e:
                print(f"Erro no loop de notificações: {e}")
                time.sleep(60)
    
    def _check_upcoming_events(self):
        """Verifica eventos próximos e envia notificações."""
        agora = datetime.now()
        
        # Busca eventos dos próximos 24 horas
        eventos = self.agenda.get_events(dias=1)
        
        for evento in eventos:
            event_id = evento["id"]
            
            # Se já notificou, pula
            if event_id in self.notificados:
                continue
            
            try:
                dt_evento = datetime.fromisoformat(evento["data_hora"])
                tempo_restante = dt_evento - agora
                
                # Notifica 1 hora antes
                if timedelta(minutes=55) <= tempo_restante <= timedelta(hours=1, minutes=5):
                    self._send_notification(evento, "1 hora")
                    self.notificados.add(event_id)
                
                # Notifica 15 minutos antes
                elif timedelta(minutes=10) <= tempo_restante <= timedelta(minutes=20):
                    self._send_notification(evento, "15 minutos")
                    self.notificados.add(event_id)
                
                # Notifica quando o evento começar
                elif tempo_restante <= timedelta(minutes=5) and tempo_restante >= timedelta(minutes=-5):
                    self._send_notification(evento, "agora")
                    self.notificados.add(event_id)
                    
            except Exception as e:
                print(f"Erro ao processar evento {event_id}: {e}")
        
        # Limpa eventos passados da lista de notificados
        self._clean_old_notifications()
    
    def _send_notification(self, evento, tempo):
        """Envia notificação de evento próximo."""
        try:
            dt_evento = datetime.fromisoformat(evento["data_hora"])
            data_str = dt_evento.strftime("%d/%m/%Y")
            hora_str = dt_evento.strftime("%H:%M")
            
            if tempo == "agora":
                mensagem = f"🔔 *Evento começando agora!*\n\n"
            else:
                mensagem = f"⏰ *Lembrete: Evento em {tempo}*\n\n"
            
            mensagem += f"📅 *{evento['titulo']}*\n"
            mensagem += f"🕐 {data_str} às {hora_str}\n"
            
            if evento.get("local"):
                mensagem += f"📍 {evento['local']}\n"
            
            if evento.get("descricao"):
                mensagem += f"📝 {evento['descricao']}\n"
            
            self.bot.send_message(self.chat_id, mensagem, parse_mode="Markdown")
            print(f"Notificação enviada: {evento['titulo']} ({tempo})")
            
        except Exception as e:
            print(f"Erro ao enviar notificação: {e}")
    
    def _clean_old_notifications(self):
        """Remove eventos passados da lista de notificados."""
        agora = datetime.now()
        eventos_passados = []
        
        for event_id in list(self.notificados):
            evento = next((e for e in self.agenda.agenda if e["id"] == event_id), None)
            if evento:
                try:
                    dt_evento = datetime.fromisoformat(evento["data_hora"])
                    if dt_evento < agora - timedelta(hours=1):
                        eventos_passados.append(event_id)
                except:
                    eventos_passados.append(event_id)
            else:
                eventos_passados.append(event_id)
        
        for event_id in eventos_passados:
            self.notificados.discard(event_id)
    
    def reset_notifications(self):
        """Reseta a lista de notificados (útil para testes)."""
        self.notificados.clear()
        print("Lista de notificados resetada")


# Dicionário global para armazenar instâncias de notificações por chat
_notificacoes_instances = {}


def get_notificacoes_manager(chat_id):
    """
    Obtém ou cria uma instância de NotificacoesManager para um chat.
    
    Args:
        chat_id: ID do chat do Telegram
        
    Returns:
        NotificacoesManager: Instância do gerenciador
    """
    if chat_id not in _notificacoes_instances:
        _notificacoes_instances[chat_id] = NotificacoesManager(chat_id)
        _notificacoes_instances[chat_id].start()
    
    return _notificacoes_instances[chat_id]

