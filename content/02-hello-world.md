+++
title = "🇦🇴 Olá, Mundo!"
description = ""
date = 2026-12-10T00:08:22+01:00
updated = 2026-12-10T00:08:22+01:00
draft = false
weight = 1020
sort_by = "weight"
template = "docs/page.html"
slug = "hello-world"

[extra]
lead = ""
toc = true
top = false
+++

Neste capítulo vais criar um serviço web RESTful simples, que devolve apenas
uma mensagem "hello world" formatada em JSON (*JavaScript Object Notation*).

Vamos percorrer os passos para preparar o ambiente de desenvolvimento e um
projeto simples.

## Preparar o ambiente de desenvolvimento

Durante o desenvolvimento deste livro usámos o Ubuntu Linux para testar os
exemplos e, em geral, recomendo o uso de Linux para o desenvolvimento em Rust.

Vais precisar também de um bom IDE. É possível escrever código Rust com um
editor de texto como o vi ou o emacs, mas acredita em mim: um IDE vai
facilitar-te muito a vida, sobretudo no início. Normalmente usamos o VS Code
com a extensão rust-analyzer ou o JetBrains RustRover.

Deves também instalar o `git`, para poderes gerir os repositórios do teu código
fonte.

Os exemplos deste capítulo foram testados com a versão 1.100 do Rust
(dezembro de 2026). A versão do `axum` que usamos mais à frente exige, no
mínimo, o Rust 1.80, por isso mantém a tua instalação atualizada com
`rustup update`.

### Instalar o Rust

Primeiro o mais importante: tens de instalar o Rust, se ainda não o fizeste.

O processo de instalação está documentado em
[rust-lang.org](https://www.rust-lang.org/tools/install) e no [Livro do
Rust](https://doc.rust-lang.org/book/ch01-01-installation.html)

Um resumo rápido:

#### Linux

Basta executar este script:

```bash
$ curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

#### Mac

Primeiro instala um compilador:

```bash
$ xcode-select --install
```

Depois executa este script:

```bash
$ curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

#### Windows

No Windows, provavelmente deves usar um dos instaladores autónomos
(*standalone*) disponíveis aqui:

[https://forge.rust-lang.org/infra/other-installation-methods.html#standalone-installers](https://forge.rust-lang.org/infra/other-installation-methods.html#standalone-installers)

Ou então inicia simplesmente um ambiente WSL2 e trabalha com Rust dentro desse
ambiente Linux.

## Preparar o *workspace*

Costumo preferir começar o projeto com um *workspace* de vários pacotes
(*multi-package*). Desta forma, podemos dividir a nossa aplicação em partes
mais pequenas e pouco acopladas, sem ter de manter um repositório diferente
para cada uma delas, e podemos trabalhar com todo o código numa só janela do
IDE.

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/hello-world/hello-world)

### Criar um *workspace* de vários pacotes

Para começar o nosso novo projeto, vamos criar um diretório para conter o
*workspace*:

```bash
$ mkdir hello-world
$ cd hello-world
```

e criar aí um ficheiro `Cargo.toml`:

```toml
[workspace]
resolver = "3"
members = [
  "hello_main"
]
```

A linha `resolver = "3"` indica que usamos o resolvedor de *features* mais
recente, que é também o que as *crates* da edição 2024 do Rust assumem por
defeito. Num *workspace* "virtual" como este, que não tem um pacote na raiz,
o `cargo` não consegue deduzi-lo sozinho: se omitires esta linha, vais ver um
aviso a dizer que o *workspace* está a usar o `resolver = "1"`.

A configuração acima indica que, para já, temos um único pacote, o pacote
`hello_main`. Inicializa também um repositório git, para impedir que o
`cargo new` crie um novo repositório para cada pacote:

```bash
$ git init
```

Eu uso o JetBrains RustRover, por isso costumo acrescentar um ficheiro
`.gitignore` para ignorar a pasta .idea e a pasta `target` do Rust:

```
.idea
target
```

Se usas o VS Code, deves acrescentar estas pastas ao `.gitignore`:

```
.vscode
.history
```


Agora podemos criar o novo pacote com o `cargo`:

```bash
cargo new hello_main
```

Se o sistema operativo não encontrar o executável `cargo`, verifica a tua
instalação do Rust. Talvez a tua variável `PATH` não contenha a pasta onde o
`rustup` instalou os binários.

Podes encontrar mais dicas de resolução de problemas aqui:
[Resolução de problemas na instalação](https://doc.rust-lang.org/book/ch01-01-installation.html#troubleshooting)

Agora, a estrutura do nosso diretório deve ter este aspeto:

```
.git
.gitignore
Cargo.toml
hello_main/
  Cargo.toml
  src/
    main.rs
```

O utilitário `cargo` criou a pasta `hello_main` e um novo `Cargo.toml` dentro
dela:

```toml
[package]
name = "hello_main"
version = "0.1.0"
edition = "2024"

[dependencies]
```

Contém o nome do pacote, um número de versão e indica que usamos a edição 2024
da linguagem Rust. A secção `dependencies` está, para já, vazia.

O Cargo cria também uma pasta `src` e, dentro dela, um ficheiro de código fonte
inicial `main.rs`:

```rust
fn main() {
    println!("Hello, world!");
}
```

Agora podemos executar `cargo build` no diretório principal do *workspace*. A
compilação cria um executável em `target/debug/hello_main` e um único ficheiro
`Cargo.lock` no diretório principal do *workspace*. O ficheiro `Cargo.lock`
fixa as nossas dependências em versões específicas.

Experimenta executar `./target/debug/hello_main`: limita-se a imprimir na
consola a mensagem `Hello, world!`.

Vamos fazer *commit* do nosso código:

```bash
$ git add .gitignore Cargo.lock Cargo.toml hello_main/ 
$ git commit -m 'workspace setup'
```

## Um servidor web simples com Axum

Vamos usar a *crate* `axum` para construir os nossos serviços web. Para
acrescentar dependências, o `cargo` tem o comando `cargo add`, que escolhe por
nós a versão mais recente compatível e a escreve no `Cargo.toml`. Na raiz do
*workspace*, executa:

```bash
$ cargo add axum --package hello_main
```

Na altura da atualização deste capítulo (dezembro de 2026), a versão atual do
`axum` é a `0.8.9`, por isso o ficheiro `hello_main/Cargo.toml` passa a ter
esta aparência:

```toml
[dependencies]
axum = "0.8.9"
```

Executa `cargo build` para descarregar as nossas dependências e compilar o
binário `hello_main`. Se espreitares o ficheiro `Cargo.lock` gerado no
diretório raiz do projeto, vais ver que inclui muitos mais pacotes, e não
apenas o `axum`. São as dependências do `axum`. Vamos usar algumas delas
diretamente no nosso projeto; a *crate* `tokio`, por exemplo, é necessária para
iniciar um *runtime* assíncrono, por isso acrescenta também essa:

```bash
$ cargo add tokio --features full --package hello_main
```

```toml
[dependencies]
axum = "0.8.9"
tokio = { version = "1.54.1", features = ["full"] }
```

Repara que esta linha é ligeiramente diferente: especificámos não só um número
de versão para o `tokio`, mas também uma lista de *features*. A *crate* `tokio`
tem muitas partes opcionais, as chamadas *features*. Por uma questão de
simplicidade, ativámos a maior parte delas de uma só vez com a opção `full`.

Agora abre o ficheiro `hello_main/src/main.rs` e transforma a nossa função
`main` numa função assíncrona:

```rust
#[tokio::main]
async fn main() {
    println!("Hello, world!");
}
```

A macro `#[tokio::main]` inicia um *runtime* assíncrono por nós e toda a função
`main` passa a ser executada como função assíncrona sobre esse *runtime*. Mais
à frente veremos em pormenor o que esta macro faz e como podes personalizar o
*runtime* criado.

Se executares `cargo build` outra vez no diretório raiz do projeto e executares
o binário resultante em `./target/debug/hello_main`, vais ver que funciona
exatamente como antes.

Agora cria o nosso primeiro *handler* de pedidos do `axum` no `main.rs`:

```rust
async fn hello() -> &'static str {
    "Hello, world!"
}
```

É bastante simples: apenas devolve uma *string slice* estática que contém
`Hello, world!`.

Agora configura o roteamento do nosso serviço web na função `main` e inicia um
servidor simples:

```rust
#[tokio::main]
async fn main() {
    let app = Router::new().route("/", get(hello));

    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
```

O método `route` associa a função `hello` ao verbo HTTP `GET` no caminho '/'.
Assim, quando um cliente envia este pedido ao nosso servidor:

```
GET / HTTP/1.1
Host: 127.0.0.1:3000

```

Nós respondemos com a nossa mensagem de olá:

```
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8

Hello, world!
```

A linha do `listener` cria um *listener* na porta 3000 e o endereço 0.0.0.0
significa que não vamos associar o nosso serviço a um endereço IP específico,
mas responder a pedidos em todas as interfaces de rede. Por fim, a chamada a
`axum::serve` inicia o nosso serviço web e obtém a configuração de roteamento
da variável `app` definida anteriormente.

Repara nas duas chamadas a `unwrap()` no fim dessas linhas: é um tratamento de
erros bastante descuidado. Tanto o *listener* como o axum podem devolver erros,
mas, para já, limitamo-nos a permitir que a aplicação entre em pânico (*panic*)
nesse caso. Podes testá-lo facilmente se iniciares a aplicação duas vezes em
paralelo: a segunda instância vai falhar ao associar-se à porta 3000, porque
ela já está ocupada pela primeira. Mais à frente vamos aprender formas mais
sofisticadas de tratar estes erros.

A palavra-chave `await` também é importante: é a forma de executar um método
assíncrono até à conclusão, e tanto o `TcpListener::bind` como o `axum::serve`
são métodos assíncronos.

Para que o código acima compile, temos de acrescentar duas instruções `use` no
topo do ficheiro `main.rs`:

```rust
use axum::Router;
use axum::routing::get;
```

Agora já podes compilar a aplicação com `cargo build` a partir do diretório
raiz do projeto e executar `./target/debug/hello_main` para a iniciar.

Para testar a aplicação, vamos usar o binário `curl` (mas também podes abrir
http://127.0.0.1:3000/ num navegador). Prefiro usar o `curl` porque mostra
muito bem o pedido e a resposta HTTP completos:

```bash
$ curl -v http://127.0.0.1:3000/

*   Trying 127.0.0.1:3000...
* Connected to 127.0.0.1 (127.0.0.1) port 3000
> GET / HTTP/1.1
> Host: 127.0.0.1:3000
> User-Agent: curl/8.5.0
> Accept: */*
> 
< HTTP/1.1 200 OK
< content-type: text/plain; charset=utf-8
< content-length: 13
< date: Wed, 09 Dec 2026 23:08:19 GMT
< 
* Connection #0 to host 127.0.0.1 left intact
Hello, world!
```

Como podes ver, esta resposta é em texto simples, e eu prometi uma resposta em
JSON. Vamos melhorar um pouco o nosso *handler* para devolver JSON! Para isso,
vamos precisar da *crate* `serde`, que torna possível serializar *structs* de
Rust em vários formatos. O suporte para o formato JSON em concreto já vem
incluído no `axum` (que usa internamente a *crate* `serde_json`), por isso não
precisamos de a acrescentar como dependência nossa.

Acrescenta a dependência ao projeto:

```bash
$ cargo add serde --features derive --package hello_main
```

O ficheiro `hello_main/Cargo.toml` fica assim:

```toml
[dependencies]
axum = "0.8.9"
serde = { version = "1.0.230", features = ["derive"] }
tokio = { version = "1.54.1", features = ["full"] }
```

Agora, no `main.rs`, podemos criar a nossa estrutura de resposta:

```rust
#[derive(Serialize)]
struct Response {
    message: &'static str,
}
```

A macro derivada `Serialize` fornece as capacidades de serialização à nossa
*struct*. Com ela, podemos criar um novo método *handler*:

```rust
async fn hello_json() -> (StatusCode, Json<Response>) {
    let response = Response {
        message: "Hello, world!",
    };

    (StatusCode::OK, Json(response))
}
```

Este método devolve uma tupla com dois elementos: o primeiro será um código de
estado HTTP, o segundo será algo a formatar como JSON. No corpo da função,
construímos uma *struct* `response` com a mensagem `Hello, world!` e devolvemo-la
como JSON, acompanhada de um código de estado HTTP/200 OK. Algumas instruções
`use` a acrescentar ao nosso `main.rs`:

```rust
use axum::http::StatusCode;
use axum::routing::get;
use axum::{Json, Router};
use serde::Serialize;
```

Agora substitui o *handler* básico `hello` pelo nosso *handler* melhorado
`hello_json`:

```rust
#[tokio::main]
async fn main() {
    let app = Router::new().route("/", get(hello_json));

    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
```

e compila o nosso projeto. O compilador vai mostrar um aviso sobre a função
`hello` não utilizada, mas podemos ignorá-lo por agora. Por fim, arranca o
binário `hello_main` e executa novamente o comando `curl`:

```bash
$ curl -v http://127.0.0.1:3000/

*   Trying 127.0.0.1:3000...
* Connected to 127.0.0.1 (127.0.0.1) port 3000
> GET / HTTP/1.1
> Host: 127.0.0.1:3000
> User-Agent: curl/8.5.0
> Accept: */*
> 
< HTTP/1.1 200 OK
< content-type: application/json
< content-length: 27
< date: Wed, 09 Dec 2026 23:08:22 GMT
< 
* Connection #0 to host 127.0.0.1 left intact
{"message":"Hello, world!"}
```

Voilà: o nosso pequeno serviço web devolveu agora uma resposta JSON
corretamente formatada, com o cabeçalho `Content-Type` definido como
`application/json`.

Com isto, o nosso primeiro serviço web em miniatura está concluído e já podemos
começar a explorar com um pouco mais de pormenor as *crates* aqui usadas:
aprender os fundamentos da serialização e da desserialização, aprender um pouco
sobre programação assíncrona e conhecer as capacidades da *crate* `axum`.

