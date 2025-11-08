"""
Utilitários para retry logic com backoff exponencial e tratamento de rate limits.
"""

import time
import random
from functools import wraps
from typing import Callable, Type, Tuple, Optional
import requests
from logger import get_logger

logger = get_logger()


class RateLimitError(Exception):
    """Exceção para rate limit."""
    def __init__(self, retry_after: int, message: str = "Rate limit atingido"):
        self.retry_after = retry_after
        self.message = message
        super().__init__(self.message)


class RetryConfig:
    """Configuração para retry."""
    
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
        retry_on: Tuple[Type[Exception], ...] = (requests.RequestException,)
    ):
        """
        Args:
            max_retries: Número máximo de tentativas
            base_delay: Delay inicial em segundos
            max_delay: Delay máximo em segundos
            exponential_base: Base para cálculo exponencial
            jitter: Se True, adiciona aleatoriedade ao delay
            retry_on: Tupla de exceções que devem ser retentadas
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
        self.retry_on = retry_on


def retry_with_backoff(config: Optional[RetryConfig] = None):
    """
    Decorator para retry com backoff exponencial e tratamento automático de rate limits.
    
    Trata automaticamente:
    - Rate limits (429) usando header Retry-After
    - Erros de rede temporários
    - Timeouts
    
    Usage:
        @retry_with_backoff(RetryConfig(max_retries=3))
        def minha_funcao():
            ...
    """
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(config.max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except requests.HTTPError as e:
                    # Trata rate limit (429) automaticamente
                    response = getattr(e, 'response', None)
                    if response and response.status_code == 429:
                        retry_after = int(response.headers.get('Retry-After', 60))
                        logger.warning(
                            "Rate limit atingido, aguardando retry-after",
                            function=func.__name__,
                            retry_after=retry_after,
                            attempt=attempt + 1
                        )
                        
                        if attempt < config.max_retries:
                            time.sleep(retry_after)
                            continue
                        else:
                            logger.error(
                                "Rate limit persistente após todas as tentativas",
                                function=func.__name__,
                                retry_after=retry_after
                            )
                            raise RateLimitError(retry_after, f"Rate limit após {config.max_retries + 1} tentativas")
                    
                    # Outros erros HTTP são tratados como erros normais
                    last_exception = e
                    if attempt == config.max_retries:
                        status_code = response.status_code if response else None
                        logger.error(
                            f"Falha HTTP após {config.max_retries + 1} tentativas",
                            function=func.__name__,
                            error=str(e),
                            status_code=status_code,
                            attempts=attempt + 1
                        )
                        raise
                    
                    # Calcula delay com backoff exponencial
                    delay = min(
                        config.base_delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )
                    
                    # Adiciona jitter se habilitado
                    if config.jitter:
                        delay = delay * (0.5 + random.random() * 0.5)
                    
                    status_code = response.status_code if response else None
                    logger.warning(
                        f"Tentativa {attempt + 1}/{config.max_retries + 1} falhou, retentando em {delay:.2f}s",
                        function=func.__name__,
                        error=str(e),
                        status_code=status_code,
                        attempt=attempt + 1,
                        delay=delay
                    )
                    
                    time.sleep(delay)
                except config.retry_on as e:
                    last_exception = e
                    
                    if attempt == config.max_retries:
                        logger.error(
                            f"Falha após {config.max_retries + 1} tentativas",
                            function=func.__name__,
                            error=str(e),
                            attempts=attempt + 1
                        )
                        raise
                    
                    # Calcula delay com backoff exponencial
                    delay = min(
                        config.base_delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )
                    
                    # Adiciona jitter se habilitado
                    if config.jitter:
                        delay = delay * (0.5 + random.random() * 0.5)
                    
                    logger.warning(
                        f"Tentativa {attempt + 1}/{config.max_retries + 1} falhou, retentando em {delay:.2f}s",
                        function=func.__name__,
                        error=str(e),
                        attempt=attempt + 1,
                        delay=delay
                    )
                    
                    time.sleep(delay)
                except Exception as e:
                    # Exceções não configuradas para retry são propagadas imediatamente
                    logger.error(
                        "Exceção não retentável",
                        function=func.__name__,
                        error=str(e),
                        error_type=type(e).__name__
                    )
                    raise
            
            # Não deveria chegar aqui, mas por segurança
            if last_exception:
                raise last_exception
        
        return wrapper
    return decorator


def retry_api_call(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs
):
    """
    Executa uma função com retry.
    
    Args:
        func: Função a ser executada
        max_retries: Número máximo de tentativas
        base_delay: Delay inicial em segundos
        **kwargs: Argumentos para a função
    
    Returns:
        Resultado da função
    
    Raises:
        Última exceção se todas as tentativas falharem
    """
    config = RetryConfig(
        max_retries=max_retries,
        base_delay=base_delay
    )
    
    decorated_func = retry_with_backoff(config)(func)
    return decorated_func(**kwargs)

