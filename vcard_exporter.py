import os
from contatos_manager import ContatosManager
from paths import Paths


class VCardExporter:
    """
    Exportador de contatos para formato vCard (.vcf).
    """
    
    def __init__(self):
        """Inicializa o exportador."""
        self.contatos = ContatosManager()
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
    
    def export_all(self, filename=None):
        """
        Exporta todos os contatos para um arquivo vCard.
        
        Args:
            filename (str): Nome do arquivo (opcional)
            
        Returns:
            str: Caminho do arquivo criado
        """
        if not filename:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"contatos_{timestamp}.vcf"
        
        filepath = os.path.join(self.data_dir, filename)
        
        contatos_list = self.contatos.get_all_contacts()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("BEGIN:VCARD\n")
            f.write("VERSION:3.0\n")
            f.write(f"PRODID:-//Assistente Pessoal Bot//vCard Export//PT\n")
            f.write("\n")
            
            for contato in contatos_list:
                self._write_contact(f, contato)
            
            f.write("END:VCARD\n")
        
        return filepath
    
    def export_contact(self, contact_id, filename=None):
        """
        Exporta um contato específico para vCard.
        
        Args:
            contact_id (int): ID do contato
            filename (str): Nome do arquivo (opcional)
            
        Returns:
            str: Caminho do arquivo criado ou None
        """
        contato = self.contatos.get_contact(contact_id)
        if not contato:
            return None
        
        if not filename:
            nome_arquivo = contato['nome'].replace(' ', '_').replace('/', '_')
            filename = f"{nome_arquivo}.vcf"
        
        filepath = os.path.join(self.data_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("BEGIN:VCARD\n")
            f.write("VERSION:3.0\n")
            self._write_contact(f, contato)
            f.write("END:VCARD\n")
        
        return filepath
    
    def _write_contact(self, file, contato):
        """Escreve um contato no formato vCard."""
        # Nome
        nome = contato['nome'].replace(',', '\\,').replace(';', '\\;')
        file.write(f"FN:{nome}\n")
        file.write(f"N:{nome};;;;\n")
        
        # Telefone
        telefone = contato['telefone']
        file.write(f"TEL;TYPE=CELL:{telefone}\n")
        
        # Email
        if contato.get('email'):
            email = contato['email']
            file.write(f"EMAIL;TYPE=INTERNET:{email}\n")
        
        # Organização (empresa)
        if contato.get('empresa'):
            empresa = contato['empresa'].replace(',', '\\,').replace(';', '\\;')
            file.write(f"ORG:{empresa}\n")
        
        # Notas
        if contato.get('notas'):
            notas = contato['notas'].replace('\n', '\\n').replace(',', '\\,')
            file.write(f"NOTE:{notas}\n")
        
        # ID interno (para referência)
        file.write(f"X-ASSISTENTE-ID:{contato['id']}\n")
        
        file.write("\n")
    
    def get_export_info(self):
        """
        Retorna informações sobre a exportação.
        
        Returns:
            dict: Informações sobre contatos disponíveis
        """
        contatos_list = self.contatos.get_all_contacts()
        return {
            "total_contatos": len(contatos_list),
            "com_email": len([c for c in contatos_list if c.get('email')]),
            "com_empresa": len([c for c in contatos_list if c.get('empresa')]),
            "data_dir": self.data_dir
        }

