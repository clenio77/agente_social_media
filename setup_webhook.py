#!/usr/bin/env python3
"""
Script para configurar o webhook do Telegram Bot.
"""

import os
import sys
from dotenv import load_dotenv
from telegram_bot import TelegramBot

load_dotenv()


def setup_webhook():
    """Configura o webhook do Telegram Bot."""
    
    # Verifica se as variáveis estão configuradas
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    webhook_url = os.getenv("TELEGRAM_WEBHOOK_URL")
    secret_token = os.getenv("TELEGRAM_WEBHOOK_SECRET_TOKEN")
    
    if not bot_token:
        print("❌ Erro: TELEGRAM_BOT_TOKEN não configurado no .env")
        sys.exit(1)
    
    if not webhook_url:
        print("❌ Erro: TELEGRAM_WEBHOOK_URL não configurado no .env")
        print("   Configure a URL completa do webhook, ex: https://seu-dominio.com/webhook")
        sys.exit(1)
    
    # Inicializa o bot
    try:
        bot = TelegramBot()
        
        # Obtém informações do bot
        print("📋 Verificando informações do bot...")
        me = bot.get_me()
        if me and me.get("ok"):
            bot_info = me.get("result", {})
            print(f"✅ Bot: @{bot_info.get('username')} ({bot_info.get('first_name')})")
        else:
            print("⚠️  Não foi possível obter informações do bot")
        
        # Configura o webhook
        print(f"\n🔗 Configurando webhook: {webhook_url}")
        result = bot.set_webhook(webhook_url, secret_token)
        
        if result and result.get("ok"):
            print("✅ Webhook configurado com sucesso!")
            print(f"   URL: {webhook_url}")
            if secret_token:
                print(f"   Token secreto: Configurado")
        else:
            print("❌ Erro ao configurar webhook:")
            print(f"   {result}")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        sys.exit(1)


def delete_webhook():
    """Remove o webhook do Telegram Bot."""
    try:
        bot = TelegramBot()
        print("🗑️  Removendo webhook...")
        result = bot.delete_webhook(drop_pending_updates=True)
        
        if result and result.get("ok"):
            print("✅ Webhook removido com sucesso!")
        else:
            print("❌ Erro ao remover webhook:")
            print(f"   {result}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Gerencia o webhook do Telegram Bot")
    parser.add_argument(
        "action",
        choices=["setup", "delete"],
        help="Ação a executar: setup (configurar) ou delete (remover)"
    )
    
    args = parser.parse_args()
    
    if args.action == "setup":
        setup_webhook()
    elif args.action == "delete":
        delete_webhook()

