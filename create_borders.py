"""
Script para criar molduras coloridas programaticamente.
"""

from PIL import Image, ImageDraw
import os

def create_border(color, filename, size=(1080, 1080), border_width=20):
    """
    Cria uma moldura colorida.
    
    Args:
        color: Tupla RGBA (r, g, b, a)
        filename: Nome do arquivo a ser criado
        size: Tamanho da moldura (largura, altura)
        border_width: Largura da borda em pixels
    """
    # Criar imagem transparente
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    width, height = size
    
    # Desenhar bordas
    # Topo
    draw.rectangle([(0, 0), (width, border_width)], fill=color)
    # Base
    draw.rectangle([(0, height - border_width), (width, height)], fill=color)
    # Esquerda
    draw.rectangle([(0, 0), (border_width, height)], fill=color)
    # Direita
    draw.rectangle([(width - border_width, 0), (width, height)], fill=color)
    
    # Salvar
    img.save(filename, "PNG")
    print(f"✅ Moldura criada: {filename}")

if __name__ == "__main__":
    # Criar molduras coloridas
    borders = {
        "moldura_vermelha.png": (255, 0, 0, 255),
        "moldura_verde.png": (0, 255, 0, 255),
        "moldura_dourada.png": (255, 215, 0, 255),
        "moldura_preta.png": (0, 0, 0, 255),
        "moldura_branca.png": (255, 255, 255, 255),
    }
    
    for filename, color in borders.items():
        if not os.path.exists(filename):
            create_border(color, filename)
        else:
            print(f"⏭️  Moldura já existe: {filename}")

