"""
Validação de imagens antes do processamento.
"""

import os
from PIL import Image
from pathlib import Path
from typing import Tuple, Optional
from logger import get_logger

logger = get_logger()


class ImageValidationError(Exception):
    """Exceção para erros de validação de imagem."""
    pass


class ImageValidator:
    """
    Validador de imagens.
    """
    
    # Formatos suportados
    SUPPORTED_FORMATS = {'JPEG', 'JPG', 'PNG', 'WEBP'}
    
    # Tamanhos máximos (em bytes)
    MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB
    
    # Dimensões mínimas e máximas (em pixels)
    MIN_WIDTH = 100
    MIN_HEIGHT = 100
    MAX_WIDTH = 10000
    MAX_HEIGHT = 10000
    
    @classmethod
    def validate_file_exists(cls, image_path: str) -> bool:
        """Valida se o arquivo existe."""
        if not os.path.exists(image_path):
            logger.error("Arquivo de imagem não encontrado", image_path=image_path)
            raise ImageValidationError(f"Arquivo não encontrado: {image_path}")
        return True
    
    @classmethod
    def validate_file_size(cls, image_path: str) -> bool:
        """Valida o tamanho do arquivo."""
        file_size = os.path.getsize(image_path)
        
        if file_size == 0:
            logger.error("Arquivo de imagem vazio", image_path=image_path)
            raise ImageValidationError("Arquivo de imagem está vazio")
        
        if file_size > cls.MAX_FILE_SIZE:
            logger.error(
                "Arquivo de imagem muito grande",
                image_path=image_path,
                file_size=file_size,
                max_size=cls.MAX_FILE_SIZE
            )
            raise ImageValidationError(
                f"Arquivo muito grande: {file_size / 1024 / 1024:.2f}MB "
                f"(máximo: {cls.MAX_FILE_SIZE / 1024 / 1024:.2f}MB)"
            )
        
        return True
    
    @classmethod
    def validate_format(cls, image_path: str) -> bool:
        """Valida o formato da imagem."""
        try:
            with Image.open(image_path) as img:
                format_name = img.format
                
                if format_name not in cls.SUPPORTED_FORMATS:
                    logger.error(
                        "Formato de imagem não suportado",
                        image_path=image_path,
                        format=format_name,
                        supported_formats=list(cls.SUPPORTED_FORMATS)
                    )
                    raise ImageValidationError(
                        f"Formato não suportado: {format_name}. "
                        f"Formatos suportados: {', '.join(cls.SUPPORTED_FORMATS)}"
                    )
                
                return True
        except Exception as e:
            if isinstance(e, ImageValidationError):
                raise
            logger.error(
                "Erro ao validar formato da imagem",
                image_path=image_path,
                error=str(e)
            )
            raise ImageValidationError(f"Erro ao validar formato: {str(e)}")
    
    @classmethod
    def validate_dimensions(cls, image_path: str) -> Tuple[int, int]:
        """Valida as dimensões da imagem."""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                
                if width < cls.MIN_WIDTH or height < cls.MIN_HEIGHT:
                    logger.error(
                        "Imagem muito pequena",
                        image_path=image_path,
                        width=width,
                        height=height,
                        min_width=cls.MIN_WIDTH,
                        min_height=cls.MIN_HEIGHT
                    )
                    raise ImageValidationError(
                        f"Dimensões muito pequenas: {width}x{height}. "
                        f"Mínimo: {cls.MIN_WIDTH}x{cls.MIN_HEIGHT}"
                    )
                
                if width > cls.MAX_WIDTH or height > cls.MAX_HEIGHT:
                    logger.error(
                        "Imagem muito grande",
                        image_path=image_path,
                        width=width,
                        height=height,
                        max_width=cls.MAX_WIDTH,
                        max_height=cls.MAX_HEIGHT
                    )
                    raise ImageValidationError(
                        f"Dimensões muito grandes: {width}x{height}. "
                        f"Máximo: {cls.MAX_WIDTH}x{cls.MAX_HEIGHT}"
                    )
                
                return width, height
        except Exception as e:
            if isinstance(e, ImageValidationError):
                raise
            logger.error(
                "Erro ao validar dimensões da imagem",
                image_path=image_path,
                error=str(e)
            )
            raise ImageValidationError(f"Erro ao validar dimensões: {str(e)}")
    
    @classmethod
    def validate_image(cls, image_path: str) -> dict:
        """
        Valida uma imagem completamente.
        
        Args:
            image_path: Caminho para a imagem
        
        Returns:
            dict: Informações da imagem validada {
                'path': str,
                'width': int,
                'height': int,
                'format': str,
                'size': int
            }
        
        Raises:
            ImageValidationError: Se a validação falhar
        """
        logger.info("Iniciando validação de imagem", image_path=image_path)
        
        # Validações básicas
        cls.validate_file_exists(image_path)
        cls.validate_file_size(image_path)
        cls.validate_format(image_path)
        width, height = cls.validate_dimensions(image_path)
        
        # Obtém informações adicionais
        file_size = os.path.getsize(image_path)
        with Image.open(image_path) as img:
            format_name = img.format
        
        result = {
            'path': image_path,
            'width': width,
            'height': height,
            'format': format_name,
            'size': file_size
        }
        
        logger.info(
            "Imagem validada com sucesso",
            image_path=image_path,
            width=width,
            height=height,
            format=format_name,
            size=file_size
        )
        
        return result
    
    @classmethod
    def is_valid_image(cls, image_path: str) -> bool:
        """
        Verifica se uma imagem é válida (sem lançar exceção).
        
        Args:
            image_path: Caminho para a imagem
        
        Returns:
            bool: True se válida, False caso contrário
        """
        try:
            cls.validate_image(image_path)
            return True
        except ImageValidationError:
            return False

