import os
import requests
from dotenv import load_dotenv
from retry_utils import retry_with_backoff, RetryConfig
from logger import get_logger

logger = get_logger()

class InstagramPostService:
    load_dotenv()

    def __init__(self):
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
        
    def post_image(self, image_url, caption):
        """
        Faz todo o fluxo de criação e publicação de um post no Instagram.
        :param image_url: URL da imagem a ser postada.
        :param caption: Legenda da postagem.
        :return: ID do post publicado ou None em caso de erro.
        """
        logger.info("Iniciando publicação de imagem no Instagram", image_url=image_url)

        media_container_id = self._create_media_container(image_url, caption)
        if not media_container_id:
            logger.error("Falha na criação do contêiner de mídia")
            return None

        post_id = self._publish_media(media_container_id)
        if not post_id:
            logger.error("Falha na publicação do post")
            return None

        logger.info("Post publicado com sucesso", post_id=post_id)
        return post_id


    @retry_with_backoff
    def _create_media_container(self, image_url, caption):
        """
        Cria um contêiner de mídia para o post.
        :param image_url: URL da imagem a ser postada.
        :param caption: Legenda da postagem.
        :return: ID do contêiner de mídia ou None em caso de erro.
        """
        url = f'{self.base_url}/media'
        payload = {
            'image_url': image_url,
            'caption': caption,
            'access_token': self.access_token
        }

        response = requests.post(url, data=payload, timeout=30)
        response.raise_for_status()  # Rate limit será tratado automaticamente pelo retry
        response_data = response.json()

        if 'id' not in response_data:
            error_msg = response_data.get('error', {}).get('message', str(response_data))
            logger.error("Erro ao criar contêiner de mídia", error=error_msg, response=response_data)
            return None

        logger.info("Container de mídia criado", container_id=response_data['id'])
        return response_data['id']

    @retry_with_backoff
    def _publish_media(self, media_container_id):
        """
        Publica o contêiner de mídia no Instagram.
        :param media_container_id: ID do contêiner de mídia.
        :return: ID do post publicado ou None em caso de erro.
        """
        url = f'{self.base_url}/media_publish'
        payload = {
            'creation_id': media_container_id,
            'access_token': self.access_token
        }

        response = requests.post(url, data=payload, timeout=30)
        response.raise_for_status()  # Rate limit será tratado automaticamente pelo retry
        response_data = response.json()

        if 'id' not in response_data:
            error_msg = response_data.get('error', {}).get('message', str(response_data))
            logger.error("Erro ao publicar post", error=error_msg, response=response_data)
            return None

        logger.info("Post publicado com sucesso", post_id=response_data['id'])
        return response_data['id']

