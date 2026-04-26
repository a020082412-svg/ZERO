with open('main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

fixed = []
inside_class = False
for line in lines:
    stripped = line.lstrip()
    if stripped.startswith('class ZeroWindow:'):
        inside_class = True
        fixed.append(line)
    elif inside_class and stripped.startswith('def __init__'):
        fixed.append('    ' + stripped)
    elif inside_class and stripped.startswith('self.'):
        fixed.append('        ' + stripped)
    else:
        fixed.append(line)

with open('main.py', 'w', encoding='utf-8') as f:
    f.writelines(fixed)

print('Listo')