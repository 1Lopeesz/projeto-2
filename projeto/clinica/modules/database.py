"""
database.py — Camada de Persistência (Repository Pattern)

Responsável por leitura/escrita em JSON e cache em memória.
Centraliza toda a lógica de persistência do sistema.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict

from modules.models import Agendamento, Paciente, Profissional, Especialidade
from modules.utils import gerar_id_agendamento


class Database:
    """Gerencia persistência de dados em JSON com cache em memória."""
    
    def __init__(self, dados_dir: str = "dados"):
        """
        Inicializa o banco de dados.
        
        Args:
            dados_dir: Diretório onde os arquivos JSON serão armazenados
        """
        self.dados_dir = Path(dados_dir)
        self.backup_dir = self.dados_dir / "backup"
        
        # Garantir que diretórios existem
        self.dados_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        
        # Caminhos dos arquivos
        self.arquivo_agendamentos = self.dados_dir / "agendamentos.json"
        self.arquivo_pacientes = self.dados_dir / "pacientes.json"
        self.arquivo_profissionais = self.dados_dir / "profissionais.json"
        self.arquivo_especialidades = self.dados_dir / "especialidades.json"
        
        # Cache em memória
        self._agendamentos: Optional[List[dict]] = None
        self._pacientes: Optional[List[dict]] = None
        self._profissionais: Optional[List[dict]] = None
        self._especialidades: Optional[List[dict]] = None
        
        # Índices para buscas O(1) por ID
        self._idx_agendamentos: Dict[str, dict] = {}  # {id: agendamento}
        self._idx_pacientes: Dict[int, dict] = {}  # {id: paciente}
        self._idx_profissionais: Dict[int, dict] = {}  # {id: profissional}
        self._idx_especialidades: Dict[int, dict] = {}  # {id: especialidade}
        
        # Contadores para IDs auto-incremento
        self._proximo_id_agendamento = None
        self._proximo_id_paciente = None
        self._proximo_id_profissional = None
        self._proximo_id_especialidade = None
        
        # Inicializar arquivos se não existirem
        self._inicializar_arquivos()
        
        # Carregar dados
        self._carregar_dados()
    
    # =========================================================================
    # INICIALIZAÇÃO
    # =========================================================================
    
    def _inicializar_arquivos(self):
        """Cria arquivos JSON vazios se não existirem."""
        if not self.arquivo_agendamentos.exists():
            self._escrever_json(self.arquivo_agendamentos, [])
        
        if not self.arquivo_pacientes.exists():
            self._escrever_json(self.arquivo_pacientes, [])
        
        if not self.arquivo_profissionais.exists():
            self._escrever_json(self.arquivo_profissionais, [])
        
        if not self.arquivo_especialidades.exists():
            self._escrever_json(self.arquivo_especialidades, [])
    
    def _carregar_dados(self):
        """Carrega todos os dados em memória e reconstrói índices."""
        self._agendamentos = self._ler_json(self.arquivo_agendamentos)
        self._pacientes = self._ler_json(self.arquivo_pacientes)
        self._profissionais = self._ler_json(self.arquivo_profissionais)
        self._especialidades = self._ler_json(self.arquivo_especialidades)
        
        # Reconstruir índices
        self._reconstruir_indices()
        
        # Calcular próximos IDs
        self._atualizar_contadores()
        
        # Pré-popular com dados iniciais se vazio
        self._pré_popular_dados_iniciais()
    
    def _atualizar_contadores(self):
        """Calcula os próximos IDs disponíveis."""
        # Agendamentos usam formato AGD-YYYY-NNNN, então contador é sequencial
        if self._agendamentos:
            ids_existentes = []
            for a in self._agendamentos:
                if "id" in a and a["id"]:
                    try:
                        # Extrair número do formato AGD-YYYY-NNNN
                        numero = int(a["id"].split("-")[-1])
                        ids_existentes.append(numero)
                    except (ValueError, IndexError):
                        # ID malformado, ignorar
                        continue
            self._proximo_id_agendamento = max(ids_existentes) + 1 if ids_existentes else 1
        else:
            self._proximo_id_agendamento = 1
        
        # Pacientes
        if self._pacientes:
            ids = []
            for p in self._pacientes:
                if "id" in p and isinstance(p["id"], int):
                    ids.append(p["id"])
            self._proximo_id_paciente = max(ids) + 1 if ids else 1
        else:
            self._proximo_id_paciente = 1
        
        # Profissionais
        if self._profissionais:
            ids = []
            for p in self._profissionais:
                if "id" in p and isinstance(p["id"], int):
                    ids.append(p["id"])
            self._proximo_id_profissional = max(ids) + 1 if ids else 1
        else:
            self._proximo_id_profissional = 1
        
        # Especialidades
        if self._especialidades:
            ids = []
            for e in self._especialidades:
                if "id" in e and isinstance(e["id"], int):
                    ids.append(e["id"])
            self._proximo_id_especialidade = max(ids) + 1 if ids else 1
        else:
            self._proximo_id_especialidade = 1
    
    def _reconstruir_indices(self):
        """
        Reconstrói todos os índices a partir dos dados carregados.
        Valida formato de ID e ignora registros malformados.
        """
        # Limpar índices
        self._idx_agendamentos.clear()
        self._idx_pacientes.clear()
        self._idx_profissionais.clear()
        self._idx_especialidades.clear()
        
        # Indexar agendamentos
        for agendamento in self._agendamentos:
            try:
                if "id" in agendamento and agendamento["id"]:
                    # Validar formato AGD-YYYY-NNNN
                    if isinstance(agendamento["id"], str) and "-" in agendamento["id"]:
                        self._idx_agendamentos[agendamento["id"]] = agendamento
            except Exception:
                # Ignorar agendamento com ID inválido
                pass
        
        # Indexar pacientes
        for paciente in self._pacientes:
            try:
                if "id" in paciente and isinstance(paciente["id"], int) and paciente["id"] > 0:
                    self._idx_pacientes[paciente["id"]] = paciente
            except Exception:
                # Ignorar paciente com ID inválido
                pass
        
        # Indexar profissionais
        for profissional in self._profissionais:
            try:
                if "id" in profissional and isinstance(profissional["id"], int) and profissional["id"] > 0:
                    self._idx_profissionais[profissional["id"]] = profissional
            except Exception:
                # Ignorar profissional com ID inválido
                pass
        
        # Indexar especialidades
        for especialidade in self._especialidades:
            try:
                if "id" in especialidade and isinstance(especialidade["id"], int) and especialidade["id"] > 0:
                    self._idx_especialidades[especialidade["id"]] = especialidade
            except Exception:
                # Ignorar especialidade com ID inválido
                pass
    
    def _pré_popular_dados_iniciais(self):
        """Pré-popula o banco com especialidades e profissionais iniciais."""
        # Só popular se vazio
        if self._especialidades or self._profissionais:
            return
        
        # Criar especialidades padrão
        especialidades_padrao = [
            {
                "nome": "Psicologia Clínica",
                "descricao": "Avaliação e tratamento de transtornos psicológicos",
                "ativo": True,
                "data_criacao": datetime.now().isoformat()
            },
            {
                "nome": "Psicologia Cognitivo-Comportamental",
                "descricao": "Tratamento baseado em TCC",
                "ativo": True,
                "data_criacao": datetime.now().isoformat()
            },
            {
                "nome": "Psicologia do Desenvolvimento",
                "descricao": "Avaliação e acompanhamento do desenvolvimento infantil",
                "ativo": True,
                "data_criacao": datetime.now().isoformat()
            },
            {
                "nome": "Terapia Familiar",
                "descricao": "Terapia focada em dinâmica familiar",
                "ativo": True,
                "data_criacao": datetime.now().isoformat()
            },
            {
                "nome": "Psicologia Organizacional",
                "descricao": "Consultoria em recursos humanos e desenvolvimento organizacional",
                "ativo": True,
                "data_criacao": datetime.now().isoformat()
            }
        ]
        
        # Salvar especialidades
        for esp in especialidades_padrao:
            esp["id"] = self._proximo_id_especialidade
            self._proximo_id_especialidade += 1
            self._especialidades.append(esp)
        
        self._escrever_json(self.arquivo_especialidades, self._especialidades)
        
        # Criar profissionais padrão (com referências às especialidades)
        profissionais_padrao = [
            {
                "nome": "Dra. Maria Silva",
                "crp": "CRP 06/123456",
                "especialidades": [1, 2],  # Clínica e TCC
                "horario_inicio": "08:00",
                "horario_fim": "17:00",
                "dias_trabalho": [1, 2, 3, 4, 5],  # Seg-sex
                "ativo": True,
                "data_criacao": datetime.now().isoformat(),
                "observacoes": "Especialista em ansiedade e depressão"
            },
            {
                "nome": "Dr. João Santos",
                "crp": "CRP 06/234567",
                "especialidades": [2, 5],  # TCC e Organizacional
                "horario_inicio": "09:00",
                "horario_fim": "18:00",
                "dias_trabalho": [1, 2, 4, 5],  # Seg, ter, qui, sex
                "ativo": True,
                "data_criacao": datetime.now().isoformat(),
                "observacoes": "Consultoria empresarial"
            },
            {
                "nome": "Psicóloga Ana Costa",
                "crp": "CRP 06/345678",
                "especialidades": [1, 3, 4],  # Clínica, desenvolvimento e familiar
                "horario_inicio": "08:30",
                "horario_fim": "16:30",
                "dias_trabalho": [2, 3, 4, 5],  # Ter-sex
                "ativo": True,
                "data_criacao": datetime.now().isoformat(),
                "observacoes": "Trabalha com crianças e famílias"
            },
            {
                "nome": "Dr. Carlos Mendes",
                "crp": "CRP 06/456789",
                "especialidades": [1, 2],  # Clínica e TCC
                "horario_inicio": "10:00",
                "horario_fim": "18:00",
                "dias_trabalho": [1, 3, 4, 5],  # Seg, qua, qui, sex
                "ativo": True,
                "data_criacao": datetime.now().isoformat(),
                "observacoes": "Especialista em trauma e PTSD"
            },
            {
                "nome": "Psicóloga Fernanda Oliveira",
                "crp": "CRP 06/567890",
                "especialidades": [3, 4, 5],  # Desenvolvimento, familiar e organizacional
                "horario_inicio": "08:00",
                "horario_fim": "17:00",
                "dias_trabalho": [1, 2, 3, 4, 5],  # Seg-sex
                "ativo": True,
                "data_criacao": datetime.now().isoformat(),
                "observacoes": "Trabalha com recursos humanos"
            }
        ]
        
        # Salvar profissionais
        for prof in profissionais_padrao:
            prof["id"] = self._proximo_id_profissional
            self._proximo_id_profissional += 1
            self._profissionais.append(prof)
        
        self._escrever_json(self.arquivo_profissionais, self._profissionais)
    
    # =========================================================================
    # OPERAÇÕES ARQUIVO (I/O)
    # =========================================================================
    
    @staticmethod
    def _ler_json(caminho: Path) -> List[dict]:
        """Lê arquivo JSON de forma segura."""
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    @staticmethod
    def _escrever_json(caminho: Path, dados: List[dict]):
        """Escreve arquivo JSON de forma segura."""
        caminho.parent.mkdir(parents=True, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
    
    def _fazer_backup(self, nome_arquivo: str) -> bool:
        """
        Faz backup de um arquivo antes de modificar.

        Args:
            nome_arquivo: Nome do arquivo a fazer backup

        Returns:
            bool: True se backup foi criado com sucesso, False caso contrário
        """
        # Sistema de backup desativado
        return True
    
    def _limpar_backups_antigos(self, dias: int = 30):
        """
        Remove backups com mais de X dias.
        
        NOTA: Sistema de backup desativado (_fazer_backup retorna True imediatamente).
        Este método é mantido para compatibilidade futura.
        """
        # Sistema de backup está desativado
        # Se reativar no futuro, implementar limpeza aqui
        pass
    
    # =========================================================================
    # AGENDAMENTOS
    # =========================================================================
    
    def carregar_agendamentos(self) -> List[dict]:
        """Retorna lista de agendamentos em cache."""
        return self._agendamentos or []
    
    def salvar_agendamento(self, agendamento: dict):
        """Salva novo agendamento e atualiza índice."""
        self._fazer_backup("agendamentos.json")
        agendamento["id"] = gerar_id_agendamento(self._proximo_id_agendamento)
        self._proximo_id_agendamento += 1
        self._agendamentos.append(agendamento)
        # Atualizar índice
        self._idx_agendamentos[agendamento["id"]] = agendamento
        self._escrever_json(self.arquivo_agendamentos, self._agendamentos)
    
    def atualizar_agendamento(self, id_agendamento: str, atualizacoes: dict):
        """Atualiza um agendamento existente."""
        self._fazer_backup("agendamentos.json")
        for agendamento in self._agendamentos:
            if agendamento["id"] == id_agendamento:
                agendamento.update(atualizacoes)
                agendamento["data_atualizacao"] = datetime.now().isoformat()
                # Atualizar índice
                self._idx_agendamentos[id_agendamento] = agendamento
                break
        self._escrever_json(self.arquivo_agendamentos, self._agendamentos)
    
    def deletar_agendamento_logico(self, id_agendamento: str, motivo: str = ""):
        """Marca agendamento como cancelado (delete lógico)."""
        self._fazer_backup("agendamentos.json")
        for agendamento in self._agendamentos:
            if agendamento["id"] == id_agendamento:
                agendamento["status"] = "cancelado"
                agendamento["cancelado_em"] = datetime.now().isoformat()
                agendamento["motivo_cancelamento"] = motivo
                agendamento["data_atualizacao"] = datetime.now().isoformat()
                # Atualizar índice
                self._idx_agendamentos[id_agendamento] = agendamento
                break
        self._escrever_json(self.arquivo_agendamentos, self._agendamentos)
    
    def obter_agendamento(self, id_agendamento: str) -> Optional[dict]:
        """Obtém um agendamento pelo ID (O(1) com índice)."""
        return self._idx_agendamentos.get(id_agendamento)
    
    # =========================================================================
    # PACIENTES
    # =========================================================================
    
    def carregar_pacientes(self) -> List[dict]:
        """Retorna lista de pacientes."""
        return self._pacientes or []
    
    def salvar_paciente(self, paciente_dict: dict) -> dict:
        """Salva novo paciente e atualiza índice."""
        self._fazer_backup("pacientes.json")
        paciente_dict["id"] = self._proximo_id_paciente
        self._proximo_id_paciente += 1
        self._pacientes.append(paciente_dict)
        # Atualizar índice
        self._idx_pacientes[paciente_dict["id"]] = paciente_dict
        self._escrever_json(self.arquivo_pacientes, self._pacientes)
        return paciente_dict
    
    def obter_paciente_por_id(self, id_paciente: int) -> Optional[dict]:
        """Obtém paciente pelo ID (O(1) com índice)."""
        return self._idx_pacientes.get(id_paciente)
    
    def obter_paciente_por_nome(self, nome: str) -> Optional[dict]:
        """Obtém paciente pelo nome (exato)."""
        for paciente in self._pacientes:
            if paciente["nome"].lower() == nome.lower():
                return paciente
        return None
    
    def atualizar_paciente(self, id_paciente: int, atualizacoes: dict) -> bool:
        """
        Atualiza dados de um paciente.
        
        Returns:
            bool: True se paciente foi atualizado, False se não encontrado
        """
        self._fazer_backup("pacientes.json")
        for paciente in self._pacientes:
            if paciente["id"] == id_paciente:
                paciente.update(atualizacoes)
                # Atualizar índice
                self._idx_pacientes[id_paciente] = paciente
                self._escrever_json(self.arquivo_pacientes, self._pacientes)
                return True
        return False
    
    # =========================================================================
    # PROFISSIONAIS
    # =========================================================================
    
    def carregar_profissionais(self) -> List[dict]:
        """Retorna lista de profissionais."""
        return self._profissionais or []
    
    def salvar_profissional(self, profissional_dict: dict) -> dict:
        """Salva novo profissional e atualiza índice."""
        self._fazer_backup("profissionais.json")
        profissional_dict["id"] = self._proximo_id_profissional
        self._proximo_id_profissional += 1
        self._profissionais.append(profissional_dict)
        # Atualizar índice
        self._idx_profissionais[profissional_dict["id"]] = profissional_dict
        self._escrever_json(self.arquivo_profissionais, self._profissionais)
        return profissional_dict
    
    def obter_profissional(self, id_profissional: int) -> Optional[dict]:
        """Obtém profissional pelo ID (O(1) com índice)."""
        return self._idx_profissionais.get(id_profissional)
    
    # =========================================================================
    # ESPECIALIDADES
    # =========================================================================
    
    def carregar_especialidades(self) -> List[dict]:
        """Retorna lista de especialidades."""
        return self._especialidades or []
    
    def salvar_especialidade(self, especialidade_dict: dict) -> dict:
        """Salva nova especialidade e atualiza índice."""
        self._fazer_backup("especialidades.json")
        especialidade_dict["id"] = self._proximo_id_especialidade
        self._proximo_id_especialidade += 1
        self._especialidades.append(especialidade_dict)
        # Atualizar índice
        self._idx_especialidades[especialidade_dict["id"]] = especialidade_dict
        self._escrever_json(self.arquivo_especialidades, self._especialidades)
        return especialidade_dict
    
    def obter_especialidade(self, id_especialidade: int) -> Optional[dict]:
        """Obtém especialidade pelo ID (O(1) com índice)."""
        return self._idx_especialidades.get(id_especialidade)
    
    # =========================================================================
    # UTILITÁRIOS
    # =========================================================================
    
    def recarregar(self):
        """Recarrega todos os dados do disco e reconstrói índices."""
        self._carregar_dados()
    
    def validar_integridade(self) -> bool:
        """
        Valida integridade dos dados.
        Retorna True se OK, False se houver problemas.
        """
        try:
            # Validar agendamentos
            for agendamento in self._agendamentos:
                assert agendamento.get("id"), "Agendamento sem ID"
                assert agendamento.get("data"), "Agendamento sem data"
                assert agendamento.get("hora"), "Agendamento sem hora"
                assert agendamento.get("status"), "Agendamento sem status"
            
            # Validar pacientes
            for paciente in self._pacientes:
                assert paciente.get("id"), "Paciente sem ID"
                assert paciente.get("nome"), "Paciente sem nome"
            
            # Validar profissionais
            for prof in self._profissionais:
                assert prof.get("id"), "Profissional sem ID"
                assert prof.get("nome"), "Profissional sem nome"
            
            # Validar especialidades
            for esp in self._especialidades:
                assert esp.get("id"), "Especialidade sem ID"
                assert esp.get("nome"), "Especialidade sem nome"
            
            return True
        except AssertionError as e:
            print(f"⚠️ Erro de integridade: {e}")
            return False
    
    def obter_estatisticas(self) -> dict:
        """Retorna estatísticas do banco."""
        return {
            "total_agendamentos": len(self._agendamentos),
            "total_pacientes": len(self._pacientes),
            "total_profissionais": len(self._profissionais),
            "total_especialidades": len(self._especialidades),
        }
