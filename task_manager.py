"""
Gerenciador de tarefas e projetos.
"""

import json
import os
from datetime import datetime, timedelta
from paths import Paths
from logger import get_logger

logger = get_logger()


class TaskManager:
    """
    Gerenciador de tarefas.
    """
    
    PRIORITY_LOW = "low"
    PRIORITY_MEDIUM = "medium"
    PRIORITY_HIGH = "high"
    
    STATUS_PENDING = "pending"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    
    def __init__(self):
        """Inicializa o gerenciador de tarefas."""
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.tasks_file = os.path.join(self.data_dir, 'tasks.json')
        self.load_tasks()
    
    def load_tasks(self):
        """Carrega tarefas do arquivo JSON."""
        if os.path.exists(self.tasks_file):
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
            except Exception as e:
                logger.error("Erro ao carregar tarefas", error=str(e))
                self.tasks = []
        else:
            self.tasks = []
    
    def save_tasks(self):
        """Salva tarefas no arquivo JSON."""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar tarefas", error=str(e))
    
    def add_task(self, titulo, prazo=None, prioridade=PRIORITY_MEDIUM, projeto_id=None, descricao=None):
        """
        Adiciona uma tarefa.
        
        Args:
            titulo (str): Título da tarefa
            prazo (str): Prazo no formato "YYYY-MM-DD HH:MM" (opcional)
            prioridade (str): Prioridade (low, medium, high)
            projeto_id (int): ID do projeto (opcional)
            descricao (str): Descrição da tarefa (opcional)
            
        Returns:
            dict: Tarefa criada
        """
        task = {
            'id': len(self.tasks) + 1,
            'titulo': titulo,
            'descricao': descricao or '',
            'prazo': prazo,
            'prioridade': prioridade,
            'status': self.STATUS_PENDING,
            'projeto_id': projeto_id,
            'criado_em': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'concluido_em': None
        }
        
        self.tasks.append(task)
        self.save_tasks()
        logger.info("Tarefa criada", task_id=task['id'], titulo=titulo)
        return task
    
    def get_all_tasks(self, filtro_status=None, filtro_prioridade=None, projeto_id=None):
        """
        Retorna todas as tarefas com filtros opcionais.
        
        Args:
            filtro_status (str): Filtrar por status
            filtro_prioridade (str): Filtrar por prioridade
            projeto_id (int): Filtrar por projeto
            
        Returns:
            list: Lista de tarefas
        """
        tasks = self.tasks.copy()
        
        if filtro_status:
            tasks = [t for t in tasks if t['status'] == filtro_status]
        
        if filtro_prioridade:
            tasks = [t for t in tasks if t['prioridade'] == filtro_prioridade]
        
        if projeto_id:
            tasks = [t for t in tasks if t.get('projeto_id') == projeto_id]
        
        return tasks
    
    def get_pending_tasks(self):
        """Retorna tarefas pendentes."""
        return self.get_all_tasks(filtro_status=self.STATUS_PENDING)
    
    def get_overdue_tasks(self):
        """Retorna tarefas com prazo vencido."""
        now = datetime.now()
        overdue = []
        
        for task in self.tasks:
            if task['status'] in [self.STATUS_COMPLETED, self.STATUS_CANCELLED]:
                continue
            
            if task.get('prazo'):
                try:
                    prazo = datetime.strptime(task['prazo'], "%Y-%m-%d %H:%M")
                    if prazo < now:
                        overdue.append(task)
                except ValueError:
                    continue
        
        return overdue
    
    def get_upcoming_tasks(self, days=7):
        """Retorna tarefas dos próximos N dias."""
        now = datetime.now()
        end_date = now + timedelta(days=days)
        upcoming = []
        
        for task in self.tasks:
            if task['status'] in [self.STATUS_COMPLETED, self.STATUS_CANCELLED]:
                continue
            
            if task.get('prazo'):
                try:
                    prazo = datetime.strptime(task['prazo'], "%Y-%m-%d %H:%M")
                    if now <= prazo <= end_date:
                        upcoming.append(task)
                except ValueError:
                    continue
        
        return sorted(upcoming, key=lambda x: x.get('prazo', ''))
    
    def complete_task(self, task_id):
        """
        Marca uma tarefa como concluída.
        
        Args:
            task_id (int): ID da tarefa
            
        Returns:
            bool: True se concluída, False se não encontrada
        """
        for task in self.tasks:
            if task['id'] == task_id:
                task['status'] = self.STATUS_COMPLETED
                task['concluido_em'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.save_tasks()
                logger.info("Tarefa concluída", task_id=task_id)
                return True
        
        logger.warning("Tarefa não encontrada", task_id=task_id)
        return False
    
    def update_task_status(self, task_id, status):
        """
        Atualiza status de uma tarefa.
        
        Args:
            task_id (int): ID da tarefa
            status (str): Novo status
            
        Returns:
            bool: True se atualizada, False se não encontrada
        """
        valid_statuses = [self.STATUS_PENDING, self.STATUS_IN_PROGRESS, 
                         self.STATUS_COMPLETED, self.STATUS_CANCELLED]
        
        if status not in valid_statuses:
            return False
        
        for task in self.tasks:
            if task['id'] == task_id:
                task['status'] = status
                if status == self.STATUS_COMPLETED:
                    task['concluido_em'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.save_tasks()
                logger.info("Status da tarefa atualizado", task_id=task_id, status=status)
                return True
        
        logger.warning("Tarefa não encontrada", task_id=task_id)
        return False
    
    def delete_task(self, task_id):
        """
        Remove uma tarefa.
        
        Args:
            task_id (int): ID da tarefa
            
        Returns:
            bool: True se removida, False se não encontrada
        """
        original_count = len(self.tasks)
        self.tasks = [t for t in self.tasks if t['id'] != task_id]
        
        if len(self.tasks) < original_count:
            self.save_tasks()
            logger.info("Tarefa removida", task_id=task_id)
            return True
        
        logger.warning("Tarefa não encontrada para remoção", task_id=task_id)
        return False
    
    def get_task_statistics(self):
        """Retorna estatísticas das tarefas."""
        total = len(self.tasks)
        pending = len(self.get_pending_tasks())
        completed = len([t for t in self.tasks if t['status'] == self.STATUS_COMPLETED])
        overdue = len(self.get_overdue_tasks())
        
        return {
            'total': total,
            'pending': pending,
            'completed': completed,
            'overdue': overdue,
            'completion_rate': (completed / total * 100) if total > 0 else 0
        }
    
    def format_tasks_list(self, tasks):
        """
        Formata lista de tarefas para exibição.
        
        Args:
            tasks (list): Lista de tarefas
            
        Returns:
            str: Lista formatada
        """
        if not tasks:
            return "✅ Nenhuma tarefa encontrada."
        
        mensagem = f"✅ *Tarefas ({len(tasks)})*\n\n"
        
        # Agrupa por prioridade
        high = [t for t in tasks if t['prioridade'] == self.PRIORITY_HIGH]
        medium = [t for t in tasks if t['prioridade'] == self.PRIORITY_MEDIUM]
        low = [t for t in tasks if t['prioridade'] == self.PRIORITY_LOW]
        
        if high:
            mensagem += "*🔴 Alta Prioridade:*\n"
            for task in high:
                mensagem += self._format_single_task(task)
            mensagem += "\n"
        
        if medium:
            mensagem += "*🟡 Média Prioridade:*\n"
            for task in medium:
                mensagem += self._format_single_task(task)
            mensagem += "\n"
        
        if low:
            mensagem += "*🟢 Baixa Prioridade:*\n"
            for task in low:
                mensagem += self._format_single_task(task)
        
        return mensagem
    
    def _format_single_task(self, task):
        """Formata uma única tarefa."""
        status_icons = {
            self.STATUS_PENDING: "⏳",
            self.STATUS_IN_PROGRESS: "🔄",
            self.STATUS_COMPLETED: "✅",
            self.STATUS_CANCELLED: "❌"
        }
        
        status_icon = status_icons.get(task['status'], "❓")
        mensagem = f"{status_icon} *ID {task['id']}* - {task['titulo']}\n"
        
        if task.get('prazo'):
            try:
                prazo = datetime.strptime(task['prazo'], "%Y-%m-%d %H:%M")
                prazo_str = prazo.strftime("%d/%m/%Y às %H:%M")
                now = datetime.now()
                if prazo < now and task['status'] != self.STATUS_COMPLETED:
                    mensagem += f"⚠️ Prazo: {prazo_str} (VENCIDO)\n"
                else:
                    mensagem += f"📅 Prazo: {prazo_str}\n"
            except ValueError:
                mensagem += f"📅 Prazo: {task['prazo']}\n"
        
        if task.get('descricao'):
            mensagem += f"📝 {task['descricao']}\n"
        
        mensagem += "\n"
        return mensagem


class ProjectManager:
    """
    Gerenciador de projetos.
    """
    
    def __init__(self, task_manager):
        """Inicializa o gerenciador de projetos."""
        self.task_manager = task_manager
        self.data_dir = os.path.join(Paths.ROOT_DIR, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.projects_file = os.path.join(self.data_dir, 'projects.json')
        self.load_projects()
    
    def load_projects(self):
        """Carrega projetos do arquivo JSON."""
        if os.path.exists(self.projects_file):
            try:
                with open(self.projects_file, 'r', encoding='utf-8') as f:
                    self.projects = json.load(f)
            except Exception as e:
                logger.error("Erro ao carregar projetos", error=str(e))
                self.projects = []
        else:
            self.projects = []
    
    def save_projects(self):
        """Salva projetos no arquivo JSON."""
        try:
            with open(self.projects_file, 'w', encoding='utf-8') as f:
                json.dump(self.projects, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error("Erro ao salvar projetos", error=str(e))
    
    def add_project(self, nome, descricao=None):
        """
        Adiciona um projeto.
        
        Args:
            nome (str): Nome do projeto
            descricao (str): Descrição do projeto (opcional)
            
        Returns:
            dict: Projeto criado
        """
        project = {
            'id': len(self.projects) + 1,
            'nome': nome,
            'descricao': descricao or '',
            'criado_em': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'ativo': True
        }
        
        self.projects.append(project)
        self.save_projects()
        logger.info("Projeto criado", project_id=project['id'], nome=nome)
        return project
    
    def get_all_projects(self, apenas_ativos=False):
        """
        Retorna todos os projetos.
        
        Args:
            apenas_ativos (bool): Se True, retorna apenas projetos ativos
            
        Returns:
            list: Lista de projetos
        """
        if apenas_ativos:
            return [p for p in self.projects if p.get('ativo', True)]
        return self.projects.copy()
    
    def get_project(self, project_id):
        """
        Retorna um projeto específico.
        
        Args:
            project_id (int): ID do projeto
            
        Returns:
            dict: Projeto ou None
        """
        for project in self.projects:
            if project['id'] == project_id:
                return project
        return None
    
    def get_project_tasks(self, project_id):
        """
        Retorna tarefas de um projeto.
        
        Args:
            project_id (int): ID do projeto
            
        Returns:
            list: Lista de tarefas do projeto
        """
        return self.task_manager.get_all_tasks(projeto_id=project_id)
    
    def delete_project(self, project_id):
        """
        Remove um projeto.
        
        Args:
            project_id (int): ID do projeto
            
        Returns:
            bool: True se removido, False se não encontrado
        """
        original_count = len(self.projects)
        self.projects = [p for p in self.projects if p['id'] != project_id]
        
        if len(self.projects) < original_count:
            self.save_projects()
            logger.info("Projeto removido", project_id=project_id)
            return True
        
        logger.warning("Projeto não encontrado para remoção", project_id=project_id)
        return False
    
    def toggle_project(self, project_id):
        """
        Ativa/desativa um projeto.
        
        Args:
            project_id (int): ID do projeto
            
        Returns:
            bool: True se alterado, False se não encontrado
        """
        for project in self.projects:
            if project['id'] == project_id:
                project['ativo'] = not project.get('ativo', True)
                self.save_projects()
                logger.info("Status do projeto alterado", project_id=project_id, ativo=project['ativo'])
                return True
        
        logger.warning("Projeto não encontrado", project_id=project_id)
        return False
    
    def format_projects_list(self, projects):
        """
        Formata lista de projetos para exibição.
        
        Args:
            projects (list): Lista de projetos
            
        Returns:
            str: Lista formatada
        """
        if not projects:
            return "📁 Nenhum projeto encontrado."
        
        mensagem = f"📁 *Projetos ({len(projects)})*\n\n"
        
        for project in projects:
            status = "✅" if project.get('ativo', True) else "❌"
            tasks = self.get_project_tasks(project['id'])
            completed_tasks = len([t for t in tasks if t['status'] == TaskManager.STATUS_COMPLETED])
            
            mensagem += f"{status} *ID {project['id']}* - {project['nome']}\n"
            if project.get('descricao'):
                mensagem += f"📝 {project['descricao']}\n"
            mensagem += f"✅ Tarefas: {completed_tasks}/{len(tasks)}\n\n"
        
        return mensagem

