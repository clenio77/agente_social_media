"""
Módulo de logging estruturado para o projeto.
Substitui print() statements por logging estruturado.
"""

import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path


class StructuredLogger:
    """
    Logger estruturado para o projeto.
    """
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StructuredLogger, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Inicializa o logger."""
        self._logger = logging.getLogger('assistente_pessoal')
        self._logger.setLevel(logging.DEBUG)
        
        # Evita duplicação de handlers
        if self._logger.handlers:
            return
        
        # Formato estruturado
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler para console
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self._logger.addHandler(console_handler)
        
        # Handler para arquivo (logs/)
        log_dir = Path(__file__).parent / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        file_handler = RotatingFileHandler(
            log_dir / 'app.log',
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        self._logger.addHandler(file_handler)
        
        # Handler para erros (logs/errors.log)
        error_handler = RotatingFileHandler(
            log_dir / 'errors.log',
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        self._logger.addHandler(error_handler)
    
    def debug(self, message, **kwargs):
        """Log de debug."""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def info(self, message, **kwargs):
        """Log de informação."""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message, **kwargs):
        """Log de aviso."""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message, exc_info=None, **kwargs):
        """Log de erro."""
        self._log_with_context(logging.ERROR, message, exc_info=exc_info, **kwargs)
    
    def critical(self, message, exc_info=None, **kwargs):
        """Log crítico."""
        self._log_with_context(logging.CRITICAL, message, exc_info=exc_info, **kwargs)
    
    def _log_with_context(self, level, message, exc_info=None, **kwargs):
        """Log com contexto adicional."""
        if kwargs:
            context = ' | '.join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} | {context}"
        
        self._logger.log(level, message, exc_info=exc_info)
    
    def log_webhook(self, update_id, chat_id=None, message_type=None):
        """Log específico para webhooks."""
        self.info(
            "Webhook recebido",
            update_id=update_id,
            chat_id=chat_id,
            message_type=message_type
        )
    
    def log_command(self, command, chat_id, success=True, error=None):
        """Log específico para comandos."""
        if success:
            self.info(
                "Comando executado",
                command=command,
                chat_id=chat_id,
                status="success"
            )
        else:
            self.error(
                "Erro ao executar comando",
                command=command,
                chat_id=chat_id,
                error=error
            )
    
    def log_api_call(self, service, endpoint, method="GET", status_code=None, error=None):
        """Log específico para chamadas de API."""
        if error:
            self.error(
                "Erro em chamada de API",
                service=service,
                endpoint=endpoint,
                method=method,
                error=str(error)
            )
        else:
            self.info(
                "Chamada de API",
                service=service,
                endpoint=endpoint,
                method=method,
                status_code=status_code
            )
    
    def log_image_processing(self, action, image_path, success=True, error=None):
        """Log específico para processamento de imagens."""
        if success:
            self.info(
                "Processamento de imagem",
                action=action,
                image_path=image_path,
                status="success"
            )
        else:
            self.error(
                "Erro no processamento de imagem",
                action=action,
                image_path=image_path,
                error=str(error) if error else "Unknown error"
            )


# Instância global do logger
logger = StructuredLogger()


def get_logger():
    """Retorna a instância do logger."""
    return logger

