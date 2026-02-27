import os
import hashlib
import shutil
import tkinter as tk
from tkinter import filedialog
from collections import defaultdict
import datetime

def get_dir_path():
    print("Por favor, selecione a pasta raiz na janela que irá abrir...")
    root = tk.Tk()
    root.withdraw()
    
    root.wm_attributes('-topmost', 1)
    
    folder_path = filedialog.askdirectory(title="Selecione a pasta raiz para buscar duplicatas de áudio")
    root.destroy()
    return folder_path

def hash_file(filepath, chunk_size=8192):
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception as e:
        print(f"\n[Erro] Não foi possível ler o arquivo '{filepath}': {e}")
        return None

def find_audio_duplicates(directory):
    audio_extensions = {'.mp3', '.wav', '.flac', '.m4a'}
    hash_map = defaultdict(list)
    
    print(f"\nIniciando escaneamento em: '{directory}'")
    print("Processando...\n")
    
    total_files_scanned = 0
    
    for root, _, files in os.walk(directory):
        term_width = shutil.get_terminal_size((80, 20)).columns - 20
        short_root = root if len(root) < term_width else "..." + root[-(term_width):]
        print(f"Lendo pasta: {short_root:<{term_width}}", end='\r', flush=True)
        
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            if ext in audio_extensions:
                filepath = os.path.join(root, filename)
                
                file_hash = hash_file(filepath)
                if file_hash:
                    hash_map[file_hash].append(filepath)
                    total_files_scanned += 1
    
    print("\n\nEscaneamento concluído!")
    print(f"Total de arquivos de áudio válidos processados: {total_files_scanned}")
    print("Analisando resultados...")
    
    duplicates = {h: paths for h, paths in hash_map.items() if len(paths) > 1}
    return duplicates

def get_unique_quarantine_path(quarantine_dir, filename):
    dest_path = os.path.join(quarantine_dir, filename)
    counter = 1
    while os.path.exists(dest_path):
        name, ext = os.path.splitext(filename)
        dest_path = os.path.join(quarantine_dir, f"{name}_{counter}{ext}")
        counter += 1
    return dest_path

def handle_duplicates(duplicates, base_dir):
    if not duplicates:
        print("\nSucesso! Nenhuma duplicata exata foi encontrada na pasta selecionada.")
        return

    total_copies = sum(len(paths) - 1 for paths in duplicates.values())
    
    print(f"\nEncontrados {len(duplicates)} grupos com arquivos idênticos.")
    print(f"Total de {total_copies} arquivos que são cópias sobressalentes.\n")
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = f"relatorio_duplicatas_{timestamp}.txt"
    report_path = os.path.join(base_dir, report_filename)
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("====================================================\n")
        f.write("       RELATÓRIO DE ÁUDIOS DUPLICADOS (SHA-256)\n")
        f.write("====================================================\n")
        f.write(f"Data/Hora: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
        f.write(f"Diretório Raiz Analisado: {base_dir}\n")
        f.write("----------------------------------------------------\n\n")
        
        for i, (file_hash, paths) in enumerate(duplicates.items(), 1):
            f.write(f"GRUPO {i} | Hash: {file_hash[:8]}...\n")
            print(f"--- GRUPO {i} ---")
            for idx, path in enumerate(paths):
                label = "(MANTER)" if idx == 0 else "(CÓPIA) "
                f.write(f"  {label} {path}\n")
                print(f" {label} {path}")
            f.write("\n")
            print()
            
    print(f"✔ Um relatório completo mapeando as duplicatas foi salvo em:")
    print(f"  -> {report_path}\n")
    
    while True:
        print("="*50)
        print(" O que deseja fazer com as duplicatas agora?")
        print(" (O 1º arquivo de cada grupo sempre será MANTIDO)")
        print("="*50)
        print(" 1. Mover as cópias para a pasta padrão 'Quarentena_Audio'")
        print(" 2. APAGAR as cópias permanentemente do computador")
        print(" 3. Não fazer nada por enquanto (Sair do script)")
        print("="*50)
        
        choice = input("\nEscolha uma opção digitando 1, 2 ou 3: ").strip()
        
        if choice == '1':
            quarantine_dir = os.path.join(base_dir, "Quarentena_Audio")
            os.makedirs(quarantine_dir, exist_ok=True)
            
            moved_count = 0
            errors_count = 0
            
            for file_hash, paths in duplicates.items():
                for path_to_move in paths[1:]:
                    try:
                        filename = os.path.basename(path_to_move)
                        dest_path = get_unique_quarantine_path(quarantine_dir, filename)
                            
                        shutil.move(path_to_move, dest_path)
                        moved_count += 1
                    except Exception as e:
                        print(f"[Erro] Falha ao mover arquivo '{path_to_move}': {e}")
                        errors_count += 1
                        
            print(f"\n✔ Ação Concluída!")
            print(f"  - {moved_count} arquivos movidos para a pasta: {quarantine_dir}")
            if errors_count > 0:
                print(f"  - {errors_count} arquivos falharam na movimentação.")
            break
            
        elif choice == '2':
            print("\nATENÇÃO: A exclusão permanente não envia os arquivos para a lixeira do Windows.")
            confirm = input("Tem CERTEZA ABSOLUTA que deseja DELETAR? (Digite 'S' para confirmar ou qualquer outra tecla para cancelar): ").strip().upper()
            
            if confirm == 'S':
                deleted_count = 0
                errors_count = 0
                for file_hash, paths in duplicates.items():
                    for path_to_del in paths[1:]:
                        try:
                            os.remove(path_to_del)
                            deleted_count += 1
                        except Exception as e:
                            print(f"[Erro] Falha ao deletar o arquivo '{path_to_del}': {e}")
                            errors_count += 1
                            
                print(f"\n✔ Ação Concluída!")
                print(f"  - {deleted_count} arquivos foram APAGADOS com sucesso.")
                if errors_count > 0:
                    print(f"  - {errors_count} arquivos falharam na deleção.")
                break
            else:
                print("\nDeleção cancelada. Voltando ao menu...\n")
                
        elif choice == '3':
            print("\nNenhuma ação de movimentação ou deleção foi realizada.")
            print("Você ainda pode consultar o relatório salvo. Encerrando o script...")
            break
            
        else:
            print("\n[!] Opção Inválida. Por favor, digite apenas 1, 2 ou 3.")

if __name__ == "__main__":
    print("="*60)
    print("      LOCALIZADOR DE ÁUDIOS DUPLICADOS (SHA-256)")
    print("="*60)
    
    target_dir = get_dir_path()
    
    if target_dir:
        dups = find_audio_duplicates(target_dir)
        handle_duplicates(dups, target_dir)
        
        print("\nFinalizado. Pressione ENTER para sair.")
        input()
    else:
        print("\nNenhum diretório selecionado. O script será encerrado.")
