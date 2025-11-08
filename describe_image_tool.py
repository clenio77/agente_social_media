import os
from openai import OpenAI
from dotenv import load_dotenv
from retry_utils import retry_with_backoff, RetryConfig
from logger import get_logger

logger = get_logger()

class ImageDescriber:
    
    # Configuração de retry para OpenAI API
    retry_config = RetryConfig(
        max_retries=3,
        base_delay=1.0,
        max_delay=30.0,
        exponential_base=2.0,
        jitter=True
    )
    
    @staticmethod
    def describe(image_url: str) -> str:
        """
        Gera uma descrição detalhada para a imagem fornecida.

        Args:
            image_url (str): URL da imagem a ser analisada.

        Returns:
            str: Descrição gerada para a imagem.
        """
        # Usa retry com configuração específica
        decorated_describe = retry_with_backoff(ImageDescriber.retry_config)(ImageDescriber._describe_internal)
        return decorated_describe(image_url)
    
    @staticmethod
    def _describe_internal(image_url: str) -> str:
        """Método interno que faz a chamada real à API."""
        load_dotenv()  # Carregar variáveis de ambiente do arquivo .env

        # Configurar o cliente OpenAI
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY não configurada no .env")
        
        client = OpenAI(api_key=api_key, timeout=60.0)

        logger.info("Descrevendo imagem com OpenAI", image_url=image_url)

        try:
            # Fazer a solicitação à API da OpenAI
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """
                                    Me dê uma ideia do contexto do ambiente da imagem e do que está ocorrendo na imagem.
                                    Quais são as expressões faciais predominantes (feliz, triste, neutro, etc.)?                                
                                    Qual é a expressão emocional delas? 
                                    Além disso, descreva qualquer objeto ou elemento marcante na cena.
                                    Tente identificar se é dia ou noite, ambiente aberto ou fechado,
                                    de festa ou calmo. O que as pessoas estão fazendo?
                                """
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url,
                                },
                            },
                        ],
                    }
                ],
                max_tokens=1000
            )

            # Extraindo a descrição da resposta
            if not response.choices or len(response.choices) == 0:
                logger.error("Resposta da OpenAI sem choices")
                raise ValueError("Resposta da OpenAI inválida: sem choices")
            
            description = response.choices[0].message.content
            if not description:
                logger.error("Descrição vazia da OpenAI")
                raise ValueError("Descrição vazia da OpenAI")
            
            logger.info("Descrição de imagem gerada com sucesso")
            return description.strip()
            
        except Exception as e:
            logger.error(
                "Erro ao descrever imagem com OpenAI",
                exc_info=True,
                error=str(e),
                error_type=type(e).__name__
            )
            raise


