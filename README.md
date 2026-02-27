# Audio Duplicate Scanner 🔍🎵

Um script Python simples, rápido e seguro para encontrar e gerenciar arquivos de áudio duplicados no Windows.

## 🚀 Como funciona
O script varre a pasta selecionada (e todas as subpastas) em busca de arquivos de áudio válidos (`.mp3`, `.wav`, `.flac`, `.m4a`). Para garantir 100% de precisão, ele não olha para o nome do arquivo, mas sim para o seu conteúdo real, validando o **Hash SHA-256**.

Para não estourar a memória RAM do computador ao ler áudios longos e pesados, a leitura é feita em blocos pequenos (Chunks).

## 🛠️ Tecnologias
Construído inteiramente com bibliotecas **nativas** do Python, garantindo que você não precise instalar nada pelo PIP:
- `os` / `shutil` (Manipulação do sistema e arquivos)
- `hashlib` (Cálculo de validação SHA-256)
- `tkinter` (Janela de seleção de pasta nativa)

## 💻 Como usar

1. Ter o **Python 3** instalado na sua máquina.
2. Clone este repositório ou baixe o script `remove_duplicates.py`.
3. Abra o terminal na pasta do script e execute:
   ```bash
   python remove_duplicates.py
   ```
4. Uma janela do Windows abrirá para você escolher em qual pasta deseja iniciar a varredura.
5. O script vasculhará e exibirá o progresso em tempo real no terminal.

## 🛡️ Ações Interativas e Seguras
Ao concluir o escaner e encontrar duplicações exatas, um relatório em `.txt` será documentado automaticamente na pasta base, informando o caminho absoluto do arquivo a ser MATIDO e o caminho das CÓPIAS.

Nenhum arquivo é alterado automaticamente! O script perguntará o que você deseja fazer através de 3 opções:
1. **Quarentena (Recomendado):** Move as cópias para uma pasta padrão chamada `Quarentena_Audio` construída dentro de sua pasta original.
2. **Deleção Direta:** Remove os arquivos sobressalentes definitivamente.
3. **Ignorar:** Finaliza o script mantendo tudo como está (por precaução).
