(define (factorial n)
  (if (<= n 1)
      1
      (* n (factorial (- n 1)))))
(print "factorial(0) =" (factorial 0))
(print "factorial(5) =" (factorial 5))
(print "factorial(10) =" (factorial 10))
