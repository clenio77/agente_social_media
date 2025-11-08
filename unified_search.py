"""
Busca inteligente unificada em todos os dados.
"""

from agenda_manager import AgendaManager
from contatos_manager import ContatosManager
from notes_manager import NotesManager
from logger import get_logger

logger = get_logger()


class UnifiedSearch:
    """
    Busca unificada em eventos, contatos, notas, etc.
    """
    
    def __init__(self):
        """Inicializa a busca unificada."""
        self.agenda = AgendaManager()
        self.contatos = ContatosManager()
        self.notes = NotesManager()
    
    def search(self, query):
        """
        Busca em todos os dados.
        
        Args:
            query (str): Termo de busca
            
        Returns:
            dict: {
                'events': list,
                'contacts': list,
                'notes': list,
                'total': int
            }
        """
        results = {
            'events': [],
            'contacts': [],
            'notes': [],
            'total': 0
        }
        
        query_lower = query.lower()
        
        # Busca em eventos
        try:
            all_events = self.agenda.get_events(days=365)  # Último ano
            for event in all_events:
                if (query_lower in event.get('titulo', '').lower() or
                    query_lower in event.get('descricao', '').lower()):
                    results['events'].append(event)
        except Exception as e:
            logger.error("Erro ao buscar eventos", error=str(e))
        
        # Busca em contatos
        try:
            results['contacts'] = self.contatos.search_contact(query)
        except Exception as e:
            logger.error("Erro ao buscar contatos", error=str(e))
        
        # Busca em notas
        try:
            results['notes'] = self.notes.search_notes(query)
        except Exception as e:
            logger.error("Erro ao buscar notas", error=str(e))
        
        results['total'] = len(results['events']) + len(results['contacts']) + len(results['notes'])
        
        logger.info(
            "Busca unificada realizada",
            query=query,
            events=len(results['events']),
            contacts=len(results['contacts']),
            notes=len(results['notes']),
            total=results['total']
        )
        
        return results
    
    def format_search_results(self, results):
        """
        Formata os resultados da busca para exibição.
        
        Args:
            results (dict): Resultados da busca
            
        Returns:
            str: Texto formatado
        """
        if results['total'] == 0:
            return "🔍 *Nenhum resultado encontrado.*\n\nTente usar termos diferentes."
        
        texto = f"🔍 *Resultados da busca ({results['total']}):*\n\n"
        
        # Eventos
        if results['events']:
            texto += f"📅 *Eventos ({len(results['events'])}):*\n"
            for event in results['events'][:5]:  # Limita a 5
                texto += f"• {event.get('titulo', 'Sem título')}\n"
                if event.get('data_hora'):
                    texto += f"  📅 {event.get('data_hora')}\n"
            if len(results['events']) > 5:
                texto += f"... e mais {len(results['events']) - 5} evento(s)\n"
            texto += "\n"
        
        # Contatos
        if results['contacts']:
            texto += f"📞 *Contatos ({len(results['contacts'])}):*\n"
            for contact in results['contacts'][:5]:  # Limita a 5
                texto += f"• {contact.get('nome', 'Sem nome')} - {contact.get('telefone', '')}\n"
            if len(results['contacts']) > 5:
                texto += f"... e mais {len(results['contacts']) - 5} contato(s)\n"
            texto += "\n"
        
        # Notas
        if results['notes']:
            texto += f"📝 *Notas ({len(results['notes'])}):*\n"
            for note in results['notes'][:5]:  # Limita a 5
                note_text = note.get('text', '')[:50]
                if len(note.get('text', '')) > 50:
                    note_text += "..."
                texto += f"• {note_text}\n"
            if len(results['notes']) > 5:
                texto += f"... e mais {len(results['notes']) - 5} nota(s)\n"
        
        return texto

