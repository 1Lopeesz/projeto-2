# 🗂️ Estrutura do Projeto - Clínica Psicológica

```
clinica/
│
├── 📄 main.py                    # Ponto de entrada da aplicação
├── 📄 requirements.txt           # Dependências do projeto
├── 📄 README.md                  # Informações gerais
├── 📄 .gitignore                 # Arquivos ignorados pelo git
│
├── 📁 modules/                   # Código fonte principal
│   ├── __init__.py
│   ├── audio_manager.py         # Gerenciamento de áudio (winsound)
│   ├── database.py              # Camada de persistência (JSON)
│   ├── models.py                # Modelos de dados
│   ├── services.py              # Lógica de negócio
│   ├── ui.py                    # Interface com usuário (CLI Rich)
│   └── utils.py                 # Funções utilitárias
│
├── 📁 dados/                     # Dados da aplicação
│   ├── agendamentos.json        # Registros de agendamentos
│   ├── pacientes.json           # Dados dos pacientes
│   ├── profissionais.json       # Dados dos profissionais
│   ├── especialidades.json      # Especialidades disponíveis
│   └── backup/                  # (Desativado) Backups automáticos
│
├── 📁 audio/                     # Arquivos de áudio
│   ├── boot.wav                 # Som de inicialização
│   ├── sucesso.wav              # Som de sucesso
│   ├── erro.wav                 # Som de erro
│   └── menu.wav                 # Som de menu
│
├── 📁 tests/                     # Testes unitários
│   ├── __init__.py
│   ├── test_services.py         # Testes dos services
│   └── test_utils.py            # Testes de utilidades
│
└── 📁 docs/                      # Documentação completa
    ├── INDEX.md                 # 📍 Índice de documentação
    ├── README.md                # Informações do projeto
    ├── ARQUITETURA.md           # Arquitetura do sistema
    ├── BANCO_DADOS.md           # Estrutura de dados
    ├── REQUISITOS.md            # Requisitos funcionais
    ├── GUIA_USUARIO.md          # Manual do usuário
    │
    ├── RELATORIO_ANALISE_CODIGO.md           # 🐛 Análise detalhada
    ├── ANALISE_CONCLUIDA.md                  # 🐛 Sumário da análise
    ├── RESUMO_PROBLEMAS.md                   # 🐛 Problemas encontrados
    │
    ├── CORRECOES_CRITICAS_IMPLEMENTADAS.md   # ✅ Correções aplicadas
    ├── CORRECOES_PRONTAS.md                  # 📋 Fila de correções
    │
    ├── MELHORIAS_ESTRATEGICAS.md             # 🚀 Roadmap de melhorias
    └── CHANGELOG.md                          # 📝 Histórico de mudanças
```

## 📖 Legenda

- **modules/** - Código Python da aplicação
- **dados/** - Banco de dados JSON (persistência)
- **audio/** - Recursos multimídia
- **tests/** - Testes automatizados
- **docs/** - Documentação e relatórios

## 🔍 Arquivos Importantes

### Configuração
- `main.py` - Execute para iniciar a aplicação
- `requirements.txt` - Instale dependências com `pip install -r requirements.txt`
- `.gitignore` - Exclui arquivos desnecessários do versionamento

### Documentação de Referência
- Leia `docs/INDEX.md` para navegar toda documentação
- `docs/README.md` - Visão geral rápida
- `docs/ARQUITETURA.md` - Como o sistema funciona
- `docs/GUIA_USUARIO.md` - Como usar a aplicação

## 📌 Notas

- **Sistema de Backup**: Desativado (retorna sucesso sem criar arquivos)
- **Áudio**: Silencioso (sem prints de status)
- **Cache Python**: Ignorado automaticamente pelo `.gitignore`

---

**Última atualização:** 13/05/2026
