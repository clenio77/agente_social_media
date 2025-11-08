"""
Serviço para enviar Status no WhatsApp via Evolution API.
"""

import os
from dotenv import load_dotenv
from logger import get_logger

load_dotenv()
logger = get_logger()


class WhatsAppStatusSender:
    """
    Classe para enviar Status no WhatsApp.
    """
    
    def __init__(self):
        """Inicializa o sender de Status."""
        self.evo_api_token = os.getenv("EVO_API_TOKEN")
        self.evo_instance_id = os.getenv("EVO_INSTANCE_NAME")
        self.evo_instance_token = os.getenv("EVO_INSTANCE_TOKEN")
        self.evo_base_url = os.getenv("EVO_BASE_URL")
        
        # Verifica se está configurado
        if not all([self.evo_api_token, self.evo_instance_id, self.evo_instance_token, self.evo_base_url]):
            logger.warning("Evolution API não configurada para WhatsApp Status")
    
    def is_configured(self):
        """Verifica se o WhatsApp está configurado."""
        return bool(
            self.evo_api_token and
            self.evo_instance_id and
            self.evo_instance_token and
            self.evo_base_url
        )
    
    def send_status(self, image_path, caption=None):
        """
        Envia uma imagem como Status no WhatsApp.
        
        Args:
            image_path (str): Caminho local da imagem
            caption (str): Legenda do Status (opcional)
            
        Returns:
            dict: {
                'success': bool,
                'message': str
            }
        """
        if not self.is_configured():
            return {
                'success': False,
                'message': 'WhatsApp não configurado. Configure EVO_API_TOKEN, EVO_INSTANCE_NAME, etc. no .env'
            }
        
        if not os.path.exists(image_path):
            return {
                'success': False,
                'message': f'Arquivo não encontrado: {image_path}'
            }
        
        try:
            import requests
            import base64
            
            # Lê a imagem e converte para base64
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            # URL da API Evolution
            url = f"{self.evo_base_url}/message/sendMedia/{self.evo_instance_id}"
            
            headers = {
                'apikey': self.evo_api_token,
                'Content-Type': 'application/json'
            }
            
            # Payload para Status
            payload = {
                'number': 'status@broadcast',  # Número especial para Status
                'mediatype': 'image',
                'media': image_data,
                'caption': caption or ''
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            logger.info("Status enviado no WhatsApp com sucesso")
            
            return {
                'success': True,
                'message': 'Status enviado com sucesso no WhatsApp!'
            }
            
        except ImportError:
            logger.error("Biblioteca requests não disponível")
            return {
                'success': False,
                'message': 'Erro: biblioteca requests não disponível'
            }
        except Exception as e:
            logger.error(
                "Erro ao enviar Status no WhatsApp",
                exc_info=True,
                error=str(e)
            )
            return {
                'success': False,
                'message': f'Erro ao enviar Status: {str(e)}'
            }
    
    def send_status_via_evolution_api(self, image_path, caption=None):
        """
        Método alternativo usando Evolution API diretamente.
        
        Args:
            image_path (str): Caminho da imagem
            caption (str): Legenda
            
        Returns:
            dict: Resultado do envio
        """
        try:
            # Tenta usar Evolution API se disponível
            from evolutionapi.client import EvolutionClient
            from evolutionapi.models.message import MediaMessage
            
            client = EvolutionClient(
                base_url=self.evo_base_url,
                api_token=self.evo_api_token
            )
            
            # Cria mensagem de mídia para Status
            media_message = MediaMessage(
                number='status@broadcast',
                mediatype='image',
                mimetype='image/jpeg',
                caption=caption or '',
                fileName=os.path.basename(image_path),
                media=''
            )
            
            # Envia
            client.messages.send_media(
                self.evo_instance_id,
                media_message,
                self.evo_instance_token,
                image_path
            )
            
            logger.info("Status enviado via Evolution API")
            
            return {
                'success': True,
                'message': 'Status enviado com sucesso!'
            }
            
        except ImportError:
            # Se Evolution API não estiver disponível, usa método HTTP direto
            return self.send_status(image_path, caption)
        except Exception as e:
            logger.error("Erro ao enviar Status via Evolution API", error=str(e))
            return {
                'success': False,
                'message': f'Erro: {str(e)}'
            }

