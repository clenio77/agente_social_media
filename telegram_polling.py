"""
Sistema de polling para receber mensagens do Telegram sem webhook.
Útil para desenvolvimento local.
"""

import time
import requests
from dotenv import load_dotenv
from app import process_command, MessageTelegram
from telegram_bot import TelegramBot
from logger import get_logger

load_dotenv()
logger = get_logger()


class TelegramPolling:
    """
    Classe para receber mensagens via polling (getUpdates).
    """
    
    def __init__(self):
        """Inicializa o polling."""
        self.bot = TelegramBot()
        self.api_url = self.bot.api_url
        self.last_update_id = 0
        self.running = False
    
    def get_updates(self, timeout=30, offset=None):
        """
        Obtém updates do Telegram.
        
        Args:
            timeout (int): Timeout em segundos
            offset (int): ID do último update recebido
            
        Returns:
            list: Lista de updates
        """
        url = f"{self.api_url}/getUpdates"
        params = {
            "timeout": timeout,
            "allowed_updates": ["message"]
        }
        
        if offset:
            params["offset"] = offset
        
        try:
            response = requests.get(url, params=params, timeout=timeout + 5)
            response.raise_for_status()
            data = response.json()
            
            if data.get("ok"):
                return data.get("result", [])
            else:
                logger.error("Erro na API do Telegram", error=data)
                return []
        except Exception as e:
            logger.error("Erro ao obter updates", error=str(e))
            return []
    
    def process_update(self, update):
        """
        Processa um update do Telegram.
        
        Args:
            update (dict): Update do Telegram
        """
        try:
            if "message" not in update:
                return
            
            message_data = update.get("message", {})
            message_keys = list(message_data.keys())
            update_id = update.get("update_id", 0)
            chat_id = message_data.get("chat", {}).get("id")
            
            # Log de debug para verificar tipos de mensagem
            if 'voice' in message_data:
                logger.info("🎤 Polling recebeu mensagem de VOZ", update_id=update_id, chat_id=chat_id)
            else:
                logger.debug("Polling recebeu mensagem", message_keys=str(message_keys), update_id=update_id, chat_id=chat_id)
            
            # Cria objeto MessageTelegram
            msg = MessageTelegram(update)
            
            # Processa apenas mensagens privadas
            if msg.scope != MessageTelegram.SCOPE_PRIVATE:
                logger.debug("Mensagem ignorada (não é privada)", chat_id=chat_id, scope=msg.scope)
                return
            
            # Processa o comando ou ação
            process_command(msg, self.bot)
            
            # Atualiza last_update_id
            self.last_update_id = update.get("update_id", 0)
            
        except Exception as e:
            logger.error("Erro ao processar update", exc_info=True, error=str(e))
    
    def start(self):
        """Inicia o polling."""
        logger.info("🔄 Iniciando polling do Telegram...")
        logger.info("📱 Aguardando mensagens...")
        logger.info("⚠️ Para parar, pressione Ctrl+C")
        print("🔄 Iniciando polling do Telegram...")
        print("📱 Aguardando mensagens...")
        print("⚠️ Para parar, pressione Ctrl+C\n")
        
        self.running = True
        
        # Primeiro, remove webhook se existir
        try:
            self.bot.delete_webhook(drop_pending_updates=True)
            logger.info("Webhook removido (usando polling agora)")
            print("✅ Webhook removido (usando polling agora)\n")
        except Exception as e:
            logger.warning("Erro ao remover webhook (pode não existir)", error=str(e))
        
        while self.running:
            try:
                # Obtém updates
                updates = self.get_updates(
                    timeout=30,
                    offset=self.last_update_id + 1 if self.last_update_id > 0 else None
                )
                
                # Processa cada update
                for update in updates:
                    self.process_update(update)
                
                # Pequena pausa para não sobrecarregar
                time.sleep(0.5)
                
            except KeyboardInterrupt:
                logger.info("Parando polling (interrupção do usuário)")
                print("\n\n🛑 Parando polling...")
                self.running = False
                break
            except Exception as e:
                logger.error("Erro no loop de polling", error=str(e))
                print(f"Erro no loop de polling: {e}")
                time.sleep(5)
    
    def stop(self):
        """Para o polling."""
        self.running = False


if __name__ == "__main__":
    polling = TelegramPolling()
    polling.start()

