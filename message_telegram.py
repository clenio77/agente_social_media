import os
import requests
from dotenv import load_dotenv


class MessageTelegram:
    """
    Classe para processar mensagens recebidas do Telegram Bot API.
    """
    
    TYPE_TEXT = "text"
    TYPE_PHOTO = "photo"
    TYPE_DOCUMENT = "document"
    TYPE_AUDIO = "audio"
    TYPE_VOICE = "voice"
    TYPE_VIDEO = "video"
    
    SCOPE_GROUP = "group"
    SCOPE_SUPERGROUP = "supergroup"
    SCOPE_PRIVATE = "private"
    SCOPE_CHANNEL = "channel"
    
    def __init__(self, update_data):
        """
        Inicializa a classe com os dados do update do Telegram.
        
        Args:
            update_data (dict): Dados do update recebido do Telegram Bot API
        """
        load_dotenv()
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
        
        self.update_data = update_data
        self.extract_common_data()
        self.extract_specific_data()
    
    def extract_common_data(self):
        """Extrai os dados comuns da mensagem do Telegram."""
        message = self.update_data.get("message", {})
        
        # Dados do chat
        chat = message.get("chat", {})
        self.chat_id = chat.get("id")
        self.chat_type = chat.get("type")  # "private", "group", "supergroup", "channel"
        self.chat_title = chat.get("title")  # Nome do grupo/channel
        self.chat_username = chat.get("username")  # Username do chat
        
        # Dados do remetente
        from_user = message.get("from", {})
        self.user_id = from_user.get("id")
        self.user_first_name = from_user.get("first_name", "")
        self.user_last_name = from_user.get("last_name", "")
        self.user_username = from_user.get("username")
        self.user_name = f"{self.user_first_name} {self.user_last_name}".strip()
        
        # Dados da mensagem
        self.message_id = message.get("message_id")
        self.message_date = message.get("date")
        self.message_thread_id = message.get("message_thread_id")  # Para tópicos em grupos
        
        # Determina o escopo
        self.determine_scope()
        
        # Caption (legenda de foto/vídeo/documento)
        self.caption = message.get("caption", "")
    
    def determine_scope(self):
        """Determina o escopo da mensagem (grupo, privado, etc)."""
        if self.chat_type == "group" or self.chat_type == "supergroup":
            self.scope = self.SCOPE_GROUP if self.chat_type == "group" else self.SCOPE_SUPERGROUP
            self.group_id = str(self.chat_id)
        elif self.chat_type == "private":
            self.scope = self.SCOPE_PRIVATE
            self.group_id = None
        elif self.chat_type == "channel":
            self.scope = self.SCOPE_CHANNEL
            self.group_id = str(self.chat_id)
        else:
            self.scope = "unknown"
            self.group_id = None
    
    def extract_specific_data(self):
        """Extrai dados específicos baseado no tipo de mensagem."""
        message = self.update_data.get("message", {})
        
        # Log de debug para verificar tipos de mensagem recebidos
        from logger import get_logger
        logger = get_logger()
        message_keys = list(message.keys())
        logger.debug("Tipos de mensagem recebidos", message_keys=str(message_keys), chat_id=self.chat_id)
        
        # Verifica o tipo de mensagem
        if "text" in message:
            self.message_type = self.TYPE_TEXT
            self.extract_text_message(message)
        elif "photo" in message:
            self.message_type = self.TYPE_PHOTO
            self.extract_photo_message(message)
        elif "document" in message:
            self.message_type = self.TYPE_DOCUMENT
            self.extract_document_message(message)
        elif "voice" in message:
            self.message_type = self.TYPE_VOICE
            logger.info("Mensagem de voz detectada", chat_id=self.chat_id)
            self.extract_voice_message(message)
        elif "audio" in message:
            self.message_type = self.TYPE_AUDIO
            self.extract_audio_message(message)
        elif "video" in message:
            self.message_type = self.TYPE_VIDEO
            self.extract_video_message(message)
        else:
            self.message_type = "unknown"
            logger.debug("Tipo de mensagem desconhecido", message_keys=str(message_keys), chat_id=self.chat_id)
    
    def extract_text_message(self, message):
        """Extrai dados de uma mensagem de texto."""
        self.text_message = message.get("text", "")
    
    def extract_photo_message(self, message):
        """Extrai dados de uma mensagem com foto."""
        photos = message.get("photo", [])
        if photos:
            # Pega a foto de maior resolução (última da lista)
            largest_photo = photos[-1]
            self.photo_file_id = largest_photo.get("file_id")
            self.photo_file_unique_id = largest_photo.get("file_unique_id")
            self.photo_width = largest_photo.get("width")
            self.photo_height = largest_photo.get("height")
            self.photo_file_size = largest_photo.get("file_size")
            
            # Caption vem no nível da mensagem
            self.image_caption = message.get("caption", "")
    
    def extract_document_message(self, message):
        """Extrai dados de uma mensagem com documento."""
        document = message.get("document", {})
        self.document_file_id = document.get("file_id")
        self.document_file_unique_id = document.get("file_unique_id")
        self.document_file_name = document.get("file_name")
        self.document_mime_type = document.get("mime_type")
        self.document_file_size = document.get("file_size")
        self.document_caption = message.get("caption", "")
    
    def extract_voice_message(self, message):
        """Extrai dados de uma nota de voz."""
        voice = message.get("voice", {})
        self.voice_file_id = voice.get("file_id")
        self.voice_file_unique_id = voice.get("file_unique_id")
        self.voice_duration = voice.get("duration")
        self.voice_mime_type = voice.get("mime_type")
        self.voice_file_size = voice.get("file_size")
        # Texto transcrito (será preenchido depois)
        self.voice_transcription = None
    
    def extract_audio_message(self, message):
        """Extrai dados de uma mensagem de áudio."""
        audio = message.get("audio", {})
        self.audio_file_id = audio.get("file_id")
        self.audio_file_unique_id = audio.get("file_unique_id")
        self.audio_duration = audio.get("duration")
        self.audio_performer = audio.get("performer")
        self.audio_title = audio.get("title")
        self.audio_mime_type = audio.get("mime_type")
        self.audio_file_size = audio.get("file_size")
    
    def extract_video_message(self, message):
        """Extrai dados de uma mensagem de vídeo."""
        video = message.get("video", {})
        self.video_file_id = video.get("file_id")
        self.video_file_unique_id = video.get("file_unique_id")
        self.video_width = video.get("width")
        self.video_height = video.get("height")
        self.video_duration = video.get("duration")
        self.video_mime_type = video.get("mime_type")
        self.video_file_size = video.get("file_size")
        self.video_caption = message.get("caption", "")
    
    def get_file_path(self, file_id):
        """
        Obtém o caminho do arquivo no servidor do Telegram.
        
        Args:
            file_id (str): ID do arquivo no Telegram
            
        Returns:
            str: Caminho do arquivo ou None em caso de erro
        """
        url = f"{self.api_url}/getFile"
        params = {"file_id": file_id}
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get("ok"):
                return data.get("result", {}).get("file_path")
            return None
        except Exception as e:
            print(f"Erro ao obter file_path: {e}")
            return None
    
    def download_file(self, file_id, save_path=None):
        """
        Baixa um arquivo do Telegram.
        
        Args:
            file_id (str): ID do arquivo no Telegram
            save_path (str): Caminho onde salvar o arquivo (opcional)
            
        Returns:
            bytes: Conteúdo do arquivo ou None em caso de erro
        """
        file_path = self.get_file_path(file_id)
        if not file_path:
            return None
        
        url = f"https://api.telegram.org/file/bot{self.bot_token}/{file_path}"
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            file_content = response.content
            
            if save_path:
                with open(save_path, 'wb') as f:
                    f.write(file_content)
            
            return file_content
        except Exception as e:
            from logger import get_logger
            logger = get_logger()
            logger.error("Erro ao baixar arquivo", error=str(e))
            return None
    
    def transcribe_voice(self):
        """
        Transcreve uma nota de voz usando a API do Telegram ou biblioteca externa.
        
        Returns:
            str: Texto transcrito ou None em caso de erro
        """
        if self.message_type != self.TYPE_VOICE:
            return None
        
        if not hasattr(self, 'voice_file_id') or not self.voice_file_id:
            return None
        
        # Se já foi transcrito, retorna o resultado
        if self.voice_transcription is not None:
            return self.voice_transcription
        
        try:
            # Primeiro, tenta usar a transcrição automática do Telegram (se disponível)
            message = self.update_data.get("message", {})
            voice_data = message.get("voice", {})
            
            # Verifica se há transcrição na mensagem (Telegram Premium ou habilitado)
            if "transcription" in voice_data:
                self.voice_transcription = voice_data.get("transcription")
                return self.voice_transcription
            
            # Se não há transcrição automática, tenta usar biblioteca externa
            # Baixa o arquivo de voz primeiro
            import tempfile
            import os
            
            # Cria arquivo temporário
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.ogg')
            temp_path = temp_file.name
            temp_file.close()
            
            try:
                # Baixa o arquivo
                file_content = self.download_file(self.voice_file_id, save_path=temp_path)
                if not file_content:
                    return None
                
                # Tenta transcrever usando speech_recognition (se disponível)
                try:
                    import speech_recognition as sr
                    from pydub import AudioSegment
                    
                    # Converte OGG para WAV (speech_recognition precisa de WAV)
                    audio = AudioSegment.from_ogg(temp_path)
                    wav_path = temp_path.replace('.ogg', '.wav')
                    audio.export(wav_path, format="wav")
                    
                    # Usa Google Speech Recognition (gratuito, requer internet)
                    r = sr.Recognizer()
                    with sr.AudioFile(wav_path) as source:
                        audio_data = r.record(source)
                    
                    # Tenta reconhecer em português
                    try:
                        text = r.recognize_google(audio_data, language='pt-BR')
                        self.voice_transcription = text
                        return text
                    except sr.UnknownValueError:
                        # Tenta em inglês como fallback
                        try:
                            text = r.recognize_google(audio_data, language='en-US')
                            self.voice_transcription = text
                            return text
                        except:
                            return None
                    except sr.RequestError as e:
                        from logger import get_logger
                        logger = get_logger()
                        logger.error("Erro no serviço de reconhecimento", error=str(e))
                        return None
                    
                except ImportError:
                    # Se speech_recognition não estiver disponível, retorna None
                    from logger import get_logger
                    logger = get_logger()
                    logger.warning("Biblioteca speech_recognition não disponível. Instale com: pip install SpeechRecognition pydub")
                    return None
                finally:
                    # Limpa arquivos temporários
                    try:
                        if os.path.exists(temp_path):
                            os.unlink(temp_path)
                        wav_path = temp_path.replace('.ogg', '.wav')
                        if os.path.exists(wav_path):
                            os.unlink(wav_path)
                    except Exception:
                        pass
                        
            except Exception as e:
                from logger import get_logger
                logger = get_logger()
                logger.error("Erro ao processar arquivo de voz", error=str(e))
                return None
                
        except Exception as e:
            from logger import get_logger
            logger = get_logger()
            logger.error("Erro ao transcrever voz", error=str(e))
            return None
    
    def get_text(self):
        """Retorna o texto da mensagem, dependendo do tipo."""
        if self.message_type == self.TYPE_TEXT:
            return self.text_message
        elif self.message_type == self.TYPE_VOICE:
            # Tenta transcrever a voz
            transcription = self.transcribe_voice()
            return transcription or ""
        elif self.message_type == self.TYPE_PHOTO:
            return self.image_caption or ""
        elif self.message_type == self.TYPE_DOCUMENT:
            return self.document_caption or ""
        elif self.message_type == self.TYPE_VIDEO:
            return self.video_caption or ""
        return ""
    
    def get_name(self):
        """Retorna o nome do remetente."""
        return self.user_name or self.user_username or f"User {self.user_id}"

