+++
title = "🇦🇴 Coisas úteis"
description = ""
date = 2026-12-10T05:32:17+01:00
updated = 2026-12-10T05:32:17+01:00
draft = false
weight = 1030
sort_by = "weight"
template = "docs/page.html"
slug = "useful-things"

[extra]
lead = ""
toc = true
top = false
+++

Neste capítulo resumimos alguns conceitos básicos, como o tratamento de erros, a conversão de dados e a serialização.

Os exemplos foram testados com o Rust 1.100 (edição 2024), `axum` 0.8.9, `anyhow` 1.0.105, `rand` 0.10.5 e `tower-http` 0.7.1 (dezembro de 2026).

## Tratamento de erros

Se tentares iniciar a aplicação quando ela já está em execução, vais ver esta
mensagem de erro feia:

```
thread 'main' (1056) panicked at hello_main/src/main.rs:25:10:
called `Result::unwrap()` on an `Err` value: Os { code: 98, kind: AddrInUse, message: "Address already in use" }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

### Sobre `unwrap` vs `expect`

Em vez do `unwrap`, podemos usar o `expect`, que nos permite acrescentar algum
contexto à mensagem de erro:

```rust
let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
    .await
    .expect("failed to bind TCP listener");
```

Infelizmente, continua a ser feio e continua a ser um *panic*:

```
thread 'main' (1316) panicked at hello_main/src/main.rs:25:10:
failed to bind TCP listener: Os { code: 98, kind: AddrInUse, message: "Address already in use" }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Os erros normais e esperados devem ser tratados de forma mais elegante.

O `expect` é útil quando o erro é inesperado, ou seja, quando, se houver um
erro, ele é um *bug* irrecuperável e a aplicação deve falhar. Dá-lhe preferência
em relação ao `unwrap`, porque te permite acrescentar contexto ao teu erro.

### Como o Rust trata os erros

As funções do Rust podem devolver um tipo `Result`, que é um *enum* com duas
variantes, `Ok` e `Err`. A variante `Err` pode conter qualquer coisa, até
coisas que não são erros. Além disso, não existe um tipo de erro padrão, apenas
uma *trait* `Error`, pelo que, de cada vez que precisas de devolver um erro,
tens de criar o teu próprio tipo.

Para simplificar isto, vamos usar a *crate*
[anyhow](https://docs.rs/anyhow/latest/anyhow/), que introduz o seu próprio
`Error`, capaz de conter erros arbitrários, acrescentar contexto aos erros e
criar erros na hora a partir de *strings*.

Vamos acrescentar o anyhow com `cargo add anyhow`.

O anyhow só deve ser usado em aplicações. Para bibliotecas, recomenda-se usar
antes uma *crate* como a
[thiserror](https://docs.rs/thiserror/latest/thiserror/), para não impor o
anyhow aos consumidores da biblioteca.

### Tratamento de erros no `main`

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/hello-world/error-handling)

Uma funcionalidade conveniente do Rust é poderes acrescentar um tipo de retorno
`Result` à tua função `main` e devolver simplesmente um erro a partir dela. Isto
imprime "Error: " seguido da representação de depuração (*debug*) do erro e
termina depois com o código de saída 1.

Normalmente, a representação de depuração não resultaria numa mensagem de erro
agradável, mas o tipo `Error` do anyhow imprime de forma legível os erros que
transporta, pelo que pode ser devolvido a partir do `main`.

Vamos acrescentar um tipo de retorno à nossa função `main`:

```rust
#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let app = Router::new().route("/", get(hello_json));

    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await?;
    axum::serve(listener, app).await?;

    Ok(())
}
```

Isto resulta numa mensagem de erro muito mais agradável:

```
Error: Address already in use (os error 98)
```

Se quisermos acrescentar contexto, podemos fazê-lo com o método `context`.
Primeiro, precisamos de `use anyhow::Context;` para acrescentar o método
`context` aos tipos de erro. Depois já podemos usar o `context`:

```rust
#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let app = Router::new().route("/", get(hello_json));

    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
        .await
        .context("failed to bind TCP listener")?;
    axum::serve(listener, app)
        .await
        .context("axum::serve failed")?;

    Ok(())
}
```

A mensagem de erro passa a ter este aspeto:

```
Error: failed to bind TCP listener

Caused by:
    Address already in use (os error 98)
```

### Tratamento de erros nos *handlers*

A maior parte dos nossos erros vai ocorrer dentro dos *handlers* de pedidos e
terá de ser devolvida ao autor da chamada, juntamente com um código de estado
HTTP adequado.

Vamos modificar o nosso *handler* "hello world" para que chame uma função que
pode falhar. Para isso vamos precisar da *crate* `rand`, por isso vamos
acrescentá-la com `cargo add rand`.

```rust
async fn hello_json() -> (StatusCode, Json<Response>) {
    let response = Response {
        message: generate_message().expect("failed to generate message"),
    };

    (StatusCode::OK, Json(response))
}

/// Generates the hello world message.
fn generate_message() -> anyhow::Result<&'static str> {
    if rand::random() {
        anyhow::bail!("no message for you");
    }
    Ok("Hello, world!")
}
```

A macro `anyhow::bail!` pode ser usada para devolver um erro na hora. Por
agora, não vamos tratar o erro; em vez disso, vamos limitar-nos a entrar em
pânico com o `expect`.

Se executares a aplicação assim e recarregares localhost:3000 algumas vezes,
acabarás por obter uma resposta vazia, com uma mensagem de erro impressa no
erro padrão (*standard error*):

```
thread 'tokio-rt-worker' (2099) panicked at hello_main/src/main.rs:13:37:
failed to generate message: no message for you
```

Embora a aplicação inteira não falhe, a *thread* que trata do pedido falha, e
não recebemos resposta. Embora os *panics* devam ser situações excecionais e
não devam ser usados para erros normais, mesmo assim devemos tratá-los.
Vamos acrescentar o *middleware* CatchPanic da *crate* tower-http. Vamos
precisar de acrescentar a *crate* e de ativar a *feature* `catch-panic`, porque
o *middleware* CatchPanic não está ativado por defeito:

```bash
$ cargo add -F catch-panic tower-http
```

Depois acrescenta o *middleware*:

```rust
let app = Router::new()
    .route("/", get(hello_json))
    .layer(tower_http::catch_panic::CatchPanicLayer::new()); // added
```

Com esta alteração, vamos obter um erro 500 Internal Server Error em caso de
*panic*.

Vamos agora corrigir o nosso *handler* para que trate mesmo o erro. O Axum
permite que os *handlers* devolvam um `Result`, mas a variante de erro tem de
implementar `IntoResponse`, para que o erro possa ser convertido numa resposta.
Por causa disto, precisamos de usar um
[newtype](https://doc.rust-lang.org/rust-by-example/generics/new_types.html)
para envolver o erro do anyhow:

```rust
struct AppError(anyhow::Error);

// This allows ? to automatically convert anyhow::Error to AppError
impl From<anyhow::Error> for AppError {
    fn from(value: anyhow::Error) -> Self {
        Self(value)
    }
}
```

A seguir, implementamos `IntoResponse`, que é onde se determina o formato
efetivo da resposta para o erro. Por agora, vamos devolver sempre um erro
interno do servidor e vamos usar a representação alternativa (`{:#}`) do anyhow, que
imprime a mensagem de erro seguida das respetivas causas:

```rust
impl IntoResponse for AppError {
    fn into_response(self) -> axum::response::Response {
        (StatusCode::INTERNAL_SERVER_ERROR, format!("{:#}", self.0)).into_response()
    }
}
```

Por fim, devolvemos `AppError` a partir do nosso *handler* em caso de erro. O
operador `?` trata da conversão por nós, porque implementámos a *trait* `From`.

```rust
async fn hello_json() -> Result<(StatusCode, Json<Response>), AppError> {
    let response = Response {
        message: generate_message().context("failed to generate message")?,
    };

    Ok((StatusCode::OK, Json(response)))
}
```

Para que o código compile, não te esqueças dos `use` necessários: `use anyhow::Context;` e `use axum::response::IntoResponse;`.

## Conversão entre estruturas de dados

A biblioteca padrão do Rust fornece duas *traits* para converter dados entre
vários tipos. São as *traits* `From` e `Into`:

```rust
pub trait From<T>: Sized {
    // Required method
    fn from(value: T) -> Self;
}

pub trait Into<T>: Sized {
    // Required method
    fn into(self) -> T;
}
```

Vejamos um exemplo simples:

```rust
struct A {
    member: String,
}

struct B {
    value: String,
}

impl From<A> for B {
    fn from(source: A) -> Self {
        Self {
            value: source.member,
        }
    }
}

fn main() {
    let a = A { member: String::from("something") };
    let b = B::from(a);
    
    println!("{}", b.value);
}
```

Aqui convertemos os dados da *struct* `A` na *struct* `B`. A *trait* `Into` é
simplesmente o inverso da `From`, pelo que, se implementarmos `From<A>` para
`B`, também podemos chamar `let b: B = a.into();`:

```rust
fn main() {
    let a = A { member: String::from("something") };
    let b: B = a.into();
    
    println!("{}", b.value);
}
```

Isto pode não parecer muito útil, mas, na realidade, há muitos casos no
desenvolvimento de serviços web em que temos de converter estruturas de dados
semelhantes umas nas outras. Imagina, por exemplo, que recebemos dados de um
serviço de *backend* e que esses dados podem ser desserializados na estrutura
A, mas temos de devolver um JSON ao nosso cliente e esse JSON só pode ser
serializado a partir da estrutura B. Podemos fazer esta conversão facilmente
com uma implementação de `From`.

A *trait* `From` não tem forma de devolver um erro. Se a conversão puder falhar,
temos de usar a `TryFrom`:

```rust
pub trait TryFrom<T>: Sized {
    type Error;

    // Required method
    fn try_from(value: T) -> Result<Self, Self::Error>;
}
```

Esta versão devolve um `Result` com dois resultados possíveis: um `Ok` com o
resultado de uma conversão bem-sucedida ou um `Err` com um erro. O tipo
associado `Error` especifica o tipo exato do erro. Um exemplo simples:

```rust
use std::num::ParseIntError;

struct Number {
    value: i32,
}

impl TryFrom<String> for Number {
    type Error = ParseIntError;
    
    fn try_from(source: String) -> Result<Self, Self::Error> {
        Ok(Number { value: source.parse()? })
    }
}

fn main() {
    match Number::try_from(String::from("42")) {
        Ok(n) => {
            println!("{}", n.value);
        },
        Err(e) => {
            println!("Conversion failed {:?}", e);
        }
    }

}
```

Aqui, o erro potencial de `source.parse()` é um `ParseIntError`, pelo que temos
de o especificar como o tipo associado `Error`.

No exemplo acima, o `42` pode ser convertido num valor i32, por isso a nossa
implementação de `TryFrom` tem sucesso, mas, se substituíres o `42` por
`notanumber`, vais obter um `ParseIntError`:

```
Conversion failed ParseIntError { kind: InvalidDigit }
```

## Serialização e desserialização

Na maior parte das vezes usamos a *crate* `serde` para a serialização e a
desserialização. Podes encontrar a documentação completa em
[serde.rs](https://serde.rs). O Serde suporta mais de uma dúzia de formatos de
serialização, incluindo JSON e XML.

Os exemplos desta secção são programas independentes. Para os experimentares, cria um projeto novo (`cargo new serde-exemplos`) e acrescenta as dependências com `cargo add serde --features derive` e `cargo add serde_json`.

Podes facilmente acrescentar capacidades de serialização e desserialização a
uma *struct* usando as macros derivadas fornecidas pelo serde:

```rust
use serde::{Serialize, Deserialize};

#[derive(Serialize, Deserialize)]
struct Message {
    content: String,
}

fn main() {
    let message = Message { content: String::from("something") };

    let serialized = serde_json::to_string(&message).unwrap();

    println!("serialized = {}", serialized);

    let deserialized: Message = serde_json::from_str(&serialized).unwrap();
    println!("deserialized content = {}", deserialized.content);
}
```

O resultado:

```
serialized = {"content":"something"}
deserialized content = something
```

O Serde trata todos os tipos primitivos inteiros e de ponto flutuante; o tipo
JSON correspondente é `number`. Os tipos `char` e `string` também são `string`
em JSON. O tipo `bool` é convertido em `boolean`.

```rust
use serde::{Serialize};

#[derive(Serialize)]
struct Message {
    n1: i64,
    n2: f64,
    b: bool,
    c: char,
    s: String,
}

fn main() {
    let message = Message { 
      n1: 42,
      n2: 3.14,
      b: true,
      c: 'C',
      s: String::from("something"), 
    };

    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

O resultado:

```
serialized = {"n1":42,"n2":3.14,"b":true,"c":"C","s":"something"}
```

Como podes ver, as *structs* são convertidas em `object`. As tuplas, os *arrays*
e os vetores são convertidos em `array`:

```rust
use serde::{Serialize};

#[derive(Serialize)]
struct Message {
    numbers: [i64;5],
    strings: Vec<String>,
    tuple: (i64, String),
}

fn main() {
    let message = Message { 
      numbers: [1,2,3,4,5],
      strings: vec![String::from("one"), String::from("two")],
      tuple: (42, String::from("something")),
    };

    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

O resultado:

```
serialized = {"numbers":[1,2,3,4,5],"strings":["one","two"],"tuple":[42,"something"]}
```

A diretriz de nomenclatura do Rust recomenda snake_case para variáveis e membros
de *structs*, mas tu (ou os teus clientes) podem preferir outros estilos para a
vossa API. O Serde oferece uma conversão fácil com o parâmetro `rename_all`:

```rust
use serde::{Serialize};

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct Message {
  one_field: i64,
  other_field: i64,
  #[serde(rename = "exception")]
  and_an_exception: i64,
}

fn main() {
    let message = Message {
      one_field: 1,
      other_field: 2,
      and_an_exception: 3,
    };

    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

O resultado:

```
serialized = {"oneField":1,"otherField":2,"exception":3}
```

Além disso, podes renomear qualquer campo, um a um, usando o parâmetro `rename`,
como podes ver no campo `and_an_exception`.

Os estilos suportados pelo `rename_all` são: `lowercase`, `UPPERCASE`,
`PascalCase`, `camelCase`, `snake_case`, `SCREAMING_SNAKE_CASE`,
`kebab-case` e `SCREAMING-KEBAB-CASE`.

Os *enums* do Rust podem ser representados em quatro estilos diferentes:

- com etiqueta interna (*internally tagged*)
- com etiqueta externa (*externally tagged*)
- com etiqueta adjacente (*adjacently tagged*)
- e sem etiqueta (*untagged*)

Primeiro, a versão com etiqueta interna:

```rust
use serde::{Serialize};

#[derive(Serialize)]
#[serde(tag = "outcome")]
enum Response {
    Success { value: String },
    Failure { error: String },
}

fn main() {
    let message = Response::Success{ value: String::from("result") };
    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

Neste caso, o objeto de resposta tem um campo com o nome da propriedade `tag`,
cujo valor é o nome da variante do *enum*, seguido dos campos da variante:

```
serialized = {"outcome":"Success","value":"result"}
```

A versão com etiqueta externa:

```rust
use serde::{Serialize};

#[derive(Serialize)]
enum Response {
    Success { value: String },
    Failure { error: String },
}

fn main() {
    let message = Response::Success{ value: String::from("result") };
    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

Neste caso, o objeto de resposta tem um único campo, com o nome da variante do
*enum*, que contém os campos da variante:

```
serialized = {"Success":{"value":"result"}}
```

A versão com etiqueta adjacente:

```rust
use serde::{Serialize};

#[derive(Serialize)]
#[serde(tag = "outcome", content = "content")]
enum Response {
    Success { value: String },
    Failure { error: String },
}

fn main() {
    let message = Response::Success{ value: String::from("result") };
    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

Neste caso, o objeto de resposta tem um campo com o nome da propriedade `tag`,
cujo valor é o nome da variante do *enum*, seguido de outro campo com o nome da
propriedade `content`. Este último contém os campos da variante:

```
serialized = {"outcome":"Success","content":{"value":"result"}}
```

Por fim, a opção sem etiqueta:

```rust
use serde::{Serialize};

#[derive(Serialize)]
#[serde(untagged)]
enum Response {
    Success { value: String },
    Failure { error: String },
}

fn main() {
    let message = Response::Success{ value: String::from("result") };
    let serialized = serde_json::to_string(&message).unwrap();
    println!("serialized = {}", serialized);
}
```

Neste caso, o objeto de resposta contém simplesmente os campos da variante:

```
serialized = {"value":"result"}
```

A desserialização é exatamente o oposto da serialização; para as versões com
etiqueta, é bastante direta. A desserialização da versão sem etiqueta pode ser
complicada em algumas situações, porque o serde tem de identificar a variante
necessária apenas com base na lista de campos e nos seus tipos.

Há muito mais para saber sobre o serde; verás alguns exemplos mais à frente e a
documentação oficial também é uma boa aliada se precisares de ajustar as coisas.

## Rust assíncrono

No código síncrono, quando chamamos uma função ou um método, esperamos sempre
que ele conclua a sua tarefa e devolva o resultado. Por exemplo, no caso de uma
operação lenta de E/S ou de rede, o programa pode ficar bloqueado durante
segundos ou minutos. Num programa de *thread* única, isto significa que,
enquanto esperamos pela resposta, não podemos continuar com nenhuma outra
tarefa. A primeira solução para este problema foi o *multithreading*. Podia ser
usado organizando as operações lentas de E/S em *threads* separadas. Esta
solução funciona bem até haver ordens de grandeza mais *threads* do que
núcleos de processador reais. Se houver demasiadas *threads*, gasta-se muito
tempo a criá-las e na comutação de contexto entre elas.

A programação assíncrona foi inventada para este problema. Num ambiente
assíncrono, quando iniciamos uma tarefa, não esperamos que ela conclua a sua
operação; recebemos apenas uma promessa (*Future*) de que a tarefa devolverá um
dia algum valor. A tarefa é então transferida para um ambiente de execução
(*async runtime*), que a executa até ela ficar bloqueada numa operação (pode
ser E/S, um pedido de rede, a espera pelo bloqueio de um *Mutex*, etc.). Neste
caso, o *runtime* põe a tarefa de lado e executa a seguinte, até esta também
ficar bloqueada. De tempos a tempos, o *runtime* pergunta também (faz *poll*)
às tarefas que foram postas de lado se podem continuar o seu trabalho. Se
puderem, volta a executá-las até ao bloqueio seguinte ou até terminarem.

O *runtime* assíncrono pode correr numa única *thread* (o node.js funciona
assim) ou em paralelo em várias *threads* ao mesmo tempo (o Rust também
suporta isto). No modo multi-*thread*, o Rust normalmente inicia tantas
*threads* quantos os núcleos de processador virtuais existentes na máquina em
que corre, mas isto pode ser ajustado conforme necessário. Pode haver também
diferenças no facto de as tarefas devolverem voluntariamente o controlo ao
*runtime* antes de bloquearem (a solução cooperativa) ou de o *runtime* decidir
interromper de tempos a tempos a execução da tarefa e começar a executar outra
(a solução preemptiva). O sistema operativo, por exemplo, executa as *threads*
de forma preemptiva: pode interromper uma *thread* a qualquer momento para dar
tempo de processador a outra. A operação assíncrona do Rust é cooperativa: as
tarefas devolvem voluntariamente o controlo ao *runtime* quando são forçadas a
esperar. Isto significa que as tarefas assíncronas do Rust não são uma boa
solução quando é preciso paralelizar tarefas de longa duração e
essencialmente intensivas em CPU. Para esse caso, as *threads* do sistema
operativo são melhores.

Normalmente, os servidores web e os servidores de aplicações web são uma área em
que ocorrem muitas operações de rede em paralelo ao mesmo tempo (até dezenas de
milhares), o que pode beneficiar da operação assíncrona.

O código de exemplo para tarefas assíncronas em Rust tem este aspeto (é um
exemplo simplificado; a operação real é um pouco mais complicada do que isto):

```rust
trait SimpleFuture {
    type Output;
    fn poll(&mut self, wake: fn()) -> Poll<Self::Output>;
}

enum Poll<T> {
    Ready(T),
    Pending,
}
```

O `SimpleFuture` define um tipo associado (`Output`), que será o valor de
retorno da tarefa, e um método `poll` com o qual o ambiente de execução pode
"perguntar" se a tarefa pode ser executada. O *poll* faz a tarefa correr até
ela bloquear ou terminar a execução. O valor de retorno do *poll* é o *enum*
`Poll<T>`, cujas duas ramificações são `Ready(T)` e `Pending`. `Ready(T)`
significa que a tarefa terminou a execução e devolve o valor de retorno (o tipo
`T` é o mesmo que o tipo `Output` associado ao `SimpleFuture`). `Pending`
significa que a tarefa está bloqueada e devolve o controlo ao *runtime*. O
parâmetro `wake: fn()` é uma *callback*, usada para que a tarefa possa avisar o
*runtime* quando voltar a ser executável. Um trecho do código de exemplo:

```rust
pub struct SocketRead<'a> {
    socket: &'a Socket,
}

impl SimpleFuture for SocketRead<'_> {
    type Output = Vec<u8>;

    fn poll(&mut self, wake: fn()) -> Poll<Self::Output> {
        if self.socket.has_data_to_read() {
            // we have data, return it
            Poll::Ready(self.socket.read_buf())
        } else {
            // we have to wait, so set the wake callback on the socket
            self.socket.set_readable_callback(wake);
            // and return control to the async runtime
            Poll::Pending
        }
    }
}
```

Neste exemplo, passamos a *callback* `wake` ao *socket*, que a chama quando
chegam dados.

Há duas formas de criar código assíncrono em Rust: como uma função/método
assíncrono ou como um bloco assíncrono:

```rust
async fn foo() -> u8 { 5 }

fn bar() -> impl Future<Output = u8> {
    // This `async` block results in a type that implements
    // `Future<Output = u8>`.
    async {
        let x: u8 = foo().await;
        x + 5
    }
}
```

A palavra-chave `async` significa, essencialmente, que a função ou o bloco não
vai devolver um valor de retorno direto (`u8`), mas um `Future`:
`Future<Output = u8>`, que acabará por resultar num valor `u8`. A execução da
tarefa começa ao chamar `await`.

No exemplo simples acima, claro, não há realmente assincronia, porque a função
nunca bloqueia: a primeira chamada a `await` devolverá imediatamente o valor de
retorno.

Repara que, nestes exemplos, não importamos o `Future`: desde a edição 2024 do Rust, o `Future` faz parte do *prelude* e está sempre disponível. Em edições anteriores, é preciso acrescentar `use std::future::Future;`.

Num ambiente assíncrono, os *lifetimes* são desenvolvidos de tal forma que o
*lifetime* do `Future` depende do *lifetime* dos parâmetros de entrada. Um
exemplo:

```rust
async fn foo(x: &u8) -> u8 { *x }

// Is equivalent to this function:
fn foo_expanded<'a>(x: &'a u8) -> impl Future<Output = u8> + 'a {
    async move { *x }
}
```

Aqui, o *lifetime* do `Future` depende do *lifetime* da referência `x`, recebida
como parâmetro de entrada. (Desde a edição 2024, os tipos `impl Trait` devolvidos já capturam por defeito todos os *lifetimes* em âmbito, pelo que o `+ 'a` deixou de ser obrigatório; mantemo-lo aqui porque torna a dependência explícita.)

Isto significa que o `await` tem de ser chamado antes de o *lifetime* dos
parâmetros de entrada expirar. O que é o `async move`? É semelhante à palavra-
chave `move` vista no caso das *closures*: transfere a posse (*ownership*) da
variável `x` para o `Future` assíncrono, porque, sem ele, ela não viveria tanto
tempo como o `Future` devolvido. É importante que este *move* transfira apenas
a posse da variável local `x` (que contém uma referência), e não a posse do
valor `u8` referenciado pela referência!

Um exemplo completo (este já pode ser executado, no *playground* do Rust, por
exemplo):

```rust
async fn borrow_x(x: &str) {
    println!("value: {}", x);
}

/*
fn bad() -> impl Future<Output = ()> {
    let x = String::from("something");
    async {
        borrow_x(&x).await // ERROR: async block may outlive the current function
    }
}
*/

fn good() -> impl Future<Output = ()> {
    async {
        let x = String::from("something");
        borrow_x(&x).await
    }
}

#[tokio::main]
async fn main() {
    // bad().await;
    good().await;
}
```

Aqui, a função `bad` não é boa porque declara uma variável local cujo
*lifetime* termina no fim da função `bad`, mas o `Future` devolvido sobrevive à
função e passaria a referir-se a uma variável local que já não existe quando o
`await` é chamado. A solução seria `async move`. Na função `good`, por outro
lado, declaramos a variável local dentro do bloco assíncrono, pelo que ela já
vive em conjunto com o `Future` devolvido.

O estranho no Rust é que não existe um único *async runtime* "padrão"; existem
várias implementações diferentes. Na área das aplicações web, o `tokio.rs` é
talvez o mais comum, mas há alguns outros (como o `smol`; o `async-std`, que também era muito usado, foi entretanto descontinuado e os seus autores recomendam a migração para o `smol`). Isto
causa também problemas de compatibilidade: uma biblioteca escrita para o
`tokio.rs` não funcionará necessariamente com o `smol`, e vice-versa (mas a
maioria das bibliotecas tenta suportar todos os *runtimes* comuns).

Mais uma coisa importante sobre o código assíncrono: num ambiente de execução
multi-*thread*, a tarefa vai parar a *threads* diferentes, essencialmente ao
acaso. Se uma tarefa ficar bloqueada, pode muito bem correr numa *thread*
diferente depois de retomada do que antes do bloqueio. Neste caso, os dados
referenciados pela tarefa têm de ser enviados para outra *thread*. Para o
permitir, o Rust exige que, se a operação de uma tarefa assíncrona for
interrompida (o *poll* devolve um valor `Pending`), o estado atual da tarefa
não contenha uma referência a dados que não possam ser transferidos em
segurança entre *threads* (todos têm de implementar a *trait* `Send`).

Um exemplo:

```rust
use std::rc::Rc;

#[derive(Default)]
struct NotSend(Rc<()>);

async fn bar() {}
async fn foo() {
    let x = NotSend::default();
    bar().await;
}

fn require_send(_: impl Send) {}

fn main() {
    require_send(foo());
}
```

O tipo contador de referências `Rc` não é seguro para *threads*, por isso não
implementa a *trait* `Send`. Quando chamamos `bar().await` no exemplo acima, o
ambiente ainda tem uma referência viva para a variável `x`, que não é segura
para *threads*, pelo que o Rust vai dar um erro.

Neste caso, temos duas opções: uma é libertar a variável `x` antes de chamar
`await`:

```rust
async fn foo() {
    {
        let x = NotSend::default();
    }
    bar().await;
}
```

Outra opção é usar o `Arc`, seguro para *threads*, em vez do `Rc`, o qual
implementa a *trait* `Send`.

Para saber mais sobre Rust assíncrono, deves ler este livro:
[Asynchronous Programming in Rust](https://rust-lang.github.io/async-book/)

## Envio de dados entre *threads*

O Rustonomicon define as corridas de dados (*data races*) com estas três regras
simples:

- duas ou mais *threads* a aceder em simultâneo a uma posição de memória
- uma ou mais delas é uma escrita
- uma ou mais delas não está sincronizada

O Rust previne maioritariamente as corridas de dados com o seu sistema de posse
(*ownership*): quando uma variável detém uma referência mutável para uma
posição de memória, nenhuma outra variável pode deter uma referência para ela.
No entanto, esta é uma restrição bastante forte, e seria muito difícil
implementar aplicações multi-*thread* úteis sem um sistema mais flexível. A
contagem de referências e a mutabilidade interior (*interior mutability*)
permitem uma abordagem mais flexível, mas exigem também uma sincronização mais
cuidadosa das operações entre *threads*.

O Rust tem duas *traits* implementadas automaticamente (as chamadas *auto traits*) para exprimir a segurança
dos tipos num contexto multi-*thread*: `Send` e `Sync`.

Um tipo é `Send` se for seguro enviá-lo para outra *thread*.\
Um tipo é `Sync` se for seguro partilhá-lo entre *threads*
(`T` é `Sync` se e só se `&T` for `Send`).

Normalmente, os tipos primitivos, como inteiros, números de ponto flutuante e
caracteres, são `Send` e `Sync`. Além disso, os tipos complexos (*structs*,
tuplos, *enums*) construídos inteiramente a partir de tipos primitivos
costumam ser também `Send` e `Sync`. Mas estes tipos não são:

- os apontadores brutos (*raw pointers*) não são `Send` nem `Sync`
  (porque não têm salvaguardas de segurança).
- o `UnsafeCell` não é `Sync` (e, por isso, o `Cell` e o `RefCell` também não).
- o `Rc` não é `Send` nem `Sync`
  (porque o `refcount` é partilhado e não sincronizado).

E, claro, quaisquer tipos complexos construídos a partir destes tipos também não
são `Send` nem `Sync`.

Para tornar a mutabilidade interior utilizável num contexto multi-*thread*,
temos duas ferramentas: os atómicos (*atomics*) e os *mutexes*. Um atómico é um
tipo primitivo cujo valor pode ser alterado de forma segura para *threads*. O
módulo `std::sync::atomic` define-os. Alguns exemplos são `AtomicBool`,
`AtomicI64` e `AtomicPtr`.

Acabámos de ver que o `Rc` não é `Send` nem `Sync` porque o seu contador de
referências não pode ser alterado de forma segura para *threads*. Mas, se
substituirmos o seu contador de referências inteiro simples por um inteiro
atómico, o tipo resultante (chamado `Arc`) passa a ser `Send` e `Sync`.
Porque é que o `Rc` não usa por defeito um contador de referências atómico?
Porque os atómicos exigem sincronização das operações ao nível do CPU e, por
isso, são muito mais lentos de aceder do que os tipos primitivos simples.

O tipo `Arc<T>` resolve o problema da partilha entre *threads*, mas ainda não
permite mutabilidade interior. Para a conseguir, precisamos de mais uma camada:
o tipo `Mutex<T>`. O `Mutex` permite que uma *thread* adquira um bloqueio
exclusivo sobre a variável embutida, e assim torna-se seguro alterar o valor
dessa variável. O `Mutex` não é a única forma de tornar mutável uma variável
partilhada num contexto multi-*thread*, é apenas a mais usada. As alternativas
incluem o `RwLock`, que permite vários bloqueios de leitura ou um único
bloqueio de escrita de cada vez, e o `ArcSwap`, que permite substituir a
referência embutida com uma única operação atómica.
