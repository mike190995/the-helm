
import sys

def read_safe(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            # Print only ASCII to be super safe
            clean_line = "".join([c if ord(c) < 128 else '?' for c in line])
            sys.stdout.write(clean_line)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        read_safe(sys.argv[1])
