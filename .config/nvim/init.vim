set number
set autoindent
set expandtab
set tabstop=4
set shiftwidth=4
set mouse=a
set clipboard=unnamedplus
syntax on
call plug#begin('~/.vim/plugged')

Plug 'morhetz/gruvbox'  " Pure Vimscript theme

call plug#end()

set termguicolors
colorscheme gruvbox
