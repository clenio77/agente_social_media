"""
Cache simples para armazenar a última foto enviada por chat.
"""

# Dicionário: chat_id -> (image_path, caption, timestamp)
_photo_cache = {}


def save_photo(chat_id, image_path, caption=""):
    """
    Salva a última foto enviada por um chat.
    
    Args:
        chat_id: ID do chat
        image_path: Caminho da imagem
        caption: Legenda da foto
    """
    from datetime import datetime
    _photo_cache[chat_id] = {
        "image_path": image_path,
        "caption": caption,
        "timestamp": datetime.now()
    }


def get_photo(chat_id):
    """
    Obtém a última foto enviada por um chat.
    
    Args:
        chat_id: ID do chat
        
    Returns:
        dict: Dados da foto ou None
    """
    from datetime import datetime, timedelta
    
    if chat_id not in _photo_cache:
        return None
    
    photo_data = _photo_cache[chat_id]
    
    # Remove se muito antiga (mais de 1 hora)
    if datetime.now() - photo_data["timestamp"] > timedelta(hours=1):
        del _photo_cache[chat_id]
        return None
    
    return photo_data


def clear_photo(chat_id):
    """Remove a foto do cache."""
    if chat_id in _photo_cache:
        del _photo_cache[chat_id]

