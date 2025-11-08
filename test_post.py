import os
from image_uploader import ImageUploader
from instagram_post_service import InstagramPostService


image = os.path.join('sandeco.png')
upload = ImageUploader()
image_cloud = upload.upload_from_path(image)
url = image_cloud['url']
instagram = InstagramPostService()
caption = """Olá, eu sou o Sandeco. Essa foto foi 
postada pela API do Instagram com minhas classes:
InstagramPostService e ImageUploader.
"""

if instagram.post_image(url, caption):
    print("Imagem postada com sucesso no Instagram!")
else:
    print("Falha ao postar a imagem no Instagram.")

# Exclui a imagem usando o deletehash
if upload.delete_image(image_cloud["deletehash"]):
    print("Imagem excluída com sucesso!")
else:
    print("Falha ao excluir a imagem.")

