"""
Serviço para publicar Stories no Instagram.
"""

import os
import time
import requests
from dotenv import load_dotenv
from retry_utils import retry_with_backoff, RetryConfig
from logger import get_logger

load_dotenv()
logger = get_logger()


class InstagramStoriesService:
    """
    Classe para publicar Stories no Instagram via Graph API.
    """
    
    def __init__(self):
        """Inicializa o serviço de Stories."""
        self.instagram_account_id = os.getenv("INSTAGRAM_ACCOUNT_ID")
        self.base_url = f'https://graph.facebook.com/v22.0/{self.instagram_account_id}'
        self.access_token = os.getenv("INSTAGRAM_API_KEY")
        
        # Configuração de retry para Instagram API
        self.retry_config = RetryConfig(
            max_retries=3,
            base_delay=2.0,
            max_delay=60.0,
            exponential_base=2.0,
            jitter=True
        )
    
    def post_story(self, image_url, caption=None):
        """
        Publica uma Story no Instagram.
        
        Args:
            image_url (str): URL da imagem (deve estar acessível publicamente)
            caption (str): Legenda da Story (opcional, limitada a caracteres)
            
        Returns:
            dict: {
                'success': bool,
                'story_id': str ou None,
                'message': str
            }
        """
        try:
            logger.info("Iniciando publicação de Story no Instagram", image_url=image_url)
            
            # Cria container de mídia para Story
            media_container_id = self._create_story_media_container(image_url)
            if not media_container_id:
                return {
                    'success': False,
                    'story_id': None,
                    'message': 'Falha na criação do container de mídia'
                }
            
            # Publica a Story
            story_id = self._publish_story(media_container_id)
            if not story_id:
                return {
                    'success': False,
                    'story_id': None,
                    'message': 'Falha na publicação da Story'
                }
            
            logger.info("Story publicada com sucesso", story_id=story_id)
            
            return {
                'success': True,
                'story_id': story_id,
                'message': f'Story publicada com sucesso! ID: {story_id}'
            }
            
        except Exception as e:
            logger.error(
                "Erro ao publicar Story no Instagram",
                exc_info=True,
                error=str(e)
            )
            return {
                'success': False,
                'story_id': None,
                'message': f'Erro ao publicar Story: {str(e)}'
            }
    
    @retry_with_backoff
    def _create_story_media_container(self, image_url):
        """
        Cria um container de mídia para Story.
        
        Args:
            image_url (str): URL da imagem
            
        Returns:
            str: ID do container ou None
        """
        url = f'{self.base_url}/media'
        payload = {
            'image_url': image_url,
            'media_type': 'STORIES',
            'access_token': self.access_token
        }
        
        response = requests.post(url, data=payload, timeout=30)
        response.raise_for_status()  # Rate limit será tratado automaticamente pelo retry
        response_data = response.json()
        
        if 'id' in response_data:
            logger.info("Container de Story criado", container_id=response_data['id'])
            return response_data['id']
        else:
            error_msg = response_data.get('error', {}).get('message', str(response_data))
            logger.error("Erro ao criar container de Story", error=error_msg, response=response_data)
            return None
    
    @retry_with_backoff
    def _publish_story(self, media_container_id):
        """
        Publica o container de mídia como Story.
        
        Args:
            media_container_id (str): ID do container
            
        Returns:
            str: ID da Story publicada ou None
        """
        url = f'{self.base_url}/media_publish'
        payload = {
            'creation_id': media_container_id,
            'access_token': self.access_token
        }
        
        response = requests.post(url, data=payload, timeout=30)
        response.raise_for_status()  # Rate limit será tratado automaticamente pelo retry
        response_data = response.json()
        
        if 'id' in response_data:
            logger.info("Story publicada", story_id=response_data['id'])
            return response_data['id']
        else:
            error_msg = response_data.get('error', {}).get('message', str(response_data))
            logger.error("Erro ao publicar Story", error=error_msg, response=response_data)
            return None

