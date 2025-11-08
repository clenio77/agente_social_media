import json
import os
from datetime import datetime, timedelta
from paths import Paths


class AgendaManager:
    """
    Gerenciador de agenda pessoal.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de agenda."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.agenda_file = os.path.join(self.data_dir, 'agenda.json')
        self.load_agenda()
    
    def load_agenda(self):
        """Carrega a agenda do arquivo JSON."""
        if os.path.exists(self.agenda_file):
            try:
                with open(self.agenda_file, 'r', encoding='utf-8') as f:
                    self.agenda = json.load(f)
            except:
                self.agenda = []
        else:
            self.agenda = []
    
    def save_agenda(self):
        """Salva a agenda no arquivo JSON."""
        with open(self.agenda_file, 'w', encoding='utf-8') as f:
            json.dump(self.agenda, f, ensure_ascii=False, indent=2)
    
    def add_event(self, titulo, data_hora, descricao=None, local=None):
        """
        Adiciona um evento à agenda.
        
        Args:
            titulo (str): Título do evento
            data_hora (str): Data e hora no formato "YYYY-MM-DD HH:MM"
            descricao (str): Descrição do evento (opcional)
            local (str): Local do evento (opcional)
            
        Returns:
            dict: Evento criado
        """
        try:
            dt = datetime.strptime(data_hora, "%Y-%m-%d %H:%M")
        except ValueError:
            try:
                dt = datetime.strptime(data_hora, "%d/%m/%Y %H:%M")
            except ValueError:
                return None
        
        evento = {
            "id": len(self.agenda) + 1,
            "titulo": titulo,
            "data_hora": dt.isoformat(),
            "descricao": descricao or "",
            "local": local or "",
            "criado_em": datetime.now().isoformat()
        }
        
        self.agenda.append(evento)
        self.save_agenda()
        return evento
    
    def get_events(self, dias=7):
        """
        Obtém eventos dos próximos N dias.
        
        Args:
            dias (int): Número de dias para frente
            
        Returns:
            list: Lista de eventos
        """
        hoje = datetime.now()
        limite = hoje + timedelta(days=dias)
        
        eventos_futuros = []
        for evento in self.agenda:
            try:
                dt = datetime.fromisoformat(evento["data_hora"])
                if hoje <= dt <= limite:
                    eventos_futuros.append(evento)
            except:
                continue
        
        # Ordena por data
        eventos_futuros.sort(key=lambda x: x["data_hora"])
        return eventos_futuros
    
    def get_today_events(self):
        """Obtém eventos de hoje."""
        hoje = datetime.now().date()
        eventos_hoje = []
        
        for evento in self.agenda:
            try:
                dt = datetime.fromisoformat(evento["data_hora"]).date()
                if dt == hoje:
                    eventos_hoje.append(evento)
            except:
                continue
        
        eventos_hoje.sort(key=lambda x: x["data_hora"])
        return eventos_hoje
    
    def delete_event(self, event_id):
        """
        Remove um evento da agenda.
        
        Args:
            event_id (int): ID do evento
            
        Returns:
            bool: True se removido com sucesso
        """
        original_len = len(self.agenda)
        self.agenda = [e for e in self.agenda if e["id"] != event_id]
        
        if len(self.agenda) < original_len:
            self.save_agenda()
            return True
        return False
    
    def format_event(self, evento):
        """Formata um evento para exibição."""
        try:
            dt = datetime.fromisoformat(evento["data_hora"])
            data_str = dt.strftime("%d/%m/%Y")
            hora_str = dt.strftime("%H:%M")
            
            texto = f"📅 {evento['titulo']}\n"
            texto += f"🕐 {data_str} às {hora_str}\n"
            
            if evento.get("local"):
                texto += f"📍 {evento['local']}\n"
            
            if evento.get("descricao"):
                texto += f"📝 {evento['descricao']}\n"
            
            texto += f"🆔 ID: {evento['id']}"
            
            return texto
        except Exception as e:
            return f"Erro ao formatar evento: {e}"
    
    def format_events_list(self, eventos):
        """Formata uma lista de eventos para exibição."""
        if not eventos:
            return "📅 Nenhum evento encontrado."
        
        texto = f"📅 *Eventos encontrados ({len(eventos)}):*\n\n"
        for evento in eventos:
            texto += self.format_event(evento) + "\n\n"
        
        return texto

