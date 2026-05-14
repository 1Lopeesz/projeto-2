# 📊 Informações do Projeto - Clínica Psicológica

## ℹ️ Visão Geral

Sistema gerenciador de agendamentos para clínica psicológica, desenvolvido em Python com interface CLI usando Rich.

## 🎯 Status Atual

✅ **Projeto Organizado e Limpo** (13/05/2026)

### Últimas Otimizações
- ✅ Sistema de print de áudio removido
- ✅ Sistema de backup desativado  
- ✅ Arquivos desnecessários removidos
- ✅ Estrutura reorganizada
- ✅ Documentação centralizada

## 📁 Estrutura

```
clinica/
├── main.py                 # Iniciar aqui
├── requirements.txt        # Dependências
├── .gitignore             # Git ignore
├── modules/               # Código Python
├── dados/                 # Banco JSON
├── audio/                 # Áudio (winsound)
├── tests/                 # Testes unitários
└── docs/                  # Documentação completa
```

## 🚀 Como Usar

### Instalação
```bash
pip install -r requirements.txt
```

### Executar
```bash
python main.py
```

## 📚 Documentação

Acesse `docs/INDEX.md` para navegação completa de:
- 📖 Guias e manuais
- 🐛 Relatórios de problemas
- ✅ Correções implementadas  
- 🚀 Melhorias futuras

## 📋 Funcionalidades

- ✅ Gerenciamento de pacientes
- ✅ Gerenciamento de profissionais
- ✅ Agendamento de consultas
- ✅ Gestão de especialidades
- ✅ Geração de relatórios
- ✅ Interface amigável (CLI Rich)
- ✅ Áudio feedback (winsound)

## 🔧 Tecnologias

- **Python 3.8+**
- **Rich** (Interface CLI)
- **JSON** (Persistência)
- **winsound** (Áudio - Windows)

## 📝 Notas Importantes

### Sistema de Áudio
- Silencioso (sem prints de status)
- Usa `winsound.Beep()` nativo
- Sons definidos: boot, menu, sucesso, erro

### Banco de Dados
- Persistência em JSON
- **Backup automático: DESATIVADO**
- Dados mantidos em `dados/`

### Limpeza do Projeto
Removidos:
- Arquivos de teste desnecessários
- Versões antigas de módulos
- Cache Python (`__pycache__/`)
- Documentação redundante

## 🎓 Referências

- `docs/ARQUITETURA.md` - Como funciona
- `docs/BANCO_DADOS.md` - Estrutura de dados
- `docs/GUIA_USUARIO.md` - Manual do usuário
- `docs/ESTRUTURA.md` - Mapa do projeto

---

**Mantido em:** 13/05/2026
**Versão:** Organizada e Otimizada
