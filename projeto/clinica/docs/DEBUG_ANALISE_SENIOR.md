# 🔍 RELATÓRIO DE DEPURAÇÃO DETALHADO - ANÁLISE SENIOR

**Data:** 13/05/2026  
**Analisador:** Programador Senior  
**Status:** ⚠️ Crítico | ⚙️ Otimização | 💡 Sugestão

---

## 🚨 PROBLEMAS CRÍTICOS

### 1️⃣ **Database - Iteração Linear Ineficiente**
**Arquivo:** `database.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO  
**Localização:** Múltiplos métodos de busca

```python
def obter_agendamento(self, id_agendamento: str):
    for agendamento in self._agendamentos:  # ← O(n) sempre
        if agendamento["id"] == id_agendamento:
            return agendamento
    return None
```

**Problema:** 
- `obter_agendamento()`, `obter_paciente_por_id()`, `obter_profissional()`, `obter_especialidade()` todas fazem busca linear
- Com 1000+ registros, vai fica lento
- Sem índices em cache

**Impacto:** Alto - chamada frequente em cada operação  
**Solução:** Cache com dicts `{id: objeto}` para O(1)

---

### 2️⃣ **Método _limpar_backups_antigos() Órfão**
**Arquivo:** `database.py`  
**Severidade:** 🚨 CRÍTICO  
**Localização:** Linhas 283-292

```python
def _limpar_backups_antigos(self, dias: int = 30):
    """Remove backups com mais de X dias."""
    if not self.backup_dir.exists():
        return
    
    limiar = datetime.now().timestamp() - (dias * 86400)
    
    for arquivo in self.backup_dir.rglob("*.json"):
        if arquivo.stat().st_mtime < limiar:
            arquivo.unlink()  # ← Vai falhar se diretório não existe!
```

**Problema:**
- Sistema de backup está desativado (`_fazer_backup()` retorna True vazio)
- Mas `backup_dir` é criado na inicialização
- Método órfão nunca é chamado, pode gerar erros silenciosos

**Impacto:** Médio - Código morto, potencial vazamento de recursos  
**Solução:** Remover método ou refatorar completamente

---

### 3️⃣ **Sem Tratamento de Erro em Atualizar Paciente**
**Arquivo:** `database.py`  
**Severidade:** ⚠️ CRÍTICO  
**Localização:** `atualizar_paciente()` linha ~350

```python
def atualizar_paciente(self, id_paciente: int, atualizacoes: dict):
    for paciente in self._pacientes:
        if paciente["id"] == id_paciente:
            paciente.update(atualizacoes)
            break
    self._escrever_json(self.arquivo_pacientes, self._pacientes)
```

**Problema:**
- Se paciente NÃO existir, silenciosamente não faz nada
- Nenhuma validação ou retorno de status
- `break` é ótimo, mas sem feedback do sucesso

**Impacto:** Médio - Bugs silenciosos  
**Solução:** Retornar bool ou lançar exception

---

### 4️⃣ **Contadores de ID com Risco de Duplicata**
**Arquivo:** `database.py`  
**Severidade:** ⚠️ CRÍTICO  
**Localização:** `_atualizar_contadores()` linhas ~92-128

```python
def _atualizar_contadores(self):
    if self._agendamentos:
        ids_existentes = [
            int(a["id"].split("-")[-1]) for a in self._agendamentos
            if "id" in a
        ]
        self._proximo_id_agendamento = max(ids_existentes) + 1 if ids_existentes else 1
```

**Problema:**
- Se JSON está corrompido ou ID mal formatado, o split() pode falhar
- `max([])` com lista vazia → ValueError não tratado
- IDs de tipo misto (int vs string) podem causar comparação errada

**Impacto:** Alto - Potencial perda de dados  
**Solução:** Try/except e validação de formato

---

### 5️⃣ **Race Condition em Múltiplos Acessos**
**Arquivo:** `database.py`  
**Severidade:** ⚠️ CRÍTICO  
**Problema Global:** Sistema é single-threaded em produção?

```python
# Thread 1: Lê self._agendamentos
agendamentos = self.db.carregar_agendamentos()

# Thread 2: Modifica self._agendamentos
self.db.salvar_agendamento(...)

# Thread 1: Continua com dados stale
```

**Impacto:** Médio/Alto em ambiente multi-thread  
**Solução:** Mutex ou flag de dirty

---

## ⚙️ PROBLEMAS DE OTIMIZAÇÃO

### 6️⃣ **Recarregar Dados Inteiros ao Salvar Um**
**Arquivo:** `database.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
def salvar_agendamento(self, agendamento: dict):
    self._fazer_backup("agendamentos.json")  # Desativado
    agendamento["id"] = gerar_id_agendamento(self._proximo_id_agendamento)
    self._proximo_id_agendamento += 1
    self._agendamentos.append(agendamento)
    self._escrever_json(self.arquivo_agendamentos, self._agendamentos)  # ← Escreve TUDO
```

**Problema:**
- Cada save() escreve JSON inteiro no disco
- Com 10k+ registros, vai ficar lento
- Sem batching de escritas

**Impacto:** Médio - Performance em escala  
**Solução:** Write-ahead logging ou batch updates

---

### 7️⃣ **Carregamento Duplo de Dados**
**Arquivo:** `database.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
def __init__(self, ...):
    self._inicializar_arquivos()  # Lê JSON
    self._carregar_dados()        # Lê JSON NOVAMENTE
```

**Problema:**
- Se arquivo não existe, cria vazio
- Depois tenta carregar o mesmo arquivo novamente
- Duas operações I/O desnecessárias

**Impacto:** Baixo/Médio - Inicialização lenta  
**Solução:** Unified initialization

---

### 8️⃣ **Pré-população com DADOS HARDCODED**
**Arquivo:** `database.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
def _pré_popular_dados_iniciais(self):
    # ~100 linhas de especialidades e profissionais hardcoded
    especialidades_padrao = [
        {"nome": "Psicologia Clínica", ...},
        {"nome": "Psicologia Cognitivo-Comportamental", ...},
        # ... mais 3 hardcoded
    ]
```

**Problema:**
- Dados iniciais hardcoded (não configurável)
- Se clicar 2x, insere duplicatas (não faz check de duplicata)
- Sem suporte a multi-idioma

**Impacto:** Baixo - Funcional mas rígido  
**Solução:** JSON de seed externo ou banco de dados

---

## 💡 PROBLEMAS DE INTEGRIDADE

### 9️⃣ **Validar Integridade com Assertions**
**Arquivo:** `database.py`  
**Severidade:** 💡 SUGESTÃO

```python
def validar_integridade(self) -> bool:
    try:
        for agendamento in self._agendamentos:
            assert agendamento.get("id"), "Agendamento sem ID"  # ← Assertions em produção?
            assert agendamento.get("data"), "Agendamento sem data"
    except AssertionError as e:
        print(f"⚠️ Erro de integridade: {e}")
        return False
```

**Problema:**
- Usar `assert` é anti-pattern para validação (pode ser removido com `-O`)
- Deve usar `if` + `raise ValueError`
- Mensagens de erro vão para stderr

**Impacto:** Baixo/Médio - Segurança em produção  
**Solução:** Substituir por ValueError/ValidationError

---

### 🔟 **Sem Validação de Tipo**
**Arquivo:** `models.py`  
**Severidade:** 💡 SUGESTÃO

```python
@dataclass
class Agendamento:
    id: str  # Qualquer string!
    data: str  # Qualquer string!
    hora: str  # Qualquer string!
```

**Problema:**
- Dataclasses sem validação de campo
- `id: str` pode ser "INVALID", "xyz", etc
- Sem método `__post_init__()` para validar

**Impacto:** Médio - Bugs silenciosos  
**Solução:** Implementar `__post_init__()` com validação

---

## 🔐 PROBLEMAS DE SEGURANÇA

### 1️⃣1️⃣ **Sem Sanitização de Email/Telefone em Salvar**
**Arquivo:** `services.py`  
**Severidade:** ⚠️ CRÍTICO

```python
def criar_agendamento(...):
    # Valida email/telefone
    if not email_valido(email):
        return False, "❌ Email inválido", None
    
    # Mas depois salva SEM SANITIZAR
    paciente = self.db.salvar_paciente({
        ...
        "email": email,  # ← String bruta!
        "telefone": telefone,  # ← String bruta!
    })
```

**Problema:**
- Email/telefone são validados mas não sanitizados
- Pode conter caracteres especiais que quebram JSON
- Sem limpar espaços extras

**Impacto:** Médio - Corrupção de dados  
**Solução:** Sanitizar antes de salvar

---

### 1️⃣2️⃣ **Injeção via Nomes**
**Arquivo:** `services.py`  
**Severidade:** 💡 SUGESTÃO

```python
def criar_agendamento(..., paciente_nome: str, ...):
    if not nome_valido(paciente_nome):
        return False, "❌ Nome inválido", None
    
    # Salva nome bruto (pode conter JSON injection em memória)
    paciente = self.db.salvar_paciente({
        "nome": paciente_nome,  # ← String bruta
    })
```

**Problema:**
- Nome pode conter caracteres Unicode/especiais
- Sem proteção contra notas com `"` ou `\n`
- JSON dump é seguro, mas comentários não

**Impacto:** Baixo - Mais prevenção  
**Solução:** Trim e verificar caracteres de controle

---

## 🐛 CODE SMELLS

### 1️⃣3️⃣ **Imports Não Usados**
**Arquivo:** `database.py`  
**Severidade:** 💡 SUGESTÃO

```python
import shutil  # ← Removido em backup desativado, mas era importado
```

**Status:** ✅ JÁ CORRIGIDO

---

### 1️⃣4️⃣ **Duplicação de Lógica em Services**
**Arquivo:** `services.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
# Em criar_agendamento()
if not hora_no_horario(hora, "08:00", "18:00"):
    return False, "❌ Horário fora...", None

# Em reagendar_agendamento()
if not hora_no_horario(nova_hora, "08:00", "18:00"):
    return False, "❌ Horário fora...", None
```

**Problema:**
- Mesmo padrão de validação repetido
- Constante "08:00-18:00" hardcoded em 5+ lugares
- Difícil manutenção se mudar horário

**Impacto:** Médio - Manutenibilidade  
**Solução:** Extrair para constante `HORARIO_FUNCIONAMENTO = ("08:00", "18:00")`

---

### 1️⃣5️⃣ **Verificação de Conflito com Código Duplicado**
**Arquivo:** `services.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
def _verificar_conflito(self, ...):
    # 15 linhas de código

def _verificar_conflito_excludente(self, ...):
    # 90% igual ao anterior
    # Só diferença é "if agendamento["id"] == id_agendamento_excludir: continue"
```

**Problema:**
- DRY violation
- Manutenção difícil
- 30 linhas que poderiam ser 15

**Impacto:** Médio - Manutenibilidade  
**Solução:** Refatorar em um único método com parâmetro opcional

---

### 1️⃣6️⃣ **Magic Numbers**
**Arquivo:** `utils.py` e `services.py`  
**Severidade:** 💡 SUGESTÃO

```python
# Em utils.py
def data_futura(data_str: str) -> bool:
    return data_obj > date.today()  # ← Sempre > (nunca >=)

# Em services.py
intervalo_min: int = 60  # ← Sempre 60 minutos por consulta
dias: int = 30  # ← Sempre 30 dias de retenção backup
```

**Problema:**
- Constantes hardcoded sem definição clara
- Sem documentação de porquê
- Difícil testar diferentes cenários

**Impacto:** Baixo/Médio - Testabilidade  
**Solução:** Extrair para constantes globais

---

### 1️⃣7️⃣ **Enums de Status em String**
**Arquivo:** `services.py`, `models.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
"status": "confirmado" | "concluido" | "cancelado"  # ← Strings soltas
```

**Problema:**
- Typos: "confirmado" vs "confirmado"
- Sem validação
- Sem type-checking

**Impacto:** Médio - Bugs silenciosos  
**Solução:** Usar Enum

```python
from enum import Enum

class StatusAgendamento(Enum):
    CONFIRMADO = "confirmado"
    CONCLUIDO = "concluido"
    CANCELADO = "cancelado"
```

---

## 📊 PROBLEMAS DE LOGGING/DEBUGGING

### 1️⃣8️⃣ **Sem Logging Estruturado**
**Arquivo:** Todos  
**Severidade:** 💡 SUGESTÃO

```python
# Atualmente: prints diretos
print(f"⚠️ Erro de integridade: {e}")

# Sem contexto, sem timestamp, sem nível
```

**Problema:**
- Sem módulo `logging`
- Sem níveis DEBUG/INFO/WARNING/ERROR
- Sem output estruturado
- Impossível desabilitar logs

**Impacto:** Baixo - Debugging  
**Solução:** Adicionar módulo `logging`

---

### 1️⃣9️⃣ **Exceções Genéricas**
**Arquivo:** `database.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
except (OSError, PermissionError) as err:
    # Mas _fazer_backup está desativado agora
    # Então esse código nunca roda
```

**Problema:**
- Tratamento de exceção em código morto
- Sem contexto de qual operação falhou
- Sem retry logic

**Impacto:** Baixo/Médio - Resilência  
**Solução:** Limpeza e melhor estrutura

---

## 🎯 PROBLEMAS DE DESIGN

### 2️⃣0️⃣ **Mixing Business Logic com UI**
**Arquivo:** `main.py`  
**Severidade:** 💡 SUGESTÃO

```python
# main.py chama diretamente:
exibir_sucesso("✅ Agendamento confirmado!")  # ← UI aqui
audio_manager.reproduzir("sucesso")  # ← Audio aqui
```

**Problema:**
- Service retorna tupla `(bool, str, dict)`
- Mensagens de UI misturadas com lógica
- Difícil testar services sem UI

**Impacto:** Baixo/Médio - Testabilidade  
**Solução:** Services retornam dados puros, main.py formata exibição

---

### 2️⃣1️⃣ **Agendamento com Dados Redundantes**
**Arquivo:** `models.py`  
**Severidade:** ⚙️ OTIMIZAÇÃO

```python
@dataclass
class Agendamento:
    paciente: dict  # {id, nome}
    profissional: dict  # {id, nome}
    especialidade: dict  # {id, nome}
```

**Problema:**
- Armazena nome também
- Mas nome pode mudar, deixando agendamento desatualizado
- Duplicação de dados

**Impacto:** Médio - Integridade referencial  
**Solução:** Armazenar apenas IDs, resolver nomes quando exibir

---

## ✅ QUALIDADES POSITIVAS

1. ✅ **Padrão de Services bem implementado** - Separação clara
2. ✅ **Validações robustas em entrada** - Muitos checks no criar_agendamento
3. ✅ **Repository Pattern corretamente usado**
4. ✅ **UI com Rich bem estruturada**
5. ✅ **Doctests completos em utils.py**
6. ✅ **Type hints espalhados pelo código**
7. ✅ **Cache em memória funcional**
8. ✅ **Audio integrado de forma limpa** (apesar de prints removidos)

---

## 📋 RESUMO - PRIORIDADES

### 🔴 CRÍTICO (Consertar AGORA):
1. Iteração linear → Cache com índices (Problema #1)
2. Método _limpar_backups órfão (Problema #2)
3. atualizar_paciente sem feedback (Problema #3)
4. Contadores ID com risco (Problema #4)

### 🟠 IMPORTANTE (Próximos PR):
5. Race conditions (Problema #5)
6. Performance em escala (Problemas #6, #7)
7. Code duplication (Problemas #15, #14)
8. Status como Enum (Problema #17)

### 🟡 SUGESTÃO (Refatorar):
9. Validação com Assertions (Problema #9)
10. Dataclasses sem validação (Problema #10)
11. Logging estruturado (Problema #18)
12. Separação UI/Business Logic (Problema #20)

---

## ❓ PRÓXIMAS ETAPAS

Como programador senior, **preciso de suas instruções:**

1. **Quer que eu implemente todos os críticos?** (1-4)
2. **Quer focar em performance?** (6-7)
3. **Quer refatoração estrutural?** (14-15)
4. **Quer adicionar testes unitários primeiro?**
5. **Qual é a prioridade business?** (escala, estabilidade, manutenibilidade)

**AGUARDANDO SUAS INSTRUÇÕES ANTES DE QUALQUER ALTERAÇÃO** ✋

---

**Documentação criada:** `docs/DEBUG_ANALISE_SENIOR.md`
