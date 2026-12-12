+++
title = "🇦🇴 Compreender o Axum"
description = ""
date = 2026-12-12T06:56:51+01:00
updated = 2026-12-12T06:56:51+01:00
draft = false
weight = 1050
sort_by = "weight"
template = "docs/page.html"
slug = "tokio-hyper-axum"

[extra]
lead = ""
toc = true
top = false
+++

Neste capítulo vais adquirir uma compreensão sólida das *crates* Axum, Tower e
Hyper, as bibliotecas que estão por baixo do nosso servidor de aplicações. Vais
aprender a compor camadas de *middleware* para acrescentar funcionalidades
transversais aos *endpoints* da tua API.

Os exemplos deste capítulo foram testados com o Rust 1.100 (edição 2024), `axum`
0.8.9, `tokio` 1.54.1, `tower-http` 0.7.1, `tracing-subscriber` 0.3.23, `chrono`
0.4.46, `jsonwebtoken` 12.0.0 e `argon2` 0.6.0 (dezembro de 2026).

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/tokio-hyper-axum/web-application)

## A pilha tokio

A nossa aplicação web vai assentar por inteiro na família de *crates* do
`tokio.rs`. São como as camadas de uma cebola.

O **Tokio** é o *runtime* assíncrono, a base de uma aplicação assíncrona,
responsável pelo escalonamento das tarefas assíncronas.

O **Hyper** é uma implementação de cliente e servidor HTTP, que suporta as
versões 1 e 2 do protocolo HTTP.

O **Tower** é uma ferramenta para construir camadas de *middleware* à volta dos
nossos *endpoints*, como autenticação, autorização, registo de pedidos, etc.

O **Axum** é a *framework* de aplicações web propriamente dita, responsável
pelo roteamento e por compor essas camadas de serviço do tower com os nossos
*endpoints*.

Vamos agora explicar o papel de cada um deles na nossa aplicação com um pouco
mais de pormenor.

### Tokio

Já viste como inicializámos o *runtime* do tokio com uma única macro
declarativa:

```rust
#[tokio::main]
async fn main() {
    ...
}
```

Mas podes inicializar o *runtime* em qualquer ponto da tua aplicação usando o
`tokio::runtime::Builder`. Desta forma também podes personalizar a configuração
do *runtime*.

Por exemplo, podes iniciar um *runtime* de uma só *thread* na *thread* atual:

```rust
use tokio::runtime::Builder;

fn main() {
    let rt = Builder::new_current_thread().enable_all().build().unwrap();

    rt.block_on(async move {
        // o teu código assíncrono vai aqui
    })
}
```

Com um executor de uma só *thread*, a tua aplicação não escala para vários
núcleos de CPU, mas também não precisas de te preocupar com a sincronização
entre *threads*.

(O `Builder` tem ainda uma opção, `unhandled_panic`, que permite desligar o
*runtime* quando uma tarefa entra em pânico. Mas é uma funcionalidade
instável, que só existe se compilares com a opção `--cfg tokio_unstable`, por
isso não a usamos aqui.)

Claro que o executor com várias *threads* é muito mais flexível, e vais usá-lo
na maior parte das vezes:

```rust
use tokio::runtime::Builder;

fn main() {
    let rt = Builder::new_multi_thread()
        .enable_all()
        .worker_threads(4)
        .thread_name("my-custom-name")
        .thread_stack_size(3 * 1024 * 1024)
        .build()
        .unwrap();
}
```

Como podes ver, é possível definir aqui muitos parâmetros. O número de
*threads* de trabalho (*worker threads*) deve ser igual ao número de núcleos
disponíveis no teu ambiente de execução, partindo do princípio de que não
queres reservar alguns núcleos para processamento em segundo plano, por
exemplo. Em geral, não deves fixar este valor no código, mas deixar o tokio
ajustar-se automaticamente ao número de núcleos disponíveis ou ler o número
pretendido da variável de ambiente `TOKIO_WORKER_THREADS`.

Também podes personalizar o nome das *threads*, para facilitar a procura de
*threads* específicas na saída do `ps` ou do `top`, por exemplo. O tamanho da
pilha (*stack*) das *threads* não é muito interessante, até ao dia em que
chegas a esse limite.

O Tokio também consegue executar tarefas síncronas, bloqueantes, mas tem de
iniciar *threads* distintas para elas, para que não interfiram com as tarefas
assíncronas. Podes definir quantas dessas *threads* bloqueantes podem correr em
simultâneo, com a chamada `max_blocking_threads()`. Por defeito são 512.

A unidade de execução no tokio é a tarefa (`Task`), assíncrona ou síncrona. A
forma mais fácil de lançar uma nova tarefa é lançar um bloco assíncrono:

```rust
use tokio::runtime::Builder;

fn main() {
    let rt = Builder::new_multi_thread().build().unwrap();

    let handle = rt.spawn(async move {
        // o teu código assíncrono vai aqui
    });

    // espera que a tarefa termine
    rt.block_on(handle).unwrap();
}
```

Para lançar uma tarefa síncrona e bloqueante, usa o `spawn_blocking`:

```rust
use tokio::runtime::Builder;

fn main() {
    let rt = Builder::new_multi_thread().build().unwrap();

    let handle = rt.spawn_blocking(|| {
        // o teu código síncrono vai aqui
    });

    rt.block_on(handle).unwrap();
}
```

Uma coisa que nunca deves fazer: chamar diretamente uma função bloqueante
numa tarefa assíncrona. Isso bloquearia a *thread* do executor assíncrono e
podes ficar sem *threads* de executor assíncronas disponíveis muito depressa.

Podes cancelar as tarefas já iniciadas a qualquer momento, com o `abort`:

```rust
let task = tokio::spawn(async move {
    // o teu código assíncrono vai aqui
});

...

task.abort();
```

Também podes esperar pela conclusão de várias tarefas que correm em paralelo,
com a macro `tokio::join!`:

```rust
#[tokio::main]
async fn main() {
    let (first, second) = tokio::join!(
        one_async_task(),
        another_async_task()
    );

    // faz algo com os valores
}
```

O Tokio não é apenas o *runtime*: oferece também muitas ferramentas úteis para a
programação assíncrona.

O módulo `tokio::time` permite acrescentar ações baseadas no tempo ao teu
código, como dormir durante um determinado período, executar algo em intervalos
regulares ou definir limites de tempo (*timeouts*) em operações assíncronas.

O módulo `tokio::net` contém implementações não bloqueantes das operações de
TCP/IP, UDP e *sockets* de domínio Unix.

O módulo `tokio::fs` oferece operações assíncronas de E/S sobre o sistema de
ficheiros.

O módulo `tokio::signal` permite tratar de forma assíncrona os sinais do
sistema operativo, tanto em sistemas do tipo Unix como no Windows.

O módulo `tokio::process` permite-te gerir processos filhos.

O módulo `tokio::sync` oferece canais de comunicação assíncronos, ao estilo do
Go (*one-shot*; vários produtores/um consumidor, *broadcast* e *watch*).
Oferece também versões assíncronas das primitivas de sincronização `Mutex` e
`RwLock` e uma implementação de `Semaphore`, que te permite limitar a
concorrência das tarefas.

Vamos ver alguns deles com mais pormenor mais à frente.

### Hyper

O Hyper é uma implementação assíncrona de cliente e servidor HTTP. Não o vamos
usar diretamente, mas tanto a pilha tower-axum, do lado do servidor, como a
*crate* `reqwest`, do lado do cliente, assentam nele.

Na implementação do lado do servidor, a abstração central é a *trait*
`Service`:

```rust
pub trait Service<Request> {
    type Response;
    type Error;
    type Future: Future<Output = Result<Self::Response, Self::Error>>;

    // Método obrigatório
    fn call(&self, req: Request) -> Self::Future;
}
```

O serviço recebe um pedido HTTP, tal como definido no módulo `http::request` da
*crate* `http`. O serviço tem dois tipos associados: `Response` e `Error`. O
primeiro define o tipo de uma resposta bem-sucedida e o segundo define o tipo
que representa os casos de erro. O próprio serviço é implementado pelo método
`call`: esse método processa o pedido recebido e devolve um `Result`
assíncrono (*future*) que acaba por se tornar uma `Response` ou um `Error`.

Quando inicias um servidor HTTP com o hyper, tens de lhe passar duas coisas: um
*listener* TCP e uma implementação da *trait* `Service` acima.

Tanto o `tower` como o `axum` implementam esta *trait* `Service`, por isso,
quando chamas `axum::serve` neste exemplo:

```rust
#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(hello));
        
    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000")
        .await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
```

ele converte essencialmente a configuração do roteador `app` numa
implementação de `Service` e inicia o servidor `hyper` no *listener* TCP
`listener`, com essa implementação de `Service` do axum.

### Tower

O Tower acrescenta mais uma camada de abstração por cima do serviço do hyper,
a *trait* `Layer`:

```rust
pub trait Layer<S> {
    /// O serviço envolvido
    type Service;
    /// Envolve o serviço dado com o middleware, devolvendo um novo serviço
    /// decorado com esse middleware.
    fn layer(&self, inner: S) -> Self::Service;
}
```

Essencialmente, uma camada (*layer*) envolve um serviço e devolve-o como um novo
serviço. A camada pode alterar o `Request` que vai para o serviço original ou a
`Response` e o `Error` devolvidos pelo serviço original. Mas não é obrigatório
que o faça: podes escrever, por exemplo, uma camada de registo que apenas
regista informação sobre o pedido que chega e a resposta que sai, sem os
alterar de forma nenhuma.

Podes compor várias camadas para construir uma pilha de *middleware* para a tua
aplicação. Aspetos do processamento de pedidos HTTP, como a autenticação, a
autorização, o tratamento de CORS, o registo, etc., podem ser implementados
como camadas.

Além disso, o tower oferece algumas implementações de `Service` que podem
envolver outros serviços e funcionar também como *middleware*. Podes usá-las
para limitar a taxa de pedidos, limitar a concorrência, tratar de *timeouts*,
fazer *caching*, etc. Vamos ver exemplos de alguns destes *middlewares* mais à
frente.

O Tower traz também uma *struct* `ServiceBuilder` para ajudar a construir
cadeias de *middleware*:

```rust
let svc = SomeService{};

let stack = ServiceBuilder::new()
    .concurrency_limit(10)
    .rate_limit(5, Duration::from_secs(1))
    .service(svc);
```

Neste exemplo, o `stack` é o serviço `svc` já envolvido pelas duas camadas.
Repara que o próprio `ServiceBuilder`, antes de chamares o `.service()`,
também implementa a *trait* `Layer`, por isso podes guardá-lo e aplicá-lo a
vários serviços. Como podes ver, é fácil acrescentar ao teu serviço um limite
de concorrência ou um limite de taxa de pedidos. (Estas duas camadas exigem a
*feature* `limit` do `tower`.)

Há mais uma *crate* relacionada com o tower: a `tower-http` acrescenta à pilha
*middlewares* específicos do protocolo HTTP e também estende o `ServiceBuilder`
do tower com funcionalidades específicas de HTTP.

Um exemplo simples de utilização do `tower-http`:

```rust
use tower_http::ServiceBuilderExt;

let middleware = ServiceBuilder::new()
    .layer(TraceLayer::new_for_http())
    .layer(TimeoutLayer::with_status_code(
        StatusCode::REQUEST_TIMEOUT,
        Duration::from_secs(10),
    ))
    .compression();
```

A primeira camada acrescenta capacidades de rastreio (*tracing*) à nossa
pilha: envia os detalhes de cada par pedido-resposta HTTP para o coletor de
dados de rastreio. A segunda define um limite de 10 segundos para o
processamento do pedido. A terceira ativa a compressão das respostas. Vamos
mostrar exemplos mais detalhados destas camadas mais à frente. (O
`ServiceBuilderExt` e o método `.compression()` exigem as *features* `util` e
`compression-gzip` do `tower-http`.)
 
### Axum

Finalmente, chegámos ao topo da nossa pilha, a *crate* `axum`. O Axum oferece-nos
três funcionalidades principais: o roteamento de pedidos, a extração de dados
dos pedidos e a serialização das respostas.

A configuração do roteamento é bastante simples: defines uma função *handler* e
atribuis-lhe um caminho e um verbo HTTP específicos. Por exemplo, para associar o
nosso `hello_handler` ao verbo `GET` do caminho `/`:

```rust
async fn hello_handler() -> &'static str {
    "Hello, world!"
}

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(hello_handler));
        
    let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
```

Mas o que podes devolver de uma função *handler* destas? Basicamente, tudo o que
possa ser convertido numa resposta HTTP. O Axum define a *trait* `IntoResponse`
para o especificar:

```rust
pub trait IntoResponse {
    /// Cria uma resposta.
    fn into_response(self) -> Response;
}
```

O Axum também oferece muitas implementações desta *trait*: uma *string slice*,
uma `String` ou uma sequência de bytes (`Bytes`, `[u8]` ou `Vec<u8>`) podem ser
convertidas numa `Response`. Podes também usar `Json<T>` para serializar
qualquer estrutura de dados serializável numa resposta formatada em JSON. Quando
precisas de especificar o código de estado da resposta HTTP, podes devolver um
tuplo composto por um código de estado e uma resposta, por exemplo:

```rust
async fn hello_handler() -> (http::StatusCode, &'static str) {
    (http::StatusCode::OK, "Hello, world!")
}
```

O Axum consegue converter várias propriedades do pedido, como cabeçalhos,
elementos do caminho, parâmetros de consulta (*query*) e o próprio corpo do
pedido, em argumentos da nossa função *handler*. Estes conversores chamam-se
extratores (*extractors*). Vamos vê-los com grande pormenor mais à frente; por
agora, só um exemplo rápido:

```rust
pub async fn get_book(
    Path(book_id): Path<i64>,
) -> Book {
    // procura o livro de alguma forma ...
}

pub fn setup_routing() -> Router {
    Router::new()
        .route("/books/{id}", get(get_book))
}
```

Este converte o elemento de caminho `{id}` num argumento `i64`. (Nota: até ao
axum 0.7, a sintaxe era `/books/:id`. A partir do axum 0.8, os parâmetros de
caminho escrevem-se entre chavetas.)

A configuração do roteador também pode combinar camadas do tower nos teus
*endpoints*, por exemplo quando precisas de uma camada de autorização sobre os
teus *endpoints*. Um exemplo simples da documentação:

```rust
let app = Router::new()
    .route("/foo", get(|| async {}))
    .route_layer(ValidateRequestHeaderLayer::bearer("password"));
```

(Atenção: o `ValidateRequestHeaderLayer::bearer` está marcado como
descontinuado no `tower-http`, com a justificação de ser "demasiado básico para
ser útil em aplicações reais", e só existe com a *feature* `auth`. Serve como
exemplo da sintaxe; mais à frente neste capítulo escrevemos o nosso próprio
*middleware* de autenticação.)

## Estrutura da aplicação web

No capítulo anterior construímos uma estrutura de aplicação para aplicações de
linha de comandos. Agora vamos continuar esta viagem implementando o
subcomando `serve`, onde vamos iniciar um *runtime* do tokio e configurar um
roteador do axum.

Primeiro, acrescenta a nova dependência ao `cli_app/Cargo.toml`: o axum. (O
tokio já lá está, desde o capítulo anterior.)

```bash
$ cargo add axum --package cli_app
```

```toml
[dependencies]
...
axum = "0.8.9"
tokio = { version = "1.54.1", features = ["full"] }
```

Executa `cargo build` para descarregar e compilar as novas dependências.

Já temos um subcomando de CLI `serve` de demonstração em `commands/serve.rs`;
agora temos de iniciar lá o *runtime* do tokio.

```rust
pub fn handle(matches: &ArgMatches, settings: &Settings) -> anyhow::Result<()> {
    let port: u16 = *matches.get_one("port").unwrap_or(&8080);

    start_tokio(port, settings)?;

    Ok(())
}

fn start_tokio(port: u16, settings: &Settings) -> anyhow::Result<()> {
    tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()?
        .block_on(async move {
            // TBD ...
            
            Ok::<(), anyhow::Error>(())
        })?;
        
    Ok(())
}
```

Ou seja:

- iniciamos um *runtime* com várias *threads*
- ativamos todos os *drivers* opcionais (como o de E/S e o de tempo)
- e passamos-lhe uma tarefa assíncrona

Tanto o `build` como o `block_on` podem devolver erros, e é por isso que temos
de acrescentar o ponto de interrogação depois de os chamar.

Agora que temos um *runtime*, podemos iniciar nele o axum. De forma semelhante
ao nosso primeiro exemplo "hello world":

```rust
tokio::runtime::Builder::new_multi_thread()
    .enable_all()
    .build()?
    .block_on(async move {
        let addr = SocketAddr::new(
            IpAddr::V4(Ipv4Addr::new(0, 0, 0, 0)), 
            port
        );
        let router = Router::new();

        let listener = tokio::net::TcpListener::bind(addr).await?;
        axum::serve(listener, router.into_make_service()).await?;

        Ok::<(), anyhow::Error>(())
    })?;
```

Mudaram algumas coisas: usamos um `SocketAddr` como parâmetro do endereço de
ligação, em vez de uma *string*, para podermos passar o número da porta que
recebemos nos parâmetros da linha de comandos. Além disso, o nosso `Router` está
vazio por agora; vamos configurá-lo daqui a pouco.

### Roteamento

Agora é altura de acrescentar algumas rotas ao nosso servidor axum, mas primeiro
temos de pensar um pouco na estrutura das rotas. As APIs costumam ter versões,
por isso é uma boa prática começar os URLs com o prefixo `/v1/` para a
primeira versão. É bastante provável que as versões posteriores da API alterem
apenas uma pequena parte dos *endpoints*, por isso é provavelmente sensato não
ligar as implementações dos *endpoints* rigidamente às versões, mas preparar uma
estrutura mais flexível. Uma configuração possível:

```
src
  api
    handlers
      mod.rs
      hello.rs
    mod.rs
    v1.rs
```

O `src/api/mod.rs` constrói a configuração completa, aninhando todas as
versões:

```rust
use axum::Router;

mod handlers;
mod v1;

pub fn configure() -> Router {
    Router::new().nest("/v1", v1::configure())
}
```

Depois, o `src/api/v1.rs` constrói a configuração da v1:

```rust
use super::handlers;
use axum::routing::get;
use axum::Router;

pub fn configure() -> Router {
    Router::new().route("/hello", get(handlers::hello::hello))
}
```

Por fim, o `src/api/handlers/hello.rs` contém o nosso único *endpoint* "hello
world":

```rust
use axum::http::StatusCode;

pub async fn hello() -> Result<String, StatusCode> {
    Ok("Hello world!".to_string())
}
```

Precisamos também do `src/api/handlers/mod.rs`, para acrescentar o `hello.rs` à
compilação:

```rust
pub mod hello;
```

Temos ainda de incluir `pub mod api;` no `src/lib.rs`. Agora já podemos
modificar o método `start_tokio` para usar as nossas rotas:

```rust
let router = crate::api::configure();

let listener = tokio::net::TcpListener::bind(addr).await?;
axum::serve(listener, router.into_make_service()).await?;
```

Executa `cargo build` e `./target/debug/cli_app serve` e testa a aplicação
com o `curl`. Deves receber algo parecido com isto:

```bash
$ curl -v http://127.0.0.1:8080/v1/hello
*   Trying 127.0.0.1:8080...
* Connected to 127.0.0.1 (127.0.0.1) port 8080
> GET /v1/hello HTTP/1.1
> Host: 127.0.0.1:8080
> User-Agent: curl/8.5.0
> Accept: */*
> 
< HTTP/1.1 200 OK
< content-type: text/plain; charset=utf-8
< content-length: 12
< date: Fri, 11 Dec 2026 23:34:21 GMT
< 
* Connection #0 to host 127.0.0.1 left intact
Hello world!
```

### Estado da aplicação

Já demonstrámos como carregar a configuração da aplicação a partir de variáveis
de ambiente ou de ficheiros, mas os nossos métodos *handler* do axum ainda não
conseguem usar esta informação. Para resolver este problema, temos de
introduzir o estado da aplicação (*application state*) e distribuí-lo por todos
os métodos *handler*.

Já criámos o `ApplicationState` no capítulo anterior, quando vimos como
recarregar a configuração (`src/state.rs`), e já tornámos a nossa *struct*
`Settings` clonável com a macro derivada `Clone`. Precisamos disso porque a
passamos à função `serve` por referência, mas o estado da aplicação tem de ter a
sua própria cópia, senão não conseguimos satisfazer o verificador de empréstimos
(*borrow checker*) do Rust. Relembra a versão atual:

```rust
use crate::settings::Settings;
use arc_swap::ArcSwap;
use std::sync::Arc;

pub struct ApplicationState {
    pub settings: ArcSwap<Settings>,
}

impl ApplicationState {
    pub fn new(settings: Settings) -> Self {
        Self {
            settings: ArcSwap::from_pointee(settings),
        }
    }

    ...
}
```

Usamos o tipo `ArcSwap` para envolver as nossas `Settings`. Isto permite-nos
distribuir as `Settings` por várias *threads* em segurança e também nos permite
substituí-las, mais tarde e a qualquer momento, por uma nova instância de
`Settings`. A inicialização do `ArcSwap` precisa de um ponteiro com contagem de
referências, `Arc`, e é o `from_pointee` que o cria por nós. Passamos-lhe uma
cópia própria da configuração (não apenas uma referência a uma instância de
`Settings`).

Agora, no método `start_tokio`, podemos usar as definições passadas pelo método
`handle` do subcomando `serve`, construir com elas um novo `ApplicationState` e
passá-lo também a todas as configurações de rotas:

```rust
pub fn handle(
    matches: &ArgMatches, 
    settings: &Settings
) -> anyhow::Result<()> {
    let port: u16 = *matches.get_one("port").unwrap_or(&8080);

    start_tokio(port, settings)?;

    Ok(())
}

fn start_tokio(port: u16, settings: &Settings) -> anyhow::Result<()> {
    tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()?
        .block_on(async move {
            let state = Arc::new(ApplicationState::new(settings.clone()));
            let router = crate::api::configure(state);

            let addr = SocketAddr::new(
                IpAddr::V4(Ipv4Addr::new(0, 0, 0, 0)), 
                port
            );

            let listener = tokio::net::TcpListener::bind(addr).await?;
            axum::serve(listener, router.into_make_service()).await?;

            Ok::<(), anyhow::Error>(())
        })?;

    Ok(())
}
```

Temos também de alterar a assinatura dos métodos `configure`. Primeiro, em
`api/mod.rs`:

```rust
use crate::state::ApplicationState;
use std::sync::Arc;

pub fn configure(state: Arc<ApplicationState>) -> Router {
    Router::new().nest("/v1", v1::configure(state))
}
```

Depois, em `api/v1.rs`. Aqui usamos o método `with_state` para passar o nosso
estado ao método *handler* `hello`.

```rust
pub fn configure(state: Arc<ApplicationState>) -> Router {
    Router::new()
        .route(
            "/hello", 
            get(handlers::hello::hello).with_state(state)
        )
}
```

Por fim, podemos usar o extrator `State` do axum para extrair o estado que
passámos na configuração do roteador anterior:

```rust
use crate::state::ApplicationState;
use axum::extract::State;
use axum::http::StatusCode;
use std::sync::Arc;

pub async fn hello(
    State(state): State<Arc<ApplicationState>>
) -> Result<String, StatusCode> {

    Ok(format!(
        "\nHello world! Using configuration from {}\n\n",
        state
            .settings
            .load()
            .config
            .location
            .clone()
            .unwrap_or("[nowhere]".to_string())
    ))
}
```

E pronto: agora os nossos métodos *handler* conseguem usar o estado da aplicação
e as definições carregadas com ele. Compila a aplicação, executa-a com o
subcomando `serve` e testa o *endpoint* com o `curl`:

```bash
$ curl -v http://127.0.0.1:8080/v1/hello
*   Trying 127.0.0.1:8080...
* Connected to 127.0.0.1 (127.0.0.1) port 8080
> GET /v1/hello HTTP/1.1
> Host: 127.0.0.1:8080
> User-Agent: curl/8.5.0
> Accept: */*
> 
< HTTP/1.1 200 OK
< content-type: text/plain; charset=utf-8
< content-length: 50
< date: Fri, 11 Dec 2026 23:34:21 GMT
< 
* Connection #0 to host 127.0.0.1 left intact

Hello world! Using configuration from [nowhere]

```

Pois, de momento não usamos nenhum ficheiro de configuração ... (Se iniciares a
aplicação com `--config config.json`, a resposta passa a dizer
`Using configuration from config.json`.)

(Se seguiste o capítulo anterior, tens no `serve.rs` a função `wait_for_signals`,
que já não é necessária aqui, podes apagá-la. Voltamos a ligar o recarregamento
da configuração ao servidor no fim deste capítulo.)

### Rastreio (*tracing*)

Podes ter reparado que a nossa aplicação é bastante calada: não escreve
nenhuma informação sobre o que se passa por baixo do capô.

Podemos ativar o rastreio básico para escrever mensagens de registo na consola.
Para isso, temos de acrescentar mais algumas *crates*:

```bash
$ cargo add tracing --package cli_app
$ cargo add tracing-subscriber --features registry,env-filter --package cli_app
$ cargo add tower-http --features trace --package cli_app
```

As novas linhas no `Cargo.toml` ficam assim:

```toml
[dependencies]
...
tower-http = { version = "0.7.1", features = ["trace"] }
tracing = "0.1.44"
tracing-subscriber = { version = "0.3.23", features = ["env-filter", "registry"] }
```

E configura o rastreio no método `start_tokio`, em `commands/serve.rs`:

```rust
use tower_http::trace::TraceLayer;
use tracing::Level;
use tracing::level_filters::LevelFilter;
use tracing_subscriber::layer::SubscriberExt;
use tracing_subscriber::fmt;
use tracing_subscriber::util::SubscriberInitExt;
...

tokio::runtime::Builder::new_multi_thread()
    .enable_all()
    .build()?
    .block_on(async move {
            let subscriber = tracing_subscriber::registry()
                .with(LevelFilter::from_level(Level::TRACE))
                .with(fmt::Layer::default());

            subscriber.init();

            let state = Arc::new(ApplicationState::new(settings.clone()));
            let router = crate::api::configure(state)
                .layer(TraceLayer::new_for_http());
        
        ...
```

Esta configuração cria um *subscriber* (assinante dos eventos de rastreio),
define o nível máximo de rastreio como `TRACE` e acrescenta a camada de
formatação por defeito (a que escreve os eventos de rastreio na consola). Por
fim, inicializamos o *subscriber*.

Além disso, acrescentamos uma `TraceLayer` à configuração do nosso roteador, de
modo a que ela emita eventos de rastreio em cada pedido HTTP.

Agora, se compilares e executares a aplicação outra vez e enviares alguns
pedidos com o curl, vais receber mensagens como estas na consola:

```
2026-12-11T23:34:21.745872Z TRACE axum::serve: connection 127.0.0.1:35246 accepted
2026-12-11T23:34:21.746551Z DEBUG request{method=GET uri=/v1/hello version=HTTP/1.1}: tower_http::trace::on_request: started processing request
2026-12-11T23:34:21.746692Z DEBUG request{method=GET uri=/v1/hello version=HTTP/1.1}: tower_http::trace::on_response: finished processing request latency=0 ms status=200
```

## A camada de serviço

Já definimos um modelo de domínio muito simples no capítulo anterior. Agora vamos
construir uma camada de serviço que consiga tratar as operações CRUD sobre
estas entidades. Na primeira iteração, vamos usar estruturas de dados simples em
memória, e não uma base de dados verdadeira.

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/tokio-hyper-axum/domain-model)

Vamos ter de lidar com o tempo, por isso temos de acrescentar a *crate* `chrono`
às nossas dependências:

```bash
$ cargo add chrono --features serde --package cli_app
```

```toml
[dependencies]
...
chrono = { version = "0.4.46", features = ["serde"] }
```

A *feature* `serde` é necessária se quisermos serializar ou desserializar os
tipos de data e hora.

Vamos criar as nossas *structs* de modelo! Cria um novo ficheiro em `cli_app/src`
chamado `model.rs` e referencia-o a partir do `lib.rs`:

```rust
pub mod model;
```

No `model.rs`, temos primeiro de criar dois *enums*: um para o estado do
utilizador e outro para o estado do artigo:

```rust
use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};

#[derive(Copy, Clone, Serialize, Deserialize)]
pub enum UserStatus {
    Active = 1,
    Blocked = 2,
}

#[derive(Copy, Clone, Serialize, Deserialize)]
pub enum PostStatus {
    Draft = 1,
    Published = 2,
}
```

As implementações das *traits* `Copy` e `Clone` permitem-nos criar cópias destes
valores do *enum*. As implementações de `Serialize` e `Deserialize` vão ser
necessárias quando tivermos de desserializar um JSON recebido num `Post`, por
exemplo, ou quando tivermos de serializar um `Post` numa resposta JSON.

Agora cria as nossas duas estruturas de entidades:

```rust
#[derive(Clone, Serialize)]
pub struct User {
    pub id: i64,
    pub username: String,
    pub password: String,
    pub status: UserStatus,
    pub created: DateTime<Utc>,
    pub updated: DateTime<Utc>,
    pub last_login: Option<DateTime<Utc>>,
}

#[derive(Clone, Serialize)]
pub struct Post {
    pub id: i64,
    pub author_id: i64,
    pub slug: String,
    pub title: String,
    pub content: String,
    pub status: PostStatus,
    pub created: DateTime<Utc>,
    pub updated: DateTime<Utc>,
}
```

A propriedade `last_login` do `User` é opcional, porque não vai ter valor até o
utilizador iniciar sessão pela primeira vez.

Como podes ver, usámos o tipo `DateTime` para guardar o momento de eventos como a
criação, a modificação e o início de sessão. O parâmetro de tipo `Utc` indica
que vamos guardar todos os dados relacionados com o tempo no fuso horário UTC.
Isto pode ser facilmente convertido para os fusos horários locais necessários.

Não podemos implementar aqui a *trait* `Copy`, porque as nossas estruturas
contêm *strings*, por isso recorremos à *trait* `Clone`.

Agora já temos o nosso modelo de dados, mas temos de guardar esses dados em
algum lado. Vamos tentar manter as coisas simples por agora, por isso não vamos
usar persistência, mas guardar os dados apenas em memória.

Uma estrutura como esta pode ser uma opção:

```rust
pub struct InMemoryPostStore {
    pub counter: i64,
    pub items: HashMap<i64, Post>,
}
```

Vamos usar o `counter` para gerar um identificador único para as nossas
instâncias de `Post` e guardar as instâncias no mapa `items`.

Um problema desta estrutura: não é segura para *threads* e temos de a partilhar
entre várias *threads* (porque usamos um *runtime* assíncrono com várias
*threads*).

Vamos envolver este armazenamento num serviço que o protege com um `Mutex`.
Usamos o `Mutex` do tokio (`tokio::sync::Mutex`), porque o seu método `lock()` é
assíncrono: enquanto espera pelo bloqueio, não bloqueia a *thread* do executor.

```rust
use tokio::sync::Mutex;

pub struct InMemoryPostService {
    data: Mutex<InMemoryPostStore>,
}
```

Agora esta estrutura de dados já pode ser passada com segurança entre várias
*threads*. Para podermos instanciar o serviço, vamos implementar-lhe a *trait*
`Default`:

```rust
impl Default for InMemoryPostService {
    fn default() -> Self {
        Self {
            data: Mutex::new(InMemoryPostStore {
                counter: 0,
                items: Default::default(),
            }),
        }
    }
}
```

Inicializamos o serviço com o `counter` a zero e um mapa `items` vazio, e
envolvemos tudo num `Mutex`.

Mais tarde vamos usar implementações mais complicadas deste serviço, mas
podemos assumir que a sua interface vai ser bastante parecida com a da
implementação atual. Vamos definir uma *trait* para isso:

```rust
#[allow(async_fn_in_trait)]
pub trait PostService {
    async fn get_all_posts(&self) -> anyhow::Result<Vec<Post>>;
    async fn get_post_by_id(&self, id: i64) -> anyhow::Result<Post>;
    async fn get_post_by_slug(&self, name: &str) -> anyhow::Result<Post>;
    async fn create_post(&self, req: CreatePostRequest) -> anyhow::Result<Post>;
    async fn update_post(&self, id: i64, req: UpdatePostRequest) -> anyhow::Result<Post>;
    async fn delete_post(&self, id: i64) -> anyhow::Result<()>;
}
```

Os métodos assíncronos em *traits* não são algo que devas usar em bibliotecas
por agora, mas são aceitáveis em aplicações. É por isso que silenciamos o aviso
sobre eles. (Se retirares o `#[allow(async_fn_in_trait)]`, o compilador avisa
que os métodos assíncronos em *traits* públicas "são desaconselhados, porque
não é possível especificar *traits* automáticas, como o `Send`, no *future*".)

Definimos algumas operações simples:

- listar todos os artigos disponíveis
- obter um artigo pelo seu identificador numérico único
- procurar um artigo pelo seu *slug*
- criar um artigo
- atualizar um artigo
- apagar um artigo

Como podes ver, a entrada das operações de criação e atualização não é uma
entidade `Post`, mas as novas estruturas `CreatePostRequest` e
`UpdatePostRequest`. Porquê? Porque, quando queremos iniciar a criação de um
`Post`, não conhecemos todas as suas propriedades. O momento de criação e o
campo `id`, por exemplo, são preenchidos automaticamente por nós. O mesmo na
atualização: não vamos poder alterar todas as propriedades de um `Post`.

Estas duas estruturas são simples, e a sua implementação do `Deserialize`
permite-nos receber os dados em JSON:

```rust
use serde::Deserialize;

#[derive(Deserialize)]
pub struct CreatePostRequest {
    pub author_id: i64,
    pub slug: String,
    pub title: String,
    pub content: String,
    pub status: PostStatus,
}

#[derive(Deserialize)]
pub struct UpdatePostRequest {
    pub slug: String,
    pub title: String,
    pub content: String,
    pub status: PostStatus,
}
```

Devolvemos sempre um `anyhow::Result` dos nossos métodos, porque estas
operações podem falhar e a aplicação tem de tratar as falhas mais tarde.

Vamos ver a implementação! Cria um diretório chamado `services` em
`cli_app/src` e, dentro dele, um ficheiro chamado `post.rs`. Depois cria
também um ficheiro chamado `mod.rs` e referencia nele o módulo `post`:

```rust
pub mod post;
```

Referencia também o módulo `services` a partir do `lib.rs`:

```rust
pub mod services;
```

Agora acrescenta-lhe a *trait* `PostService`, as *structs* `InMemoryPostStore` e
`InMemoryPostService` e as duas estruturas de pedido acima.

Comecemos a implementação da *trait* `PostService` para o `InMemoryPostService`:

```rust
impl PostService for InMemoryPostService {
    async fn get_all_posts(&self) -> anyhow::Result<Vec<Post>> {
        let data = self.data.lock().await;
        Ok(data.items.values().map(|post| (*post).clone()).collect())
    }
    ...
}
```

Primeiro bloqueamos o *mutex*, depois percorremos os valores guardados no
`HashMap` e devolvemos um clone de cada artigo num `Vec`. Porquê os clones?
Porque os chamadores do nosso serviço não podem manter referências diretas para
dentro do nosso mapa protegido pelo *mutex*. Isso violaria as regras do
verificador de empréstimos. O *mutex* bloqueado é libertado automaticamente
quando `data` sai de âmbito (quando retornamos do método `get_all_posts`).

Agora, a procura de um único artigo, pelo id ou pelo *slug*:

```rust
async fn get_post_by_id(&self, id: i64) -> anyhow::Result<Post> {
    let data = self.data.lock().await;

    match data.items.get(&id) {
        Some(post) => Ok((*post).clone()),
        None => anyhow::bail!("Post not found: {}", id),
    }
}

async fn get_post_by_slug(&self, slug: &str) -> anyhow::Result<Post> {
    let data = self.data.lock().await;
    for (_id, post) in data.items.iter() {
        if post.slug == slug {
            return Ok(post.clone());
        }
    }

    anyhow::bail!("Post not found: {}", slug)
}    
```

Como podes ver, devolvemos um erro quando o artigo não é encontrado. Para
procurar pelo *slug*, temos de percorrer os elementos do mapa e verificá-los um
a um. Isto não é muito eficiente, mas é suficientemente bom por agora.

Para criar um artigo, passamos uma estrutura `CreatePostRequest`:

```rust
async fn create_post(&self, req: CreatePostRequest) -> anyhow::Result<Post> {
    let mut data = self.data.lock().await;
    data.counter += 1;
    let ts = chrono::offset::Utc::now();
    let post = Post {
        id: data.counter,
        author_id: req.author_id,
        slug: req.slug,
        title: req.title,
        content: req.content,
        status: req.status,
        created: ts,
        updated: ts,
    };

    data.items.insert(post.id, post);

    match data.items.get(&data.counter) {
        None => {
            anyhow::bail!("Post not found: {}", data.counter)
        }
        Some(post) => Ok(post.clone()),
    }
}
```

Incrementamos o contador para obter um novo identificador único, obtemos a hora
atual e preenchemos a instância de `Post` com todos os dados. Por fim,
inserimos o artigo criado no mapa. A operação de inserção consome a nossa
instância de `Post`, por isso não a podemos devolver diretamente. Temos duas
opções: criar um clone antes da inserção ou procurar o artigo inserido no mapa e
fazer o clone desse. Implementei esta última, mas podes usar as duas abordagens.

Agora, no método de atualização, atualizamos diretamente a instância guardada:

```rust
async fn update_post(&self, id: i64, req: UpdatePostRequest) -> anyhow::Result<Post> {
    let mut data = self.data.lock().await;
    let post = data
        .items
        .get_mut(&id)
        .ok_or(anyhow::anyhow!("Post not found: {}", id))?;

    post.slug = req.slug;
    post.title = req.title;
    post.content = req.content;
    post.status = req.status;
    post.updated = chrono::offset::Utc::now();

    Ok(post.clone())
}
```

O método `data.items.get_mut()` devolve uma referência mutável para a instância
de `Post` guardada. Além dos campos recebidos, atualizamos também o momento da
última modificação (`updated`). No fim do método devolvemos outra vez um clone
do artigo.

Por fim, a última operação da lista CRUD:

```rust
async fn delete_post(&self, id: i64) -> anyhow::Result<()> {
    let mut data = self.data.lock().await;
    match data.items.remove(&id) {
        None => {
            anyhow::bail!("Post not found: {}", id)
        }
        Some(_) => Ok(()),
    }
}
```

Aqui não temos nada para devolver em caso de eliminação bem-sucedida.

Agora, como exercício, podes implementar o `InMemoryUserService` para guardar
os utilizadores da mesma forma que fizemos para os artigos. Podes encontrar a
solução nos exemplos de código do livro. Para o poderes comparar com a tua,
aqui fica uma solução possível, em `services/user.rs` (não te esqueças de
acrescentar `pub mod user;` ao `services/mod.rs`):

```rust
use crate::model::{User, UserStatus};
use std::collections::HashMap;
use tokio::sync::Mutex;

pub struct CreateUserRequest {
    pub username: String,
    pub password: String,
    pub status: UserStatus,
}

#[allow(async_fn_in_trait)]
pub trait UserService {
    async fn get_all_users(&self) -> anyhow::Result<Vec<User>>;
    async fn get_user_by_id(&self, id: i64) -> anyhow::Result<User>;
    async fn get_user_by_name(&self, name: &str) -> anyhow::Result<User>;
    async fn create_user(&self, req: CreateUserRequest) -> anyhow::Result<User>;
}

pub struct InMemoryUserStore {
    pub counter: i64,
    pub items: HashMap<i64, User>,
}

pub struct InMemoryUserService {
    data: Mutex<InMemoryUserStore>,
}

impl Default for InMemoryUserService {
    fn default() -> Self {
        Self {
            data: Mutex::new(InMemoryUserStore {
                counter: 0,
                items: Default::default(),
            }),
        }
    }
}

impl UserService for InMemoryUserService {
    async fn get_all_users(&self) -> anyhow::Result<Vec<User>> {
        let data = self.data.lock().await;
        Ok(data.items.values().cloned().collect())
    }

    async fn get_user_by_id(&self, id: i64) -> anyhow::Result<User> {
        let data = self.data.lock().await;
        match data.items.get(&id) {
            Some(user) => Ok(user.clone()),
            None => anyhow::bail!("User not found: {}", id),
        }
    }

    async fn get_user_by_name(&self, name: &str) -> anyhow::Result<User> {
        let data = self.data.lock().await;
        match data.items.values().find(|user| user.username == name) {
            Some(user) => Ok(user.clone()),
            None => anyhow::bail!("User not found: {}", name),
        }
    }

    async fn create_user(&self, req: CreateUserRequest) -> anyhow::Result<User> {
        let mut data = self.data.lock().await;
        data.counter += 1;
        let ts = chrono::offset::Utc::now();
        let user = User {
            id: data.counter,
            username: req.username,
            password: req.password,
            status: req.status,
            created: ts,
            updated: ts,
            last_login: None,
        };

        data.items.insert(user.id, user.clone());

        Ok(user)
    }
}
```

Por fim, temos de estender o nosso `ApplicationState` com os novos serviços:

```rust
use crate::services::post::InMemoryPostService;
use crate::services::user::InMemoryUserService;
use crate::settings::Settings;
use arc_swap::ArcSwap;
use std::sync::Arc;

pub struct ApplicationState {
    pub settings: ArcSwap<Settings>,
    pub user_service: Arc<InMemoryUserService>,
    pub post_service: Arc<InMemoryPostService>,
}

impl ApplicationState {
    pub fn new(settings: Settings) -> Self {
        Self {
            settings: ArcSwap::from_pointee(settings),
            user_service: Arc::new(InMemoryUserService::default()),
            post_service: Arc::new(InMemoryPostService::default()),
        }
    }

    ...
}
```

Agora a nossa aplicação está pronta para guardar artigos na memória do processo,
por isso podemos começar a implementação dos *endpoints* da API para eles.

## *Endpoints* CRUD básicos

**CRUD** é a abreviatura de *Create, Read, Update, Delete* (criar, ler,
atualizar, apagar). São as operações básicas sobre uma entidade no estilo de API
REST.

A estrutura de URLs recomendada para estas operações:

- `GET /v1/posts` - lista todos os artigos ou consulta um subconjunto deles
- `GET /v1/posts/{id}` - obtém um artigo específico
- `POST /v1/posts` - cria um novo artigo
- `PUT /v1/posts/{id}` - atualiza um artigo existente
- `DELETE /v1/posts/{id}` - apaga um artigo

Para implementar esta estrutura de URLs, temos de estender o `src/api/v1.rs`:

```rust
pub fn configure(state: Arc<ApplicationState>) -> Router {
    Router::new()
        .route(
            "/hello",
            get(handlers::hello::hello).with_state(state.clone()),
        )
        .route(
            "/posts",
            post(handlers::posts::create).with_state(state.clone()),
        )
        .route(
            "/posts",
            get(handlers::posts::list).with_state(state.clone()),
        )
        .route(
            "/posts/{id}",
            get(handlers::posts::get).with_state(state.clone()),
        )
        .route(
            "/posts/{id}",
            put(handlers::posts::update).with_state(state.clone()),
        )
        .route(
            "/posts/{id}",
            delete(handlers::posts::delete).with_state(state),
        )
}
```

- o *handler* `posts::create` responde aos pedidos `POST`,
- o *handler* `posts::list` responde aos pedidos `GET /v1/posts`
- o *handler* `posts::get` responde aos pedidos `GET /v1/posts/{id}`
- o *handler* `posts::update` responde aos pedidos `PUT`
- por fim, o *handler* `posts::delete` responde aos pedidos `DELETE`

Como podes ver, o padrão do URL pode incluir marcadores, como `{id}` - os
*handlers* recebem estes parâmetros através dos chamados extratores
(*extractors*). Os pedidos `POST` e `PUT` têm de conter um corpo de pedido em
JSON, e os métodos *handler* apropriados também recebem o pedido já
interpretado através de extratores.

Os *handlers* abaixo devolvem um `AppError` quando algo corre mal. Já
conhecemos o `AppError` do capítulo anterior; aqui vamos estendê-lo para
guardar também o código de estado HTTP que a resposta de erro deve ter. Cria o
ficheiro `src/api/error.rs` (e acrescenta `pub mod error;` ao `src/api/mod.rs`):

```rust
use axum::http::StatusCode;
use axum::response::{IntoResponse, Response};

pub struct AppError(StatusCode, anyhow::Error);

// Qualquer erro do anyhow converte-se num erro 500 (Internal Server Error).
impl From<anyhow::Error> for AppError {
    fn from(value: anyhow::Error) -> Self {
        Self(StatusCode::INTERNAL_SERVER_ERROR, value)
    }
}

// Quando queremos outro código de estado, indicamo-lo explicitamente.
impl From<(StatusCode, anyhow::Error)> for AppError {
    fn from((status, error): (StatusCode, anyhow::Error)) -> Self {
        Self(status, error)
    }
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        (self.0, format!("{:#}", self.1)).into_response()
    }
}
```

Vamos agora ver as implementações! Primeiro temos de criar um novo ficheiro
chamado `posts.rs` em `src/api/handlers` e referenciar o módulo em
`handlers/mod.rs`:

```rust
pub mod posts;
```

Agora, no `posts.rs`, começa pelos `use` necessários e pelo *handler* `create`:

```rust
use crate::api::error::AppError;
use crate::api::response::posts::{ListPostsResponse, SinglePostResponse};
use crate::services::post::{CreatePostRequest, PostService, UpdatePostRequest};
use crate::state::ApplicationState;
use axum::extract::{Path, State};
use axum::http::StatusCode;
use axum::Json;
use std::sync::Arc;

pub async fn create(
    State(state): State<Arc<ApplicationState>>,
    Json(payload): Json<CreatePostRequest>,
) -> Result<Json<SinglePostResponse>, AppError> {
    let post = state.post_service.create_post(payload).await?;

    let response = SinglePostResponse { data: post };

    Ok(Json(response))
}
```

O primeiro parâmetro da função *handler* é o extrator `State`, que recebe o
estado da aplicação que passámos com o método `.with_state()`.

O segundo parâmetro é um extrator `Json`. O `CreatePostRequest` já foi definido
em `services/post.rs`. Implementa a *trait* `Deserialize`, por isso a *framework*
axum consegue desserializar o corpo do pedido JSON para ele, usando o extrator
`Json`. Só temos de passar o pedido ao `post_service` e tratar a sua resposta. O
extrator `Json` pode falhar quando o corpo do pedido não é um documento JSON
válido ou quando o seu conteúdo não corresponde à estrutura de
`CreatePostRequest`. Neste caso o axum devolve uma resposta de erro do cliente:
`400 Bad Request` se o JSON tiver erros de sintaxe, `422 Unprocessable Entity`
se o JSON for válido mas faltarem campos ou tiverem o tipo errado e
`415 Unsupported Media Type` se o pedido não trouxer o cabeçalho
`Content-Type: application/json`. Também tratamos os potenciais erros do
`post_service`: o operador `?` converte-os num `AppError`, e isso resulta numa
resposta `500 Internal Server Error`.

Se tudo correr bem, devolvemos o artigo acabado de criar em JSON, mas embebido
numa estrutura chamada `SinglePostResponse`. Definimos esta *struct* em
`api/response/posts.rs`:

```rust
use crate::model::Post;
use serde::Serialize;

#[derive(Serialize)]
pub struct SinglePostResponse {
    pub data: Post,
}
```

É simplesmente um contentor para um único artigo. No futuro vamos provavelmente
estender esta estrutura com alguns metadados. Tem uma "irmã", chamada
`ListPostsResponse`, que consegue devolver vários artigos num *array*:

```rust
#[derive(Serialize)]
pub struct ListPostsResponse {
    pub data: Vec<Post>,
}
```

(Não te esqueças dos ficheiros `src/api/response/mod.rs`, com `pub mod posts;`,
e da declaração `pub mod response;` no `src/api/mod.rs`.)

O *handler* `update` é bastante parecido:

```rust
pub async fn update(
    State(state): State<Arc<ApplicationState>>,
    Path(id): Path<i64>,
    Json(payload): Json<UpdatePostRequest>,
) -> Result<Json<SinglePostResponse>, AppError> {
    let post = state.post_service.update_post(id, payload).await?;

    let response = SinglePostResponse { data: post };

    Ok(Json(response))
}
```

O extrator `Path` recebe o elemento `{id}` do caminho do pedido, o extrator
`Json` interpreta agora o corpo como um `UpdatePostRequest` e devolvemos o
artigo atualizado da mesma forma que antes. O extrator `Path` pode falhar se o
elemento `{id}` não for um número: isso resulta numa resposta
`400 Bad Request`.

O *handler* `delete` não tem corpo no pedido nem na resposta:

```rust
pub async fn delete(
    State(state): State<Arc<ApplicationState>>,
    Path(id): Path<i64>,
) -> Result<Json<()>, AppError> {
    state.post_service.delete_post(id).await?;

    Ok(Json(()))
}
```

O *handler* `list` não recebe parâmetros extra e devolve uma
`ListPostsResponse`, aquela que embebe um *array* de artigos:

```rust
pub async fn list(
    State(state): State<Arc<ApplicationState>>,
) -> Result<Json<ListPostsResponse>, AppError> {
    let posts = state.post_service.get_all_posts().await?;

    let response = ListPostsResponse { data: posts };

    Ok(Json(response))
}
```

Por fim, o *handler* `get` recebe o parâmetro de caminho `{id}` através do
extrator `Path`:

```rust
pub async fn get(
    State(state): State<Arc<ApplicationState>>,
    Path(id): Path<i64>,
) -> Result<Json<SinglePostResponse>, AppError> {
    let post = state.post_service.get_post_by_id(id).await;

    match post {
        Ok(post) => {
            let response = SinglePostResponse { data: post };

            Ok(Json(response))
        }
        Err(e) => Err(AppError::from((StatusCode::NOT_FOUND, e))),
    }
}
```

e devolve um único artigo na resposta ou `404 Not Found` quando nenhum artigo
corresponde ao pedido.

## Autenticação

Até agora conseguimos criar alguns *endpoints* CRUD básicos para o nosso serviço
de blogue. Agora temos de implementar a autenticação e a autorização.

Vamos tentar iniciar sessão (*login*) de um utilizador num novo *endpoint* da API,
`POST /v1/login`, e devolver, em caso de sucesso, um *token* JWT que certifica a
sua identidade. Um consumidor da API poderá usar esse *token* JWT nas chamadas
seguintes para se autenticar.

Um *token* JWT empacota um conjunto de informações (*claims*) num objeto JSON
pequeno e fácil de transmitir. Isto torna-o perfeito para cenários como a
autenticação na web. Os JWT são assinados digitalmente, com uma chave secreta
(HMAC) ou com um par de chaves pública/privada (RSA ou ECDSA). Esta assinatura
garante que a informação dentro do *token* não foi adulterada. Quando inicias
sessão num sistema, o servidor pode gerar um JWT e enviá-lo de volta ao teu
navegador. O teu navegador inclui então esse JWT nos pedidos seguintes, como
*token* Bearer, para provar a tua identidade.

Um JWT tem três partes separadas por pontos:

**Cabeçalho (*Header*)**: contém metadados sobre o próprio *token*:

- `alg`: o algoritmo de assinatura (por exemplo, HMAC SHA256, RS256)
- `typ`: especifica que este é um *token* JWT

**Carga (*Payload*)**: a parte principal, onde vivem os teus dados. Inclui
*claims* como:

- `iss`: emissor do *token*
- `sub`: assunto do *token* (muitas vezes o identificador do utilizador)
- `exp`: momento de expiração do *token*
- `iat`: momento de emissão

ou quaisquer outros dados personalizados, consoante o teu caso de uso.

**Assinatura (*Signature*)**: verifica a integridade do *token*. É calculada
combinando o cabeçalho codificado, a carga codificada, um segredo (ou chave
privada) e o algoritmo especificado.

A principal vantagem do JWT é ser *stateless* (sem estado). O servidor não
precisa de guardar dados de sessão. Isto facilita o escalamento e a utilização
num ambiente distribuído.

Para testar a autenticação JWT, vamos acrescentar autorização ao *endpoint*
`POST /v1/posts` da API, para que só utilizadores autorizados possam submeter
novos artigos.

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/tokio-hyper-axum/login)

Primeiro, temos de acrescentar novas dependências ao `cli_app/Cargo.toml`:

```bash
$ cargo add jsonwebtoken --features rust_crypto --package cli_app
$ cargo add argon2 --package cli_app
```

```toml
[dependencies]
...
argon2 = "0.6.0"
jsonwebtoken = { version = "12.0.0", features = ["rust_crypto"] }
```

Vamos usar a `jsonwebtoken` para gerar e validar os *tokens* JWT e a `argon2`
para tratar das palavras-passe. (A partir da versão 10, a `jsonwebtoken` obriga
a escolher o *backend* criptográfico com uma *feature*: `rust_crypto`, em Rust
puro, ou `aws_lc_rs`.)

Temos de estender a estrutura do nosso projeto: acrescenta uma pasta `request`
em `src/api` e a declaração de módulo apropriada no `src/api/mod.rs`:

```rust
// ...
pub mod request;
// ...
```

Cria uma nova *struct* para o pedido de início de sessão em
`src/api/request/login.rs`:

```rust
use serde::Deserialize;

#[derive(Deserialize)]
pub struct LoginRequest {
    pub username: String,
    pub password: String,
}
```

A macro `Deserialize` garante que conseguimos desserializar este pedido a partir
de JSON.

Acrescenta também um ficheiro `mod.rs` em `src/api/request`, que referencia o
módulo `login`:

```rust
pub mod login;
```

Cria uma nova *struct* para a resposta ao início de sessão em
`src/api/response/login.rs`:

```rust
use serde::Serialize;

#[derive(Serialize)]
pub struct LoginResponse {
    pub status: String,
    pub token: String,
}
```

A macro `Serialize` garante que conseguimos serializar esta resposta em JSON.

E a declaração de módulo apropriada em `src/api/response/mod.rs`:

```rust
pub mod login;
```

Também vamos precisar de uma *struct* para guardar as *claims* do *token* JWT.
Pu-la também no `response/mod.rs`:

```rust
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct TokenClaims {
    pub sub: String,
    pub iat: usize,
    pub exp: usize,
}
```

O campo `sub` é o assunto do *token* (geralmente o nome de utilizador ou o seu
identificador), o campo `iat` guarda o *timestamp* Unix do momento de geração do
*token* e o campo `exp` guarda o *timestamp* Unix do momento da sua expiração.

Para criar um *endpoint* de início de sessão, temos de estender a declaração da
nossa API em `src/api/v1.rs`:

```rust
// ...
    .route(
        "/posts/{id}",
        delete(handlers::posts::delete).with_state(state.clone()),
    )
    .route(
        "/login", 
        post(handlers::login::login).with_state(state)
    )
```

E implementar a funcionalidade de início de sessão em
`src/api/handlers/login.rs`:

```rust
use crate::api::request::login::LoginRequest;
use crate::api::response::login::LoginResponse;
use crate::api::response::TokenClaims;
use crate::state::ApplicationState;
use axum::extract::State;
use axum::http::StatusCode;
use axum::Json;
use jsonwebtoken::{encode, EncodingKey, Header};
use std::sync::Arc;

pub async fn login(
    State(_state): State<Arc<ApplicationState>>,
    Json(payload): Json<LoginRequest>,
) -> Result<Json<LoginResponse>, StatusCode> {

    ...

}
```

Não te esqueças de acrescentar a linha `pub mod login;` ao
`src/api/handlers/mod.rs`!

Vamos ver os `use`: as *structs* `LoginRequest` e `LoginResponse` são para os
dados do pedido e da resposta, respetivamente. Já expliquei também o
`TokenClaims`. Já usámos o `State`, o `ApplicationState`, o `StatusCode` e o
extrator `Json`, por isso deves conhecê-los. Vou tratar da `jsonwebtoken` daqui
a pouco.

Por agora vou implementar uma função de início de sessão fictícia, que devolve
sempre sucesso, sem verificar a palavra-passe.

Vamos precisar de alguns dados para preencher a estrutura `TokenClaims`:

```rust
pub async fn login(
    State(_state): State<Arc<ApplicationState>>,
    Json(payload): Json<LoginRequest>,
) -> Result<Json<LoginResponse>, StatusCode> {

    let now = chrono::Utc::now();
    let iat = now.timestamp() as usize;
    let exp = (now + chrono::Duration::minutes(60)).timestamp() as usize;
    let claims = TokenClaims {
        sub: payload.username,
        exp,
        iat,
    };

    // ...
}
```

Usamos o `chrono` para obter o *timestamp* atual e convertê-lo em `usize` para o
campo `iat`. O campo `exp` é semelhante: o *timestamp* atual mais 60 minutos
(mais à frente vamos usar um parâmetro de *timeout* configurável). Por agora, o
assunto do *token* guarda o nome de utilizador.

O passo seguinte é codificar o *token*:

```rust
let secret = "secret";

let key = EncodingKey::from_secret(secret.as_bytes()).unwrap();
let token = encode(&Header::default(), &claims, &key).unwrap();

let response = LoginResponse {
    status: "success".to_string(),
    token,
};

Ok(Json(response))
```

O segredo não é lá muito secreto neste caso; vamos lê-lo da configuração mais à
frente. (Na `jsonwebtoken` 12, o `EncodingKey::from_secret` devolve um
`Result`, por isso, para já, usamos `unwrap()`; daqui a pouco tratamos os erros
como deve ser.) Por fim, devolvemos o *token* na resposta.

Agora estende a nossa configuração para acrescentar um *timeout* do *token* e um
segredo do *token* (`src/settings.rs`):

```rust
pub struct Settings {
    #[serde(default)]
    pub config: ConfigInfo,
    #[serde(default)]
    pub database: Database,
    #[serde(default)]
    pub logging: Logging,
    pub token_secret: Option<String>,
    pub token_timeout_seconds: Option<i64>,
}
```

para os podermos usar no *handler* de início de sessão:

```rust
let secret = state
    .settings
    .load()
    .token_secret
    .clone()
    .unwrap_or("secret".to_string());
let timeout = state
    .settings
    .load()
    .token_timeout_seconds
    .unwrap_or(3600);
```

(E, em vez dos 60 minutos fixos, calculamos o momento de expiração com
`chrono::Duration::seconds(timeout)`.)

Para acrescentar autenticação aos *endpoints*, temos de implementar um
*middleware*:

```rust
pub async fn auth(
    State(state): State<Arc<ApplicationState>>,
    mut req: Request<Body>,
    next: Next,
) -> Result<impl IntoResponse, AppError> {
  // TBD
}
```

O *middleware* recebe o estado da aplicação, para poder ler a configuração da
aplicação, etc. Recebe também o pedido HTTP, para poder extrair dele o cabeçalho
`Authorization`. O parâmetro `next` é o *middleware* seguinte na cadeia de
*middlewares* do axum.

O *middleware* devolve uma resposta de erro ou chama o *middleware* seguinte na
cadeia.

Para implementar este *middleware*, cria um novo diretório em `src/api`, chamado
`middleware`, e um ficheiro `auth.rs` dentro dele. Acrescenta a declaração de
módulo apropriada ao `src/api/middleware/mod.rs`:

```rust
pub mod auth;
```

Referencia também o módulo `middleware` a partir do `src/api/mod.rs`:

```rust
pub mod middleware;
```

Primeiro, temos de extrair o *token* do cabeçalho `Authorization`:

```rust
let token = req
    .headers()
    .get(header::AUTHORIZATION)
    .and_then(|auth_header| auth_header.to_str().ok())
    .and_then(|auth_value| {
        auth_value
            .strip_prefix("Bearer ")
            .map(|stripped| stripped.to_owned())
    });
```

Tentamos obter o valor do cabeçalho, convertê-lo em *string* e depois retirar-lhe
o prefixo `Bearer `. Se tudo correr bem, ficamos com o valor do *token*.

Devolve um erro se o *token* estiver em falta:

```rust
let token = token.ok_or_else(|| {
    AppError::from((
        StatusCode::UNAUTHORIZED, 
        anyhow::anyhow!("Missing bearer token")
    ))
})?;
```

Agora carrega o segredo das definições e valida o *token*:

```rust
let secret = state
    .settings
    .load()
    .token_secret
    .clone()
    .unwrap_or("secret".to_string());

let key = DecodingKey::from_secret(secret.as_bytes()).context("invalid token secret")?;

let claims = decode::<TokenClaims>(&token, &key, &Validation::default())
    .map_err(|_| {
        AppError::from((
            StatusCode::UNAUTHORIZED, 
            anyhow::anyhow!("Invalid bearer token")
        ))
    })?
    .claims;
```

(O `.context(...)` vem de `use anyhow::Context;`.) A configuração por defeito da
`Validation` garante que o algoritmo de encriptação é o `HS256` e que o *token*
não expirou. Devolvemos um erro se a validação falhar. Por fim, acrescentamos as
*claims* ao pedido, como extensão, e chamamos o *middleware* seguinte da cadeia:

```rust
req.extensions_mut().insert(claims);
Ok(next.run(req).await)
```

Esta extensão vai ser o primeiro parâmetro da função *handler*:
`Extension(_claims): Extension<TokenClaims>,`. Neste caso ignoramos as *claims*,
mas o *handler* poderia implementar regras de autorização mais complexas com base
no valor `sub` do *token* (que contém o nome de utilizador).

O *token* pode ser mais complexo e incluir propriedades adicionais do
utilizador, como papéis (*roles*), etc. Isto pode ser útil para regras de
autorização mais complexas.

Agora temos de acrescentar o *middleware* à configuração do roteador em
`src/api/v1.rs`. No *endpoint* `POST /posts`, por exemplo:

```rust
    .route(
        "/posts",
        post(handlers::posts::create)
            .with_state(state.clone())
            .route_layer(middleware::from_fn_with_state(state.clone(), auth)),
    )
```

e modifica a função *handler* para receber as *claims* do *token*:

```rust
pub async fn create(
    Extension(_claims): Extension<TokenClaims>,
    State(state): State<Arc<ApplicationState>>,
    Json(payload): Json<CreatePostRequest>,
) -> Result<Json<SinglePostResponse>, AppError> {
    let post = state.post_service.create_post(payload).await?;

    let response = SinglePostResponse { data: post };

    Ok(Json(response))
}
```

(Com `use axum::Extension;` e `use crate::api::response::TokenClaims;`.)

Para implementar um método `login` mais realista, vamos verificar a existência do
utilizador no `user_service`:

```rust
pub async fn login(
    State(state): State<Arc<ApplicationState>>,
    Json(payload): Json<LoginRequest>,
) -> Result<Json<LoginResponse>, AppError> {
    let user = match state.user_service.get_user_by_name(&payload.username).await {
        Ok(user) => user,
        Err(_) => {
            return Err(AppError::from((
                StatusCode::UNAUTHORIZED,
                anyhow::anyhow!("Invalid username or password"),
            )))
        }
    };
    ...
}
```

Isto pode ser estendido para verificar também a palavra-passe do utilizador. Numa
implementação ingénua, comparando simplesmente a palavra-passe com um valor
guardado. Numa implementação mais realista, usando *hashes* de palavras-passe,
com a *crate* `argon2`, por exemplo. Uma forma de encriptar uma palavra-passe (em
`src/password.rs`, que referencias no `lib.rs` com `pub mod password;`):

```rust
use anyhow::anyhow;
use argon2::Argon2;
use argon2::password_hash::PasswordHasher;

pub fn encrypt_password(password: &str) -> anyhow::Result<String> {
    let argon2 = Argon2::default();

    if let Ok(hash) = argon2.hash_password(password.as_bytes()) {
        Ok(hash.to_string())
    } else {
        Err(anyhow!("Failed to hash password"))
    }
}
```

e para a verificar:

```rust
use argon2::password_hash::phc::PasswordHash;
use argon2::password_hash::PasswordVerifier;

pub fn validate_password(password: &str, hash: &str) -> anyhow::Result<()> {
    let argon2 = Argon2::default();
    let parsed_hash = PasswordHash::new(hash).map_err(|e| anyhow!(e.to_string()))?;

    argon2
        .verify_password(password.as_bytes(), &parsed_hash)
        .map_err(|_e| anyhow!("Failed to verify password"))
}
```

(Nas versões anteriores da `argon2`, era preciso gerar à mão um *salt* aleatório
com o `SaltString` e o `OsRng`. Na versão 0.6, o `hash_password` gera sozinho um
*salt* aleatório e as *hashes* usam o formato PHC, do módulo `phc` da
`password_hash`.)

Um aviso prático: o Argon2 é propositadamente lento, e numa compilação de
depuração (`cargo build`, sem `--release`) é ainda muito mais lento. Nos nossos
testes, uma verificação de palavra-passe demorava cerca de 425 milissegundos em
modo de depuração. Não te assustes, numa compilação `--release` é bastante
mais rápido.

Juntando tudo, o *handler* de início de sessão fica assim:

```rust
pub async fn login(
    State(state): State<Arc<ApplicationState>>,
    Json(payload): Json<LoginRequest>,
) -> Result<Json<LoginResponse>, AppError> {
    let invalid_login = || {
        AppError::from((
            StatusCode::UNAUTHORIZED,
            anyhow::anyhow!("Invalid username or password"),
        ))
    };

    let user = state
        .user_service
        .get_user_by_name(&payload.username)
        .await
        .map_err(|_| invalid_login())?;

    validate_password(&payload.password, &user.password).map_err(|_| invalid_login())?;

    let secret = state
        .settings
        .load()
        .token_secret
        .clone()
        .unwrap_or("secret".to_string());
    let timeout = state.settings.load().token_timeout_seconds.unwrap_or(3600);

    let now = chrono::Utc::now();
    let iat = now.timestamp() as usize;
    let exp = (now + chrono::Duration::seconds(timeout)).timestamp() as usize;
    let claims = TokenClaims {
        sub: user.username,
        exp,
        iat,
    };

    let key = EncodingKey::from_secret(secret.as_bytes()).context("invalid token secret")?;
    let token = encode(&Header::default(), &claims, &key).context("failed to encode the token")?;

    let response = LoginResponse {
        status: "success".to_string(),
        token,
    };

    Ok(Json(response))
}
```

Repara que devolvemos a mesma mensagem, `Invalid username or password`, tanto
quando o utilizador não existe como quando a palavra-passe está errada. Assim,
quem ataca a API não consegue descobrir que nomes de utilizador existem.

Um problema: o serviço de utilizadores em memória arranca com a lista de
utilizadores vazia, por isso, neste momento, ninguém consegue iniciar sessão.
Vamos criar um utilizador `admin` por defeito durante o arranque da aplicação,
no ficheiro `src/commands/serve.rs`:

```rust
state.user_service.create_user(CreateUserRequest {
    username: "admin".to_string(),
    password: encrypt_password("admin")?,
    status: UserStatus::Active,
}).await?;
```

Nunca faças isto numa aplicação real! É um risco de segurança, porque deixámos
no código uma palavra-passe muito conhecida.

Vamos testar. Inicia a aplicação e experimenta:

```bash
$ curl -i -X POST http://127.0.0.1:8080/v1/posts \
    -H 'Content-Type: application/json' \
    -d '{"author_id":1,"slug":"a","title":"A","content":"x","status":"Draft"}'
HTTP/1.1 401 Unauthorized

Missing bearer token

$ curl -X POST http://127.0.0.1:8080/v1/login \
    -H 'Content-Type: application/json' \
    -d '{"username":"admin","password":"admin"}'
{"status":"success","token":"eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."}

$ curl -X POST http://127.0.0.1:8080/v1/posts \
    -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..." \
    -H 'Content-Type: application/json' \
    -d '{"author_id":1,"slug":"hello-rust","title":"Hello Rust","content":"First post","status":"Draft"}'
{"data":{"id":1,"author_id":1,"slug":"hello-rust","title":"Hello Rust","content":"First post","status":"Draft","created":"2026-12-11T23:34:22.709078753Z","updated":"2026-12-11T23:34:22.709078753Z"}}
```

(O cabeçalho completo da primeira resposta tem mais linhas; mostrámos só o
essencial. Os *tokens* são abreviados aqui, e o teu terá um valor diferente.)

## O padrão *middleware*

O conceito de *middleware* ou camada (*layer*) do Axum assenta no `tower` e no
`tower-http`. Pensa no *middleware* como camadas que envolvem os teus
*handlers* de rotas (as funções que, no fim, respondem aos pedidos web). Cada
camada tem o poder de:

- inspecionar e modificar os pedidos recebidos antes de chegarem ao teu *handler*
- inspecionar e modificar as respostas enviadas depois de o teu *handler* fazer o
  seu trabalho

O Axum trabalha sobretudo com duas abordagens para criar *middleware*:
*middleware* a partir de funções e implementações de `tower::Layer`.

Uma função de *middleware* é uma função assíncrona que recebe um `Request` e um
`Next` (que representa a camada seguinte da cadeia). A função faz as suas
modificações e depois chama `next.run(request).await` para passar o pedido,
possivelmente modificado, à camada de *middleware* seguinte ou ao teu *handler*
de rota. O *middleware* `auth` que criámos na secção anterior é um exemplo desta
abordagem.

Se precisares de um *middleware* mais complexo, crias uma *struct* que implemente
a *trait* `tower::Layer`. Isto dá-te mais controlo sobre a forma como o
*middleware* é aplicado em toda a tua aplicação.

O *middleware* é útil para simplificar preocupações comuns do desenvolvimento
web:

- autenticação, autorização: proteger rotas, verificando se um utilizador tem
  sessão iniciada e as permissões necessárias.
- registo, rastreio (*logging*, *tracing*): registar informação crucial sobre
  pedidos e respostas, para depuração ou análise
- tratamento de CORS: permitir a partilha de recursos entre origens diferentes
  (*cross-origin resource sharing*) para aplicações web que usam domínios
  diferentes
- compressão: reduzir o tamanho das respostas, para carregamentos de página mais
  rápidos
- proteção contra CSRF: impedir ataques de falsificação de pedidos entre sites
  (*cross-site request forgery*)
- limitação de taxa (*rate limiting*): proteger contra torrentes de pedidos
  excessivos
- tratamento de erros: oferecer uma gestão de erros centralizada e respostas
  coerentes aos utilizadores

Estas camadas podem ser aplicadas a rotas específicas, a grupos de rotas ou
globalmente, a todas as rotas da tua aplicação.

A *crate* `tower-http` fornece um conjunto de *middlewares* prontos a usar, que
podem ser aproveitados em aplicações axum. (Os exemplos abaixo usam as
*features* `trace`, `compression-gzip`, `timeout`, `cors` e `limit` do
`tower-http`, e o método `service_fn` do `ServiceBuilder` exige a *feature*
`util` do `tower`.)

### Trace

Este *middleware* acrescenta registo de alto nível dos pedidos e das respostas,
incluindo o método, o caminho, o código de estado e mais. Perfeito para depuração
e monitorização.

Exemplo simples:

```rust
let mut service = ServiceBuilder::new()
    .layer(TraceLayer::new_for_http())
    .service_fn(handle);
```

Um exemplo mais detalhado:

```rust
let service = ServiceBuilder::new()
    .layer(
        TraceLayer::new_for_http()
            .make_span_with(
                DefaultMakeSpan::new().include_headers(true)
            )
            .on_request(
                DefaultOnRequest::new().level(Level::INFO)
            )
            .on_response(
                DefaultOnResponse::new()
                    .level(Level::INFO)
                    .latency_unit(LatencyUnit::Micros)
            )
    )
    .service_fn(handle);    
```

Aqui podemos definir níveis de rastreio diferentes para pedidos e respostas,
escolher a unidade de medida da latência, decidir se incluímos os cabeçalhos nos
dados do *span*, etc.

Nos métodos `on_request`, `on_response` e semelhantes podes até fornecer as tuas
próprias implementações, que substituem por completo as de omissão.

### Compression

Este ativa mecanismos de compressão, como o gzip, para reduzir o tamanho das
respostas e melhorar o desempenho da rede.

Exemplo:

```rust
let mut service = ServiceBuilder::new()
    // Comprime as respostas com base no cabeçalho `Accept-Encoding`.
    .layer(CompressionLayer::new())
    .service_fn(handle);
```

### Timeout

Este *middleware* define um limite de tempo para a conclusão dos pedidos, o que
ajuda a evitar pedidos pendurados que consomem recursos indefinidamente.

Exemplo:

```rust
let svc = ServiceBuilder::new()
    // Termina os pedidos ao fim de 30 segundos
    .layer(TimeoutLayer::with_status_code(
        StatusCode::REQUEST_TIMEOUT,
        Duration::from_secs(30),
    ))
    .service_fn(handle);
```

(Nas versões anteriores do `tower-http`, usava-se `TimeoutLayer::new(duração)`.
Na versão atual, esse método está marcado como descontinuado, e o
`with_status_code` permite escolher o código de estado devolvido, aqui
`408 Request Timeout`.)

### CORS

Este oferece mecanismos para implementar políticas de partilha de recursos entre
origens diferentes (*Cross-Origin Resource Sharing*), permitindo que aplicações
web em domínios diferentes interajam.

Exemplo:

```rust
let cors = CorsLayer::new()
    // permite `GET` e `POST` ao aceder ao recurso
    .allow_methods([Method::GET, Method::POST])
    // permite pedidos de qualquer origem
    .allow_origin(Any);
```

### Limit

Este *middleware* limita o tamanho dos pedidos recebidos, impedindo ataques que
tentam sobrecarregar o servidor com pedidos gigantescos.

Exemplo:

```rust
let mut svc = ServiceBuilder::new()
    // Limita os pedidos recebidos a 4096 bytes.
    .layer(RequestBodyLimitLayer::new(4096))
    .service_fn(handle);
```

### Rate limiting

Se quiseres implementar algum tipo de limitação da taxa de pedidos, podes usar a
*crate* `tower-governor`. Ela fornece um *middleware* que consegue limitar o
número de pedidos por período de tempo. Podes definir limites com base no
endereço IP do par (*peer*), em cabeçalhos com o endereço IP, globalmente ou
através de chaves personalizadas. Também podes configurar picos de pedidos
(*burst*), assim:

```rust
use tower_governor::governor::GovernorConfigBuilder;

let governor_conf = Box::new(
    GovernorConfigBuilder::default()
       .per_second(2)
       .burst_size(5)
       .finish()
       .unwrap(),
);
```

### Proteção contra CSRF

Dois padrões comuns de proteção contra CSRF são o padrão do cookie de dupla
submissão (*double submit cookie*) e o padrão do *token* sincronizador
(*synchronizer token*).

#### Padrão do cookie de dupla submissão (*Double Submit Cookie*)

Gera-se um *token* CSRF aleatório e guarda-se numa sessão do lado do servidor. O
mesmo *token* é colocado num cookie com as opções de segurança `HttpOnly` e
`SameSite`. Os formulários incluem o *token* como campo escondido. Na submissão,
o servidor compara o *token* do cookie com o dos dados do formulário. Este
método é usado sobretudo em aplicações web tradicionais, que dependem de
sessões do lado do servidor.

#### Padrão do *token* sincronizador (*Synchronizer Token*)

Os *tokens* CSRF continuam a ser gerados no servidor, mas podem ser guardados de
outras formas (por exemplo, em memória ou numa *cache* distribuída). Os *tokens*
são expostos num *endpoint* protegido da API, que o teu *frontend* chama para os
obter. Os *frontends* incluem os *tokens* nos cabeçalhos dos pedidos (por
exemplo, `X-CSRF-Token`).

Este método é mais adequado para aplicações de página única (*single-page
applications*) e para APIs.

Existe uma implementação deste padrão para o axum na *crate* `axum-csrf`, cuja
versão atual (0.12) já suporta o axum 0.8. Em alternativa, podes implementar o
teu próprio *middleware* com base nele.

O `tower-http` também oferece, com a *feature* `csrf` (desde a versão 0.7), uma
`CsrfLayer` com uma abordagem mais moderna, que não precisa de *tokens*: baseia-se
nos cabeçalhos `Sec-Fetch-Site` e `Origin` que os navegadores modernos enviam, e
rejeita com `403 Forbidden` os pedidos que alteram dados e vêm de outra origem.
Atenção: se tiveres um *proxy* reverso ou um balanceador de carga que reescreva o
cabeçalho `Host` ou remova o `Origin`, esta proteção fica enfraquecida; configura
os intermediários para encaminharem os dois cabeçalhos sem alterações.

## Encerramento gracioso (*Graceful shutdown*)

Quando quiseres parar a tua aplicação, deves fazê-lo de forma graciosa. Isto
significa que deves parar de aceitar novos pedidos, esperar que os pedidos em
curso terminem e só depois desligar o servidor.

Primeiro, tens de implementar um tratador de sinais:

```rust
async fn shutdown_signal() {
    let ctrl_c = async {
        signal::ctrl_c()
            .await
            .expect("failed to install Ctrl+C handler");
    };

    #[cfg(unix)]
    let terminate = async {
        signal::unix::signal(signal::unix::SignalKind::terminate())
            .expect("failed to install signal handler")
            .recv()
            .await;
    };

    #[cfg(not(unix))]
    let terminate = std::future::pending::<()>();

    tokio::select! {
        _ = ctrl_c => {},
        _ = terminate => {},
    }
}
```

Esta função espera por um sinal `Ctrl+C` ou por um sinal `SIGTERM`. Podes usá-la
para parar o servidor de forma graciosa. A implementação real no axum 0.8 é esta,
onde `signal` é a função de tratamento de sinais que criaste acima:

```rust
let (signal_tx, signal_rx) = watch::channel(());
tokio::spawn(async move {
    signal.await;
    trace!("received graceful shutdown signal. Telling tasks to shutdown");
    drop(signal_rx);
});
```

Assim, quando o *future* devolvido pela função `shutdown_signal` termina, a
tarefa lançada liberta (`drop`) o receptor `signal_rx`. O ciclo principal do axum
repara nisso e deixa de aceitar novos pedidos:

```rust
let (io, remote_addr) = tokio::select! {
    conn = listener.accept() => conn,
    _ = signal_tx.closed() => {
        trace!("signal received, not accepting new connections");
        break;
    }
};
```

Agora, na função `main`, podes ativar o encerramento gracioso desta forma:

```rust
#[tokio::main]
async fn main() {

    // Cria uma aplicação axum normal.
    let app = Router::new()
        .route("/slow", get(|| sleep(Duration::from_secs(5))))
        .route("/forever", get(std::future::pending::<()>))
        .layer((
            // O encerramento gracioso espera que os pedidos pendentes
            // terminem. Acrescenta um limite de tempo para que os pedidos
            // não fiquem pendurados para sempre.
            TimeoutLayer::with_status_code(
                StatusCode::REQUEST_TIMEOUT,
                Duration::from_secs(30),
            ),
        ));

    // Cria um `TcpListener` com o tokio.
    let listener = TcpListener::bind("0.0.0.0:3000").await.unwrap();

    // Executa o servidor com encerramento gracioso
    axum::serve(listener, app)
        .with_graceful_shutdown(shutdown_signal())
        .await
        .unwrap();
}
```

Repara que acrescentámos uma `TimeoutLayer` à configuração do roteador. Isto
garante que os pedidos não ficam pendurados para sempre, para que o
encerramento possa terminar num tempo razoável depois de o servidor deixar de
aceitar novos pedidos.

### Juntando tudo

No nosso comando `serve`, o método `start_tokio` fica, no fim deste capítulo,
assim (aproveitamos também para voltar a ligar o recarregamento da configuração
com o sinal `SIGHUP`, que escrevemos no capítulo anterior, agora numa tarefa
lançada ao lado do servidor):

```rust
fn start_tokio(port: u16, settings: &Settings) -> anyhow::Result<()> {
    tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()?
        .block_on(async move {
            let subscriber = tracing_subscriber::registry()
                .with(LevelFilter::from_level(Level::TRACE))
                .with(fmt::Layer::default());

            subscriber.init();

            let state = Arc::new(ApplicationState::new(settings.clone()));

            state
                .user_service
                .create_user(CreateUserRequest {
                    username: "admin".to_string(),
                    password: encrypt_password("admin")?,
                    status: UserStatus::Active,
                })
                .await?;

            tokio::spawn(reload_on_hangup(state.clone()));

            let router = crate::api::configure(state)
                .layer(TraceLayer::new_for_http())
                .layer(TimeoutLayer::with_status_code(
                    StatusCode::REQUEST_TIMEOUT,
                    Duration::from_secs(30),
                ));

            let addr = SocketAddr::new(IpAddr::V4(Ipv4Addr::new(0, 0, 0, 0)), port);

            let listener = tokio::net::TcpListener::bind(addr).await?;
            axum::serve(listener, router.into_make_service())
                .with_graceful_shutdown(shutdown_signal())
                .await?;

            Ok::<(), anyhow::Error>(())
        })?;

    Ok(())
}

async fn reload_on_hangup(state: Arc<ApplicationState>) -> anyhow::Result<()> {
    let mut hangup = unix_signal(SignalKind::hangup())?;

    loop {
        hangup.recv().await;

        match state.reload_settings() {
            Ok(()) => tracing::info!("configuration reloaded"),
            Err(e) => tracing::error!("could not reload the configuration: {e:#}"),
        }
    }
}
```

(Com `use tokio::signal::unix::{signal as unix_signal, SignalKind};` e
`use tokio::signal;` no topo do ficheiro, além da função `shutdown_signal` acima.
O `unix_signal` só existe em sistemas Unix; no Windows, protege-o com
`#[cfg(unix)]`, como fizemos no capítulo anterior.)

Experimenta. Inicia o servidor e, enquanto um pedido lento está em curso, envia-lhe
um `SIGTERM` (`kill -TERM`). O servidor deixa de aceitar novas ligações, mas
termina o pedido que já estava em curso e só depois sai, com o código de saída 0.
