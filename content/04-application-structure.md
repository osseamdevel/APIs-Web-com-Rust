+++
title = "🇦🇴 Estrutura da aplicação"
description = ""
date = 2026-12-11T09:34:25+01:00
updated = 2026-12-11T09:34:25+01:00
draft = false
weight = 1040
sort_by = "weight"
template = "docs/page.html"
slug = "application-structure"

[extra]
lead = ""
toc = true
top = false
+++

Neste capítulo vais aprender a criar uma arquitetura de aplicação flexível.
Esta arquitetura vai fornecer uma base sólida para os capítulos que se seguem.
Vais aprender a ler variáveis de ambiente e ficheiros de configuração e a
juntá-los numa única configuração unificada da aplicação. Vais também aprender
a acrescentar diferentes comandos CLI à tua aplicação, para facilitar tarefas
simples, como a execução de migrações.

Os exemplos deste capítulo foram testados com o Rust 1.100 (edição 2024),
`clap` 4.6.10, `anyhow` 1.0.105, `config` 0.15.27 e `dotenvy` 0.15.7
(dezembro de 2026).

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/application-structure/application-structure)

## Estrutura para comandos CLI

Primeiro vamos tratar da leitura dos argumentos da linha de comandos, para a
qual vamos usar a *crate* `clap`. Vais aprender a criar diferentes subcomandos
para a tua aplicação CLI e a acrescentar-lhes parâmetros.

Vamos partir de uma estrutura semelhante à da aplicação `hello_world`, mas
desta vez a *crate* chamar-se-á `cli_app`. Cria o ficheiro `Cargo.toml` do
*workspace*:

```toml
[workspace]
resolver = "3"

members = [
  "cli_app"
]
```

e inicializa a *crate* da aplicação:

```
$ cargo new cli_app
```

Acrescenta agora as dependências à *crate* `cli_app`, a `clap` e a `anyhow`:

```bash
$ cargo add clap anyhow --package cli_app
```

O ficheiro `cli_app/Cargo.toml` fica assim:

```toml
[package]
name = "cli_app"
version = "0.1.0"
edition = "2024"

[dependencies]
anyhow = "1.0.105"
clap = "4.6.10"
```

Acrescentei também o `anyhow` porque vamos usá-lo para o tratamento de erros.

Executa `cargo build` para garantir que as dependências são descarregadas e
compiladas corretamente.

Para criar um novo subcomando com o `clap`, tens de fazer duas coisas:

- acrescentar o subcomando à configuração do clap
- tratar os diferentes comandos de acordo com os parâmetros da linha de comandos

Poderíamos acrescentar estes excertos de código simplesmente ao `main.rs`, mas
assim o `main.rs` ficaria inchado muito depressa.

Prefiro pôr estas coisas num módulo Rust dedicado, chamado `commands`.

Vamos à pasta `cli_app/src` e criamos um novo diretório `commands`:

```bash
$ cd cli_app/src
$ mkdir commands
$ cd commands
```

No diretório `commands`, cria um novo ficheiro `mod.rs` e acrescenta-lhe dois
métodos: um para configurar o comando e outro para tratar os argumentos da CLI:

```rust
use clap::{ArgMatches, Command};

pub fn configure(command: Command) -> Command {
    command.subcommand(Command::new("hello").about("Hello World!"))
}

pub fn handle(matches: &ArgMatches) -> anyhow::Result<()> {
    if let Some((cmd, _matches)) = matches.subcommand() {
        match cmd {
            "hello" => { println!("Hello world!"); },
            _ => {}
        }
    }

    Ok(())
}
```

O método `configure` limita-se a receber uma configuração `Command` existente e
a acrescentar-lhe um novo subcomando `hello`.

O método `handle` recebe as correspondências de argumentos (*matches*)
devolvidas pelo clap e verifica se o nosso subcomando `hello` foi chamado. Se
foi, imprime `Hello world!` na consola.

Repara no tipo de retorno `anyhow::Result<()>`: por defeito, o método `handle`
não devolve nada, mas pode devolver um erro se algo correr mal.

Agora, para usar este código a partir do `main.rs`, temos de o alterar um pouco:

```rust
mod commands;

use clap::Command;

pub fn main() -> anyhow::Result<()> {

    let mut command = Command::new("Sample CLI application");
    command = commands::configure(command);
    
    let matches = command.get_matches();
    commands::handle(&matches)?;

    Ok(())
}
```

Primeiro, temos de acrescentar no topo a declaração `mod commands`, para
integrar o nosso novo módulo no código.

No método `main`, temos de tornar a instância de `command` mutável, porque o
método `commands::configure` cria uma nova versão dela.

O método `get_matches()` faz o trabalho pesado: interpreta por nós os
argumentos da linha de comandos.

Depois de chamar `command.get_matches()`, chamamos também `commands::handle`
para tratar todos os subcomandos que configurámos.

Repara no ponto de interrogação no fim da chamada a `commands::handle`: quando
o método devolve um resultado de erro, a execução do `main` é interrompida
nesse ponto e o método `main` também devolve um erro.

Mais um truque: normalmente é útil organizar a *crate* de modo a conter um
ficheiro `lib.rs` e um ficheiro `main.rs`. Assim ela passa a conter, ao mesmo
tempo, uma biblioteca e um binário. Isto pode facilitar mais tarde os testes e
as medições de desempenho (*benchmarking*).

Para o fazer, acrescenta um ficheiro `lib.rs` ao diretório `src` e move para lá
a declaração `mod commands` do `main.rs`:

```rust
pub mod commands;
```

Temos de a tornar pública, para que o `main.rs` a possa usar. Agora altera
também o ficheiro `main.rs`:

```rust
use clap::Command;
use cli_app::commands;

pub fn main() -> anyhow::Result<()> {
  ...
}
```

O nome do módulo da biblioteca é equivalente ao nome da nossa *crate*:
`cli_app`, por isso, para importar o módulo `commands`, acrescentamos
`use cli_app::commands` ao `main.rs`.

Vamos agora complicar um pouco as coisas: acrescentar mais subcomandos. Para o
fazer, vou dividir o módulo `commands` em submódulos. Acrescenta um novo
ficheiro `hello.rs` à pasta `commands` e move para lá a configuração e o
tratador (*handler*) do subcomando `hello`:

```rust
use clap::{ArgMatches, Command};

pub const COMMAND_NAME: &str = "hello";

pub fn configure() -> Command {
    Command::new(COMMAND_NAME).about("Hello World!")
}

pub fn handle(_matches: &ArgMatches) -> anyhow::Result<()> {
    println!("Hello World!");

    Ok(())
}
```

Alterei um pouco o método `configure()`, para que apenas devolva um novo
`Command` e não configure um já existente. Além disso, passei a *string*
`hello` para uma constante, porque vamos usá-la em vários locais.

Agora altera o `commands/mod.rs` para usar o novo submódulo `hello`:

```rust
mod hello;

use clap::{ArgMatches, Command};

pub fn configure(command: Command) -> Command {
    command
        .subcommand(hello::configure())
        .arg_required_else_help(true)
}

pub fn handle(matches: &ArgMatches) -> anyhow::Result<()> {
    if let Some((cmd, matches)) = matches.subcommand() {
        match cmd {
            hello::COMMAND_NAME => hello::handle(matches)?,
            _ => {}
        }
    }

    Ok(())
}
```

O método `configure` acrescenta à configuração principal do clap, como
subcomando, o novo `Command` devolvido por `hello::configure()`. Outra pequena
alteração: definimos a opção `arg_required_else_help` como `true`, para que, de
cada vez que chamares a tua aplicação sem argumentos, ela mostre uma breve
descrição dos subcomandos disponíveis.

O método `handle` limita-se a delegar o processamento no método `handle` do
módulo `hello`, se o subcomando especificado for `hello`. Repara no ponto de
interrogação: os erros são devolvidos imediatamente.

Vamos agora acrescentar mais um comando: o comando `serve` vai, mais tarde,
executar o nosso servidor web. Cria um novo ficheiro chamado
`commands/serve.rs`:

```rust
use clap::{ArgMatches, Command};

pub const COMMAND_NAME: &str = "serve";

pub fn configure() -> Command {
    Command::new(COMMAND_NAME).about("Start HTTP server")
}

pub fn handle(_matches: &ArgMatches) -> anyhow::Result<()> {
 
    println!("TBD: start the webserver on port ??? ");

    Ok(())
}
```

e modifica o `commands/mod.rs` para usar também o subcomando de `serve.rs`:

```rust
mod hello;
mod serve;

use clap::{ArgMatches, Command};

pub fn configure(command: Command) -> Command {
    command
        .subcommand(hello::configure())
        .subcommand(serve::configure())
        .arg_required_else_help(true)
}

pub fn handle(matches: &ArgMatches) -> anyhow::Result<()> {
    if let Some((cmd, matches)) = matches.subcommand() {
        match cmd {
            hello::COMMAND_NAME => hello::handle(matches)?,
            serve::COMMAND_NAME => serve::handle(matches)?,
            _ => {}
        }
    }

    Ok(())
}
```

Estás a ver o padrão? Se precisares de mais subcomandos, basta acrescentar mais
submódulos e chamá-los nos métodos `configure` e `handle`.

Compila de novo o nosso projeto com `cargo build` e executa o binário resultante
em `target/debug/cli_app`. De cada vez que o chamares sem argumentos adicionais,
ele vai simplesmente mostrar uma mensagem de ajuda:

```bash
$ ./target/debug/cli_app 
Usage: cli_app [COMMAND]

Commands:
  hello  Hello World!
  serve  Start HTTP server
  help   Print this message or the help of the given subcommand(s)

Options:
  -h, --help  Print help
```

Mas, se especificares um dos subcomandos, o `serve` por exemplo, a aplicação
vai executá-lo:

```bash
$ ./target/debug/cli_app serve

TBD: start the webserver on port ???

```

Deves ter reparado que o nosso método `serve` tem de iniciar o servidor numa
porta TCP específica, mas ainda não há forma de a especificar. Temos de
introduzir argumentos de linha de comandos para isso. A porta TCP é um valor
inteiro de 16 bits, por isso temos de a converter para uma variável `u16`.
Vamos chamar ao parâmetro `--port` e acrescentar-lhe também uma versão curta,
`-p`:

```rust
use clap::{value_parser, Arg, ArgMatches, Command};

pub const COMMAND_NAME: &str = "serve";

pub fn configure() -> Command {
    Command::new(COMMAND_NAME).about("Start HTTP server").arg(
        Arg::new("port")
            .short('p')
            .long("port")
            .value_name("PORT")
            .help("TCP port to listen on")
            .default_value("8080")
            .value_parser(value_parser!(u16)),
    )
}
```

Usamos o método `.long()` para especificar o nome completo do parâmetro e o
`.short()` para especificar a versão curta, de um só caractere. Temos também de
definir um marcador a mostrar na mensagem de ajuda, que é o `.value_name()`. A
mensagem `.help()` descreve o parâmetro. Quando compilamos e executamos a nossa
aplicação CLI, podemos obter uma mensagem de ajuda detalhada para o nosso
subcomando:

```bash
$ ./target/debug/cli_app help serve

Start HTTP server

Usage: cli_app serve [OPTIONS]

Options:
  -p, --port <PORT>  TCP port to listen on [default: 8080]
  -h, --help         Print help
```

Especificámos também um valor por defeito para a porta, 8080, e definimos a
propriedade `value_parser`, para que o clap saiba que o argumento tem de ser
convertido para um valor `u16`.

Por fim, atualiza o nosso tratador (*handler*) para usar o novo argumento:

```rust
pub fn handle(matches: &ArgMatches) -> anyhow::Result<()> {
    let port: u16 = *matches.get_one("port").unwrap_or(&8080);

    println!("TBD: start the webserver on port {}", port);

    Ok(())
}
```

O método `matches.get_one()` tenta obter o argumento chamado `port`. Usamos o
`unwrap_or` para especificar um valor por defeito para o caso de a conversão
dar erro. O analisador de argumentos `clap` mostra mensagens de erro úteis
sempre que tentas especificar argumentos inválidos:

```bash
$ ./target/debug/cli_app serve --port notanumber
error: invalid value 'notanumber' for '--port <PORT>': invalid digit found in string

For more information, try '--help'.

$ ./target/debug/cli_app serve --port 100000
error: invalid value '100000' for '--port <PORT>': 100000 is not in 0..=65535

For more information, try '--help'.

$ ./target/debug/cli_app serve --port 
error: a value is required for '--port <PORT>' but none was supplied

For more information, try '--help'.
```

## Parâmetros da linha de comandos

Já vimos como definir um argumento com valor, o `--port`. O `clap` oferece muito
mais. Para experimentar as opções mais úteis, vamos criar um comando de exemplo
chamado `greet` (cumprimentar). Serve apenas para experimentar, por isso podes
apagá-lo no fim. Cria o ficheiro `commands/greet.rs`:
 
```rust
use clap::{Arg, ArgAction, ArgMatches, Command};
 
pub const COMMAND_NAME: &str = "greet";
 
pub fn configure() -> Command {
    Command::new(COMMAND_NAME)
        .about("Greet someone")
        .visible_alias("hi")
        .arg(
            Arg::new("name")
                .short('n')
                .long("name")
                .alias("who")
                .value_name("NAME")
                .help("Who to greet")
                .required(true),
        )
        .arg(
            Arg::new("title")
                .long("title")
                .value_name("TITLE")
                .help("Honorific to use")
                .value_parser(["mr", "ms", "dr"]),
        )
        .arg(
            Arg::new("tag")
                .short('t')
                .long("tag")
                .value_name("TAG")
                .help("Add a tag, can be repeated")
                .action(ArgAction::Append),
        )
        .arg(
            Arg::new("loud")
                .short('l')
                .long("loud")
                .help("SHOUT the greeting")
                .action(ArgAction::SetTrue),
        )
        .arg(
            Arg::new("verbose")
                .short('v')
                .long("verbose")
                .help("Increase verbosity, can be repeated (-vv)")
                .action(ArgAction::Count),
        )
}
 
pub fn handle(matches: &ArgMatches) -> anyhow::Result<()> {
    // O argumento é obrigatório: o clap garante que ele existe.
    let name: &String = matches.get_one("name").expect("required argument");
 
    let mut greeting = match matches.get_one::<String>("title") {
        Some(title) => format!("Hello, {title} {name}!"),
        None => format!("Hello, {name}!"),
    };
 
    if matches.get_flag("loud") {
        greeting = greeting.to_uppercase();
    }
    println!("{greeting}");
 
    if let Some(tags) = matches.get_many::<String>("tag") {
        let tags: Vec<&str> = tags.map(String::as_str).collect();
        println!("tags: {}", tags.join(", "));
    }
 
    let verbosity = matches.get_count("verbose");
    if verbosity > 0 {
        println!("verbosity level: {verbosity}");
    }
 
    Ok(())
}
```
 
Regista-o no `commands/mod.rs` exatamente como fizemos com o `hello` e o
`serve`: acrescenta `mod greet;`, a linha `.subcommand(greet::configure())` no
método `configure` e a linha `greet::COMMAND_NAME => greet::handle(matches)?,`
no `match` do método `handle`.
 
Vamos ver, uma a uma, as opções que acabámos de usar.
 
### Aliases
 
Um subcomando pode ter nomes alternativos. O `.visible_alias("hi")` dá ao
subcomando `greet` o nome alternativo `hi`, que aparece na lista de comandos da
ajuda. Com `.alias("hi")` ele funcionaria da mesma forma, mas ficaria escondido.
Os argumentos também têm `alias()` e `short_alias()` (e as versões
`visible_...`): aqui o `--who` é um sinónimo, escondido, de `--name`.
 
```bash
$ ./target/debug/cli_app --help
Usage: cli_app [COMMAND]
 
Commands:
  greet  Greet someone [alias: hi]
  hello  Hello World!
  serve  Start HTTP server
  help   Print this message or the help of the given subcommand(s)
 
Options:
  -h, --help  Print help
```
 
Repara que o `matches.subcommand()` devolve sempre o nome original do
subcomando (`greet`), mesmo quando o utilizador escreve `hi`. Por isso o `match`
do método `handle` não precisa de conhecer os aliases.
 
### Argumentos obrigatórios
 
Com `.required(true)`, o `clap` recusa-se a executar o comando se o argumento
não for indicado, e mostra uma mensagem de erro clara:
 
```bash
$ ./target/debug/cli_app greet
error: the following required arguments were not provided:
  --name <NAME>
 
Usage: cli_app greet --name <NAME>
 
For more information, try '--help'.
```
 
Como o `clap` garante que o argumento existe, o `get_one("name")` nunca devolve
`None` neste caso. É uma situação em que o `expect` faz sentido, como vimos no
capítulo anterior: se alguma vez falhasse, seria um *bug* nosso e não um erro
do utilizador.
 
### Opções simples e contadores
 
Uma opção que não recebe valor (um *flag*) usa `ArgAction::SetTrue` e lê-se com
`get_flag()`. Já o `ArgAction::Count` conta quantas vezes a opção foi escrita, o
que é útil para o nível de detalhe das mensagens: `-v`, `-vv`, `-vvv`. O
`get_count()` devolve esse número.
 
### Argumentos repetidos
 
Com `ArgAction::Append`, o mesmo argumento pode ser especificado várias vezes, e
`get_many()` devolve todos os valores pela ordem em que foram escritos:
 
```bash
$ ./target/debug/cli_app greet --name Ana
Hello, Ana!
 
$ ./target/debug/cli_app greet --who Ana
Hello, Ana!
 
$ ./target/debug/cli_app hi -n Ana --title dr -l -t rust -t axum -vv
HELLO, DR ANA!
tags: rust, axum
verbosity level: 2
```
 
### Valores permitidos
 
Se passares uma lista de valores ao `.value_parser(["mr", "ms", "dr"])`, o `clap`
só aceita esses valores. Eles aparecem na ajuda do comando e, se o utilizador
escrever outro valor, recebe um erro que diz quais são os permitidos:
 
```bash
$ ./target/debug/cli_app help greet
Greet someone
 
Usage: cli_app greet [OPTIONS] --name <NAME>
 
Options:
  -n, --name <NAME>    Who to greet
      --title <TITLE>  Honorific to use [possible values: mr, ms, dr]
  -t, --tag <TAG>      Add a tag, can be repeated
  -l, --loud           SHOUT the greeting
  -v, --verbose...     Increase verbosity, can be repeated (-vv)
  -h, --help           Print help
 
$ ./target/debug/cli_app greet -n Ana --title king
error: invalid value 'king' for '--title <TITLE>'
  [possible values: mr, ms, dr]
 
For more information, try '--help'.
```
 
### Estilo alternativo: macros derivadas
 
Até aqui descrevemos a CLI com chamadas de método, o chamado estilo *builder*. O
`clap` também permite descrevê-la com macros derivadas: em vez de construir
`Command` e `Arg`, declaramos *structs* e *enums* normais e deixamos o `clap`
gerar o resto. Para isso é preciso ativar a *feature* `derive`:
 
```bash
$ cargo add clap --features derive --package cli_app
```
 
Esta é a nossa CLI (com o `--config`, o `hello` e o `serve --port`) escrita nesse
estilo:
 
```rust
use clap::{Parser, Subcommand};
 
#[derive(Parser)]
#[command(name = "Sample CLI application")]
struct Cli {
    /// Configuration file location
    #[arg(short, long)]
    config: Option<String>,
 
    #[command(subcommand)]
    command: Commands,
}
 
#[derive(Subcommand)]
enum Commands {
    /// Hello World!
    Hello,
    /// Start HTTP server
    Serve {
        /// TCP port to listen on
        #[arg(short, long, default_value_t = 8080)]
        port: u16,
    },
}
 
fn main() -> anyhow::Result<()> {
    let cli = Cli::parse();
 
    match cli.command {
        Commands::Hello => println!("Hello World!"),
        Commands::Serve { port } => {
            println!("TBD: start the webserver on port {}", port);
        }
    }
 
    Ok(())
}
```
 
Os comentários `///` não são comentários comuns: o `clap` usa-os como texto de
ajuda, por isso fazem parte do que o programa mostra no terminal e, tal como as
outras mensagens do programa, ficam em inglês neste exemplo. A ajuda gerada é
praticamente igual à do estilo *builder*:
 
```bash
$ ./target/debug/cli_app
Usage: cli_app [OPTIONS] <COMMAND>
 
Commands:
  hello  Hello World!
  serve  Start HTTP server
  help   Print this message or the help of the given subcommand(s)
 
Options:
  -c, --config <CONFIG>  Configuration file location
  -h, --help             Print help
```
 
Como o campo `command` não é um `Option`, o `clap` percebe que o subcomando é
obrigatório e, sem argumentos, mostra a ajuda e termina com erro.
 
Qual escolher? O estilo derivado é mais curto e mais seguro: o valor da porta é
um campo `u16` verificado pelo compilador, em vez de uma *string* mágica
`"port"` usada em `get_one()`. O estilo *builder* é mais flexível e permite
construir a CLI de forma dinâmica, módulo a módulo, que é o padrão que usamos
neste capítulo, com um submódulo por comando. Por isso, neste livro continuamos
com o estilo *builder*, mas ambos produzem uma CLI equivalente e podes usar o
que preferires nos teus projetos.

## Configuração da aplicação

Toda a aplicação precisa de alguma configuração. Por exemplo: o URL para aceder
a um serviço de *backend* ou a uma base de dados, o nível de registo (*log*), os
endereços dos coletores de dados de telemetria, etc. Estas configurações podem
vir de muitas fontes: ficheiros de configuração, variáveis de ambiente,
ficheiros .env, argumentos da linha de comandos, etc.

A *crate* `config` oferece uma forma fácil de ler valores de configuração
destas fontes. O nosso código de exemplo vai começar onde terminámos o
tratamento dos parâmetros da linha de comandos. Podes encontrar o código de
exemplo desta secção na pasta `application-structure/application-configuration`.

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/application-structure/application-configuration)

Primeiro, acrescenta as nossas novas dependências ao projeto:

```bash
$ cargo add config dotenvy --package cli_app
$ cargo add serde --features derive --package cli_app
```

A secção de dependências do `cli_app/Cargo.toml` fica assim:

```toml
[dependencies]
anyhow = "1.0.105"
clap = "4.6.10"
config = "0.15.27"
dotenvy = "0.15.7"
serde = { version = "1.0.230", features = ["derive"] }
```

Vamos usar a *crate* `dotenvy` para ler ficheiros `.env` para variáveis de
ambiente. (A *crate* `dotenv`, usada na primeira edição deste livro, deixou de
ser mantida e está marcada como tal no registo de avisos de segurança do Rust,
o RustSec; o `dotenvy` é a alternativa mantida, com a mesma API.) A *crate*
`serde` vai ser usada para desserializar ficheiros de configuração em formato
JSON.

A seguir, temos de construir uma estrutura para a configuração da nossa
aplicação. Cria um ficheiro chamado `settings.rs` em `cli_app/src` e
referencia-o a partir do `cli_app/src/lib.rs`:

```rust
pub mod commands;
pub mod settings;
```

Começa com uma estrutura de configuração simples: cria uma *struct* `Database`
para guardar a configuração da base de dados, uma *struct* `Logging` para
guardar a configuração do registo (*logging*) e uma *struct* `Settings` que
inclui as duas, `Database` e `Logging`. O nosso `settings.rs` fica assim:

```rust
pub struct Database {
    pub url: String,
}

pub struct Logging {
    pub log_level: String,
}

pub struct Settings {
    pub database: Database,
    pub logging: Logging,
}
```

Para podermos desserializar estas *structs* a partir de vários formatos, temos
de lhes acrescentar a macro derivada `Deserialize`. Acrescento também a macro
derivada `Default`, para poder instanciar estas *structs* sem especificar um
valor para todos os campos. A macro `Debug` também é útil, para podermos
registar facilmente o conteúdo da configuração mais tarde.

Agora as nossas *structs* ficam assim:

```rust
use serde::Deserialize;

#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Database {
    pub url: String,
}

#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Logging {
    pub log_level: String,
}

#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Settings {
    pub database: Database,
    pub logging: Logging,
}
```

Acrescentei também o marcador `#[allow(unused)]`, para silenciar os avisos do
compilador sobre campos não usados.

Há ainda outro problema com este esquema: todos os campos são obrigatórios,
por isso, por exemplo, não podes importar um JSON vazio e usar os valores por
defeito para todas as opções de configuração.

Há duas formas possíveis de resolver este problema:

- tornar os campos opcionais com `Option<>`
- ou usar valores por defeito

Costumo preferir `Option<>` para valores básicos, como *strings*, números e
indicadores booleanos. Desta forma, podemos facilmente substituir os valores
em falta pelos valores por defeito mais tarde:

```rust
#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Database {
    pub url: Option<String>,
}

#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Logging {
    pub log_level: Option<String>
}

...

let log_level = settings.logging.log_level.as_deref().unwrap_or("info");
```

Para as estruturas, prefiro usar valores por defeito, para que seja sempre
construída por nós uma estrutura de configuração vazia:

```rust
#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Settings {
    #[serde(default)]
    pub database: Database,
    #[serde(default)]
    pub logging: Logging,
}
```

A *crate* `config` consegue carregar a configuração tanto de ficheiros de
configuração como de variáveis de ambiente. Um ficheiro de configuração é
prático para a maior parte da configuração; as variáveis de ambiente são
preferíveis para valores sensíveis, como palavras-passe, e para definições que
costumam variar entre ambientes diferentes. Numa implantação baseada em
kubernetes, provavelmente toda a configuração será construída a partir de
variáveis de ambiente.

Para usar em simultâneo um ficheiro de configuração e variáveis de ambiente,
usamos uma configuração em camadas:

```rust
impl Settings {
    pub fn new(location: &str, env_prefix: &str) -> anyhow::Result<Self> {
        let s = Config::builder()
            .add_source(File::with_name(location))
            .add_source(
                Environment::with_prefix(env_prefix)
                    .separator("__")
                    .prefix_separator("__"),
            )
            .build()?;

        let settings = s.try_deserialize()?;

        Ok(settings)
    }
}
```

Primeiro carregamos um ficheiro de configuração a partir de `location` e depois
sobrepomos a essas definições os valores encontrados nas variáveis de ambiente.

Supondo um valor de `env_prefix` igual a `APP`, os nomes das variáveis de
ambiente terão este aspeto:

- `APP__DATABASE__URL`
- `APP__LOGGING__LOG_LEVEL`

Prefiro também guardar a localização do ficheiro de configuração e outros
parâmetros necessários para poder recarregar a configuração mais tarde:

```rust
use config::{Config, Environment, File};

...

#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct ConfigInfo {
    pub location: Option<String>,
    pub env_prefix: Option<String>,
}

#[derive(Debug, Deserialize, Default)]
#[allow(unused)]
pub struct Settings {
    #[serde(default)]
    pub config: ConfigInfo,
    #[serde(default)]
    pub database: Database,
    #[serde(default)]
    pub logging: Logging,
}

impl Settings {
    pub fn new(location: &str, env_prefix: &str) -> anyhow::Result<Self> {
        let s = Config::builder()
            .add_source(File::with_name(location))
            .add_source(
                Environment::with_prefix(env_prefix)
                    .separator("__")
                    .prefix_separator("__"),
            )
            .set_override("config.location", location)?
            .set_override("config.env_prefix", env_prefix)?
            .build()?;

        let settings = s.try_deserialize()?;

        Ok(settings)
    }
}
```

Guardamos os valores de `location` e `env_prefix` em `Settings` com as chamadas
a `set_override`.

Agora, para usar estas estruturas, temos de estender o nosso `main.rs`.
Primeiro, acrescenta um novo argumento de linha de comandos para que os
utilizadores possam especificar a localização do ficheiro de configuração, mas
assume `config.json` quando nada for indicado:

```rust
use clap::{Arg, Command};
use cli_app::commands;

fn main() -> anyhow::Result<()> {
    let mut command = Command::new("Sample CLI application")
            .arg(
                Arg::new("config")
                    .short('c')
                    .long("config")
                    .help("Configuration file location")
                    .default_value("config.json"),
            );

    command = commands::configure(command);

    let matches = command.get_matches();

    let config_location = matches
        .get_one::<String>("config")
        .map(|s| s.as_str())
        .unwrap_or("");
    
    commands::handle(&matches)?;

    Ok(())
}
```

A configuração de `arg` deve ser-te familiar da secção anterior. Lemos o
`config_location` com a chamada `matches::get_one::<String>`. Temos de
especificar o tipo, porque, neste caso, o compilador não o consegue adivinhar.
Uma sintaxe alternativa é:

```rust
    let config_location = matches
        .get_one("config")
        .map(|s: &String| s.as_str())
        .unwrap_or("");
```

Aqui, o tipo especificado no parâmetro `s` da *closure* dá ao compilador
informação suficiente, por isso não precisamos de o especificar na chamada a
`get_one()`.

Agora já podemos carregar a nossa configuração no `main.rs`. Não te esqueças de
importar o módulo `settings`, com `use cli_app::{commands, settings};`:

```rust
let settings = settings::Settings::new(config_location, "APP")?;

println!(
    "db url: {}",
    settings
        .database
        .url
        .unwrap_or("missing database url".to_string())
);

println!(
    "log level: {}",
    settings.logging.log_level.unwrap_or("info".to_string())
);
```

Usámos o `println!` para imprimir alguns valores da configuração. Como podes
ver, substituímos os valores em falta com `unwrap_or()`.

Agora vai ao diretório raiz do projeto, compila e testa o nosso código:

```bash
$ cargo build
...
$ ./target/debug/cli_app hello
Error: configuration file "config.json" not found
```

Pois, falta-nos o `config.json`. Cria um simples:

```json
{
   "database": {
       "url": "pgsql://"
   }
}
```

E executa de novo:

```bash
$ ./target/debug/cli_app hello
db url: pgsql://
log level: info
Hello World!
```

Podemos ver o URL da base de dados configurado no `config.json` e o nível de
registo por defeito. Agora define uma variável de ambiente para sobrepor o URL
da base de dados:

```bash
$ export APP__DATABASE__URL="mysql://"
$ ./target/debug/cli_app hello
db url: mysql://
log level: info
Hello World!
```

Se acrescentarmos a leitura do dotenvy no topo da função `main()`:

```rust
use dotenvy::dotenv;

fn main() -> anyhow::Result<()> {
    dotenv().ok();

    ...
}
```

Então também podemos carregar um ficheiro `.env`. Vamos criar um ficheiro `.env`
simples:

```
APP__LOGGING__LOG_LEVEL="warn"
```

E executar a nossa aplicação outra vez:

```bash
$ ./target/debug/cli_app 
db url: mysql://
log level: warn
Hello World!
```

Como podes ver, ele carregou também o ficheiro `.env`.

De momento, tens de usar um `config.json` para conseguir iniciar a aplicação.
Podes torná-lo opcional e depender inteiramente das variáveis de ambiente.
Modifica ligeiramente o tratamento de argumentos no `main.rs`:

```rust
let config_location = matches
    .get_one("config")
    .map(|s: &String| Some(s.as_str()))
    .unwrap_or(None);
```

Agora o nosso `config_location` é opcional. Modifica também o `settings.rs`:

```rust
impl Settings {
    pub fn new(location: Option<&str>, env_prefix: &str) -> anyhow::Result<Self> {
        let mut builder = Config::builder();
        if let Some(location) = location {
            builder = builder.add_source(File::with_name(location));
        }

        let s = builder
            .add_source(
                Environment::with_prefix(env_prefix)
                    .separator("__")
                    .prefix_separator("__"),
            )
            .set_override("config.location", location)?
            .set_override("config.env_prefix", env_prefix)?
            .build()?;

        ...
    }
}
```

Tens também de remover o valor por defeito da configuração do `command`! Agora
podes apagar o `config.json` e a aplicação continua a funcionar como esperado:

```bash
$ ./target/debug/cli_app hello
db url: mysql://
log level: info
Hello World!
```

O formato do ficheiro de configuração não se limita ao JSON: a *crate* `config`
também consegue usar TOML, YAML, INI e outros.

### Subcomandos

Mais uma coisa a fazer: temos de passar a configuração (*settings*) a todos os
subcomandos, para que a possam usar. De momento, chamamos o módulo `commands`
assim no `main.rs`:

```rust
commands::handle(&matches)?;
```

Vamos alterá-lo para passar também a configuração:

```rust
commands::handle(&matches, &settings)?;
```

Podemos também remover do `main.rs` as duas macros `println!`, que já não são
necessárias.

Temos de modificar o método `handle` do `commands/mod.rs` para aceitar o novo
parâmetro e passá-lo a todos os subcomandos:

```rust
pub fn handle(
    matches: &ArgMatches, 
    settings: &Settings
) -> anyhow::Result<()> {        
    if let Some((cmd, matches)) = matches.subcommand() {
        match cmd {
            hello::COMMAND_NAME => hello::handle(matches, settings)?,
            serve::COMMAND_NAME => serve::handle(matches, settings)?,
            _ => {}
        }
    }

    Ok(())
}
```

Por fim, estende os métodos `handle` de `hello.rs` e de `serve.rs` para aceitarem
o parâmetro `settings` (com um sublinhado como prefixo, já que por agora não o
usamos).

```rust
pub fn handle(
    _matches: &ArgMatches, 
    _settings: &Settings
) -> anyhow::Result<()> {        
    ...
}
```

Não te esqueças de acrescentar a instrução `use crate::settings::Settings` no
topo de todos estes módulos de comandos.

## (Re)carregar a configuração

Algumas definições podem mudar sem reiniciar a aplicação: o nível de registo
(*log*), um limite de pedidos, o valor de uma *feature flag*. Reiniciar um
serviço em produção tem custos, como as ligações interrompidas, por isso é útil
conseguir pedir à aplicação que volte a ler a sua configuração enquanto corre.
 
Atenção: nem tudo pode ser recarregado. A porta em que o servidor já está a
escutar, ou uma ligação à base de dados que já foi aberta, não mudam só porque o
ficheiro de configuração mudou. Convém decidir quais são as definições
"recarregáveis" e lê-las sempre a partir da configuração atual. As restantes
continuam a valer apenas a partir do arranque.
 
Precisamos de duas coisas.
 
A primeira já a preparámos: guardámos em `ConfigInfo` a localização do ficheiro
e o prefixo das variáveis de ambiente. Com isso, uma `Settings` sabe construir
outra a partir das mesmas fontes. Acrescenta o método `reload` ao
`settings.rs`, que usa o `anyhow::Context` para dar uma mensagem de erro clara
se o prefixo faltar:
 
```rust
use anyhow::Context;
 
impl Settings {
    /// Constrói uma nova `Settings` a partir das mesmas fontes desta.
    pub fn reload(&self) -> anyhow::Result<Settings> {
        let env_prefix = self
            .config
            .env_prefix
            .as_deref()
            .context("the environment variable prefix is missing")?;
 
        Settings::new(self.config.location.as_deref(), env_prefix)
    }
}
```
 
Vamos também precisar de copiar a configuração, por isso acrescenta `Clone` às
macros derivadas de todas as *structs* do `settings.rs`: `#[derive(Debug,
Deserialize, Default, Clone)]`.
 
A segunda coisa é um sítio partilhado onde guardar a configuração atual e que
permita trocá-la por uma nova sem bloquear quem a está a ler. Já conheces a
ferramenta, do capítulo anterior: o `ArcSwap` substitui a referência guardada
com uma única operação atómica. Quem lê nunca fica à espera, e quem recarrega
nunca deixa ninguém a ver uma configuração a meio da troca. Acrescenta a
dependência:
 
```bash
$ cargo add arc-swap --package cli_app
```
 
e cria o ficheiro `cli_app/src/state.rs`, referenciando-o em `lib.rs`
(`pub mod state;`):
 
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
 
    pub fn reload_settings(&self) -> anyhow::Result<()> {
        // Constrói a nova configuração a partir da atual...
        let new_settings = self.settings.load().reload()?;
        // ...e só depois troca. Se a leitura falhar, nada muda.
        self.settings.store(Arc::new(new_settings));
 
        Ok(())
    }
}
```
 
Repara na ordem: a nova configuração é construída por inteiro **antes** de ser
trocada. Se o ficheiro tiver um erro, o `?` devolve o erro e a configuração
antiga continua em vigor. É o comportamento certo: um erro de escrita num
ficheiro de configuração não deve deitar abaixo um serviço que estava a
funcionar.
 
Falta decidir **quando** recarregar. Em sistemas Unix, a convenção é enviar ao
processo o sinal `SIGHUP`. Vamos usá-lo no comando `serve`, que precisa de um
*runtime* assíncrono para esperar pelos sinais. Acrescenta o `tokio` com
`cargo add tokio --features full --package cli_app` e altera o `commands/serve.rs`
(a função `configure` não muda):
 
```rust
use crate::settings::Settings;
use crate::state::ApplicationState;
use clap::{value_parser, Arg, ArgMatches, Command};
use std::sync::Arc;
use tokio::signal::unix::{signal, SignalKind};
 
pub fn handle(matches: &ArgMatches, settings: &Settings) -> anyhow::Result<()> {
    let port: u16 = *matches.get_one("port").unwrap_or(&8080);
    let state = Arc::new(ApplicationState::new(settings.clone()));
 
    let runtime = tokio::runtime::Runtime::new()?;
    runtime.block_on(async {
        println!("TBD: start the webserver on port {}", port);
 
        wait_for_signals(state).await
    })
}
 
async fn wait_for_signals(state: Arc<ApplicationState>) -> anyhow::Result<()> {
    let mut hangup = signal(SignalKind::hangup())?;
 
    loop {
        tokio::select! {
            _ = hangup.recv() => {
                match state.reload_settings() {
                    Ok(()) => println!(
                        "configuration reloaded, log level: {}",
                        state.settings.load().logging.log_level.as_deref().unwrap_or("info")
                    ),
                    Err(e) => eprintln!(
                        "could not reload the configuration, keeping the old one: {e:#}"
                    ),
                }
            }
            _ = tokio::signal::ctrl_c() => {
                println!("shutting down");
                return Ok(());
            }
        }
    }
}
```
 
O `tokio::select!` espera por vários eventos ao mesmo tempo e executa o ramo do
primeiro que acontecer: um `SIGHUP` recarrega a configuração e um `Ctrl+C` (que
é o sinal `SIGINT`) termina o programa. Por agora o servidor web continua por
fazer, mas a estrutura já está pronta para o receber.
 
Vamos experimentar. Num terminal, com um `config.json` que define o nível de
registo como `info`, inicia o servidor:
 
```bash
$ ./target/debug/cli_app --config config.json serve --port 3000
TBD: start the webserver on port 3000
```
 
Noutro terminal, edita o `config.json`, muda o `log_level` para `debug` e envia
o sinal ao processo:
 
```bash
$ kill -HUP $(pgrep cli_app)
```
 
No primeiro terminal aparece:
 
```
configuration reloaded, log level: debug
```
 
Agora estraga de propósito o ficheiro (por exemplo, apaga metade do JSON) e envia
outro `SIGHUP`. A aplicação queixa-se, mas continua a funcionar com a
configuração anterior:
 
```
could not reload the configuration, keeping the old one: EOF while parsing a value at line 1 column 28 in config.json
```
 
Corrige o ficheiro, envia mais um `SIGHUP` e a nova configuração é carregada. No
fim, `Ctrl+C` termina a aplicação com `shutting down`.
 
Há alguns pontos a ter em conta:
 
- **As variáveis de ambiente não mudam.** As variáveis de ambiente de um
  processo em execução não podem ser alteradas a partir de fora, por isso o
  recarregamento só "vê" as alterações feitas aos ficheiros de configuração. O
  ficheiro `.env` também é lido apenas no arranque.
- **Lê a configuração uma vez por pedido.** O `state.settings.load()` devolve um
  "retrato" da configuração naquele instante. Quando tratares um pedido, chama
  `load()` uma única vez, no início, e usa esse retrato até ao fim. Se chamasses
  `load()` várias vezes, uma recarga a meio do pedido poderia fazê-lo ver
  algumas definições antigas e outras novas.
- **O `SIGHUP` só existe em sistemas Unix.** No Windows, o módulo
  `tokio::signal::unix` não está disponível (podes protegê-lo com
  `#[cfg(unix)]`). Podes então recarregar por outras vias: um *endpoint*
  administrativo bem protegido, um comando da CLI ou a monitorização do ficheiro
  com uma *crate* como a `notify`.

## Ambientes diferentes

A tua aplicação vai, muito provavelmente, correr em diferentes ambientes de
destino. Primeiro no teu próprio ambiente de desenvolvimento, depois num
ambiente de pré-produção (*staging*) ou de demonstração e, por fim, num ou mais
ambientes de produção.

Podes preparar a tua aplicação para todos estes ambientes de destino de várias
formas. Algumas abordagens fixam no código da aplicação a lista dos ambientes
possíveis ou enviam para o repositório de código-fonte ficheiros de
configuração específicos para cada ambiente de destino. Estas abordagens podem
funcionar quando só existe um número limitado de ambientes fixos, mas não as
consideramos uma boa prática.

A melhor abordagem é tornar a configuração e o código completamente
independentes um do outro. Claro que podes incluir na tua aplicação uma
configuração de exemplo, para mostrar todas as definições possíveis, mas a
configuração real deve ser fornecida pelo teu ambiente de destino.

Imagina, por exemplo, que entregas a tua aplicação como uma imagem de contentor
docker, o que é bastante comum hoje em dia. A própria imagem não deve conter
nenhuma configuração. Podes seguir duas abordagens: ler todos os parâmetros de
configuração a partir de variáveis de ambiente ou usar uma mistura de ficheiros
de configuração e variáveis de ambiente. Quando usas apenas variáveis de
ambiente, estas podem ser especificadas num ficheiro `compose.yaml` (ou
`docker-compose.yml`) ou na definição de um pod do kubernetes. Quando tens de
usar ficheiros de configuração, estes podem ser montados como volumes em
locais específicos. Tanto o docker compose como o kubernetes permitem atribuir
estes volumes aos contentores. Se o teu alvo for o kubernetes, também podes
criar *helm charts* para a tua aplicação, que podem servir de modelos para a
implantação. Vamos mostrar-te alguns exemplos em capítulos posteriores.

Quando entregas a tua aplicação como um único binário, ela será iniciada, muito
provavelmente, por algum tipo de gestão de serviços: por um *script* de
arranque (*init*), por uma unidade do systemd ou pelo supervisord, por exemplo.
Estas soluções também podem especificar variáveis de ambiente e argumentos de
linha de comandos para a tua aplicação. Quando a aplicação é implantada como um
único binário, os engenheiros de DevOps costumam usar algum tipo de sistema de
gestão de configuração (como Ansible, Puppet, Chef, etc.) para automatizar a
implantação da aplicação; estes sistemas podem gerar os ficheiros de
configuração necessários a partir de modelos e de um conjunto predefinido de
variáveis.

## O modelo de domínio

Nos próximos capítulos vamos construir uma API de exemplo. Para manter as
coisas simples, será uma aplicação de blogging simplificada. Os nossos dois
primeiros modelos serão o `User` (utilizador), que escreve artigos de blogue, e
o próprio `Post` (artigo).

Um `User` tem as seguintes propriedades:

- **id**: um identificador único, um número `i64`, por exemplo
- **username**: também único, mas do tipo *String* e alterável pelo utilizador
- **password**: para a autenticação do utilizador
- **status**: para indicar o estado ativo ou bloqueado do utilizador
- **created**: o momento em que o utilizador foi criado
- **updated**: a última vez em que as propriedades do utilizador foram modificadas
- **last_login**: a última vez em que o utilizador iniciou sessão

Um `Post` tem as seguintes propriedades:

- **id**: um identificador único, um número `i64`
- **author_id**: identificador único do autor (o `User` que criou o `Post`)
- **title**: título do artigo do blogue
- **content**: conteúdo do artigo do blogue
- **slug**: um identificador único do tipo *String*, derivado do título, adequado
  para usar em URLs
- **status**: para indicar o estado de rascunho ou publicado do artigo
- **created**: o momento em que o artigo foi criado
- **updated**: a última vez em que as propriedades do artigo foram modificadas
