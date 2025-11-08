"""
Verificador de configuração - verifica quais APIs estão configuradas.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class ConfigChecker:
    """Verifica quais configurações estão disponíveis."""
    
    def __init__(self):
        """Inicializa o verificador."""
        self.configs = {}
        self.check_all()
    
    def check_all(self):
        """Verifica todas as configurações."""
        self.configs = {
            "telegram": self.check_telegram(),
            "openai": self.check_openai(),
            "instagram": self.check_instagram(),
            "imgur": self.check_imgur(),
        }
    
    def check_telegram(self):
        """Verifica configuração do Telegram."""
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        webhook_url = os.getenv("TELEGRAM_WEBHOOK_URL")
        
        return {
            "configured": bool(token),
            "token": bool(token),
            "webhook_url": bool(webhook_url),
            "status": "✅ Configurado" if token else "❌ Não configurado"
        }
    
    def check_openai(self):
        """Verifica configuração da OpenAI."""
        api_key = os.getenv("OPENAI_API_KEY")
        
        return {
            "configured": bool(api_key),
            "api_key": bool(api_key),
            "status": "✅ Configurado" if api_key else "❌ Não configurado"
        }
    
    def check_instagram(self):
        """Verifica configuração do Instagram."""
        account_id = os.getenv("INSTAGRAM_ACCOUNT_ID")
        api_key = os.getenv("INSTAGRAM_API_KEY")
        
        return {
            "configured": bool(account_id and api_key),
            "account_id": bool(account_id),
            "api_key": bool(api_key),
            "status": "✅ Configurado" if (account_id and api_key) else "❌ Não configurado"
        }
    
    def check_imgur(self):
        """Verifica configuração do Imgur."""
        client_id = os.getenv("IMGUR_CLIENT_ID")
        client_secret = os.getenv("IMGUR_CLIENT_SECRET")
        
        return {
            "configured": bool(client_id and client_secret),
            "client_id": bool(client_id),
            "client_secret": bool(client_secret),
            "status": "✅ Configurado" if (client_id and client_secret) else "❌ Não configurado"
        }
    
    def get_status_summary(self):
        """Retorna resumo do status."""
        summary = []
        
        summary.append(f"📱 Telegram: {self.configs['telegram']['status']}")
        summary.append(f"🤖 OpenAI: {self.configs['openai']['status']}")
        summary.append(f"📸 Instagram: {self.configs['instagram']['status']}")
        summary.append(f"🖼️ Imgur: {self.configs['imgur']['status']}")
        
        return "\n".join(summary)
    
    def can_use_instagram(self):
        """Verifica se pode usar funcionalidades do Instagram."""
        return (
            self.configs['telegram']['configured'] and
            self.configs['openai']['configured'] and
            self.configs['instagram']['configured'] and
            self.configs['imgur']['configured']
        )
    
    def can_use_basic_features(self):
        """Verifica se pode usar funcionalidades básicas (agenda/contatos)."""
        return self.configs['telegram']['configured']
    
    def get_missing_configs(self):
        """Retorna lista de configurações faltando."""
        missing = []
        
        if not self.configs['telegram']['configured']:
            missing.append("TELEGRAM_BOT_TOKEN")
        
        if not self.configs['openai']['configured']:
            missing.append("OPENAI_API_KEY")
        
        if not self.configs['instagram']['account_id']:
            missing.append("INSTAGRAM_ACCOUNT_ID")
        
        if not self.configs['instagram']['api_key']:
            missing.append("INSTAGRAM_API_KEY")
        
        if not self.configs['imgur']['client_id']:
            missing.append("IMGUR_CLIENT_ID")
        
        if not self.configs['imgur']['client_secret']:
            missing.append("IMGUR_CLIENT_SECRET")
        
        return missing


def print_status():
    """Imprime status das configurações."""
    checker = ConfigChecker()
    
    print("\n" + "="*50)
    print("📊 STATUS DAS CONFIGURAÇÕES")
    print("="*50)
    print(checker.get_status_summary())
    print("="*50)
    
    if checker.can_use_basic_features():
        print("\n✅ Funcionalidades básicas disponíveis:")
        print("   - Agenda")
        print("   - Contatos")
        print("   - Notificações")
        print("   - Backup")
    
    if checker.can_use_instagram():
        print("\n✅ Funcionalidades do Instagram disponíveis:")
        print("   - Postar no Instagram")
        print("   - Agendar posts")
        print("   - Gerar legendas com IA")
    else:
        print("\n⚠️ Funcionalidades do Instagram NÃO disponíveis")
        missing = checker.get_missing_configs()
        if missing:
            print("\n❌ Configurações faltando:")
            for config in missing:
                print(f"   - {config}")
    
    print("\n" + "="*50 + "\n")


if __name__ == "__main__":
    print_status()

