#!/usr/bin/env python3
"""
Script para arreglar problemas de codificación Unicode en Windows
Reemplaza emojis por texto compatible
"""

def fix_unicode_issues():
    """Arreglar problemas de Unicode en los archivos principales"""
    
    import re
    from pathlib import Path
    
    # Mapeo de emojis a texto
    emoji_replacements = {
        '🚀': '[ROCKET]',
        '📊': '[CHART]', 
        '🎯': '[TARGET]',
        '✅': '[OK]',
        '❌': '[ERROR]',
        '⚠️': '[WARNING]',
        '💡': '[INFO]',
        '🔍': '[SEARCH]',
        '📁': '[FOLDER]',
        '🎉': '[SUCCESS]',
        '🔥': '[FIRE]',
        '⚡': '[LIGHTNING]',
        '🔐': '[LOCK]',
        '🔗': '[LINK]',
        '📈': '[TRENDING_UP]',
        '📉': '[TRENDING_DOWN]',
        '💰': '[MONEY]',
        '🏆': '[TROPHY]',
        '📱': '[MOBILE]',
        '💻': '[COMPUTER]',
        '🌐': '[GLOBE]',
        '🔄': '[REFRESH]',
        '🛑': '[STOP]',
        '▶️': '[PLAY]',
        '⏸️': '[PAUSE]'
    }
    
    # Archivos a procesar
    files_to_fix = [
        'src/dashboard/dashboard_complete.py',
        'run_dashboard_complete.py'
    ]
    
    project_dir = Path(__file__).parent
    
    for file_path in files_to_fix:
        full_path = project_dir / file_path
        
        if not full_path.exists():
            print(f"[WARNING] Archivo no encontrado: {full_path}")
            continue
            
        print(f"[INFO] Procesando: {full_path}")
        
        try:
            # Leer archivo
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Reemplazar emojis
            original_content = content
            for emoji, replacement in emoji_replacements.items():
                content = content.replace(emoji, replacement)
            
            # Guardar si hubo cambios
            if content != original_content:
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[OK] Archivo actualizado: {full_path}")
            else:
                print(f"[INFO] Sin cambios necesarios: {full_path}")
                
        except Exception as e:
            print(f"[ERROR] Error procesando {full_path}: {e}")
    
    print("[SUCCESS] Proceso completado")

if __name__ == "__main__":
    print("[INIT] Arreglando problemas de codificación Unicode...")
    print("=" * 60)
    fix_unicode_issues()
    print("=" * 60)
    print("[DONE] Ahora puedes ejecutar el dashboard sin errores de codificación")