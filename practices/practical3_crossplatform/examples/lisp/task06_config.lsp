; An INI-like configuration expressed as S-expressions.
; A section contains named values (strings, numbers, booleans).
(define (setting key value) (array key value))
(define (section name settings) (array name settings))

(define config
  (array
    (section "general" (array
      (setting "name" "Crossplatform Lab")
      (setting "version" 3)))
    (section "display" (array
      (setting "width" 800)
      (setting "height" 520)
      (setting "fullscreen" #f)))
    (section "audio" (array
      (setting "volume" 75)))))

; Read values by section name and key name.
(define (get-setting cfg section-name key-name default-value)
  (define sections
    (filter (lambda (item) (string=? (ref item 0) section-name)) cfg))
  (if (= (len sections) 0)
      default-value
      (begin
        (define matches
          (filter (lambda (item) (string=? (ref item 0) key-name))
                  (ref (ref sections 0) 1)))
        (if (= (len matches) 0) default-value (ref (ref matches 0) 1)))))

; Print corresponding INI-style representation.
(for (i 0 (len config))
  (define current (ref config i))
  (display "[") (display (ref current 0)) (display "]") (newline)
  (define values (ref current 1))
  (for (j 0 (len values))
    (define item (ref values j))
    (display (ref item 0)) (display "=") (display (ref item 1)) (newline))
  (newline))
(print "Application:" (get-setting config "general" "name" "unknown"))
(print "Width:" (get-setting config "display" "width" 0))
(print "Missing key:" (get-setting config "display" "theme" "default"))
