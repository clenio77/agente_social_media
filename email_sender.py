"""
Sistema de envio de emails via SMTP.
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv
from logger import get_logger
from retry_utils import retry_with_backoff, RetryConfig
from contatos_manager import ContatosManager

load_dotenv()
logger = get_logger()


class EmailSender:
    """
    Classe para enviar emails via SMTP.
    """
    
    def __init__(self):
        """Inicializa o sender de email."""
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", self.smtp_username)
        self.from_name = os.getenv("SMTP_FROM_NAME", "Assistente Pessoal Bot")
        
        self.contatos = ContatosManager()
        
        # Verifica se está configurado
        if not self.smtp_username or not self.smtp_password:
            logger.warning("SMTP não configurado. Configure SMTP_USERNAME e SMTP_PASSWORD no .env")
    
    def is_configured(self):
        """Verifica se o email está configurado."""
        return bool(self.smtp_username and self.smtp_password)
    
    @retry_with_backoff(RetryConfig(max_retries=2, base_delay=2.0))
    def _send_email_internal(self, to_email, subject, body, html_body=None, attachments=None):
        """Método interno para enviar email com retry."""
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{self.from_name} <{self.from_email}>"
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Adiciona corpo do email
        if html_body:
            part1 = MIMEText(body, 'plain', 'utf-8')
            part2 = MIMEText(html_body, 'html', 'utf-8')
            msg.attach(part1)
            msg.attach(part2)
        else:
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # Adiciona anexos se houver
        if attachments:
            for attachment_path in attachments:
                if os.path.exists(attachment_path):
                    with open(attachment_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(attachment_path)}'
                        )
                        msg.attach(part)
        
        # Envia email
        with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.send_message(msg)
    
    def send_email(
        self,
        to_email,
        subject,
        body,
        html_body=None,
        attachments=None,
        to_contact_id=None
    ):
        """
        Envia um email.
        
        Args:
            to_email (str): Email do destinatário
            subject (str): Assunto do email
            body (str): Corpo do email (texto)
            html_body (str): Corpo HTML (opcional)
            attachments (list): Lista de caminhos de arquivos para anexar
            to_contact_id (int): ID do contato (opcional, para usar email do contato)
            
        Returns:
            dict: {
                'success': bool,
                'message': str,
                'to_email': str
            }
        """
        if not self.is_configured():
            return {
                'success': False,
                'message': 'Email não configurado. Configure SMTP_USERNAME e SMTP_PASSWORD no .env',
                'to_email': to_email
            }
        
        # Se fornecido ID do contato, busca o email
        if to_contact_id:
            contato = self.contatos.get_contact(to_contact_id)
            if not contato:
                return {
                    'success': False,
                    'message': f'Contato {to_contact_id} não encontrado',
                    'to_email': None
                }
            if not contato.get('email'):
                return {
                    'success': False,
                    'message': f'Contato {contato["nome"]} não tem email cadastrado',
                    'to_email': None
                }
            to_email = contato['email']
        
        try:
            self._send_email_internal(to_email, subject, body, html_body, attachments)
            
            logger.info(
                "Email enviado com sucesso",
                to_email=to_email,
                subject=subject,
                has_attachments=bool(attachments)
            )
            
            return {
                'success': True,
                'message': f'Email enviado com sucesso para {to_email}',
                'to_email': to_email
            }
        except Exception as e:
            logger.error(
                "Erro ao enviar email",
                exc_info=True,
                to_email=to_email,
                subject=subject,
                error=str(e)
            )
            return {
                'success': False,
                'message': f'Erro ao enviar email: {str(e)}',
                'to_email': to_email
            }
    
    def send_email_to_contact(self, contact_id, subject, body, html_body=None, attachments=None):
        """
        Envia email para um contato salvo.
        
        Args:
            contact_id (int): ID do contato
            subject (str): Assunto
            body (str): Corpo do email
            html_body (str): Corpo HTML (opcional)
            attachments (list): Anexos (opcional)
            
        Returns:
            dict: Resultado do envio
        """
        return self.send_email(
            to_email=None,
            subject=subject,
            body=body,
            html_body=html_body,
            attachments=attachments,
            to_contact_id=contact_id
        )
    
    def format_email_body(self, text, format_type='plain'):
        """
        Formata texto para email.
        
        Args:
            text (str): Texto a formatar
            format_type (str): 'plain' ou 'html'
            
        Returns:
            str: Texto formatado
        """
        if format_type == 'html':
            # Converte Markdown básico para HTML
            html = text.replace('\n', '<br>')
            html = html.replace('*', '<strong>', 1).replace('*', '</strong>', 1)
            html = html.replace('_', '<em>', 1).replace('_', '</em>', 1)
            return f"<html><body>{html}</body></html>"
        return text

