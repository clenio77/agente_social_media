"""
Limpeza automática de arquivos temporários.
"""

import os
import time
from pathlib import Path
from datetime import datetime, timedelta
from logger import get_logger

logger = get_logger()


class TempCleaner:
    """
    Gerenciador de limpeza de arquivos temporários.
    """
    
    def __init__(self, temp_dir: str = 'temp', max_age_hours: int = 24):
        """
        Args:
            temp_dir: Diretório de arquivos temporários
            max_age_hours: Idade máxima dos arquivos em horas antes de serem removidos
        """
        self.temp_dir = Path(temp_dir)
        self.max_age_hours = max_age_hours
        self.max_age_seconds = max_age_hours * 3600
    
    def clean_old_files(self) -> int:
        """
        Remove arquivos antigos do diretório temporário.
        
        Returns:
            int: Número de arquivos removidos
        """
        if not self.temp_dir.exists():
            logger.debug("Diretório temporário não existe", temp_dir=str(self.temp_dir))
            return 0
        
        removed_count = 0
        current_time = time.time()
        
        try:
            for file_path in self.temp_dir.iterdir():
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    
                    if file_age > self.max_age_seconds:
                        try:
                            file_path.unlink()
                            removed_count += 1
                            logger.debug(
                                "Arquivo temporário removido",
                                file_path=str(file_path),
                                age_hours=file_age / 3600
                            )
                        except Exception as e:
                            logger.error(
                                "Erro ao remover arquivo temporário",
                                file_path=str(file_path),
                                error=str(e)
                            )
        except Exception as e:
            logger.error(
                "Erro ao limpar arquivos temporários",
                temp_dir=str(self.temp_dir),
                error=str(e)
            )
        
        if removed_count > 0:
            logger.info(
                "Limpeza de arquivos temporários concluída",
                removed_count=removed_count,
                temp_dir=str(self.temp_dir)
            )
        
        return removed_count
    
    def clean_file(self, file_path: str) -> bool:
        """
        Remove um arquivo específico.
        
        Args:
            file_path: Caminho do arquivo a ser removido
        
        Returns:
            bool: True se removido com sucesso, False caso contrário
        """
        path = Path(file_path)
        
        if not path.exists():
            logger.debug("Arquivo não existe para remoção", file_path=file_path)
            return False
        
        try:
            path.unlink()
            logger.debug("Arquivo removido", file_path=file_path)
            return True
        except Exception as e:
            logger.error(
                "Erro ao remover arquivo",
                file_path=file_path,
                error=str(e)
            )
            return False
    
    def get_temp_size(self) -> int:
        """
        Obtém o tamanho total do diretório temporário em bytes.
        
        Returns:
            int: Tamanho total em bytes
        """
        if not self.temp_dir.exists():
            return 0
        
        total_size = 0
        try:
            for file_path in self.temp_dir.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except Exception as e:
            logger.error(
                "Erro ao calcular tamanho do diretório temporário",
                temp_dir=str(self.temp_dir),
                error=str(e)
            )
        
        return total_size
    
    def get_file_count(self) -> int:
        """
        Obtém o número de arquivos no diretório temporário.
        
        Returns:
            int: Número de arquivos
        """
        if not self.temp_dir.exists():
            return 0
        
        try:
            return sum(1 for _ in self.temp_dir.iterdir() if _.is_file())
        except Exception as e:
            logger.error(
                "Erro ao contar arquivos temporários",
                temp_dir=str(self.temp_dir),
                error=str(e)
            )
            return 0


# Instância global
_cleaner = None


def get_temp_cleaner(temp_dir: str = 'temp', max_age_hours: int = 24) -> TempCleaner:
    """Retorna a instância do limpeza temporária."""
    global _cleaner
    if _cleaner is None:
        _cleaner = TempCleaner(temp_dir, max_age_hours)
    return _cleaner

