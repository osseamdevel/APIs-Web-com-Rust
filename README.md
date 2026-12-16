# 🇦🇴 Desenvolvimento de APIs com Rust
 
Tradução para **português de Angola** do livro *API Development with Rust*, com
o código de exemplo atualizado para as versões atuais do Rust e das *crates*.
 
[![Build e publicação](https://github.com/osseamdevel/APIs-Web-com-Rust/actions/workflows/deploy.yml/badge.svg)](https://github.com/USER/REPO/actions/workflows/deploy.yml)
 
📖 **Lê o livro online:** https://osseamdevel.github.io/APIs-Web-com-Rust
 
> O conhecimento tem um preço. Este livro existe para que a língua não seja um
> deles.
 
## Sobre este projeto
 
O livro original ensina a construir serviços REST resilientes, seguros e
observáveis com Rust, usando `axum` e `tokio`, do "Hello, world!" até à
implantação na nuvem.
 
Esta versão:
 
- está escrita em português de Angola, com tratamento por "tu";
- mantém em inglês os termos técnicos que se usam assim no dia a dia
  (*crate*, *trait*, *handler*, *middleware*...);
- traduz também os comentários dentro dos blocos de código;
- atualiza e testa o código com as versões atuais (por exemplo, Rust 1.100 com
  edição 2024 e `axum` 0.8);
- corrige gralhas e imprecisões encontradas no original;
- completa secções que estavam por escrever no original (no capítulo
  *Estrutura da aplicação*: «Parâmetros da linha de comandos» e «(Re)carregar a
  configuração»), com código testado;
- acrescenta o capítulo **Motivação** e **Disclaimer**, que não existe no original.
 
### Estado da tradução
 
- [x] Motivação *(texto original desta edição)*
- [x] Prefácio
- [x] Disclaimer *(texto original desta edição)*
- [x] Introdução
- [x] Olá, Mundo!
- [x] Coisas úteis
- [x] Estrutura da aplicação
- [x] Compreender o Axum
- [x] Persistência
- [x] Desenho de APIs
- [ ] Resiliência
- [ ] Observabilidade
- [ ] Testes
- [ ] Implantação
 
## Atribuição e licença
 
Este trabalho é uma **tradução e adaptação** de:
 
> **API Development with Rust**, de József Dubravszky, Nikola Kovács e Sándor
> Apáti.\
> Site: https://rust-api.dev/ \
> Código-fonte do site: https://github.com/Rust-Book-Collective/rust-api-dev \
> Licença do original: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
 
**Alterações feitas:** tradução para português de Angola, atualização do código e
das versões de dependências, correção de erros do texto original, tradução dos
comentários em código e adição do capítulo Motivação e Disclaimer. Cada capítulo traduzido
mantém a estrutura do original.
 
**Esta tradução não é oficial** e não foi revista nem endossada pelos autores
originais. Quaisquer erros de tradução são da responsabilidade de quem a
mantém.
 
Conforme exige a licença do original, **o conteúdo deste repositório (texto) é
distribuído sob a mesma licença, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)**.
Podes copiá-lo, adaptá-lo e redistribuí-lo, inclusive comercialmente, desde que
dês o devido crédito aos autores originais e a esta tradução, indiques se fizeste
alterações e mantenhas a mesma licença.
 
O código de exemplo original tem a sua própria licença, [MIT](https://github.com/Rust-Book-Collective/rust-api-code/blob/main/LICENSE),
no repositório https://github.com/Rust-Book-Collective/rust-api-code. O livro é
gerado com [mdBook](https://rust-lang.github.io/mdBook/).
 
## Como contribuir
 
Encontraste um erro de tradução, uma gralha ou código que já não funciona? Ajuda
é bem-vinda:
 
1. Abre uma *issue* a descrever o problema, indicando o capítulo.
2. Ou faz um *fork*, corrige o ficheiro em `content/` e abre um *pull request*.
 
Convenções da tradução:
 
- português de Angola, ortografia do Acordo Ortográfico de 1990;
- tratamento por "tu";
- código, nomes de *crates*, comandos e literais de texto ficam em inglês;
- comentários dentro dos blocos de código são traduzidos.
 
## Como compilar o livro localmente
 
Precisas de [Python 3.11+](https://www.python.org/) e do
[mdBook](https://github.com/rust-lang/mdBook/releases) 0.5.x.
 
```sh
cargo install mdbook --version "^0.5"   # ou descarrega o binário das releases
python3 scripts/prepare.py
mdbook serve --open
```
 
### Estrutura do repositório
 
- `content/`: capítulos em Markdown. **É aqui que se edita.**
- `scripts/prepare.py`: gera `src/` e o `SUMMARY.md` a partir de `content/`.
- `book.toml`: configuração do mdBook.
- `.github/workflows/deploy.yml`: compila o livro e publica no GitHub Pages.
 
Os capítulos cujo nome começa por `00-` não são numerados no sumário. Os que
têm `draft = true` no *front matter* ficam de fora do livro publicado.
 
## Autoria da tradução
 
Traduzido e mantido por **Ossiam Guerra**.