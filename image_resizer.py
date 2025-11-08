"""
Sistema de redimensionamento de imagens para diferentes formatos.
Suporta Feed do Instagram (quadrado), Stories (vertical) e WhatsApp Status.
"""

from PIL import Image
import os
from logger import get_logger

logger = get_logger()


class ImageResizer:
    """
    Classe para redimensionar imagens para diferentes formatos de redes sociais.
    """
    
    # Formatos padrão
    FORMAT_INSTAGRAM_FEED = (1080, 1080)  # Quadrado
    FORMAT_INSTAGRAM_STORIES = (1080, 1920)  # Vertical 9:16
    FORMAT_WHATSAPP_STATUS = (720, 1280)  # Vertical 9:16
    
    @staticmethod
    def resize_for_stories(image_path, output_path=None, target_format='instagram'):
        """
        Redimensiona imagem para formato Stories (vertical).
        
        Args:
            image_path (str): Caminho da imagem original
            output_path (str): Caminho de saída (opcional, sobrescreve original se None)
            target_format (str): 'instagram' ou 'whatsapp'
            
        Returns:
            str: Caminho da imagem redimensionada
        """
        if target_format == 'instagram':
            target_size = ImageResizer.FORMAT_INSTAGRAM_STORIES
        elif target_format == 'whatsapp':
            target_size = ImageResizer.FORMAT_WHATSAPP_STATUS
        else:
            target_size = ImageResizer.FORMAT_INSTAGRAM_STORIES
        
        if output_path is None:
            output_path = image_path
        
        try:
            # Abre a imagem
            img = Image.open(image_path)
            original_size = img.size
            logger.info(
                "Redimensionando imagem para Stories",
                original_size=original_size,
                target_size=target_size,
                format=target_format
            )
            
            # Calcula proporção
            target_ratio = target_size[0] / target_size[1]  # 9:16 = 0.5625
            img_ratio = img.width / img.height
            
            # Redimensiona mantendo proporção e corta se necessário
            if img_ratio > target_ratio:
                # Imagem é mais larga - ajusta pela altura
                new_height = target_size[1]
                new_width = int(new_height * img_ratio)
                img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Corta centralmente
                left = (new_width - target_size[0]) // 2
                img_resized = img_resized.crop((left, 0, left + target_size[0], target_size[1]))
            else:
                # Imagem é mais alta - ajusta pela largura
                new_width = target_size[0]
                new_height = int(new_width / img_ratio)
                img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Corta centralmente
                top = (new_height - target_size[1]) // 2
                img_resized = img_resized.crop((0, top, target_size[0], top + target_size[1]))
            
            # Converte para RGB se necessário
            if img_resized.mode != 'RGB':
                img_resized = img_resized.convert('RGB')
            
            # Salva
            img_resized.save(output_path, quality=95)
            
            logger.info(
                "Imagem redimensionada para Stories",
                output_path=output_path,
                final_size=img_resized.size
            )
            
            return output_path
            
        except Exception as e:
            logger.error(
                "Erro ao redimensionar imagem para Stories",
                exc_info=True,
                image_path=image_path,
                error=str(e)
            )
            raise
    
    @staticmethod
    def resize_for_feed(image_path, output_path=None):
        """
        Redimensiona imagem para formato Feed do Instagram (quadrado).
        
        Args:
            image_path (str): Caminho da imagem original
            output_path (str): Caminho de saída (opcional)
            
        Returns:
            str: Caminho da imagem redimensionada
        """
        target_size = ImageResizer.FORMAT_INSTAGRAM_FEED
        
        if output_path is None:
            output_path = image_path
        
        try:
            img = Image.open(image_path)
            original_size = img.size
            
            logger.info(
                "Redimensionando imagem para Feed",
                original_size=original_size,
                target_size=target_size
            )
            
            # Calcula corte central quadrado
            width, height = img.size
            size = min(width, height)
            left = (width - size) // 2
            top = (height - size) // 2
            right = left + size
            bottom = top + size
            
            # Corta e redimensiona
            img_cropped = img.crop((left, top, right, bottom))
            img_resized = img_cropped.resize(target_size, Image.Resampling.LANCZOS)
            
            # Converte para RGB se necessário
            if img_resized.mode != 'RGB':
                img_resized = img_resized.convert('RGB')
            
            # Salva
            img_resized.save(output_path, quality=95)
            
            logger.info(
                "Imagem redimensionada para Feed",
                output_path=output_path,
                final_size=img_resized.size
            )
            
            return output_path
            
        except Exception as e:
            logger.error(
                "Erro ao redimensionar imagem para Feed",
                exc_info=True,
                image_path=image_path,
                error=str(e)
            )
            raise
    
    @staticmethod
    def add_black_bars(image_path, output_path=None, target_format='instagram'):
        """
        Adiciona barras pretas para manter proporção sem cortar.
        
        Args:
            image_path (str): Caminho da imagem
            output_path (str): Caminho de saída
            target_format (str): 'instagram' ou 'whatsapp'
            
        Returns:
            str: Caminho da imagem com barras
        """
        if target_format == 'instagram':
            target_size = ImageResizer.FORMAT_INSTAGRAM_STORIES
        else:
            target_size = ImageResizer.FORMAT_WHATSAPP_STATUS
        
        if output_path is None:
            output_path = image_path
        
        try:
            img = Image.open(image_path)
            
            # Cria imagem preta do tamanho target
            result = Image.new('RGB', target_size, color='black')
            
            # Calcula posição para centralizar
            img.thumbnail(target_size, Image.Resampling.LANCZOS)
            x = (target_size[0] - img.size[0]) // 2
            y = (target_size[1] - img.size[1]) // 2
            
            # Cola a imagem centralizada
            result.paste(img, (x, y))
            result.save(output_path, quality=95)
            
            logger.info(
                "Barras pretas adicionadas",
                output_path=output_path,
                final_size=result.size
            )
            
            return output_path
            
        except Exception as e:
            logger.error(
                "Erro ao adicionar barras pretas",
                exc_info=True,
                image_path=image_path,
                error=str(e)
            )
            raise

