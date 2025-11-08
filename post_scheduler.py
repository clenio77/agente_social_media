import os
import json
import threading
import time
from datetime import datetime
from paths import Paths
from telegram_bot import TelegramBot
from image_telegram_saver import ImageTelegramSaver
from instagram_send import InstagramSend
from message_telegram import MessageTelegram


class PostScheduler:
    """
    Agendador de posts no Instagram.
    """
    
    def __init__(self):
        """Inicializa o agendador."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.scheduled_file = os.path.join(self.data_dir, 'posts_agendados.json')
        self.load_scheduled()
        self.running = False
        self.thread = None
    
    def load_scheduled(self):
        """Carrega posts agendados do arquivo."""
        if os.path.exists(self.scheduled_file):
            try:
                with open(self.scheduled_file, 'r', encoding='utf-8') as f:
                    self.scheduled_posts = json.load(f)
            except:
                self.scheduled_posts = []
        else:
            self.scheduled_posts = []
    
    def save_scheduled(self):
        """Salva posts agendados no arquivo."""
        with open(self.scheduled_file, 'w', encoding='utf-8') as f:
            json.dump(self.scheduled_posts, f, ensure_ascii=False, indent=2)
    
    def schedule_post(self, image_path, caption, schedule_datetime, chat_id):
        """
        Agenda um post para data/hora específica.
        
        Args:
            image_path (str): Caminho da imagem
            caption (str): Legenda do post
            schedule_datetime (datetime): Data/hora para publicar
            chat_id: ID do chat para notificar
            
        Returns:
            dict: Post agendado
        """
        post = {
            "id": len(self.scheduled_posts) + 1,
            "image_path": image_path,
            "caption": caption,
            "schedule_datetime": schedule_datetime.isoformat(),
            "chat_id": chat_id,
            "status": "agendado",
            "criado_em": datetime.now().isoformat()
        }
        
        self.scheduled_posts.append(post)
        self.save_scheduled()
        
        # Inicia o serviço se não estiver rodando
        if not self.running:
            self.start()
        
        return post
    
    def start(self):
        """Inicia o serviço de agendamento em background."""
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._check_loop, daemon=True)
        self.thread.start()
        print("📅 Serviço de agendamento de posts iniciado")
    
    def stop(self):
        """Para o serviço de agendamento."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        print("📅 Serviço de agendamento parado")
    
    def _check_loop(self):
        """Loop principal que verifica posts agendados."""
        while self.running:
            try:
                self._check_scheduled_posts()
                time.sleep(60)  # Verifica a cada minuto
            except Exception as e:
                print(f"Erro no loop de agendamento: {e}")
                time.sleep(60)
    
    def _check_scheduled_posts(self):
        """Verifica e publica posts agendados."""
        agora = datetime.now()
        posts_para_publicar = []
        
        for post in self.scheduled_posts:
            if post.get("status") != "agendado":
                continue
            
            try:
                dt_agendado = datetime.fromisoformat(post["schedule_datetime"])
                
                # Se chegou a hora (com margem de 1 minuto)
                if dt_agendado <= agora:
                    posts_para_publicar.append(post)
            except Exception as e:
                print(f"Erro ao processar post agendado {post.get('id')}: {e}")
        
        # Publica os posts
        for post in posts_para_publicar:
            self._publish_scheduled_post(post)
    
    def _publish_scheduled_post(self, post):
        """Publica um post agendado."""
        try:
            bot = TelegramBot()
            chat_id = post["chat_id"]
            
            # Verifica se a imagem ainda existe
            image_path = post["image_path"]
            if not os.path.exists(image_path):
                post["status"] = "erro"
                post["erro"] = "Imagem não encontrada"
                self.save_scheduled()
                bot.send_message(chat_id, f"❌ Erro: Imagem do post agendado {post['id']} não encontrada.")
                return
            
            # Publica no Instagram
            bot.send_message(chat_id, f"📸 Publicando post agendado {post['id']}...")
            
            InstagramSend.send_instagram(image_path, post["caption"])
            
            # Atualiza status
            post["status"] = "publicado"
            post["publicado_em"] = datetime.now().isoformat()
            self.save_scheduled()
            
            bot.send_message(chat_id, f"✅ Post agendado {post['id']} publicado com sucesso!")
            
        except Exception as e:
            print(f"Erro ao publicar post agendado {post.get('id')}: {e}")
            post["status"] = "erro"
            post["erro"] = str(e)
            self.save_scheduled()
            
            try:
                bot = TelegramBot()
                bot.send_message(
                    post["chat_id"],
                    f"❌ Erro ao publicar post agendado {post['id']}: {str(e)}"
                )
            except:
                pass
    
    def get_scheduled_posts(self, status=None):
        """
        Obtém posts agendados.
        
        Args:
            status (str): Filtrar por status (opcional)
            
        Returns:
            list: Lista de posts
        """
        if status:
            return [p for p in self.scheduled_posts if p.get("status") == status]
        return self.scheduled_posts
    
    def cancel_post(self, post_id):
        """
        Cancela um post agendado.
        
        Args:
            post_id (int): ID do post
            
        Returns:
            bool: True se cancelado
        """
        for post in self.scheduled_posts:
            if post["id"] == post_id and post.get("status") == "agendado":
                post["status"] = "cancelado"
                post["cancelado_em"] = datetime.now().isoformat()
                self.save_scheduled()
                return True
        return False
    
    def format_scheduled_post(self, post):
        """Formata um post agendado para exibição."""
        try:
            dt = datetime.fromisoformat(post["schedule_datetime"])
            data_str = dt.strftime("%d/%m/%Y")
            hora_str = dt.strftime("%H:%M")
            
            status_emoji = {
                "agendado": "⏰",
                "publicado": "✅",
                "cancelado": "❌",
                "erro": "⚠️"
            }
            
            emoji = status_emoji.get(post.get("status"), "❓")
            
            texto = f"{emoji} *Post #{post['id']}*\n"
            texto += f"📅 {data_str} às {hora_str}\n"
            texto += f"📝 Legenda: {post['caption'][:50]}...\n" if len(post.get('caption', '')) > 50 else f"📝 Legenda: {post.get('caption', 'Sem legenda')}\n"
            texto += f"📊 Status: {post.get('status', 'desconhecido')}\n"
            
            return texto
        except Exception as e:
            return f"Erro ao formatar post: {e}"


# Instância global do agendador
_scheduler_instance = None


def get_scheduler():
    """Obtém a instância global do agendador."""
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = PostScheduler()
        _scheduler_instance.start()
    return _scheduler_instance

