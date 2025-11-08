"""
Importador de contatos de arquivos vCard (.vcf).
"""

import re
import os
from contatos_manager import ContatosManager
from logger import get_logger

logger = get_logger()


class VCardImporter:
    """
    Importador de contatos de arquivos vCard.
    """
    
    def __init__(self):
        """Inicializa o importador."""
        self.contatos = ContatosManager()
    
    def import_from_file(self, filepath):
        """
        Importa contatos de um arquivo vCard.
        
        Args:
            filepath (str): Caminho do arquivo .vcf
            
        Returns:
            dict: {
                'success': bool,
                'imported': int,
                'skipped': int,
                'errors': list
            }
        """
        if not os.path.exists(filepath):
            logger.error("Arquivo vCard não encontrado", filepath=filepath)
            return {
                'success': False,
                'imported': 0,
                'skipped': 0,
                'errors': [f"Arquivo não encontrado: {filepath}"]
            }
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.import_from_string(content)
        except Exception as e:
            logger.error("Erro ao ler arquivo vCard", filepath=filepath, error=str(e))
            return {
                'success': False,
                'imported': 0,
                'skipped': 0,
                'errors': [f"Erro ao ler arquivo: {str(e)}"]
            }
    
    def import_from_string(self, vcard_content):
        """
        Importa contatos de uma string vCard.
        
        Args:
            vcard_content (str): Conteúdo do arquivo vCard
            
        Returns:
            dict: {
                'success': bool,
                'imported': int,
                'skipped': int,
                'errors': list
            }
        """
        # Divide em vCards individuais
        vcards = re.split(r'BEGIN:VCARD', vcard_content)
        
        imported = 0
        skipped = 0
        errors = []
        
        for vcard in vcards:
            if not vcard.strip() or 'END:VCARD' not in vcard:
                continue
            
            try:
                contato = self._parse_vcard('BEGIN:VCARD' + vcard)
                if contato:
                    # Verifica se já existe (por telefone)
                    telefone_limpo = ''.join(filter(str.isdigit, contato.get('telefone', '')))
                    existe = any(
                        ''.join(filter(str.isdigit, c['telefone'])) == telefone_limpo
                        for c in self.contatos.get_all_contacts()
                    )
                    
                    if existe:
                        skipped += 1
                        logger.debug("Contato já existe, pulando", nome=contato.get('nome'))
                    else:
                        self.contatos.add_contact(
                            nome=contato.get('nome', ''),
                            telefone=contato.get('telefone', ''),
                            email=contato.get('email'),
                            empresa=contato.get('empresa'),
                            notas=contato.get('notas')
                        )
                        imported += 1
                        logger.info("Contato importado", nome=contato.get('nome'))
            except Exception as e:
                errors.append(f"Erro ao processar contato: {str(e)}")
                logger.error("Erro ao importar contato", error=str(e))
        
        logger.info(
            "Importação de vCard concluída",
            imported=imported,
            skipped=skipped,
            errors=len(errors)
        )
        
        return {
            'success': True,
            'imported': imported,
            'skipped': skipped,
            'errors': errors
        }
    
    def _parse_vcard(self, vcard_text):
        """
        Faz parse de um vCard individual.
        
        Args:
            vcard_text (str): Texto do vCard
            
        Returns:
            dict: Dados do contato ou None
        """
        contato = {}
        
        # Nome (FN)
        fn_match = re.search(r'FN:(.+?)(?:\n|$)', vcard_text)
        if fn_match:
            contato['nome'] = fn_match.group(1).strip()
        else:
            # Tenta N (formato: N:LastName;FirstName;...)
            n_match = re.search(r'N:(.+?)(?:\n|$)', vcard_text)
            if n_match:
                parts = n_match.group(1).split(';')
                nome = ' '.join([p for p in parts if p]).strip()
                if nome:
                    contato['nome'] = nome
        
        if not contato.get('nome'):
            return None
        
        # Telefone
        tel_match = re.search(r'TEL[^:]*:(.+?)(?:\n|$)', vcard_text)
        if tel_match:
            telefone = tel_match.group(1).strip()
            # Remove caracteres não numéricos exceto +
            telefone = re.sub(r'[^\d+]', '', telefone)
            contato['telefone'] = telefone
        else:
            return None  # Telefone é obrigatório
        
        # Email
        email_match = re.search(r'EMAIL[^:]*:(.+?)(?:\n|$)', vcard_text)
        if email_match:
            contato['email'] = email_match.group(1).strip()
        
        # Organização (empresa)
        org_match = re.search(r'ORG:(.+?)(?:\n|$)', vcard_text)
        if org_match:
            contato['empresa'] = org_match.group(1).strip()
        
        # Notas
        note_match = re.search(r'NOTE:(.+?)(?:\n|END:VCARD)', vcard_text, re.DOTALL)
        if note_match:
            notas = note_match.group(1).strip()
            # Remove escapes
            notas = notas.replace('\\n', '\n').replace('\\,', ',')
            contato['notas'] = notas
        
        return contato

