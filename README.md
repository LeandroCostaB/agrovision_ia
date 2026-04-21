# AgroVision AI 🌾👁️

Sistema de monitoramento inteligente para o agronegócio que combina Visão Computacional em tempo real com análise contextual via IA Generativa local.

## 🚀 Funcionalidades
- **Detecção em Tempo Real**: Identificação de pessoas, veículos e animais utilizando YOLOv8.
- **Análise Contextual**: Integração com Ollama (Llama 3) para triagem de eventos e recomendações operacionais.
- **Dashboard Interativo**: Interface web moderna com stream MJPEG e chat interativo com o agente de IA.
- **Persistência de Eventos**: Registro automático de detecções em banco de dados SQLite com captura de evidências.

## 🏗️ Arquitetura
O projeto segue uma estrutura modular:
- `/services`: Lógica de detecção, repositório de eventos e clientes de IA.
- `/static`: Assets da interface e capturas de tela das detecções.
- `/templates`: Interface web em HTML/Jinja2.

## 🛠️ Pré-requisitos
- Python 3.10 ou superior.
- [Ollama](https://ollama.com/) instalado e rodando localmente.
- Modelo Llama 3 baixado (`ollama pull llama3`).

## ⚙️ Instalação e Setup

1. **Clonar o repositório**:
   ```bash
   git clone https://github.com/seu-usuario/agrovision.git
   cd agrovision
   ```

2. **Ambiente Virtual**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # No Windows: venv\Scripts\activate
   ```

3. **Dependências**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configuração**:
   ```bash
   cp .env.example .env
   # Edite o .env se precisar alterar a fonte da câmera (CAMERA_SOURCE)
   ```

## 🚦 Execução

1. **Inicie o Backend**:
   ```bash
   uvicorn app:app --reload
   ```

2. **Acesse a Interface**:
   Abra o navegador em `http://127.0.0.1:8000`.

## ⚠️ Segurança e Ética
- O sistema é projetado para monitoramento operacional e segurança patrimonial.
- Não deve ser utilizado para identificação biométrica ou invasão de privacidade sem consentimento.
- Dados sensíveis e capturas são ignorados pelo controle de versão conforme definido no `.gitignore`.

---
Desenvolvido para transformar o monitoramento rural com inteligência artificial acessível.
