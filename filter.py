
from PIL import Image
import pilgram


class FilterImage:
    """Aplica filtros de imagem usando pilgram."""
    
    # Mapeamento de filtros disponíveis
    FILTERS_MAP = {
        "mayfair": pilgram.mayfair,
        "clarendon": pilgram.clarendon,
        "gingham": pilgram.gingham,
        "juno": pilgram.juno,
        "lark": pilgram.lark,
        "moon": pilgram.moon,
        "reyes": pilgram.reyes,
        "aden": pilgram.aden,
        "perpetua": pilgram.perpetua,
        "slumber": pilgram.slumber,
        "crema": pilgram.crema,
        "ludwig": pilgram.ludwig,
        "_1977": pilgram._1977,
        "brooklyn": pilgram.brooklyn,
        "xpro2": pilgram.xpro2,
    }
    
    @staticmethod
    def process(image_path, filter_name="mayfair"):
        """
        Processa a imagem aplicando um filtro.
        
        Args:
            image_path (str): Caminho da imagem
            filter_name (str): Nome do filtro a aplicar (padrão: mayfair)
                              Use "nenhum" para não aplicar filtro
        
        Returns:
            str: Caminho da imagem processada
        """
        # Se não há filtro ou filtro é "nenhum", retorna sem processar
        if not filter_name or filter_name.lower() == "nenhum":
            return image_path
        
        filter_name_lower = filter_name.lower()
        
        # Obtém função do filtro ou usa mayfair como padrão
        filter_func = FilterImage.FILTERS_MAP.get(
            filter_name_lower,
            pilgram.mayfair  # padrão
        )
        
        im = Image.open(image_path)
        filter_func(im).save(image_path)
        
        return image_path

# Exemplo de uso:
#filepath = os.path.join(Paths.ROOT_DIR, "temp", "temp-1733594830377.png")
#image = FilterImage.process(filepath)
