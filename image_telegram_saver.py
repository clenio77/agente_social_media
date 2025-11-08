import os
import time
from paths import Paths
from message_telegram import MessageTelegram
from logger import get_logger

logger = get_logger()


class ImageTelegramSaver:
    """
    Classe para baixar e salvar imagens recebidas do Telegram.
    """

    @staticmethod
    def process(message_telegram: MessageTelegram, directory='temp'):
        """
        Baixa e salva a imagem do Telegram.
        
        Args:
            message_telegram (MessageTelegram): Objeto MessageTelegram com os dados da mensagem
            directory (str): Diretório onde salvar a imagem
            
        Returns:
            str: Caminho completo do arquivo salvo ou None em caso de erro
        """
        if message_telegram.message_type != MessageTelegram.TYPE_PHOTO:
            logger.warning(
                "Tipo de mensagem não é foto",
                message_type=message_telegram.message_type,
                chat_id=message_telegram.chat_id
            )
            return None
        
        # Gera nome único para o arquivo
        timestamp_ms = int(time.time() * 1000)
        timestamp_str_ms = str(timestamp_ms)
        file_name = f"temp-{timestamp_str_ms}.jpg"
        
        # Garante que o diretório existe
        os.makedirs(directory, exist_ok=True)
        
        # Cria o caminho completo da imagem
        filepath = os.path.join(Paths.ROOT_DIR, directory, file_name)
        
        logger.info(
            "Baixando imagem do Telegram",
            chat_id=message_telegram.chat_id,
            file_path=filepath
        )
        
        # Baixa a imagem do Telegram
        file_content = message_telegram.download_file(
            message_telegram.photo_file_id,
            save_path=filepath
        )
        
        if file_content:
            logger.info(
                "Imagem baixada com sucesso",
                chat_id=message_telegram.chat_id,
                file_path=filepath,
                file_size=os.path.getsize(filepath) if os.path.exists(filepath) else 0
            )
            return filepath
        else:
            logger.error(
                "Erro ao baixar imagem do Telegram",
                chat_id=message_telegram.chat_id,
                file_id=message_telegram.photo_file_id
            )
            return None

