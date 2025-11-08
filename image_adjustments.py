"""
Módulo para ajustes de imagem: brilho, contraste e saturação.
"""

from PIL import Image, ImageEnhance
from logger import get_logger

logger = get_logger()


class ImageAdjustments:
    """Classe para aplicar ajustes em imagens."""
    
    @staticmethod
    def adjust_brightness(image_path, factor, output_path=None):
        """
        Ajusta o brilho da imagem.
        
        Args:
            image_path: Caminho da imagem original
            factor: Fator de brilho (1.0 = normal, >1.0 = mais brilhante, <1.0 = mais escuro)
            output_path: Caminho para salvar (None = sobrescreve original)
        
        Returns:
            str: Caminho da imagem ajustada
        """
        if output_path is None:
            output_path = image_path
        
        try:
            image = Image.open(image_path)
            enhancer = ImageEnhance.Brightness(image)
            adjusted_image = enhancer.enhance(factor)
            adjusted_image.save(output_path)
            logger.info("Brilho ajustado", image_path=image_path, factor=factor)
            return output_path
        except Exception as e:
            logger.error("Erro ao ajustar brilho", error=str(e), image_path=image_path)
            raise
    
    @staticmethod
    def adjust_contrast(image_path, factor, output_path=None):
        """
        Ajusta o contraste da imagem.
        
        Args:
            image_path: Caminho da imagem original
            factor: Fator de contraste (1.0 = normal, >1.0 = mais contraste, <1.0 = menos contraste)
            output_path: Caminho para salvar (None = sobrescreve original)
        
        Returns:
            str: Caminho da imagem ajustada
        """
        if output_path is None:
            output_path = image_path
        
        try:
            image = Image.open(image_path)
            enhancer = ImageEnhance.Contrast(image)
            adjusted_image = enhancer.enhance(factor)
            adjusted_image.save(output_path)
            logger.info("Contraste ajustado", image_path=image_path, factor=factor)
            return output_path
        except Exception as e:
            logger.error("Erro ao ajustar contraste", error=str(e), image_path=image_path)
            raise
    
    @staticmethod
    def adjust_saturation(image_path, factor, output_path=None):
        """
        Ajusta a saturação da imagem.
        
        Args:
            image_path: Caminho da imagem original
            factor: Fator de saturação (1.0 = normal, >1.0 = mais saturado, <1.0 = menos saturado, 0.0 = preto e branco)
            output_path: Caminho para salvar (None = sobrescreve original)
        
        Returns:
            str: Caminho da imagem ajustada
        """
        if output_path is None:
            output_path = image_path
        
        try:
            image = Image.open(image_path)
            enhancer = ImageEnhance.Color(image)
            adjusted_image = enhancer.enhance(factor)
            adjusted_image.save(output_path)
            logger.info("Saturação ajustada", image_path=image_path, factor=factor)
            return output_path
        except Exception as e:
            logger.error("Erro ao ajustar saturação", error=str(e), image_path=image_path)
            raise
    
    @staticmethod
    def apply_all_adjustments(image_path, brightness=1.0, contrast=1.0, saturation=1.0, output_path=None):
        """
        Aplica todos os ajustes de uma vez.
        
        Args:
            image_path: Caminho da imagem original
            brightness: Fator de brilho
            contrast: Fator de contraste
            saturation: Fator de saturação
            output_path: Caminho para salvar
        
        Returns:
            str: Caminho da imagem ajustada
        """
        if output_path is None:
            output_path = image_path
        
        try:
            image = Image.open(image_path)
            
            # Aplica ajustes em sequência
            if brightness != 1.0:
                enhancer = ImageEnhance.Brightness(image)
                image = enhancer.enhance(brightness)
            
            if contrast != 1.0:
                enhancer = ImageEnhance.Contrast(image)
                image = enhancer.enhance(contrast)
            
            if saturation != 1.0:
                enhancer = ImageEnhance.Color(image)
                image = enhancer.enhance(saturation)
            
            image.save(output_path)
            logger.info("Ajustes aplicados", 
                       image_path=image_path,
                       brightness=brightness,
                       contrast=contrast,
                       saturation=saturation)
            return output_path
        except Exception as e:
            logger.error("Erro ao aplicar ajustes", error=str(e), image_path=image_path)
            raise

