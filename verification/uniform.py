"""Generate a portable SMT-LIB query. Run: python uniform.py > cutoff.smt2
Then: z3 cutoff.smt2. Expected: unsat."""
def query():
    lines = ['(set-logic QF_LIA)']
    def declare(name, sort='Int'):
        lines.append(f'(declare-const {name} {sort})')
    def define(name, expr, args='', sort='Int'):
        lines.append(f'(define-fun {name} ({args}) {sort} {expr})')
    for name in ('k','r','g','j','origin'): declare(name)
    for name in ('b0','b1','b2','cutleft'): declare(name,'Bool')
    define('d','(- k r)')
    define('K','(- k 1)')
    define('R','(ite cutleft r (- r 1))')
    define('c','(ite cutleft 5 (+ d 5))')
    def assertion(expr): lines.append(f'(assert {expr})')
    assertion('(and (>= k 3) (<= 0 r) (<= r k) (<= 1 g) (<= g 2))')
    assertion('(ite cutleft (> d 12) (> r 12))')
    assertion('(and (<= 0 origin) (<= origin 3) (<= 0 j) (<= j k))')
    # A has k columns. B has k+g columns. True denotes B.
    define('len','(+ n (ite b g 0))','(n Int) (b Bool)')
    define('off','(ite (= origin 0) 0 (ite (= origin 1) n (ite (= origin 2) t (+ n 1))))','(n Int) (t Int)')
    assertion('(< (off k r) (len k b0))')
    # 0,1,2,3 denote 00,01,10,11.
    define('column','(ite b (ite (= i (- (len n b) 1)) 2 (ite (= i (- (len n b) 2)) 3 1)) (ite (= i 0) 0 (ite (>= i (- n 2)) 3 2)))','(n Int) (b Bool) (i Int)')
    args='(n Int) (t Int) (z Int)'
    define('u','(+ (off n t) z)',args)
    define('v','(- (u n t z) (len n b0))',args)
    define('w','(- (v n t z) (len n b1))',args)
    define('block','(ite (< (v n t z) 0) b0 (ite (< (w n t z) 0) b1 b2))',args,'Bool')
    define('pos','(ite (< (v n t z) 0) (u n t z) (ite (< (w n t z) 0) (v n t z) (w n t z)))',args)
    define('col','(column n (block n t z) (pos n t z))',args)
    bad=['(>= (off K R) (len K b0))','(>= (w k r j) (len k b2))',
         '(and (distinct j c) (distinct (col k r j) (col K R (ite (< j c) j (- j 1)))))',
         '(or (< (col k r c) 1) (> (col k r c) 2) (distinct (col k r c) (col k r (- c 1))) (distinct (col k r c) (col k r (+ c 1))))',
         '(distinct (block k r k) (block K R K))']
    for old,new in [('0','0'),('k','K'),('(+ k 1)','(+ K 1)'),('r','R'),('(- r 1)','(- R 1)'),('(- r 2)','(- R 2)')]:
        # Only valid target offsets enter the boundary equations.
        bad.append(f'(distinct (= (pos k r k) {old}) (= (pos K R K) {new}))')
    assertion('(or '+' '.join(bad)+')')
    return '\n'.join(lines+['(check-sat)'])
if __name__=='__main__': print(query())
