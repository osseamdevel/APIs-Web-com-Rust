+++
title = "🏆 Disclaimer"
description = ""
date = 2026-12-13T09:29:04+01:00
updated = 2026-12-13T09:29:04+01:00
draft = false
weight = 1002
sort_by = "weight"
template = "docs/page.html"
slug = "rust-fundamentals"

[extra]
unnumbered = true
lead = ""
toc = true
top = false
+++

Este capítulo é para ti, se ao ler o livro sentiste que te faltam algumas bases em
Rust. Não há vergonha nenhuma nisso: o Rust é uma linguagem exigente, e quase toda
a gente precisa de parar, reforçar os fundamentos e voltar. Quem faz isto não está
a desistir. Está a construir o chão onde vai pisar.

A ideia é simples: aqui encontras **tudo o que precisas de saber de Rust para ler
este livro e construir a tua primeira API REST**, e nada mais. Não vamos cobrir a
linguagem toda (para isso existe o livro oficial, que recomendamos no fim). Vamos
cobrir o que o resto do livro usa.

## Como usar este capítulo

Este capítulo assume que já escreveste algum programa noutra linguagem e que sabes o
que é uma variável, uma função, um `if` e um ciclo. Se nunca programaste, não faz
mal: lê com calma, mas pode ser preciso dedicar mais tempo a cada secção.

Algumas dicas, que valem para o livro todo:

- **Escreve o código à mão.** Copiar e colar não ensina a mão a lembrar-se.
- **Experimenta partir as coisas.** Muda um valor, apaga um `mut`, e vê o que o
  compilador diz. Vais aprender mais com os erros do que com os acertos.
- **Lê as mensagens do compilador.** Em Rust, são muitas vezes a melhor explicação
  disponível, e até sugerem a correção. Vamos ver exemplos reais.
- **Não tentes decorar tudo de uma vez.** Quando voltares ao livro e algo não
  fizer sentido, regressa à secção certa deste capítulo. No fim, há uma tabela que
  liga cada conceito aos capítulos do livro onde ele aparece.

Os exemplos deste capítulo foram testados com o Rust 1.100 (edição 2024), `tokio`
1.54, `serde` 1.0 e `serde_json` 1.0 (dezembro de 2026).

## As ferramentas

Quando instalas o Rust com o `rustup`, ficas com três ferramentas principais:

- `rustup`: instala e atualiza o Rust (por exemplo, `rustup update`)
- `rustc`: o compilador. Quase nunca o chamas diretamente
- `cargo`: o gestor de projetos e de dependências. **É o que vais usar sempre**

Para criar um projeto novo:

```bash
$ cargo new meu_projeto
    Creating binary (application) `meu_projeto` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
```

O `cargo` cria esta estrutura:

```
meu_projeto/
  Cargo.toml
  .gitignore
  src/
    main.rs
```

O ficheiro `Cargo.toml` descreve o projeto:

```toml
[package]
name = "meu_projeto"
version = "0.1.0"
edition = "2024"

[dependencies]
```

O campo `edition` indica a edição da linguagem (uma espécie de "versão" com
alterações de sintaxe, que nunca quebra o código antigo). A secção `[dependencies]`
é onde ficam as bibliotecas externas, a que o Rust chama *crates*. O ficheiro
`src/main.rs` é o ponto de entrada do programa:

```rust
fn main() {
    println!("Hello, world!");
}
```

Os comandos que vais usar todos os dias:

| Comando | O que faz |
|---|---|
| `cargo run` | compila e executa o programa |
| `cargo check` | só verifica se o código compila, sem gerar o programa (é muito mais rápido) |
| `cargo build` | compila o programa (em `target/debug/`) |
| `cargo build --release` | compila com otimizações, para produção |
| `cargo test` | executa os testes |
| `cargo add nome` | acrescenta uma dependência ao `Cargo.toml` |
| `cargo fmt` | formata o código segundo o estilo oficial |

```bash
$ cargo run
   Compiling meu_projeto v0.1.0 (/home/ana/meu_projeto)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.10s
     Running `target/debug/meu_projeto`
Hello, world!
```

Na primeira compilação, o `cargo` também cria o ficheiro `Cargo.lock`, que fixa as
versões exatas das dependências. E as dependências vêm do
[crates.io](https://crates.io), o repositório público de *crates*. Por exemplo,
para usar a `serde`:

```bash
$ cargo add serde --features derive
```

**Dica:** durante o desenvolvimento, usa o `cargo check` com muita frequência. A
compilação completa do Rust pode demorar, e o `cargo check` dá-te as mesmas
mensagens de erro em muito menos tempo.

## Variáveis, tipos e mutabilidade

```rust
const MAX_PORT: u16 = 65535;

fn main() {
    let name = "Ana";
    let mut visits = 0;
    visits += 1;
    visits += 1;

    let visits = visits as f64 / 2.0;

    let response: (u16, &str) = (200, "OK");
    let ports = [8080, 8081, 8082];
    let owned = String::from("owned text");

    println!("{name} visitou {visits} vezes");
    println!("estado {} {}", response.0, response.1);
    println!("primeira porta: {}, total: {}", ports[0], ports.len());
    println!("{owned} tem {} bytes; limite {MAX_PORT}", owned.len());
}
```

O resultado:

```
Ana visitou 1 vezes
estado 200 OK
primeira porta: 8080, total: 3
owned text tem 10 bytes; limite 65535
```

O que há de novo aqui:

- **`let` cria uma variável, e por defeito ela é imutável.** Para a poderes alterar,
  tens de escrever `let mut`. É uma escolha deliberada: o código fica mais fácil de
  raciocinar quando as coisas não mudam sem aviso.
- **Sombreamento (*shadowing*).** Podes voltar a declarar uma variável com o mesmo
  nome, até com outro tipo (`let visits = visits as f64 / 2.0;`). Cria-se uma
  variável nova, que "tapa" a anterior.
- **Constantes** usam `const`, exigem o tipo e escrevem-se em maiúsculas.
- **Tipos numéricos:** inteiros com sinal (`i8`, `i16`, `i32`, `i64`...), sem sinal
  (`u8`, `u16`, `u32`, `u64`...) e decimais (`f32`, `f64`). Se não disseres nada, um
  inteiro é `i32` e um decimal é `f64`. As portas TCP, por exemplo, cabem num
  `u16`. O Rust não converte entre números sozinho: usas `as` (`visits as f64`).
- **Outros tipos básicos:** `bool`, `char` (um caractere Unicode, entre aspas
  simples) e `&str` (texto entre aspas duplas).
- **Tuplos e *arrays*:** `(u16, &str)` agrupa valores de tipos diferentes, e acedes
  com `.0`, `.1`. O *array* `[8080, 8081, 8082]` tem tamanho fixo.
- **`println!` e os marcadores:** `{}` mostra um valor para leitura humana, `{:?}`
  mostra uma representação de depuração, `{nome}` usa a variável com esse nome, e
  `{:.2}` mostra duas casas decimais.

O que acontece se tentares alterar uma variável sem `mut`?

```rust
fn main() {
    let x = 5;
    x = 6;
    println!("{x}");
}
```

```
error[E0384]: cannot assign twice to immutable variable `x`
 --> src/main.rs:3:5
  |
2 |     let x = 5;
  |         - first assignment to `x`
3 |     x = 6;
  |     ^^^^^ cannot assign twice to immutable variable
  |
help: consider making this binding mutable
  |
2 |     let mut x = 5;
  |         +++
```

O compilador diz o que está mal **e como corrigir**. Habitua-te a ler isto.

### `String` e `&str`

Esta é a confusão mais comum de quem começa, e aparece em todo o livro. São dois
tipos de texto:

- `&str` é uma "vista" de texto que já existe. Os textos entre aspas no código
  (`"Ana"`) são `&str`. Não se pode alterar nem crescer.
- `String` é um texto que **pertence ao programa**, vive na memória dinâmica
  (*heap*) e pode crescer. Cria-se com `String::from("...")` ou `"...".to_string()`.

Regra prática: **os parâmetros de funções que só leem texto recebem `&str`; as
estruturas que guardam texto usam `String`.**

## Funções e controlo de fluxo

```rust
fn status_text(code: u16) -> &'static str {
    match code {
        200 => "OK",
        404 => "Not Found",
        500..=599 => "Server Error",
        _ => "Unknown",
    }
}

fn square(x: i32) -> i32 {
    x * x
}

fn main() {
    let n = 7;
    let kind = if n % 2 == 0 { "par" } else { "ímpar" };
    println!("{n} é {kind}, quadrado = {}", square(n));

    for code in [200, 404, 503, 999] {
        println!("{code} -> {}", status_text(code));
    }

    let mut countdown = 3;
    while countdown > 0 {
        print!("{countdown}... ");
        countdown -= 1;
    }
    println!("fim");

    let mut attempts = 0;
    let result = loop {
        attempts += 1;
        if attempts == 3 {
            break attempts * 10;
        }
    };
    println!("loop devolveu {result}");
}
```

O resultado:

```
7 é ímpar, quadrado = 49
200 -> OK
404 -> Not Found
503 -> Server Error
999 -> Unknown
3... 2... 1... fim
loop devolveu 30
```

Tira daqui estas ideias:

- **Em Rust, quase tudo é uma expressão**, isto é, devolve um valor. Por isso
  `x * x` no fim da função `square`, **sem ponto e vírgula**, é o valor de retorno.
  Se escreveres `x * x;` com ponto e vírgula, deixa de ser devolvido, e o
  compilador reclama. O `if` também é uma expressão, e é por isso que `let kind =
  if ... { ... } else { ... };` funciona.
- Os parâmetros e o tipo de retorno (`-> i32`) têm sempre de ter o tipo escrito.
- **`match`** compara um valor com vários padrões. Tem de ser **exaustivo**: o `_`
  apanha tudo o que sobrar. Se te esqueceres de um caso, o código não compila.
  Vais ver muito `match` neste livro.
- Os ciclos são `for` (sobre qualquer coisa que se possa percorrer), `while` e
  `loop` (infinito, até um `break`, que pode até devolver um valor).

## Posse e empréstimos (*ownership* e *borrowing*)

Este é **o** conceito que distingue o Rust, e o mais importante deste capítulo. É
ele que permite ao Rust ser seguro e rápido ao mesmo tempo, sem precisar de um
coletor de lixo. Não te assustes se ao início parecer estranho: acontece a todos.

A ideia vem de três regras:

1. **Cada valor tem um único dono** (uma variável).
2. **Quando o dono sai de âmbito, o valor é libertado** (a memória é limpa
   automaticamente).
3. **Atribuir ou passar um valor a uma função transfere a posse** (diz-se que o
   valor é *movido*), a não ser que o tipo seja simples e copiável.

```rust
fn print_len(text: &String) -> usize {
    text.len()
}

fn add_exclamation(text: &mut String) {
    text.push('!');
}

fn consume(text: String) {
    println!("consumi '{text}'");
}

fn main() {
    // Mover
    let a = String::from("olá");
    let b = a;
    println!("b = {b}");

    // Clonar
    let c = b.clone();
    println!("b = {b}, c = {c}");

    // Emprestar (só leitura)
    let n = print_len(&c);
    println!("'{c}' tem {n} bytes e ainda é nosso");

    // Emprestar (para alterar)
    let mut d = String::from("Rust");
    add_exclamation(&mut d);
    println!("{d}");

    // Passar a posse
    consume(d);

    // Tipos pequenos são copiados, não movidos
    let x = 5;
    let y = x;
    println!("x = {x}, y = {y}");

    // Fatias (slices)
    let sentence = String::from("hello rust world");
    let first = &sentence[0..5];
    println!("primeira palavra: {first}");
}
```

```
b = olá
b = olá, c = olá
'olá' tem 4 bytes e ainda é nosso
Rust!
consumi 'Rust!'
x = 5, y = 5
primeira palavra: hello
```

Vamos por partes.

**Mover.** Em `let b = a;`, a posse do texto passou de `a` para `b`. A variável `a`
deixou de ser válida. E se a tentares usar?

```rust
fn main() {
    let a = String::from("olá");
    let b = a;
    println!("{a} {b}");
}
```

```
error[E0382]: borrow of moved value: `a`
 --> src/main.rs:4:16
  |
2 |     let a = String::from("olá");
  |         - move occurs because `a` has type `String`, which does not implement the `Copy` trait
3 |     let b = a;
  |             - value moved here
4 |     println!("{a} {b}");
  |                ^ value borrowed here after move
  |
help: consider cloning the value if the performance cost is acceptable
  |
3 |     let b = a.clone();
  |              ++++++++
```

Este é **o erro mais comum de quem aprende Rust**, e já sabes lê-lo: o valor foi
movido na linha 3. Há duas saídas: clonar (`a.clone()`, que faz uma cópia
completa, com algum custo) ou, melhor, emprestar.

**Emprestar.** Em vez de passar a posse, passas uma referência: `&c` (só leitura)
ou `&mut d` (para poder alterar). É o "empréstimo". Quem empresta continua a ser o
dono, e a função apenas usa o valor durante um tempo. Foi isso que fizemos em
`print_len(&c)`: depois da chamada, `c` continua nosso.

**A regra de ouro dos empréstimos:** em cada momento, podes ter **ou** várias
referências de leitura (`&T`) **ou** uma única referência de escrita (`&mut T`),
mas nunca as duas ao mesmo tempo. Parece restritivo, mas é exatamente o que impede
as corridas de dados (*data races*), o tema do capítulo *Coisas úteis*. Vê o que o
compilador diz quando a violas:

```rust
fn main() {
    let mut names = vec![String::from("Ana")];
    let first = &names[0];
    names.push(String::from("Rui"));
    println!("{first}");
}
```

```
error[E0502]: cannot borrow `names` as mutable because it is also borrowed as immutable
 --> src/main.rs:4:5
  |
3 |     let first = &names[0];
  |                  ----- immutable borrow occurs here
4 |     names.push(String::from("Rui"));
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here
5 |     println!("{first}");
  |                ----- immutable borrow later used here
```

Porquê o erro? Quando `names.push` cresce o vetor, ele pode mudar de sítio na
memória, e `first` ficaria a apontar para um lugar que já não é válido. O Rust
impede isso **em tempo de compilação**, e não com um erro misterioso em produção.

**Tipos copiáveis.** Os tipos pequenos e simples (inteiros, decimais, `bool`,
`char`) implementam a *trait* `Copy`: atribuí-los copia o valor, e por isso
`let y = x;` deixa `x` válido.

**Fatias (*slices*).** `&sentence[0..5]` é uma referência para um pedaço do texto,
sem copiar nada. O tipo é `&str`: as fatias de texto e os literais são o mesmo tipo.

**Resumo para guardar:**

| Quero... | Uso |
|---|---|
| ler um valor numa função, sem ficar com ele | `&T` |
| alterar um valor numa função, sem ficar com ele | `&mut T` |
| entregar o valor à função de vez | `T` (move) |
| duas cópias independentes | `.clone()` |

## Estruturas (*structs*), enumerações (*enums*) e `match`

As estruturas agrupam dados com nome, e os *enums* representam "uma de várias
possibilidades". É assim que modelamos o domínio da nossa API (`User`, `Post`,
`PostStatus`...).

```rust
#[derive(Debug, Clone, Copy, PartialEq)]
enum PostStatus {
    Draft,
    Published,
}

#[derive(Debug, Clone)]
struct Post {
    id: i64,
    title: String,
    status: PostStatus,
}

impl Post {
    // Função associada (como um "construtor")
    fn new(id: i64, title: &str) -> Self {
        Self {
            id,
            title: title.to_string(),
            status: PostStatus::Draft,
        }
    }

    // Método: recebe &self ou &mut self
    fn publish(&mut self) {
        self.status = PostStatus::Published;
    }

    fn is_public(&self) -> bool {
        self.status == PostStatus::Published
    }
}

enum Shape {
    Circle { radius: f64 },
    Rectangle { width: f64, height: f64 },
    Point,
}

fn area(shape: &Shape) -> f64 {
    match shape {
        Shape::Circle { radius } => 3.14159 * radius * radius,
        Shape::Rectangle { width, height } => width * height,
        Shape::Point => 0.0,
    }
}

fn main() {
    let mut post = Post::new(1, "Olá Rust");
    println!("{:?}", post);
    println!("público? {}", post.is_public());

    post.publish();
    println!("público? {}", post.is_public());
    println!("{} (id {})", post.title, post.id);

    let shapes = [
        Shape::Circle { radius: 2.0 },
        Shape::Rectangle { width: 3.0, height: 4.0 },
        Shape::Point,
    ];
    for shape in &shapes {
        println!("área = {:.2}", area(shape));
    }
}
```

```
Post { id: 1, title: "Olá Rust", status: Draft }
público? false
público? true
Olá Rust (id 1)
área = 12.57
área = 12.00
área = 0.00
```

- **`impl`** é onde se definem as funções e os métodos de um tipo. Uma função sem
  `self` (como `new`) chama-se com `Post::new(...)`. Um método (com `&self` ou
  `&mut self`) chama-se com `post.publish()`. Repara que `publish` recebe `&mut
  self`: precisa de alterar o `post`, por isso a variável tem de ser `let mut`.
- **`#[derive(...)]`** pede ao compilador que escreva código por ti: `Debug` permite
  mostrar o valor com `{:?}`, `Clone` permite `.clone()`, `PartialEq` permite
  comparar com `==`. No livro vais ver muito `#[derive(Serialize, Deserialize)]`.
- **Os *enums* do Rust são muito mais poderosos do que noutras linguagens**: cada
  variante pode guardar dados diferentes (`Circle { radius }`, `Point` sem nada). O
  `match` extrai esses dados. E, como é exaustivo, se acrescentares uma variante
  nova, o compilador diz-te todos os sítios que tens de atualizar.

## `Option` e `Result`: sem `null` e sem exceções

O Rust não tem `null` nem exceções. Em vez disso, tem dois *enums* na biblioteca
padrão, que vais ver **em todo o livro**:

```rust
enum Option<T> {
    Some(T),   // há um valor
    None,      // não há valor
}

enum Result<T, E> {
    Ok(T),     // correu bem, com este valor
    Err(E),    // correu mal, com este erro
}
```

Como `None` e `Err` são variantes de um *enum*, o compilador **obriga-te a tratá-los**.
Não há como esquecer um caso e ter uma surpresa em produção.

```rust
use std::collections::HashMap;
use std::num::ParseIntError;

fn parse_port(text: &str) -> Result<u16, ParseIntError> {
    let port = text.trim().parse::<u16>()?;
    Ok(port)
}

fn find_user(users: &HashMap<i64, String>, id: i64) -> Option<&String> {
    users.get(&id)
}

fn main() {
    let mut users = HashMap::new();
    users.insert(1, String::from("admin"));

    // Option com match
    match find_user(&users, 1) {
        Some(name) => println!("encontrado: {name}"),
        None => println!("não existe"),
    }

    // Option com if let e valores por defeito
    if let Some(name) = find_user(&users, 2) {
        println!("encontrado: {name}");
    } else {
        println!("utilizador 2 não existe");
    }
    let name = find_user(&users, 2).map(|s| s.as_str()).unwrap_or("anónimo");
    println!("nome: {name}");

    // Result com match
    for input in ["8080", "  3000 ", "abc", "99999"] {
        match parse_port(input) {
            Ok(port) => println!("{input:?} -> porta {port}"),
            Err(e) => println!("{input:?} -> erro: {e}"),
        }
    }
}
```

```
encontrado: admin
utilizador 2 não existe
nome: anónimo
"8080" -> porta 8080
"  3000 " -> porta 3000
"abc" -> erro: invalid digit found in string
"99999" -> erro: number too large to fit in target type
```

As ferramentas essenciais:

- **`match`** e **`if let`**: tratam os dois casos de forma explícita.
- **`unwrap_or(valor)`**: devolve o valor, ou o valor por defeito se for `None` ou
  `Err`. O `.map(...)` transforma o valor de dentro, se existir.
- **`unwrap()`** e **`expect("mensagem")`**: devolvem o valor, mas **entram em
  pânico (*panic*)** e param o programa se for `None` ou `Err`. Só os uses quando o
  erro seria um *bug* teu, e prefere o `expect`, porque a mensagem ajuda. (Vimos
  isto no capítulo *Coisas úteis*.)
- **O operador `?`** é a ferramenta mais usada. Em `text.trim().parse::<u16>()?`,
  se o resultado for `Ok(valor)`, o `?` tira o valor e continua. Se for `Err(e)`,
  **sai da função de imediato, devolvendo esse erro**. É o que torna o tratamento
  de erros em Rust tão limpo. Para usar o `?`, a função tem de devolver um `Result`
  (ou um `Option`).

Neste livro, para simplificar o tipo de erro, usamos a *crate* `anyhow`, que
oferece um `anyhow::Result<T>` capaz de guardar qualquer erro (explicado no
capítulo *Coisas úteis*).

## Coleções, iteradores e *closures*

As duas coleções que vais usar mais são o `Vec<T>` (uma lista que cresce) e o
`HashMap<K, V>` (um dicionário).

```rust
use std::collections::HashMap;

fn main() {
    let mut numbers = vec![5, 3, 8, 1];
    numbers.push(10);
    numbers.sort();
    println!("{numbers:?}, tamanho {}", numbers.len());

    let doubled: Vec<i32> = numbers.iter().map(|n| n * 2).collect();
    let big: Vec<&i32> = numbers.iter().filter(|n| **n > 4).collect();
    let total: i32 = numbers.iter().sum();
    println!("dobros {doubled:?}, grandes {big:?}, soma {total}");

    let mut stock: HashMap<String, u32> = HashMap::new();
    stock.insert("café".to_string(), 10);
    stock.insert("chá".to_string(), 4);
    *stock.entry("café".to_string()).or_insert(0) += 5;
    let mut keys: Vec<_> = stock.keys().collect();
    keys.sort();
    for key in keys {
        println!("{key}: {}", stock[key]);
    }

    // Closures capturam variáveis do ambiente
    let factor = 3;
    let multiply = |x: i32| x * factor;
    println!("multiplicar(7) = {}", multiply(7));
}
```

```
[1, 3, 5, 8, 10], tamanho 5
dobros [2, 6, 10, 16, 20], grandes [5, 8, 10], soma 27
café: 15
chá: 4
multiplicar(7) = 21
```

- `vec![...]` é uma macro que cria um `Vec`. O ponto de exclamação, como em
  `println!`, indica que é uma macro (vê a secção sobre macros mais à frente).
- **Iteradores:** `.iter()` percorre os elementos, e podes encadear operações:
  `.map(...)` transforma, `.filter(...)` seleciona, `.sum()` soma, e `.collect()`
  junta tudo numa coleção (o tipo, `Vec<i32>`, diz ao `collect` o que construir).
  São preguiçosos: nada acontece até ao `collect` ou ao `sum`.
- **Closures** são funções anónimas, com a sintaxe `|parâmetros| expressão`. A
  diferença para uma função normal é que **capturam as variáveis à sua volta**:
  `multiply` usa o `factor`, que está fora dela. Vais vê-las muito nos *handlers*
  e nos *middlewares* do axum.
- `HashMap`: `.insert`, `.get` (que devolve um `Option`), e o `.entry(...)
  .or_insert(...)` para "obter ou criar". O `*` desreferencia a referência
  devolvida, para podermos alterar o valor.

## Módulos, *crates* e visibilidade

À medida que um programa cresce, dividimo-lo em módulos. Por defeito, **tudo é
privado**; o que queres expor tem de levar `pub`:

```rust
mod shop {
    pub struct Product {
        pub name: String,
        price_cents: u32, // privado
    }

    impl Product {
        pub fn new(name: &str, price_cents: u32) -> Self {
            Self { name: name.to_string(), price_cents }
        }

        pub fn price(&self) -> f64 {
            self.price_cents as f64 / 100.0
        }
    }

    pub mod discount {
        pub fn apply(price: f64, percent: f64) -> f64 {
            price * (1.0 - percent / 100.0)
        }
    }
}

use shop::discount;
use shop::Product;

fn main() {
    let p = Product::new("Livro", 2500);
    println!("{} custa {:.2}", p.name, p.price());
    println!("com desconto: {:.2}", discount::apply(p.price(), 10.0));
}
```

```
Livro custa 25.00
com desconto: 22.50
```

- `use` traz um nome para o âmbito atual, para não escreveres o caminho todo.
- Um campo sem `pub` (`price_cents`) só pode ser usado dentro do módulo: o resto do
  programa tem de passar pelos métodos públicos. Isto chama-se **encapsulamento**.
- **Em projetos reais, cada módulo costuma ficar no seu ficheiro.** Se escreveres
  `mod shop;` no `main.rs`, o Rust procura o conteúdo em `src/shop.rs` (ou em
  `src/shop/mod.rs`, quando o módulo tem submódulos). É a estrutura que usamos no
  capítulo *Estrutura da aplicação*, com `src/commands/mod.rs`, `src/api/...`, etc.
- Nos caminhos, `crate::` é a raiz do projeto e `super::` é o módulo pai.
- Um projeto pode ter ao mesmo tempo um `main.rs` (o programa) e um `lib.rs` (uma
  biblioteca reutilizável), como fazemos no capítulo *Estrutura da aplicação*.
- Um **workspace** agrupa vários projetos (*crates*) num só repositório, como
  fazemos desde o capítulo *Olá, Mundo!*.

## *Traits* e genéricos

Uma *trait* define um **comportamento** que vários tipos podem ter, como as
interfaces de outras linguagens. Os genéricos permitem escrever código que funciona
com vários tipos. Juntos, são a base de quase todas as abstrações do livro: o
`IntoResponse`, o `Service`, o `Layer`, o `PostService`...

```rust
use std::fmt::Display;

trait Describe {
    fn describe(&self) -> String;

    // Método com implementação por defeito
    fn shout(&self) -> String {
        self.describe().to_uppercase()
    }
}

struct Dog;
struct Car {
    brand: String,
}

impl Describe for Dog {
    fn describe(&self) -> String {
        "um cão".to_string()
    }
}

impl Describe for Car {
    fn describe(&self) -> String {
        format!("um carro {}", self.brand)
    }
}

// Genérico com limite de trait (trait bound)
fn print_twice<T: Describe>(item: &T) {
    println!("{} / {}", item.describe(), item.describe());
}

// Equivalente, com `impl Trait`
fn announce(item: &impl Describe) {
    println!("Atenção: {}", item.shout());
}

fn largest<T: PartialOrd + Copy>(items: &[T]) -> T {
    let mut best = items[0];
    for &item in items {
        if item > best {
            best = item;
        }
    }
    best
}

fn show<T: Display>(value: T) -> String {
    format!("<{value}>")
}

// From / Into
struct Celsius(f64);
struct Fahrenheit(f64);

impl From<Celsius> for Fahrenheit {
    fn from(c: Celsius) -> Self {
        Fahrenheit(c.0 * 9.0 / 5.0 + 32.0)
    }
}

fn main() {
    print_twice(&Dog);
    announce(&Car { brand: "Toyota".to_string() });
    println!("maior = {}, {}", largest(&[3, 9, 2]), largest(&[1.5, 0.2]));
    println!("{} {}", show(42), show("texto"));

    let f: Fahrenheit = Celsius(100.0).into();
    println!("100 °C = {} °F", f.0);
}
```

```
um cão / um cão
Atenção: UM CARRO TOYOTA
maior = 9, 1.5
<42> <texto>
100 °C = 212 °F
```

- `impl Describe for Dog` diz "o tipo `Dog` sabe fazer o que `Describe` pede". Uma
  *trait* pode trazer métodos já implementados (`shout`), que cada tipo herda.
- **`<T: Describe>`** lê-se "para qualquer tipo `T` que implemente `Describe`". É um
  **limite de *trait*** (*trait bound*). Sem ele, a função não saberia o que pode
  fazer com o `item`. A forma `&impl Describe` é uma abreviatura.
- O `largest` funciona com inteiros e decimais, porque ambos têm os limites
  `PartialOrd` (comparáveis) e `Copy`. Os genéricos que já viste, como `Vec<T>`,
  `Option<T>`, `Result<T, E>` e `Json<T>` (do axum), são o mesmo mecanismo.
- **`From` e `Into`** são as *traits* de conversão entre tipos. Se implementares
  `From<A> for B`, ganhas o `Into<B>` para `A` de graça (`.into()`). Aparecem no
  `?` (que converte os erros com `From`), no `AppError`, etc.
- As macros `#[derive(...)]`, que já usámos, implementam *traits* automaticamente
  (`Debug`, `Clone`, `PartialEq`, `Default`...).

## Tempos de vida (*lifetimes*): o mínimo

Os *lifetimes* são a parte do Rust que mais assusta, mas para este livro precisas
de pouco. O ponto de partida: **uma referência nunca pode viver mais do que o valor
a que aponta**. O compilador verifica isso sempre, e quase sempre deduz sozinho. Só
pede ajuda quando não consegue:

```rust
fn longest(a: &str, b: &str) -> &str {
    if a.len() > b.len() { a } else { b }
}
```

```
error[E0106]: missing lifetime specifier
 --> src/main.rs:1:33
  |
1 | fn longest(a: &str, b: &str) -> &str {
  |               ----     ----     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `a` or `b`
help: consider introducing a named lifetime parameter
  |
1 | fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {
  |           ++++     ++          ++          ++
```

A função devolve uma referência, mas o compilador não sabe se ela vem de `a` ou de
`b`, e portanto não sabe até quando é válida. A solução é dizer-lho com uma
**anotação de *lifetime***, o `'a`:

```rust
fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() > b.len() { a } else { b }
}

struct Config<'a> {
    name: &'a str,
}

fn main() {
    let greeting: &'static str = "vive durante todo o programa";
    println!("{greeting}");

    let one = String::from("abc");
    let two = String::from("de");
    println!("mais longa: {}", longest(&one, &two));

    let cfg = Config { name: &one };
    println!("config {}", cfg.name);
}
```

```
vive durante todo o programa
mais longa: abc
config abc
```

Lê-se assim: "o resultado vive, no máximo, tanto quanto as duas entradas". A anotação
não altera a duração de nada: **só descreve a relação** para o compilador verificar.

O que levar daqui:

- **`'static`** é o *lifetime* "para sempre". Os textos escritos no código
  (`"olá"`) são `&'static str`. Vais vê-lo, por exemplo, nos *handlers* que devolvem
  `&'static str`.
- Uma *struct* que guarda uma referência precisa de um *lifetime* (`Config<'a>`).
  **A forma mais simples de evitar isso é guardar `String` em vez de `&str`**, e é o
  que fazemos nas estruturas do livro.
- Se o compilador pedir um *lifetime* e não souberes qual, tenta primeiro devolver
  um valor com posse (`String`, ou um `.clone()`) em vez de uma referência.

## Ponteiros inteligentes e *threads*

Um servidor web trata de muitos pedidos ao mesmo tempo, por isso vais precisar de
partilhar dados entre *threads*. Os tipos que se usam:

- **`Box<T>`**: guarda um valor no *heap*. É o ponteiro inteligente mais simples.
- **`Rc<T>`**: contagem de referências, para partilhar um valor entre vários donos
  **numa só *thread***.
- **`Arc<T>`**: o mesmo, mas **seguro para várias *threads*** (a contagem é atómica).
- **`Mutex<T>`**: garante que só uma *thread* de cada vez acede ao valor lá dentro.

A combinação clássica é `Arc<Mutex<T>>`: "um valor partilhado por várias *threads*,
que pode ser alterado com exclusão mútua". É o que está por baixo do nosso serviço
em memória, no capítulo *Compreender o Axum*.

```rust
use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    // Box: um valor no heap
    let boxed = Box::new(42);
    println!("box: {}", *boxed);

    // Arc<Mutex<T>>: dados partilhados e alteráveis entre threads
    let counter = Arc::new(Mutex::new(0));
    let mut handles = vec![];

    for _ in 0..4 {
        let counter = Arc::clone(&counter);
        handles.push(thread::spawn(move || {
            for _ in 0..1000 {
                *counter.lock().unwrap() += 1;
            }
        }));
    }

    for handle in handles {
        handle.join().unwrap();
    }

    println!("contador = {}", *counter.lock().unwrap());
}
```

```
box: 42
contador = 4000
```

Quatro *threads* incrementam o mesmo contador mil vezes cada, e o resultado é
sempre 4000, sem corridas de dados. O `Arc::clone` **não copia o valor**: só
incrementa a contagem e dá-nos outro "dono". O `move` na *closure* transfere o
nosso `Arc` para a *thread*. O `.lock()` bloqueia o `Mutex` até o valor sair de
âmbito.

E se usássemos o `Rc` em vez do `Arc`?

```
error[E0277]: `Rc<i32>` cannot be sent between threads safely
 --> src/main.rs:6:32
```

O Rust **recusa-se a compilar**, porque o `Rc` não é seguro entre *threads*. É o
sistema de tipos, através das *traits* `Send` e `Sync` (vê o capítulo *Coisas
úteis*), a garantir que não há corridas de dados.

## Código assíncrono

Numa aplicação web, uma grande parte do tempo é passada **à espera**: da rede, da
base de dados, do disco. O código assíncrono permite que, enquanto uma tarefa
espera, o programa trate de outras, sem precisar de uma *thread* por pedido.

Três ideias chegam:

1. Uma função `async fn` não executa quando é chamada: devolve um **`Future`**, uma
   "promessa" de um resultado futuro.
2. **`.await`** espera pelo resultado de um `Future`, deixando outras tarefas
   correrem entretanto.
3. É preciso um ***runtime*** para executar os `Future`. O livro usa o `tokio`, e
   a macro `#[tokio::main]` cria-o por ti.

```rust
use std::time::Duration;
use tokio::time::sleep;

async fn fetch(name: &str, millis: u64) -> String {
    sleep(Duration::from_millis(millis)).await;
    format!("{name} pronto após {millis} ms")
}

#[tokio::main]
async fn main() {
    // Uma de cada vez: demora a soma dos tempos (~300 ms)
    let start = std::time::Instant::now();
    let a = fetch("A", 100).await;
    let b = fetch("B", 200).await;
    println!("{a}; {b} [{} ms]", start.elapsed().as_millis() / 10 * 10);

    // Em simultâneo: demora só o mais lento (~200 ms)
    let start = std::time::Instant::now();
    let (a, b) = tokio::join!(fetch("A", 100), fetch("B", 200));
    println!("{a}; {b} [{} ms]", start.elapsed().as_millis() / 10 * 10);

    // Tarefas independentes
    let task = tokio::spawn(async { fetch("C", 50).await });
    println!("{}", task.await.unwrap());
}
```

```
A pronto após 100 ms; B pronto após 200 ms [300 ms]
A pronto após 100 ms; B pronto após 200 ms [200 ms]
C pronto após 50 ms
```

Compara os dois primeiros tempos: esperar pelas duas tarefas **em sequência** demora
300 ms, e com o `tokio::join!` as duas esperas acontecem **em simultâneo**, e demora
só 200 ms. É esta a vantagem do assíncrono.

Regras práticas:

- Só podes usar `.await` dentro de uma função `async`.
- **Nunca bloqueies dentro de código assíncrono.** Um `std::thread::sleep` ou um
  cálculo muito demorado paralisa a *thread* do *runtime* e atrasa todas as outras
  tarefas. Usa `tokio::time::sleep` ou, para trabalho pesado, `spawn_blocking`.
- Os *handlers* do axum são funções `async`, e é por isso que no livro vês `async
  fn` e `.await` por todo o lado.

## Macros e `serde`: de *structs* a JSON

Já reparaste nos pontos de exclamação (`println!`, `vec!`) e nos atributos entre
`#[...]`? São **macros**: código que escreve código, em tempo de compilação. Não
precisas de saber escrevê-las, só de as reconhecer:

- `nome!(...)`: macros "de chamada", como `println!`, `vec!`, `format!`
- `#[derive(...)]`: macros derivadas, que implementam *traits* por ti
- `#[tokio::main]`, `#[test]`: macros de atributo, que transformam a função a seguir

A *crate* `serde` usa isto para converter *structs* em JSON e vice-versa, e é a
ponte entre o teu código Rust e o corpo dos pedidos e respostas da tua API:

```rust
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
struct Post {
    id: i64,
    title: String,
    tags: Vec<String>,
    published: bool,
}

fn main() {
    let post = Post {
        id: 1,
        title: "Olá Rust".to_string(),
        tags: vec!["rust".to_string(), "api".to_string()],
        published: true,
    };

    let json = serde_json::to_string(&post).unwrap();
    println!("{json}");

    let text = r#"{"id": 2, "title": "Outro", "tags": [], "published": false}"#;
    let other: Post = serde_json::from_str(text).unwrap();
    println!("{other:?}");

    let broken = r#"{"id": "dois"}"#;
    match serde_json::from_str::<Post>(broken) {
        Ok(_) => println!("ok"),
        Err(e) => println!("erro: {e}"),
    }
}
```

```
{"id":1,"title":"Olá Rust","tags":["rust","api"],"published":true}
Post { id: 2, title: "Outro", tags: [], published: false }
erro: invalid type: string "dois", expected i64 at line 1 column 13
```

Duas linhas de `derive` e a `struct` já se converte em JSON e volta. E repara no
último caso: JSON com um tipo errado **dá um erro claro**, em vez de entrar no teu
programa com dados inválidos. É por isso que, nos *handlers* do axum, o extrator
`Json<CreatePostRequest>` te dá uma validação básica de graça. (Para o `r#"..."#`:
é um texto "cru", que permite escrever aspas sem as escapar.)

## Testes

O Rust tem testes embutidos. Uma função marcada com `#[test]` é um teste, e
costuma viver num módulo `tests` no fim do ficheiro:

```rust
/// Verifica se um número é uma porta TCP válida.
pub fn is_valid_port(port: u32) -> bool {
    (1..=65535).contains(&port)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn accepts_common_ports() {
        assert!(is_valid_port(80));
        assert!(is_valid_port(8080));
    }

    #[test]
    fn rejects_zero_and_too_large() {
        assert!(!is_valid_port(0));
        assert!(!is_valid_port(65536));
    }
}
```

```bash
$ cargo test
running 2 tests
test tests::accepts_common_ports ... ok
test tests::rejects_zero_and_too_large ... ok

test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

O `#[cfg(test)]` faz com que este módulo só seja compilado ao testar. As macros
`assert!` e `assert_eq!(a, b)` falham o teste (com uma mensagem útil) quando a
condição não se verifica. Vamos usar testes mais à frente, no livro.

## Projeto: a tua lista de tarefas

Hora de juntar tudo num programa de verdade. Vamos construir uma **lista de tarefas
na consola**, que usa quase tudo o que aprendeste: *structs*, *enums*, `HashMap`,
`Result` com um tipo de erro nosso, o operador `?`, métodos e `match`.

Cria um projeto novo (`cargo new tarefas`) e escreve este código no `src/main.rs`:

```rust
use std::collections::HashMap;
use std::fmt;
use std::io::{self, BufRead};

#[derive(Debug, Clone, PartialEq)]
enum Status {
    Pending,
    Done,
}

#[derive(Debug, Clone)]
struct Task {
    id: u32,
    title: String,
    status: Status,
}

#[derive(Debug)]
enum TaskError {
    EmptyTitle,
    NotFound(u32),
    InvalidId(String),
    UnknownCommand(String),
}

impl fmt::Display for TaskError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            TaskError::EmptyTitle => write!(f, "o título não pode estar vazio"),
            TaskError::NotFound(id) => write!(f, "a tarefa {id} não existe"),
            TaskError::InvalidId(text) => write!(f, "'{text}' não é um número válido"),
            TaskError::UnknownCommand(cmd) => write!(f, "comando desconhecido: {cmd}"),
        }
    }
}

#[derive(Default)]
struct TaskList {
    next_id: u32,
    tasks: HashMap<u32, Task>,
}

impl TaskList {
    fn add(&mut self, title: &str) -> Result<u32, TaskError> {
        let title = title.trim();
        if title.is_empty() {
            return Err(TaskError::EmptyTitle);
        }

        self.next_id += 1;
        let task = Task {
            id: self.next_id,
            title: title.to_string(),
            status: Status::Pending,
        };
        self.tasks.insert(task.id, task);

        Ok(self.next_id)
    }

    fn complete(&mut self, id: u32) -> Result<(), TaskError> {
        let task = self.tasks.get_mut(&id).ok_or(TaskError::NotFound(id))?;
        task.status = Status::Done;

        Ok(())
    }

    fn list(&self) -> Vec<&Task> {
        let mut tasks: Vec<&Task> = self.tasks.values().collect();
        tasks.sort_by_key(|task| task.id);
        tasks
    }
}

fn run(list: &mut TaskList, line: &str) -> Result<String, TaskError> {
    let (command, argument) = line.split_once(' ').unwrap_or((line, ""));

    match command {
        "add" => {
            let id = list.add(argument)?;
            Ok(format!("tarefa {id} criada"))
        }
        "done" => {
            let id: u32 = argument
                .trim()
                .parse()
                .map_err(|_| TaskError::InvalidId(argument.trim().to_string()))?;
            list.complete(id)?;
            Ok(format!("tarefa {id} concluída"))
        }
        "list" => {
            let lines: Vec<String> = list
                .list()
                .iter()
                .map(|task| {
                    let mark = if task.status == Status::Done { "x" } else { " " };
                    format!("[{mark}] {}: {}", task.id, task.title)
                })
                .collect();
            Ok(lines.join("\n"))
        }
        other => Err(TaskError::UnknownCommand(other.to_string())),
    }
}

fn main() {
    let mut list = TaskList::default();

    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        if line.trim() == "quit" {
            break;
        }

        match run(&mut list, line.trim()) {
            Ok(message) => println!("{message}"),
            Err(error) => println!("erro: {error}"),
        }
    }
}
```

Executa com `cargo run` e escreve comandos, um por linha: `add Comprar pão`, `add
Estudar Rust`, `done 1`, `list`, e `quit` para sair. Uma sessão de exemplo:

```
tarefa 1 criada
tarefa 2 criada
tarefa 1 concluída
erro: a tarefa 9 não existe
erro: o título não pode estar vazio
[x] 1: Comprar pão
[ ] 2: Estudar Rust
erro: 'abc' não é um número válido
erro: comando desconhecido: foo
```

Repara em quantos conceitos estão ali:

- **`TaskError`** é um *enum* com dados em cada variante, e implementa `Display`
  (uma *trait*) para mostrar mensagens legíveis.
- **`TaskList::add` devolve `Result`**, e o `run` usa o **`?`** para propagar o erro
  sem escrever um `match`. O `.map_err(...)` converte o erro de `parse` no nosso.
- **`ok_or(TaskError::NotFound(id))?`** transforma o `Option` do `get_mut` num
  `Result`, e o `?` trata do resto.
- **`&mut self`** nos métodos que alteram a lista, `&self` no que só lê: a regra dos
  empréstimos em ação.
- **`#[derive(Default)]`** cria a `TaskList::default()`, vazia.
- **`HashMap`, iteradores e *closures*** em `list()` e em `run`.

### Desafios

Para fixar, tenta fazer estas alterações sozinho, de dificuldade crescente:

1. Acrescenta o comando `delete <id>`, que apaga uma tarefa (e dá o erro
   `NotFound` se ela não existir).
2. Acrescenta um comando `pending`, que lista só as tarefas por concluir.
3. Torna o `Task` serializável com `serde` (`#[derive(Serialize, Deserialize)]`) e
   acrescenta o comando `save`, que escreve a lista em JSON num ficheiro
   (`std::fs::write`).
4. Escreve testes (`#[test]`) para o `TaskList::add` e `TaskList::complete`.
5. O desafio final: ao chegares ao capítulo *Compreender o Axum*, volta aqui e
   repara que um `Task` com `id`, `title` e `status` é exatamente a forma do
   `Post` da API. Transformar esta lista numa API REST é, essencialmente,
   trocar a leitura da consola por *handlers* HTTP.

## Estás pronto? Uma lista de verificação

Antes de avançares, vê se consegues explicar cada ponto **por palavras tuas**. Não
precisas de saber tudo de cor, mas de reconhecer as ideias:

- [ ] Sei criar um projeto com `cargo new` e correr com `cargo run`
- [ ] Sei a diferença entre `let` e `let mut`, e entre `String` e `&str`
- [ ] Sei dizer o que acontece quando passo um `String` a uma função (a posse
      move-se) e como evitar isso com `&` e `&mut`
- [ ] Sei ler a mensagem `borrow of moved value` e corrigi-la
- [ ] Sei criar uma `struct`, um `enum` e usar `match`
- [ ] Sei o que são `Option` e `Result`, e sei usar o operador `?`
- [ ] Sei usar `Vec`, `HashMap`, e `.iter().map().collect()`
- [ ] Sei dividir o código em módulos e usar `pub` e `use`
- [ ] Sei o que é uma *trait* e um limite `<T: Trait>`
- [ ] Sei que `Arc<Mutex<T>>` serve para partilhar dados entre *threads*
- [ ] Sei o que fazem `async`, `.await` e `#[tokio::main]`
- [ ] Sei usar `#[derive(Serialize, Deserialize)]` para converter em JSON

Se algum ponto ainda estiver nublado, volta à secção correspondente e, sobretudo,
**escreve código**. Se todos os pontos te soaram familiares, estás pronto.

### Onde isto aparece no livro

| Conceito | Onde o vais encontrar |
|---|---|
| `cargo`, *crates*, *workspace* | *Olá, Mundo!* e *Estrutura da aplicação* |
| Posse e empréstimos | em todo o livro, e a fundo em *Coisas úteis* |
| *Structs*, *enums* e `match` | *Compreender o Axum* (modelo de dados) e *Coisas úteis* (`serde`) |
| `Option`, `Result` e `?` | *Coisas úteis*, e todos os capítulos seguintes |
| *Traits* e genéricos | *Coisas úteis* (`From`, `TryFrom`) e *Compreender o Axum* (`Service`, `Layer`, `IntoResponse`) |
| *Closures* e iteradores | *Compreender o Axum* (*handlers*, *middleware*) e *Persistência* |
| Módulos e `lib.rs` | *Estrutura da aplicação* |
| *Lifetimes* | *Coisas úteis* (código assíncrono) |
| `Arc`, `Mutex`, `Send`, `Sync` | *Coisas úteis* e *Compreender o Axum* (estado da aplicação) |
| `async`, `.await`, `tokio` | *Coisas úteis*, *Compreender o Axum* e *Persistência* |
| Macros, `derive`, `serde` | *Olá, Mundo!*, *Coisas úteis* e *Persistência* (`sqlx::query!`) |

## Para continuar a estudar

Este capítulo é um atalho, não substitui um bom livro. Quando quiseres ir mais
fundo:

- **[The Rust Programming Language](https://doc.rust-lang.org/book/)**, o livro
  oficial (em inglês), e a melhor referência para aprender Rust a sério. Existem
  traduções comunitárias para português (BR e PT), mas as listas oficiais
  indicam que a maior parte das traduções ainda está em curso, por isso podem
  estar desatualizadas em relação ao original.
- **[Rust by Example](https://doc.rust-lang.org/rust-by-example/)**: aprende
  vendo exemplos curtos e executáveis.
- **[Rustlings](https://github.com/rust-lang/rustlings)**: pequenos exercícios
  que corres no teu computador, e em que corriges código que não compila. Muito
  bom para treinar a leitura dos erros do compilador.
- **[Exercism](https://exercism.org/tracks/rust)**: exercícios com revisão por
  mentores, de forma gratuita.
- **[A documentação da biblioteca padrão](https://doc.rust-lang.org/std/)** e o
  [docs.rs](https://docs.rs), onde está a documentação de todas as *crates*.
  Com `cargo doc --open`, geras a documentação do teu próprio projeto.
- **[users.rust-lang.org](https://users.rust-lang.org)**, o fórum oficial. Faz
  perguntas lá: a comunidade é conhecida por ser acolhedora com quem está a
  começar.

### Glossário rápido

| Em português | Em inglês | Em poucas palavras |
|---|---|---|
| posse | *ownership* | cada valor tem um único dono |
| empréstimo | *borrowing* | usar um valor sem ficar com ele (`&` e `&mut`) |
| tempo de vida | *lifetime* | até quando uma referência é válida |
| *crate* | *crate* | uma biblioteca ou um programa em Rust |
| *trait* | *trait* | um comportamento que os tipos podem ter |
| *runtime* | *runtime* | o motor que executa o código assíncrono |
| *handler* | *handler* | a função que responde a um pedido HTTP |
| *middleware* | *middleware* | uma camada que envolve os *handlers* |

Quando te sentires pronto, avança para a Introdução. E, se mais à frente voltares
a sentir que te falta chão, volta cá sem culpa. Todos fazemos isso.
