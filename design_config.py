"""
Sistema de configuração de design de imagens por usuário.
Gerencia filtros, molduras e preferências de processamento.
"""

import json
import os
from pathlib import Path
from logger import get_logger

logger = get_logger()

# Diretório para armazenar configurações
CONFIG_DIR = Path("data")
CONFIG_DIR.mkdir(exist_ok=True)


class DesignConfig:
    """Gerencia configurações de design por usuário."""
    
    # Filtros disponíveis do pilgram
    AVAILABLE_FILTERS = {
        "mayfair": {
            "name": "Mayfair",
            "description": "Estilo vintage suave",
            "default": True
        },
        "clarendon": {
            "name": "Clarendon",
            "description": "Alto contraste"
        },
        "gingham": {
            "name": "Gingham",
            "description": "Preto e branco estilizado"
        },
        "juno": {
            "name": "Juno",
            "description": "Cores vibrantes"
        },
        "lark": {
            "name": "Lark",
            "description": "Tons quentes"
        },
        "moon": {
            "name": "Moon",
            "description": "Preto e branco"
        },
        "reyes": {
            "name": "Reyes",
            "description": "Tons suaves"
        },
        "aden": {
            "name": "Aden",
            "description": "Cores pastéis"
        },
        "perpetua": {
            "name": "Perpetua",
            "description": "Estilo clássico"
        },
        "slumber": {
            "name": "Slumber",
            "description": "Tons frios"
        },
        "crema": {
            "name": "Crema",
            "description": "Tons quentes suaves"
        },
        "ludwig": {
            "name": "Ludwig",
            "description": "Alto contraste"
        },
        "_1977": {
            "name": "1977",
            "description": "Estilo retro"
        },
        "brooklyn": {
            "name": "Brooklyn",
            "description": "Estilo urbano"
        },
        "xpro2": {
            "name": "X-Pro II",
            "description": "Estilo profissional"
        },
        "nenhum": {
            "name": "Nenhum",
            "description": "Sem filtro"
        }
    }
    
    # Molduras disponíveis
    AVAILABLE_BORDERS = {
        "azul": {
            "name": "Azul",
            "description": "Moldura azul padrão",
            "file": "moldura.png",
            "default": True
        },
        "vermelha": {
            "name": "Vermelha",
            "description": "Moldura vermelha",
            "file": "moldura_vermelha.png",
            "color": (255, 0, 0, 255)
        },
        "verde": {
            "name": "Verde",
            "description": "Moldura verde",
            "file": "moldura_verde.png",
            "color": (0, 255, 0, 255)
        },
        "dourada": {
            "name": "Dourada",
            "description": "Moldura dourada",
            "file": "moldura_dourada.png",
            "color": (255, 215, 0, 255)
        },
        "preta": {
            "name": "Preta",
            "description": "Moldura preta",
            "file": "moldura_preta.png",
            "color": (0, 0, 0, 255)
        },
        "branca": {
            "name": "Branca",
            "description": "Moldura branca",
            "file": "moldura_branca.png",
            "color": (255, 255, 255, 255)
        },
        "nenhuma": {
            "name": "Nenhuma",
            "description": "Sem moldura"
        }
    }
    
    def __init__(self, chat_id):
        """Inicializa configuração para um usuário."""
        self.chat_id = chat_id
        self.config_file = CONFIG_DIR / f"design_config_{chat_id}.json"
        self.load_config()
    
    def load_config(self):
        """Carrega configuração do arquivo ou usa padrões."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.filter = config.get("filter", "mayfair")
                    self.border = config.get("border", "azul")
                    self.enable_filter = config.get("enable_filter", True)
                    self.enable_border = config.get("enable_border", True)
                    self.brightness = config.get("brightness", 1.0)
                    self.contrast = config.get("contrast", 1.0)
                    self.saturation = config.get("saturation", 1.0)
            except Exception as e:
                logger.error("Erro ao carregar configuração de design", 
                           chat_id=self.chat_id, error=str(e))
                self._set_defaults()
        else:
            self._set_defaults()
    
    def _set_defaults(self):
        """Define valores padrão."""
        self.filter = "mayfair"
        self.border = "azul"
        self.enable_filter = True
        self.enable_border = True
        self.brightness = 1.0
        self.contrast = 1.0
        self.saturation = 1.0
    
    def save_config(self):
        """Salva configuração no arquivo."""
        try:
            config = {
                "filter": self.filter,
                "border": self.border,
                "enable_filter": self.enable_filter,
                "enable_border": self.enable_border,
                "brightness": self.brightness,
                "contrast": self.contrast,
                "saturation": self.saturation
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            logger.debug("Configuração de design salva", chat_id=self.chat_id)
        except Exception as e:
            logger.error("Erro ao salvar configuração de design",
                       chat_id=self.chat_id, error=str(e))
    
    def set_filter(self, filter_name):
        """Define o filtro a ser usado."""
        filter_name_lower = filter_name.lower()
        
        if filter_name_lower == "nenhum":
            self.enable_filter = False
            self.filter = "nenhum"
        elif filter_name_lower in self.AVAILABLE_FILTERS:
            self.filter = filter_name_lower
            self.enable_filter = True
            return True
        else:
            return False
        
        self.save_config()
        return True
    
    def set_border(self, border_name):
        """Define a moldura a ser usada."""
        border_name_lower = border_name.lower()
        
        if border_name_lower == "nenhuma":
            self.enable_border = False
            self.border = "nenhuma"
        elif border_name_lower in self.AVAILABLE_BORDERS:
            self.border = border_name_lower
            self.enable_border = True
        else:
            return False
        
        self.save_config()
        return True
    
    def get_filter_info(self):
        """Retorna informações sobre o filtro atual."""
        if not self.enable_filter or self.filter == "nenhum":
            return {
                "name": "Nenhum",
                "description": "Filtro desativado",
                "enabled": False
            }
        
        filter_info = self.AVAILABLE_FILTERS.get(self.filter, {})
        return {
            "name": filter_info.get("name", self.filter),
            "description": filter_info.get("description", ""),
            "enabled": True
        }
    
    def get_border_info(self):
        """Retorna informações sobre a moldura atual."""
        if not self.enable_border or self.border == "nenhuma":
            return {
                "name": "Nenhuma",
                "description": "Moldura desativada",
                "enabled": False
            }
        
        border_info = self.AVAILABLE_BORDERS.get(self.border, {})
        return {
            "name": border_info.get("name", self.border),
            "description": border_info.get("description", ""),
            "file": border_info.get("file", ""),
            "enabled": True
        }
    
    def get_border_file(self):
        """Retorna o caminho do arquivo da moldura ou None."""
        if not self.enable_border or self.border == "nenhuma":
            return None
        
        border_info = self.AVAILABLE_BORDERS.get(self.border, {})
        border_file = border_info.get("file")
        
        # Se o arquivo não existe mas há uma cor definida, cria a moldura
        if border_file and not os.path.exists(border_file):
            color = border_info.get("color")
            if color:
                # Tenta criar a moldura
                try:
                    from create_borders import create_border
                    create_border(color, border_file)
                except Exception as e:
                    logger.warning("Erro ao criar moldura", border=self.border, error=str(e))
        
        if border_file and os.path.exists(border_file):
            return border_file
        
        return None
    
    def format_filters_list(self):
        """Formata lista de filtros disponíveis."""
        mensagem = "📋 *Filtros Disponíveis:*\n\n"
        
        for filter_key, filter_info in self.AVAILABLE_FILTERS.items():
            current_marker = " ✅ (atual)" if filter_key == self.filter else ""
            enabled_marker = "" if self.enable_filter else " ⚠️ (desativado)"
            
            mensagem += f"• *{filter_info['name']}*{current_marker}{enabled_marker}\n"
            mensagem += f"  _{filter_info['description']}_\n\n"
        
        mensagem += "\n💡 Use `/filtro [nome]` para escolher um filtro"
        mensagem += "\n💡 Use `/filtro nenhum` para desativar filtros"
        
        return mensagem
    
    def format_borders_list(self):
        """Formata lista de molduras disponíveis."""
        mensagem = "🖼️ *Molduras Disponíveis:*\n\n"
        
        for border_key, border_info in self.AVAILABLE_BORDERS.items():
            current_marker = " ✅ (atual)" if border_key == self.border else ""
            enabled_marker = "" if self.enable_border else " ⚠️ (desativado)"
            
            mensagem += f"• *{border_info['name']}*{current_marker}{enabled_marker}\n"
            mensagem += f"  _{border_info['description']}_\n\n"
        
        mensagem += "\n💡 Use `/moldura [nome]` para escolher uma moldura"
        mensagem += "\n💡 Use `/moldura nenhuma` para desativar molduras"
        
        return mensagem
    
    def set_brightness(self, value):
        """Define o valor de brilho (0.0 a 2.0, padrão 1.0)."""
        try:
            brightness = float(value)
            brightness = max(0.0, min(2.0, brightness))  # Limita entre 0.0 e 2.0
            self.brightness = brightness
            self.save_config()
            return True
        except (ValueError, TypeError):
            return False
    
    def set_contrast(self, value):
        """Define o valor de contraste (0.0 a 2.0, padrão 1.0)."""
        try:
            contrast = float(value)
            contrast = max(0.0, min(2.0, contrast))  # Limita entre 0.0 e 2.0
            self.contrast = contrast
            self.save_config()
            return True
        except (ValueError, TypeError):
            return False
    
    def set_saturation(self, value):
        """Define o valor de saturação (0.0 a 2.0, padrão 1.0)."""
        try:
            saturation = float(value)
            saturation = max(0.0, min(2.0, saturation))  # Limita entre 0.0 e 2.0
            self.saturation = saturation
            self.save_config()
            return True
        except (ValueError, TypeError):
            return False
    
    def get_adjustments_info(self):
        """Retorna informações sobre os ajustes atuais."""
        return {
            "brightness": self.brightness,
            "contrast": self.contrast,
            "saturation": self.saturation
        }


def get_design_config(chat_id):
    """Obtém instância de DesignConfig para um usuário."""
    return DesignConfig(chat_id)

