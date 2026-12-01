import sys

def main():
    path = r'D:\UY-PPT\photocraft-main\crates\ui-egui\src\i18n\ar.tsv'
    with open(path, 'r', encoding='utf-8') as f:
        lines = [line.strip('\r\n') for line in f]
    
    entries = []
    errors = []
    for n, line in enumerate(lines):
        if not line.strip() or line.startswith('#'):
            continue
        cols = line.split('\t')
        if len(cols) == 3 and cols[1] and cols[2]:
            entries.append((cols[0], cols[1], cols[2]))
        else:
            errors.append((n+1, line))
            
    print(f"Total entries: {len(entries)}")
    print(f"Total error lines: {len(errors)}")
    
    contexts = {}
    for ctx, src, tr in entries:
        contexts[ctx] = contexts.get(ctx, 0) + 1
    print("Context counts:")
    for c, count in sorted(contexts.items(), key=lambda x: -x[1])[:10]:
        print(f"  {repr(c)}: {count}")

if __name__ == '__main__':
    main()
