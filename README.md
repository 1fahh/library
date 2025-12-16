# Sistema de Gerenciamento de Biblioteca

Sistema CLI para gerenciamento de acervo bibliotecário. Controle livros, empréstimos e devoluções com interface interativa.

## Pré-requisitos

- Python 3.12+
- Docker e Docker Compose

## Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/1fahh/umc-library.git
cd umc-library
```

### 2. Crie o ambiente virtual

```bash
python3.12 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Suba o banco de dados

```bash
docker-compose up -d
```

### 5. Execute a aplicação

```bash
python main.py
```

## Uso do Sistema

### Modo Interativo

```bash
📝 Digite um comando: menu
```

### Modo Comando

**Adicionar livro:**

```bash
adicionar L001 "Dom Casmurro" "Machado de Assis" 1899 Romance
```

**Consultar por ID:**

```bash
consultar_id L001
```

**Consultar por título:**

```bash
consultar_titulo "Dom Casmurro"
```

**Atualizar livro:**

```bash
atualizar L001 titulo "Dom Casmurro - Edição Especial"
```

Campos disponíveis: `titulo`, `autor`, `ano_publicacao`, `genero`

**Remover livro:**

```bash
remover L001
```

**Alugar livro:**

```bash
alugar L001 "João Silva" 14
```

Parâmetros: `<id_livro> <nome_cliente> <dias_emprestimo>`

**Devolver livro:**

```bash
devolver L001
```

**Ver relatório:**

```bash
relatorio
```

**Ver ajuda:**

```bash
ajuda
```

## Configuração

Edite as credenciais em `docker-compose.yml`:

```yaml
environment:
  MYSQL_DATABASE: umc-library
  MYSQL_USER: library
  MYSQL_PASSWORD: "123"
```

E em `main.py`:

```python
db_connection = DatabaseConnection(
    host="localhost",
    port=3306,
    user="library",
    password="123",
    database="umc-library",
)
```
