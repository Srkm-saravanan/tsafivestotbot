import os
import sys

def check_imports(root_dir):
    found_any = False
    for root, dirs, files in os.walk(root_dir):
        if 'venv' in root or '__pycache__' in root:
            continue
        for file in files:
            if file.endswith('.py'):
                found_any = True
                path = os.path.join(root, file)
                print(f"Checking {path}...")
                with open(path, 'r') as f:
                    content = f.read()
                try:
                    compile(content, file, 'exec')
                except Exception as e:
                    print(f"Error in {path}: {e}")
    if not found_any:
        print("No python files found!")

if __name__ == "__main__":
    check_imports('.')
