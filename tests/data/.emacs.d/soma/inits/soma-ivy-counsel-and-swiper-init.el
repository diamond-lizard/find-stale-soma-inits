;; Test file for duplicate repo bug.
;; Three use-package forms reference the same (owner, repo, ref).
;; Do not modify — test assertions depend on exact values.

(use-package ivy
  :ensure (:host github
           :repo "emacs-packages/swiper"
           :ref "e33b028ed4b1258a211c87fd5fe801bed25de429"))
(use-package swiper
  :ensure (:host github
           :repo "emacs-packages/swiper"
           :ref "e33b028ed4b1258a211c87fd5fe801bed25de429"))
(use-package counsel
  :ensure (:host github
           :repo "emacs-packages/swiper"
           :ref "e33b028ed4b1258a211c87fd5fe801bed25de429"))
