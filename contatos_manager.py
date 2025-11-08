import json
import os
from datetime import datetime
from paths import Paths


class ContatosManager:
    """
    Gerenciador de lista telefônica/contatos.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de contatos."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.contatos_file = os.path.join(self.data_dir, 'contatos.json')
        self.load_contatos()
    
    def load_contatos(self):
        """Carrega os contatos do arquivo JSON."""
        if os.path.exists(self.contatos_file):
            try:
                with open(self.contatos_file, 'r', encoding='utf-8') as f:
                    self.contatos = json.load(f)
            except:
                self.contatos = []
        else:
            self.contatos = []
    
    def save_contatos(self):
        """Salva os contatos no arquivo JSON."""
        with open(self.contatos_file, 'w', encoding='utf-8') as f:
            json.dump(self.contatos, f, ensure_ascii=False, indent=2)
    
    def add_contact(self, nome, telefone, email=None, empresa=None, notas=None):
        """
        Adiciona um contato à lista.
        
        Args:
            nome (str): Nome do contato
            telefone (str): Número de telefone
            email (str): Email (opcional)
            empresa (str): Empresa (opcional)
            notas (str): Notas adicionais (opcional)
            
        Returns:
            dict: Contato criado
        """
        # Remove caracteres não numéricos do telefone
        telefone_limpo = ''.join(filter(str.isdigit, telefone))
        
        contato = {
            "id": len(self.contatos) + 1,
            "nome": nome,
            "telefone": telefone_limpo,
            "email": email or "",
            "empresa": empresa or "",
            "notas": notas or "",
            "criado_em": datetime.now().isoformat()
        }
        
        self.contatos.append(contato)
        self.save_contatos()
        return contato
    
    def search_contact(self, query):
        """
        Busca contatos por nome, telefone ou email.
        
        Args:
            query (str): Termo de busca
            
        Returns:
            list: Lista de contatos encontrados
        """
        query_lower = query.lower()
        resultados = []
        
        for contato in self.contatos:
            if (query_lower in contato["nome"].lower() or
                query_lower in contato["telefone"] or
                query_lower in contato.get("email", "").lower() or
                query_lower in contato.get("empresa", "").lower()):
                resultados.append(contato)
        
        return resultados
    
    def get_contact(self, contact_id):
        """
        Obtém um contato por ID.
        
        Args:
            contact_id (int): ID do contato
            
        Returns:
            dict: Contato ou None
        """
        for contato in self.contatos:
            if contato["id"] == contact_id:
                return contato
        return None
    
    def delete_contact(self, contact_id):
        """
        Remove um contato da lista.
        
        Args:
            contact_id (int): ID do contato
            
        Returns:
            bool: True se removido com sucesso
        """
        original_len = len(self.contatos)
        self.contatos = [c for c in self.contatos if c["id"] != contact_id]
        
        if len(self.contatos) < original_len:
            self.save_contatos()
            return True
        return False
    
    def update_contact(self, contact_id, **kwargs):
        """
        Atualiza um contato.
        
        Args:
            contact_id (int): ID do contato
            **kwargs: Campos para atualizar
            
        Returns:
            bool: True se atualizado com sucesso
        """
        for contato in self.contatos:
            if contato["id"] == contact_id:
                for key, value in kwargs.items():
                    if key in contato:
                        contato[key] = value
                self.save_contatos()
                return True
        return False
    
    def format_contact(self, contato):
        """Formata um contato para exibição."""
        texto = f"👤 *{contato['nome']}*\n"
        texto += f"📞 {contato['telefone']}\n"
        
        if contato.get("email"):
            texto += f"📧 {contato['email']}\n"
        
        if contato.get("empresa"):
            texto += f"🏢 {contato['empresa']}\n"
        
        if contato.get("notas"):
            texto += f"📝 {contato['notas']}\n"
        
        texto += f"🆔 ID: {contato['id']}"
        
        return texto
    
    def format_contacts_list(self, contatos):
        """Formata uma lista de contatos para exibição."""
        if not contatos:
            return "📞 Nenhum contato encontrado."
        
        texto = f"📞 *Contatos encontrados ({len(contatos)}):*\n\n"
        for contato in contatos:
            texto += self.format_contact(contato) + "\n\n"
        
        return texto
    
    def get_all_contacts(self):
        """Retorna todos os contatos."""
        return self.contatos



