import os
import base64
import tempfile
from dotenv import load_dotenv
from imgurpython import ImgurClient
from retry_utils import retry_with_backoff, RetryConfig
from logger import get_logger

from paths import Paths

from PIL import Image
import io

logger = get_logger()

class ImageUploader():
    def __init__(self):
        """
        Inicializa o cliente Imgur com as credenciais obtidas do arquivo .env.
        """
        load_dotenv()
        self.client_id = os.getenv("IMGUR_CLIENT_ID")
        self.client_secret = os.getenv("IMGUR_CLIENT_SECRET")

        if not self.client_id or not self.client_secret:
            raise ValueError("As credenciais do Imgur não foram configuradas corretamente.")

        self.client = ImgurClient(self.client_id, self.client_secret)
        
        # Configuração de retry para Imgur API
        self.retry_config = RetryConfig(
            max_retries=3,
            base_delay=1.0,
            max_delay=30.0,
            exponential_base=2.0,
            jitter=True
        )
        


    @retry_with_backoff
    def upload_from_path(self, image_path: str) -> dict:
        """
        Faz o upload de uma imagem localizada no sistema de arquivos.

        :param image_path: Caminho absoluto da imagem a ser enviada.
        :return: Dicionário contendo id, url, e deletehash da imagem enviada.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"O arquivo especificado não foi encontrado: {image_path}")

        try:
            uploaded_image = self.client.upload_from_path(image_path, config=None, anon=True)
            logger.info("Imagem enviada para Imgur", image_id=uploaded_image.get("id"))
            return {
                "id": uploaded_image["id"],
                "url": uploaded_image["link"],
                "deletehash": uploaded_image["deletehash"],
                "image_path": image_path
            }
        except Exception as e:
            logger.error("Erro ao fazer upload para Imgur", error=str(e), image_path=image_path)
            raise

    def upload_from_base64(self, image_base64: str) -> dict:
        """
        Faz o upload de uma imagem fornecida como string Base64.

        :param image_base64: String contendo os dados da imagem em Base64.
        :return: Dicionário contendo id, url, e deletehash da imagem enviada.
        """
        temp_image_path = None
        try:
            # Decodificar Base64 para bytes
            image_data = base64.b64decode(image_base64)

            # Abrir a imagem em memória para verificar a qualidade
            image = Image.open(io.BytesIO(image_data))

            # Salvar a imagem como PNG sem compressão em um arquivo temporário
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_image:
                image.save(temp_image.name, format="PNG", optimize=False)
                temp_image_path = temp_image.name

            # Fazer o upload usando o caminho do arquivo temporário
            return self.upload_from_path(temp_image_path)
        except Exception as e:
            logger.error("Erro ao enviar imagem ao Imgur (Base64)", error=str(e))
            raise
        finally:
            # Garantir que o arquivo temporário seja excluído
            if temp_image_path and os.path.exists(temp_image_path):
                try:
                    os.remove(temp_image_path)
                except Exception as e:
                    logger.warning("Erro ao remover arquivo temporário", error=str(e))


    @retry_with_backoff
    def delete_image(self, deletehash: str) -> bool:
        """
        Deleta uma imagem no Imgur usando o deletehash.

        :param deletehash: Código único fornecido pelo Imgur no momento do upload.
        :return: True se a imagem foi deletada com sucesso, False caso contrário.
        """
        try:
            self.client.delete_image(deletehash)
            logger.info("Imagem deletada do Imgur", deletehash=deletehash)
            return True
        except Exception as e:
            logger.error("Erro ao deletar imagem do Imgur", error=str(e), deletehash=deletehash)
            return False

