import os

from crew_post_instagram import InstagramPostCrew
from instagram_post_service import InstagramPostService
from instagram_stories_service import InstagramStoriesService
from image_uploader import ImageUploader

from describe_image_tool import ImageDescriber
from border import ImageWithBorder
from filter import FilterImage
from image_resizer import ImageResizer
from image_adjustments import ImageAdjustments
from image_validator import ImageValidator, ImageValidationError
from design_config import get_design_config
from logger import get_logger
import hashlib
import json
import os
from pathlib import Path

logger = get_logger()

# Cache de descrições de IA
CACHE_DIR = Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_image_hash(image_path):
    """Gera hash MD5 da imagem para cache."""
    hash_md5 = hashlib.md5()
    with open(image_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def get_cached_description(image_hash):
    """Obtém descrição do cache se existir."""
    cache_file = CACHE_DIR / f"desc_{image_hash}.json"
    if cache_file.exists():
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                logger.info("Descrição obtida do cache", image_hash=image_hash)
                return data.get('description')
        except Exception as e:
            logger.warning("Erro ao ler cache", error=str(e))
    return None


def cache_description(image_hash, description):
    """Salva descrição no cache."""
    cache_file = CACHE_DIR / f"desc_{image_hash}.json"
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump({'description': description, 'hash': image_hash}, f, ensure_ascii=False)
        logger.info("Descrição salva no cache", image_hash=image_hash)
    except Exception as e:
        logger.warning("Erro ao salvar cache", error=str(e))


class InstagramSend:
    
    @staticmethod
    def send_instagram(image_path, caption, chat_id=None, progress_callback=None, already_processed=False):
        """
        Processa e publica imagem no Instagram.
        
        Args:
            image_path (str): Caminho da imagem
            caption (str): Legenda original
            chat_id (int, optional): ID do chat para usar configurações personalizadas
            progress_callback (callable, optional): Função para enviar mensagens de progresso
            already_processed (bool): Se True, pula processamento (imagem já processada do preview)
        """
        # Valida imagem antes de processar
        try:
            if progress_callback:
                progress_callback("🔍 Validando imagem... (10%)")
            ImageValidator.validate_image(image_path)
        except ImageValidationError as e:
            if progress_callback:
                progress_callback(f"❌ Erro de validação: {str(e)}")
            raise
        
        # Se a imagem já está processada (vem do preview), pula processamento
        if not already_processed:
            # Obtém configurações de design do usuário
            if chat_id:
                design_config = get_design_config(chat_id)
                filter_name = design_config.filter if design_config.enable_filter else "nenhum"
                border_path = design_config.get_border_file() if design_config.enable_border else None
                adjustments = design_config.get_adjustments_info()
            else:
                # Usa padrões se não há chat_id
                filter_name = "mayfair"
                border_path = "moldura.png"
                adjustments = {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}
            
            # Aplica ajustes de imagem primeiro (brilho, contraste, saturação)
            if any(v != 1.0 for v in adjustments.values()):
                if progress_callback:
                    progress_callback("⚙️ Aplicando ajustes de imagem... (20%)")
                image_path = ImageAdjustments.apply_all_adjustments(
                    image_path,
                    brightness=adjustments['brightness'],
                    contrast=adjustments['contrast'],
                    saturation=adjustments['saturation']
                )
            
            # Aplica filtro (se habilitado)
            if filter_name and filter_name != "nenhum":
                if progress_callback:
                    filter_info = get_design_config(chat_id).get_filter_info() if chat_id else {"name": "Mayfair"}
                    progress_callback(f"✨ Aplicando filtro: {filter_info['name']} (40%)")
                image_path = FilterImage.process(image_path, filter_name)
            elif progress_callback:
                progress_callback("⚠️ Filtro: Desativado (40%)")
            
            # Aplica a borda na imagem (se habilitado)
            if border_path:
                if progress_callback:
                    border_info = get_design_config(chat_id).get_border_info() if chat_id else {"name": "Azul"}
                    progress_callback(f"🖼️ Adicionando moldura: {border_info['name']} (60%)")
                image = ImageWithBorder.create_bordered_image(
                    border_path=border_path,
                    image_path=image_path,
                    output_path=image_path                
                )
            elif progress_callback:
                progress_callback("⚠️ Moldura: Desativada (60%)")
        else:
            # Imagem já processada, apenas informa
            if progress_callback:
                progress_callback("✅ Usando imagem processada do preview (60%)")
        
        # Envia a imagem para o imgur (apenas uma vez - otimizado)
        if progress_callback:
            progress_callback("📤 Fazendo upload da imagem... (70%)")
        image = ImageUploader().upload_from_path(image_path)
        
        # Verifica cache de descrição antes de chamar IA
        image_hash = get_image_hash(image_path)
        describe = get_cached_description(image_hash)
        
        if describe:
            if progress_callback:
                progress_callback("✅ Usando descrição do cache (80%)")
        else:
            # Descreve a imagem usando gpt-4o-mini
            if progress_callback:
                progress_callback("🤖 Analisando imagem com IA... (75%)")
            describe = ImageDescriber.describe(image['url'])
            # Salva no cache
            cache_description(image_hash, describe)
            if progress_callback:
                progress_callback("✅ Descrição gerada e salva no cache (80%)")
        
        # Cria a legenda do post com agentes com CrewAI
        if progress_callback:
            progress_callback("✍️ Gerando legenda com IA... (85%)")
        
        crew = InstagramPostCrew()
        caption = crew.kickoff(inputs={"caption": caption,
            "describe": describe,
            "estilo": "Divertido, Alegre, Sarcástico e descontraído",
            "pessoa": "Terceira pessoa do singular",
            "sentimento": "Positivo",
            "tamanho":"200 palavras",
            "genero":"Masculino",
            "emojs":"sim",
            "girias":"sim"
        })
        
        # Obtém informações de filtro e moldura para a legenda
        if chat_id:
            design_config = get_design_config(chat_id)
            filter_info = design_config.get_filter_info()
            border_info = design_config.get_border_info()
            filter_name = filter_info['name'] if filter_info['enabled'] else "Nenhum"
            border_name = border_info['name'] if border_info['enabled'] else "Nenhuma"
        else:
            filter_name = "Mayfair"
            border_name = "Azul"
        
        # Adicionando informações ao final da legenda depois da Legenda do CrewAI
        caption = caption + "\n\n-------------------"
        caption = caption + "\n\n Essa postagem foi toda realizada por um agente inteligente"
        caption = caption + "\n O agente desempenhou as seguintes ações:"
        caption = caption + "\n 1 - Identificação e reconhecimento do ambiente da fotografia"
        caption = caption + f"\n 2 - Aplicação de filtro: {filter_name}"
        caption = caption + f"\n 3 - Aplicação de moldura: {border_name}"
        caption = caption + "\n 4 - Definição de uma persona divertida, Alegre, Sarcástica e descontraída"
        caption = caption + "\n 5 - Criação da legenda com base na imagem e na persona"
        caption = caption + "\n 6 - Postagem no feed do instagram"
        caption = caption + "\n 7 - Técnica ensinada no livro Agentes Inteligentes 2 - CrewAI Intermediário"
        
        # Postando a imagem no instagram
        if progress_callback:
            progress_callback("📱 Publicando no Instagram... (95%)")
        
        insta_post = InstagramPostService()
        insta_post.post_image(image['url'], caption)
        
        # Apaga imagem do imgur após publicação
        ImageUploader().delete_image(image["deletehash"])
        
        if progress_callback:
            progress_callback("✅ Post publicado com sucesso! (100%)")
        
        # Verificar se o arquivo existe e apagar
        if os.path.exists(image_path):
            os.remove(image_path)
    
    @staticmethod
    def process_image_preview(image_path, chat_id=None, progress_callback=None):
        """
        Processa imagem e retorna caminho da imagem processada (sem publicar).
        Usado para preview antes de publicar.
        
        Args:
            image_path (str): Caminho da imagem original
            chat_id (int, optional): ID do chat para usar configurações personalizadas
            progress_callback (callable, optional): Função para enviar mensagens de progresso
            
        Returns:
            str: Caminho da imagem processada ou None em caso de erro
        """
        import shutil
        import time
        
        # Cria cópia da imagem para não modificar a original
        timestamp_ms = int(time.time() * 1000)
        preview_path = image_path.replace('.jpg', f'_preview_{timestamp_ms}.jpg')
        preview_path = preview_path.replace('.png', f'_preview_{timestamp_ms}.png')
        shutil.copy2(image_path, preview_path)
        
        try:
            # Obtém configurações de design do usuário
            if chat_id:
                design_config = get_design_config(chat_id)
                filter_name = design_config.filter if design_config.enable_filter else "nenhum"
                border_path = design_config.get_border_file() if design_config.enable_border else None
                adjustments = design_config.get_adjustments_info()
            else:
                # Usa padrões se não há chat_id
                filter_name = "mayfair"
                border_path = "moldura.png"
                adjustments = {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}
            
            # Aplica ajustes de imagem primeiro
            if any(v != 1.0 for v in adjustments.values()):
                if progress_callback:
                    progress_callback("⚙️ Aplicando ajustes de imagem...")
                preview_path = ImageAdjustments.apply_all_adjustments(
                    preview_path,
                    brightness=adjustments['brightness'],
                    contrast=adjustments['contrast'],
                    saturation=adjustments['saturation']
                )
            
            # Aplica filtro (se habilitado)
            if filter_name and filter_name != "nenhum":
                if progress_callback:
                    filter_info = get_design_config(chat_id).get_filter_info() if chat_id else {"name": "Mayfair"}
                    progress_callback(f"✨ Aplicando filtro: {filter_info['name']}")
                preview_path = FilterImage.process(preview_path, filter_name)
            
            # Aplica a borda na imagem (se habilitado)
            if border_path:
                if progress_callback:
                    border_info = get_design_config(chat_id).get_border_info() if chat_id else {"name": "Azul"}
                    progress_callback(f"🖼️ Adicionando moldura: {border_info['name']}")
                preview_path = ImageWithBorder.create_bordered_image(
                    border_path=border_path,
                    image_path=preview_path,
                    output_path=preview_path                
                )
            
            return preview_path
            
        except Exception as e:
            logger.error(
                "Erro ao processar preview",
                exc_info=True,
                chat_id=chat_id,
                image_path=image_path,
                error=str(e)
            )
            # Remove preview em caso de erro
            if os.path.exists(preview_path):
                os.remove(preview_path)
            return None
    
    @staticmethod
    def send_instagram_story(image_path, caption="", chat_id=None, progress_callback=None, already_processed=False):
        """
        Processa e publica Story no Instagram.
        
        Args:
            image_path (str): Caminho da imagem
            caption (str): Legenda da Story (opcional, limitada)
            chat_id (int, optional): ID do chat para usar configurações personalizadas
            progress_callback (callable, optional): Função para enviar mensagens de progresso
            already_processed (bool): Se True, pula processamento (imagem já processada do preview)
        """
        import shutil
        import time
        
        # Cria cópia para não modificar original
        timestamp_ms = int(time.time() * 1000)
        story_path = image_path.replace('.jpg', f'_story_{timestamp_ms}.jpg')
        story_path = story_path.replace('.png', f'_story_{timestamp_ms}.png')
        shutil.copy2(image_path, story_path)
        
        try:
            # Se a imagem já está processada (vem do preview), pula processamento
            if not already_processed:
                # Obtém configurações de design do usuário
                if chat_id:
                    design_config = get_design_config(chat_id)
                    filter_name = design_config.filter if design_config.enable_filter else "nenhum"
                    adjustments = design_config.get_adjustments_info()
                else:
                    filter_name = "mayfair"
                    adjustments = {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}
                
                # Redimensiona para formato Stories (1080x1920)
                if progress_callback:
                    progress_callback("📐 Redimensionando para formato Stories (1080x1920)... (20%)")
                story_path = ImageResizer.resize_for_stories(story_path, target_format='instagram')
                
                # Aplica ajustes de imagem
                if any(v != 1.0 for v in adjustments.values()):
                    if progress_callback:
                        progress_callback("⚙️ Aplicando ajustes de imagem... (40%)")
                    story_path = ImageAdjustments.apply_all_adjustments(
                        story_path,
                        brightness=adjustments['brightness'],
                        contrast=adjustments['contrast'],
                        saturation=adjustments['saturation']
                    )
                
                # Aplica filtro (se habilitado) - Stories geralmente não usa moldura
                if filter_name and filter_name != "nenhum":
                    if progress_callback:
                        filter_info = get_design_config(chat_id).get_filter_info() if chat_id else {"name": "Mayfair"}
                        progress_callback(f"✨ Aplicando filtro: {filter_info['name']} (60%)")
                    story_path = FilterImage.process(story_path, filter_name)
                elif progress_callback:
                    progress_callback("⚠️ Filtro: Desativado (60%)")
            else:
                # Imagem já processada, apenas informa
                if progress_callback:
                    progress_callback("✅ Usando imagem processada do preview (60%)")
            
            # Envia a imagem para o imgur
            if progress_callback:
                progress_callback("📤 Fazendo upload da imagem... (80%)")
            image = ImageUploader().upload_from_path(story_path)
            
            # Publica Story no Instagram
            if progress_callback:
                progress_callback("📱 Publicando Story no Instagram... (90%)")
            
            stories_service = InstagramStoriesService()
            result = stories_service.post_story(image['url'], caption)
            
            # Apaga imagem do imgur
            ImageUploader().delete_image(image["deletehash"])
            
            if result['success']:
                logger.info(
                    "Story publicada com sucesso",
                    chat_id=chat_id,
                    story_id=result.get('story_id'),
                    image_path=story_path
                )
                if progress_callback:
                    progress_callback(f"✅ Story publicada com sucesso! ID: {result.get('story_id')} (100%)")
            else:
                logger.error(
                    "Erro ao publicar Story",
                    chat_id=chat_id,
                    message=result.get('message')
                )
                if progress_callback:
                    progress_callback(f"❌ Erro ao publicar Story: {result.get('message')}")
            
            # Limpa arquivo temporário
            if os.path.exists(story_path):
                os.remove(story_path)
                
        except Exception as e:
            logger.error(
                "Erro ao processar e publicar Story",
                exc_info=True,
                chat_id=chat_id,
                image_path=image_path,
                error=str(e)
            )
            if progress_callback:
                progress_callback(f"❌ Erro ao processar Story: {str(e)}")
            # Limpa arquivo temporário em caso de erro
            if os.path.exists(story_path):
                os.remove(story_path)
    
    @staticmethod
    def process_story_preview(image_path, chat_id=None, progress_callback=None):
        """
        Processa imagem para preview de Story (sem publicar).
        
        Args:
            image_path (str): Caminho da imagem original
            chat_id (int, optional): ID do chat para usar configurações personalizadas
            progress_callback (callable, optional): Função para enviar mensagens de progresso
            
        Returns:
            str: Caminho da imagem processada ou None em caso de erro
        """
        import shutil
        import time
        
        # Cria cópia da imagem para não modificar a original
        timestamp_ms = int(time.time() * 1000)
        preview_path = image_path.replace('.jpg', f'_story_preview_{timestamp_ms}.jpg')
        preview_path = preview_path.replace('.png', f'_story_preview_{timestamp_ms}.png')
        shutil.copy2(image_path, preview_path)
        
        try:
            # Obtém configurações de design do usuário
            if chat_id:
                design_config = get_design_config(chat_id)
                filter_name = design_config.filter if design_config.enable_filter else "nenhum"
                adjustments = design_config.get_adjustments_info()
            else:
                filter_name = "mayfair"
                adjustments = {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}
            
            # Redimensiona para formato Stories
            if progress_callback:
                progress_callback("📐 Redimensionando para formato Stories (1080x1920)...")
            preview_path = ImageResizer.resize_for_stories(preview_path, target_format='instagram')
            
            # Aplica ajustes de imagem
            if any(v != 1.0 for v in adjustments.values()):
                if progress_callback:
                    progress_callback("⚙️ Aplicando ajustes de imagem...")
                preview_path = ImageAdjustments.apply_all_adjustments(
                    preview_path,
                    brightness=adjustments['brightness'],
                    contrast=adjustments['contrast'],
                    saturation=adjustments['saturation']
                )
            
            # Aplica filtro (se habilitado) - Stories não usa moldura
            if filter_name and filter_name != "nenhum":
                if progress_callback:
                    filter_info = get_design_config(chat_id).get_filter_info() if chat_id else {"name": "Mayfair"}
                    progress_callback(f"✨ Aplicando filtro: {filter_info['name']}")
                preview_path = FilterImage.process(preview_path, filter_name)
            
            return preview_path
            
        except Exception as e:
            logger.error(
                "Erro ao processar preview de Story",
                exc_info=True,
                chat_id=chat_id,
                image_path=image_path,
                error=str(e)
            )
            # Remove preview em caso de erro
            if os.path.exists(preview_path):
                os.remove(preview_path)
            return None
        