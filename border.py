from PIL import Image


class ImageWithBorder:
    @staticmethod
    def create_bordered_image(image_path, border_path=None, output_path=None, target_size=(1080, 1080)):
        """
        Cria a imagem com a borda e salva no caminho especificado.
        Se border_path for None, apenas redimensiona a imagem sem moldura.

        Args:
            image_path (str): Caminho da imagem base.
            border_path (str, optional): Caminho da borda. Se None, não aplica moldura.
            output_path (str, optional): Caminho para salvar a imagem resultante.
                                         Se None, usa image_path.
            target_size (tuple): Dimensão alvo para o corte central (largura, altura).
        Returns:
            str: Caminho da imagem resultante.
        """
        if output_path is None:
            output_path = image_path
        
        # Abrir a imagem
        image = Image.open(image_path)
        
        # Se não há moldura, apenas redimensiona e corta
        if border_path is None or not border_path:
            # Calcular o corte central da imagem
            width, height = image.size
            left = (width - target_size[0]) // 2
            top = (height - target_size[1]) // 2
            right = left + target_size[0]
            bottom = top + target_size[1]
            cropped_image = image.crop((left, top, right, bottom))
            
            # Criar imagem RGBA do tamanho alvo
            result = Image.new("RGBA", target_size)
            result.paste(cropped_image, (0, 0))
            result.save(output_path)
            return output_path
        
        # Processamento com moldura
        border = Image.open(border_path)
        
        # Calcular o corte central da imagem
        width, height = image.size
        left = (width - target_size[0]) // 2
        top = (height - target_size[1]) // 2
        right = left + target_size[0]
        bottom = top + target_size[1]
        cropped_image = image.crop((left, top, right, bottom))
        
        # Colocar a imagem redimensionada sobre a borda
        result = Image.new("RGBA", border.size)
        result.paste(cropped_image, (0, 0))
        result.paste(border, (0, 0), mask=border)
        
        # Salvar a imagem resultante
        result.save(output_path)
        return output_path


