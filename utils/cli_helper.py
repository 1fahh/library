from colorama import init, Fore, Style

init(autoreset=True)

class CLIHelper:
    @staticmethod
    def exibir_ajuda():
        """Exibe instruções de uso do sistema com estilo e emojis."""
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "📖 AJUDA - SISTEMA DE GERENCIAMENTO DE BIBLIOTECA 📖".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)
        print(Fore.CYAN + "Comandos disponíveis:" + Style.RESET_ALL)
        print(Fore.WHITE + """
  adicionar <id> "titulo" "autor" <ano> "genero"  - Adiciona um novo livro
  consultar_id <id>                        - Consulta um livro por ID
  consultar_titulo "titulo"                - Consulta livros por título
  atualizar <id> <campo> "valor"           - Atualiza um campo do livro
  remover <id>                             - Remove um livro
  alugar <id> "nome_cliente" [dias]        - Aluga um livro para um cliente
  devolver <id>                            - Devolve um livro
  relatorio                                - Exibe o relatório de livros
  menu                                     - Abre a interface interativa
  ajuda                                    - Mostra esta ajuda
  sair                                     - Encerra o sistema
        """ + Style.RESET_ALL)
        print(Fore.CYAN + "Exemplos:" + Style.RESET_ALL)
        print(Fore.WHITE + """
  adicionar LIV001 "O Pequeno Príncipe" "Antoine de Saint-Exupéry" 1943 "Infantil"
  consultar_id LIV001
  consultar_titulo "Pequeno Príncipe"
  atualizar LIV001 genero "Literatura Infantil"
  alugar LIV001 "João Silva" 7
  devolver LIV001
        """ + Style.RESET_ALL)
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

    @staticmethod
    def exibir_cabecalho():
        """Exibe o cabeçalho do sistema com estilo e emojis."""
        print(Fore.CYAN + "\n" + "═" * 60)
        print(Fore.CYAN + "📚 SISTEMA DE GERENCIAMENTO DE BIBLIOTECA 📚".center(60))
        print(Fore.CYAN + "═" * 60 + Style.RESET_ALL)
        print(Fore.YELLOW + "ℹ️ Digite 'ajuda' para ver os comandos disponíveis." + Style.RESET_ALL)
        print(Fore.YELLOW + "ℹ️ Digite 'menu' para acessar o menu interativo." + Style.RESET_ALL)
        print(Fore.CYAN + "═" * 60 + Style.RESET_ALL)

    @staticmethod
    def processar_comando(comando: str) -> list[str]:
        """Processa o comando dividindo em partes, preservando strings entre aspas."""
        if not comando or not comando.strip():
            return []

        partes = []
        atual = ""
        em_aspas = False

        for char in comando.strip() + " ":  # Adiciona espaço para processar a última parte
            if char == '"' and not em_aspas:
                em_aspas = True
            elif char == '"' and em_aspas:
                em_aspas = False
                if atual:  # Adiciona apenas se atual não estiver vazio
                    partes.append(atual)
                    atual = ""
            elif char == " " and not em_aspas:
                if atual:
                    partes.append(atual)
                    atual = ""
            else:
                atual += char

        # Remove elementos vazios e espaços extras
        partes = [p.strip() for p in partes if p.strip()]
        return partes