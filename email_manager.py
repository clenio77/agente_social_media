"""
Gerenciador de envio de emails.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv
from logger import get_logger
from contatos_manager import ContatosManager

load_dotenv()
logger = get_logger()


class EmailManager:
    """
    Gerenciador de envio de emails via SMTP.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de emails."""
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", self.smtp_user)
        self.contatos = ContatosManager()
        self.history_file = os.path.join("data", "email_history.json")
        self.load_history()
    
    def load_history(self):
        """Carrega histórico de emails."""
        import json
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        else:
            self.history = []
    
    def save_history(self):
        """Salva histórico de emails."""
        import json
        os.makedirs("data", exist_ok=True)
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar histórico de emails", error=str(e))
    
    def is_configured(self):
        """Verifica se o email está configurado."""
        return bool(self.smtp_user and self.smtp_password)
    
    def send_email(self, to_email, subject, body, html=False, attachments=None):
        """
        Envia um email.
        
        Args:
            to_email (str): Email do destinatário
            subject (str): Assunto do email
            body (str): Corpo do email
            html (bool): Se True, corpo é HTML
            attachments (list): Lista de caminhos de arquivos para anexar
            
        Returns:
            dict: {
                'success': bool,
                'message': str
            }
        """
        if not self.is_configured():
            return {
                'success': False,
                'message': 'Email não configurado. Configure SMTP_USER e SMTP_PASSWORD no .env'
            }
        
        try:
            # Cria mensagem
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Adiciona corpo
            if html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Adiciona anexos se houver
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                            encoders.encode_base64(part)
                            part.add_header(
                                'Content-Disposition',
                                f'attachment; filename= {os.path.basename(file_path)}'
                            )
                            msg.attach(part)
            
            # Envia email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            
            # Salva no histórico
            email_record = {
                'to': to_email,
                'subject': subject,
                'sent_at': datetime.now().isoformat(),
                'success': True
            }
            self.history.append(email_record)
            self.save_history()
            
            logger.info("Email enviado com sucesso", to=to_email, subject=subject)
            
            return {
                'success': True,
                'message': f'Email enviado com sucesso para {to_email}'
            }
            
        except Exception as e:
            logger.error("Erro ao enviar email", exc_info=True, to=to_email, error=str(e))
            
            # Salva erro no histórico
            email_record = {
                'to': to_email,
                'subject': subject,
                'sent_at': datetime.now().isoformat(),
                'success': False,
                'error': str(e)
            }
            self.history.append(email_record)
            self.save_history()
            
            return {
                'success': False,
                'message': f'Erro ao enviar email: {str(e)}'
            }
    
    def send_email_to_contact(self, contact_id, subject, body, html=False):
        """
        Envia email para um contato salvo.
        
        Args:
            contact_id (int): ID do contato
            subject (str): Assunto
            body (str): Corpo do email
            html (bool): Se True, corpo é HTML
            
        Returns:
            dict: Resultado do envio
        """
        contact = self.contatos.get_contact(contact_id)
        if not contact:
            return {
                'success': False,
                'message': f'Contato {contact_id} não encontrado'
            }
        
        email = contact.get('email')
        if not email:
            return {
                'success': False,
                'message': f'Contato {contact.get("nome")} não tem email cadastrado'
            }
        
        return self.send_email(email, subject, body, html)
    
    def get_email_history(self, limit=10):
        """Retorna histórico de emails."""
        return self.history[-limit:] if limit else self.history
    
    def format_email_history(self, history=None):
        """Formata histórico de emails para exibição."""
        if history is None:
            history = self.get_email_history(10)
        
        if not history:
            return "📧 Nenhum email enviado ainda."
        
        texto = f"📧 *Histórico de Emails ({len(history)}):*\n\n"
        
        for email in reversed(history[-10:]):  # Últimos 10
            sent_at = datetime.fromisoformat(email.get('sent_at', datetime.now().isoformat()))
            sent_str = sent_at.strftime("%d/%m/%Y %H:%M")
            
            status = "✅" if email.get('success') else "❌"
            texto += f"{status} *{email.get('subject', 'Sem assunto')}*\n"
            texto += f"📧 Para: {email.get('to')}\n"
            texto += f"📅 {sent_str}\n\n"
        
        return texto

