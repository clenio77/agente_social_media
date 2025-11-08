import os
import requests
from dotenv import load_dotenv
from logger import get_logger
from retry_utils import retry_with_backoff, RetryConfig

logger = get_logger()


class TelegramBot:
    """
    Classe para enviar mensagens via Telegram Bot API.
    """
    
    def __init__(self):
        """Inicializa o bot com o token do Telegram."""
        load_dotenv()
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not self.bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN não configurado no .env")
        
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    @retry_with_backoff(RetryConfig(max_retries=3, base_delay=1.0))
    def _send_message_internal(self, url, payload, files=None, data=None):
        """Método interno para enviar mensagem com retry."""
        if files:
            response = requests.post(url, files=files, data=data, timeout=30)
        else:
            response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def send_message(self, chat_id, text, parse_mode=None, reply_to_message_id=None):
        """
        Envia uma mensagem de texto.
        
        Args:
            chat_id (str|int): ID do chat (grupo ou usuário)
            text (str): Texto da mensagem
            parse_mode (str): Modo de parse (HTML, Markdown, MarkdownV2)
            reply_to_message_id (int): ID da mensagem para responder
            
        Returns:
            dict: Resposta da API ou None em caso de erro
        """
        url = f"{self.api_url}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text
        }
        
        if parse_mode:
            payload["parse_mode"] = parse_mode
        
        if reply_to_message_id:
            payload["reply_to_message_id"] = reply_to_message_id
        
        try:
            result = self._send_message_internal(url, payload)
            logger.log_api_call("Telegram", "/sendMessage", "POST", status_code=200)
            return result
        except requests.RequestException as e:
            logger.log_api_call("Telegram", "/sendMessage", "POST", error=str(e))
            return None
        except Exception as e:
            logger.error("Erro inesperado ao enviar mensagem", error=str(e), chat_id=chat_id)
            return None
    
    def send_photo(self, chat_id, photo_path, caption=None, reply_to_message_id=None):
        """
        Envia uma foto.
        
        Args:
            chat_id (str|int): ID do chat
            photo_path (str): Caminho local da foto
            caption (str): Legenda da foto
            reply_to_message_id (int): ID da mensagem para responder
            
        Returns:
            dict: Resposta da API ou None em caso de erro
        """
        url = f"{self.api_url}/sendPhoto"
        
        try:
            with open(photo_path, 'rb') as photo:
                files = {'photo': photo}
                data = {'chat_id': chat_id}
                
                if caption:
                    data['caption'] = caption
                
                if reply_to_message_id:
                    data['reply_to_message_id'] = reply_to_message_id
                
                try:
                    result = self._send_message_internal(url, None, files=files, data=data)
                    logger.log_api_call("Telegram", "/sendPhoto", "POST", status_code=200)
                    return result
                except requests.RequestException as e:
                    logger.log_api_call("Telegram", "/sendPhoto", "POST", error=str(e))
                    return None
        except FileNotFoundError:
            logger.error("Arquivo de foto não encontrado", photo_path=photo_path)
            return None
        except Exception as e:
            logger.error("Erro inesperado ao enviar foto", error=str(e), chat_id=chat_id)
            return None
    
    def send_document(self, chat_id, document_path, caption=None, reply_to_message_id=None):
        """
        Envia um documento.
        
        Args:
            chat_id (str|int): ID do chat
            document_path (str): Caminho local do documento
            caption (str): Legenda do documento
            reply_to_message_id (int): ID da mensagem para responder
            
        Returns:
            dict: Resposta da API ou None em caso de erro
        """
        url = f"{self.api_url}/sendDocument"
        
        try:
            with open(document_path, 'rb') as document:
                files = {'document': document}
                data = {'chat_id': chat_id}
                
                if caption:
                    data['caption'] = caption
                
                if reply_to_message_id:
                    data['reply_to_message_id'] = reply_to_message_id
                
                try:
                    result = self._send_message_internal(url, None, files=files, data=data)
                    logger.log_api_call("Telegram", "/sendDocument", "POST", status_code=200)
                    return result
                except requests.RequestException as e:
                    logger.log_api_call("Telegram", "/sendDocument", "POST", error=str(e))
                    return None
        except FileNotFoundError:
            logger.error("Arquivo de documento não encontrado", document_path=document_path)
            return None
        except Exception as e:
            logger.error("Erro inesperado ao enviar documento", error=str(e), chat_id=chat_id)
            return None
    
    def set_webhook(self, webhook_url, secret_token=None):
        """
        Configura o webhook do bot.
        
        Args:
            webhook_url (str): URL do webhook
            secret_token (str): Token secreto para validação (opcional)
            
        Returns:
            dict: Resposta da API
        """
        url = f"{self.api_url}/setWebhook"
        payload = {"url": webhook_url}
        
        if secret_token:
            payload["secret_token"] = secret_token
        
        try:
            result = self._send_message_internal(url, payload)
            logger.info("Webhook configurado com sucesso", webhook_url=webhook_url)
            return result
        except requests.RequestException as e:
            logger.log_api_call("Telegram", "/setWebhook", "POST", error=str(e))
            return None
        except Exception as e:
            logger.error("Erro inesperado ao configurar webhook", error=str(e))
            return None
    
    def delete_webhook(self, drop_pending_updates=False):
        """
        Remove o webhook do bot.
        
        Args:
            drop_pending_updates (bool): Se True, descarta updates pendentes
            
        Returns:
            dict: Resposta da API
        """
        url = f"{self.api_url}/deleteWebhook"
        payload = {"drop_pending_updates": drop_pending_updates}
        
        try:
            result = self._send_message_internal(url, payload)
            logger.info("Webhook removido com sucesso")
            return result
        except requests.RequestException as e:
            logger.log_api_call("Telegram", "/deleteWebhook", "POST", error=str(e))
            return None
        except Exception as e:
            logger.error("Erro inesperado ao remover webhook", error=str(e))
            return None
    
    def get_me(self):
        """
        Obtém informações sobre o bot.
        
        Returns:
            dict: Informações do bot
        """
        url = f"{self.api_url}/getMe"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            result = response.json()
            logger.log_api_call("Telegram", "/getMe", "GET", status_code=200)
            return result
        except requests.RequestException as e:
            logger.log_api_call("Telegram", "/getMe", "GET", error=str(e))
            return None
        except Exception as e:
            logger.error("Erro inesperado ao obter informações do bot", error=str(e))
            return None

