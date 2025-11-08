import os
import shutil
import json
from datetime import datetime
from paths import Paths


class BackupManager:
    """
    Gerenciador de backups automáticos.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de backup."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        self.backup_dir = os.path.join(Paths.ROOT_DIR, 'backups')
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
    
    def create_backup(self, include_images=False):
        """
        Cria um backup de todos os dados.
        
        Args:
            include_images (bool): Se True, inclui imagens temporárias
            
        Returns:
            str: Caminho do arquivo de backup criado
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{timestamp}"
        backup_path = os.path.join(self.backup_dir, backup_name)
        os.makedirs(backup_path, exist_ok=True)
        
        # Backup de arquivos JSON
        json_files = ['agenda.json', 'contatos.json', 'posts_agendados.json']
        for json_file in json_files:
            source = os.path.join(self.data_dir, json_file)
            if os.path.exists(source):
                dest = os.path.join(backup_path, json_file)
                shutil.copy2(source, dest)
        
        # Backup de imagens (opcional)
        if include_images:
            images_backup = os.path.join(backup_path, 'images')
            os.makedirs(images_backup, exist_ok=True)
            
            # Copia imagens da pasta temp
            temp_dir = os.path.join(Paths.ROOT_DIR, 'temp')
            if os.path.exists(temp_dir):
                for file in os.listdir(temp_dir):
                    if file.endswith(('.png', '.jpg', '.jpeg')):
                        shutil.copy2(
                            os.path.join(temp_dir, file),
                            os.path.join(images_backup, file)
                        )
        
        # Cria arquivo de metadados do backup
        metadata = {
            "timestamp": timestamp,
            "datetime": datetime.now().isoformat(),
            "files": json_files,
            "include_images": include_images,
            "backup_path": backup_path
        }
        
        metadata_file = os.path.join(backup_path, 'metadata.json')
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Backup criado: {backup_path}")
        return backup_path
    
    def list_backups(self):
        """
        Lista todos os backups disponíveis.
        
        Returns:
            list: Lista de backups com informações
        """
        backups = []
        
        if not os.path.exists(self.backup_dir):
            return backups
        
        for item in os.listdir(self.backup_dir):
            backup_path = os.path.join(self.backup_dir, item)
            if os.path.isdir(backup_path):
                metadata_file = os.path.join(backup_path, 'metadata.json')
                
                if os.path.exists(metadata_file):
                    try:
                        with open(metadata_file, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                            backups.append({
                                "name": item,
                                "path": backup_path,
                                **metadata
                            })
                    except:
                        backups.append({
                            "name": item,
                            "path": backup_path,
                            "datetime": "Desconhecido"
                        })
        
        # Ordena por data (mais recente primeiro)
        backups.sort(key=lambda x: x.get("datetime", ""), reverse=True)
        return backups
    
    def restore_backup(self, backup_name):
        """
        Restaura um backup específico.
        
        Args:
            backup_name (str): Nome do backup
            
        Returns:
            bool: True se restaurado com sucesso
        """
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        if not os.path.exists(backup_path):
            print(f"❌ Backup não encontrado: {backup_name}")
            return False
        
        # Restaura arquivos JSON
        json_files = ['agenda.json', 'contatos.json', 'posts_agendados.json']
        restored = []
        
        for json_file in json_files:
            source = os.path.join(backup_path, json_file)
            if os.path.exists(source):
                dest = os.path.join(self.data_dir, json_file)
                shutil.copy2(source, dest)
                restored.append(json_file)
        
        print(f"✅ Backup restaurado: {backup_name}")
        print(f"   Arquivos restaurados: {', '.join(restored)}")
        return True
    
    def delete_backup(self, backup_name):
        """
        Deleta um backup.
        
        Args:
            backup_name (str): Nome do backup
            
        Returns:
            bool: True se deletado
        """
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        if os.path.exists(backup_path):
            shutil.rmtree(backup_path)
            print(f"✅ Backup deletado: {backup_name}")
            return True
        
        return False
    
    def cleanup_old_backups(self, keep_last=10):
        """
        Remove backups antigos, mantendo apenas os N mais recentes.
        
        Args:
            keep_last (int): Quantidade de backups para manter
        """
        backups = self.list_backups()
        
        if len(backups) <= keep_last:
            print(f"✅ Nenhum backup antigo para remover (mantendo {len(backups)} backups)")
            return
        
        backups_to_delete = backups[keep_last:]
        
        for backup in backups_to_delete:
            self.delete_backup(backup["name"])
        
        print(f"✅ Limpeza concluída: {len(backups_to_delete)} backups removidos")
    
    def get_backup_info(self, backup_name):
        """
        Obtém informações sobre um backup específico.
        
        Args:
            backup_name (str): Nome do backup
            
        Returns:
            dict: Informações do backup ou None
        """
        backup_path = os.path.join(self.backup_dir, backup_name)
        metadata_file = os.path.join(backup_path, 'metadata.json')
        
        if os.path.exists(metadata_file):
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        return None
    
    def format_backup_list(self, backups):
        """Formata lista de backups para exibição."""
        if not backups:
            return "📦 Nenhum backup encontrado."
        
        texto = f"📦 *Backups disponíveis ({len(backups)}):*\n\n"
        
        for i, backup in enumerate(backups[:10], 1):  # Mostra apenas os 10 primeiros
            dt_str = backup.get("datetime", "Desconhecido")
            if dt_str != "Desconhecido":
                try:
                    dt = datetime.fromisoformat(dt_str)
                    dt_str = dt.strftime("%d/%m/%Y %H:%M")
                except:
                    pass
            
            texto += f"{i}. 📦 {backup['name']}\n"
            texto += f"   📅 {dt_str}\n"
            texto += f"   📁 {backup['path']}\n\n"
        
        if len(backups) > 10:
            texto += f"... e mais {len(backups) - 10} backups"
        
        return texto

