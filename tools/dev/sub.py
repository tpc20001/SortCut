def sub(p, L):
    s = open(p, encoding='utf-8').read()
    for a, b in L:
        n = s.count(a)
        assert n == 1, (p, n, a[:120])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
