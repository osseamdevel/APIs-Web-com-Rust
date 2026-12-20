+++
title = "🇦🇴 Observabilidade"
description = ""
date = 2026-12-20T11:51:57+01:00
updated = 2026-12-20T11:51:57+01:00
draft = false
weight = 1090
sort_by = "weight"
template = "docs/page.html"
slug = "observability"

[extra]
lead = ""
toc = true
top = false
+++

Vamos começar este capítulo com a integração com o OpenTelemetry. O
OpenTelemetry pode ser usado para recolher todo o tipo de dados de telemetria:
métricas, registos (*logs*) e rastreio (*traces*). Neste exemplo vamos
concentrar-nos no rastreio, e mostrar mais tarde como gerar métricas a partir
desses eventos de rastreio.

## Integração com o OpenTelemetry

Nesta secção vamos implementar o básico da integração com o OpenTelemetry.

O que é o OpenTelemetry? Segundo o seu site,
[opentelemetry.io](https://opentelemetry.io/):

"O OpenTelemetry é um conjunto de ferramentas, APIs e SDKs. Usa-o para
instrumentar, gerar, recolher e exportar dados de telemetria (métricas,
registos e rastreio), para te ajudar a analisar o desempenho e o comportamento
do teu software."

Já usamos rastreio nesta aplicação, mas os eventos são simplesmente escritos na
saída padrão. Usando o OpenTelemetry, podemos encaminhar estes dados para
vários coletores de dados.

Ao longo deste exemplo vamos usar o [Jaeger](https://www.jaegertracing.io/)
como coletor de dados, correndo localmente num contentor docker. O Jaeger é um
projeto de código aberto, graduado pela CNCF, e não exige nenhum registo nem
conta: basta arrancá-lo. É também a alternativa mais citada quando se fala de
OpenTelemetry, por isso é um bom ponto de partida. Claro que podes usar
qualquer outro coletor de dados que suporte o OpenTelemetry, como o Grafana
Tempo, o HyperDX, ou um serviço gerido do teu fornecedor de nuvem preferido.

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/observability/opentelemetry).

### Arrancar o coletor

Para arrancar o Jaeger, acrescenta este serviço ao `docker-compose.yml` do teu
projeto (podes juntá-lo ao serviço da base de dados que já tens do capítulo
*Persistência*):

```yaml
services:
  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"   # interface web
      - "4318:4318"     # recetor OTLP, via HTTP
```

E arranca-o:

```bash
$ docker compose up -d jaeger
```

A interface do Jaeger fica disponível em `http://127.0.0.1:16686/`, e o
recetor OTLP, que é para onde a nossa aplicação vai enviar os dados, em
`http://127.0.0.1:4318/v1/traces`.

### As dependências

Já temos uma configuração mínima de rastreio em `src/commands/serve.rs`:

```rust
    let subscriber = tracing_subscriber::registry()
        .with(LevelFilter::from_level(Level::TRACE))
        .with(fmt::Layer::default());

    subscriber.init();
```

Esta escreve os eventos na saída padrão. Vamos substituí-la por uma
configuração mais complexa, que encaminha os eventos para o coletor.

Primeiro, temos de acrescentar as dependências do OpenTelemetry ao
`Cargo.toml`:

```bash
$ cargo add opentelemetry --features metrics,logs --package cli_app
$ cargo add opentelemetry_sdk --features rt-tokio,logs,experimental_trace_batch_span_processor_with_async_runtime --package cli_app
$ cargo add opentelemetry-otlp --features http-json,metrics,logs,reqwest-client,reqwest-rustls --package cli_app
$ cargo add opentelemetry-semantic-conventions --package cli_app
$ cargo add tracing-opentelemetry --package cli_app
```

```toml
[dependencies]
opentelemetry = { version = "0.33.1", features = ["metrics", "logs"] }
opentelemetry_sdk = { version = "0.33.1", features = ["rt-tokio", "logs", "experimental_trace_batch_span_processor_with_async_runtime"] }
opentelemetry-otlp = { version = "0.33.1", features = ["http-json", "metrics", "logs", "reqwest-client", "reqwest-rustls"] }
opentelemetry-semantic-conventions = "0.33.1"
tracing-opentelemetry = "0.34.0"
```

A *crate* `opentelemetry` é a *crate* principal, que fornece as bases da
implementação do OpenTelemetry. A *crate* `opentelemetry_sdk` é o SDK oficial
para o OpenTelemetry. A *crate* `opentelemetry-otlp` é a implementação do
protocolo OpenTelemetry; é esta que é usada para enviar de facto os dados aos
coletores, através da rede.

A *crate* `opentelemetry-semantic-conventions` fornece as convenções
semânticas para os eventos do OpenTelemetry. A *crate* `tracing-opentelemetry`
é a ponte entre as *crates* `tracing` e `opentelemetry`.

Sobre as *features* que usámos: a `rt-tokio` ativa o suporte ao *runtime*
`tokio`, e a `experimental_trace_batch_span_processor_with_async_runtime` ativa
a variante do processador de *spans* em lote que corre como uma tarefa
assíncrona normal, em vez de numa *thread* dedicada à parte (vamos já ver
porque é que isto importa). A `reqwest-client` escolhe o cliente HTTP
assíncrono `reqwest` para enviar os dados ao coletor.

### Configuração da aplicação

Agora temos de acrescentar uma opção às definições da aplicação, para os
utilizadores poderem ativar a integração com o OpenTelemetry.

Acrescenta o seguinte ao `src/settings.rs`:

```rust
#[derive(Deserialize, Debug, Clone)]
#[serde(rename_all = "camelCase")]
pub struct OtlpTarget {
    pub address: String,
    pub authorization: Option<String>,
}
```

e estende a *struct* `Logging` com o campo `otlp_target`:

```rust
#[derive(Debug, Deserialize, Default, Clone)]
#[allow(unused)]
pub struct Logging {
    pub log_level: Option<String>,
    pub otlp_target: Option<OtlpTarget>,
}
```

Desta forma podemos configurar o endereço do coletor e a chave de autorização
nas definições da aplicação (quer por ficheiro de configuração, quer por
variáveis de ambiente).

### Iniciar o rastreio

Agora, para iniciar a integração com o OpenTelemetry, temos de alterar o
ficheiro `src/commands/serve.rs`. Primeiro, temos de acrescentar o código de
inicialização do OpenTelemetry. Temos de importar bastante coisa:

```rust
use crate::settings::OtlpTarget;
use opentelemetry::trace::TracerProvider as _;
use opentelemetry::{global, KeyValue};
use opentelemetry_otlp::{SpanExporter, WithExportConfig, WithHttpConfig};
use opentelemetry_sdk::propagation::TraceContextPropagator;
use opentelemetry_sdk::runtime;
use opentelemetry_sdk::trace::span_processor_with_async_runtime::BatchSpanProcessor;
use opentelemetry_sdk::trace::{RandomIdGenerator, Sampler, SdkTracerProvider, Tracer};
use opentelemetry_sdk::Resource;
use std::collections::HashMap;
```

Depois, acrescentamos a função `init_tracer`, que vai inicializar a integração
com o OpenTelemetry, com base nas definições de `OtlpTarget`:

```rust
pub fn init_tracer(otlp_target: &OtlpTarget) -> anyhow::Result<Tracer> {
    // ...
}
```

Esta função vai devolver uma instância de `Tracer`, que podemos usar para criar
*spans* na nossa aplicação.

Se quisermos ativar o rastreio distribuído, temos de configurar a propagação de
contexto do OpenTelemetry:

```rust
    global::set_text_map_propagator(TraceContextPropagator::new());
```

Agora, primeiro temos de criar uma instância de `SpanExporter`, que vai enviar
os dados ao coletor. Vamos usar a *crate* `opentelemetry_otlp` para isso:

```rust
    let otlp_endpoint = otlp_target.address.as_str();

    let mut builder = SpanExporter::builder()
        .with_http()
        .with_endpoint(otlp_endpoint);

    if let Some(authorization) = &otlp_target.authorization {
        let mut headers = HashMap::new();
        headers.insert(String::from("Authorization"), authorization.clone());
        builder = builder.with_headers(headers);
    };

    let exporter = builder.build()?;
```

Criamos a instância de `SpanExporter` com o transporte HTTP e o endereço do
coletor. Se a chave de autorização estiver definida, acrescentamo-la aos
cabeçalhos do pedido HTTP. Por fim, construímos o exportador.

A seguir, temos de criar o processador que vai agrupar os *spans* em lotes
(*batches*) antes de os enviar ao exportador:

```rust
    let processor = BatchSpanProcessor::builder(exporter, runtime::Tokio).build();
```

Aqui há um pormenor importante. O processador em lote tem de executar o envio
dos dados de forma assíncrona, em segundo plano. A *crate* `opentelemetry_sdk`
oferece duas formas de o fazer: por defeito, cria uma *thread* do sistema
operativo dedicada, que trata do envio de forma síncrona e bloqueante; a outra
forma, que ativámos com a *feature*
`experimental_trace_batch_span_processor_with_async_runtime`, lança uma tarefa
assíncrona normal no nosso próprio *runtime* `tokio` (indicado pelo
`runtime::Tokio` acima), tal como qualquer outra tarefa da nossa aplicação.

Usamos a segunda forma de propósito. O exportador HTTP que escolhemos
(`reqwest-client`) é assíncrono e precisa de um `runtime` `tokio` ativo para
fazer os seus pedidos de rede. Se o processador por defeito, baseado numa
*thread* dedicada, tentar usar este exportador assíncrono fora do contexto do
`tokio`, a aplicação entra em pânico com um erro deste género:

```
thread 'OpenTelemetry.Traces.BatchProcessor' panicked:
there is no reactor running, must be called from the context of a Tokio 1.x runtime
```

Ao usarmos a variante baseada em `tokio::spawn`, o processador corre dentro do
mesmo `runtime` da nossa aplicação, e este problema desaparece.

Agora, criamos uma instância de `TracerProvider`, que vai fornecer as
instâncias de `Tracer` à nossa aplicação. O *provider* usa o processador que já
criámos para enviar os dados ao coletor:

```rust
    let tracer_provider = SdkTracerProvider::builder()
        .with_span_processor(processor)
        .with_sampler(Sampler::AlwaysOn)
        .with_id_generator(RandomIdGenerator::default())
        .with_max_events_per_span(64)
        .with_max_attributes_per_span(16)
        .with_resource(
            Resource::builder()
                .with_attributes(vec![KeyValue::new("service.name", "sample_application")])
                .build(),
        )
        .build();

    let tracer = tracer_provider.tracer("sample_application");

    // Mantém o provider vivo durante toda a execução do programa, para que os
    // spans em lote continuem a ser exportados.
    global::set_tracer_provider(tracer_provider);

    Ok(tracer)
}
```

Configurámos o *provider* com alguns valores razoáveis por defeito. A maior
parte deles é opcional; acrescentámo-los apenas para mostrar as
possibilidades. Também definimos um nome de serviço, que podemos usar para
identificar o serviço no coletor.

Por fim, registamos o *tracer provider* globalmente, com
`global::set_tracer_provider`. Isto é importante: se a variável `tracer_provider`
saísse de âmbito no final desta função e fosse destruída, o processador em
lote pararia de funcionar. Ao registá-lo globalmente, garantimos que fica vivo
durante toda a execução do programa.

### Ligar tudo no `serve`

Finalmente, temos de alterar a função `serve` em `src/commands/serve.rs`, para
inicializar a integração com o OpenTelemetry quando existir um `OtlpTarget`
definido nas configurações.

Primeiro, criamos a camada `telemetry_layer`, que vai ser usada para
encaminhar os eventos de rastreio ao coletor. Repara que é um `Option`, porque
só a queremos usar se o `OtlpTarget` estiver definido nas configurações:

```rust
    let telemetry_layer = if let Some(otlp_target) = settings.logging.otlp_target.clone() {
        let tracer = init_tracer(&otlp_target)?;
        Some(tracing_opentelemetry::layer().with_tracer(tracer))
    } else {
        None
    };
```

Depois, criamos a camada `stdout_log`, que vai escrever os eventos na saída
padrão:

```rust
    let stdout_log = tracing_subscriber::fmt::layer().with_filter(
        tracing_subscriber::EnvFilter::try_from_default_env()
            .unwrap_or(tracing_subscriber::EnvFilter::new("info")),
    );
```

Desta vez usamos o `EnvFilter` para definir o nível de registo com base na
variável de ambiente `RUST_LOG` (os valores possíveis, para uma configuração
global, são `trace`, `debug`, `info`, `warn`, `error`). Vamos usar o nível
`info` como predefinição. Para mais informação sobre o `EnvFilter`, consulta a
[documentação](https://docs.rs/tracing-subscriber/latest/tracing_subscriber/filter/struct.EnvFilter.html).

Por fim, criamos o *subscriber* com a `telemetry_layer` e a camada
`stdout_log`:

```rust
    let subscriber = tracing_subscriber::registry()
        .with(telemetry_layer)
        .with(stdout_log);

    subscriber.init();
```

Felizmente, a *crate* `tracing` aceita `Option` como camadas (*layers*), por
isso podemos simplesmente passar a `telemetry_layer` e a `stdout_log` ao
método `with` do `registry`, e funciona como esperado: quando a
`telemetry_layer` é `None`, ela simplesmente não faz nada.

## Instrumentar a aplicação

Já estamos prontos para enviar eventos de rastreio ao coletor, mas temos de
acrescentar instrumentação à nossa aplicação, para que ela envie de facto
alguns eventos.

Por exemplo, podemos acrescentar uma camada à nossa configuração do axum, para
rastrear todos os pedidos, em `src/api/mod.rs`. Usámos o exemplo do
repositório do próprio axum:

```rust
pub fn configure(state: Arc<ApplicationState>) -> Router {
    Router::new()
        .merge(SwaggerUi::new("/swagger-ui").url(
            "/v1/api-docs/openapi.json",
            crate::api::v1::ApiDoc::openapi(),
        ))
        .nest("/v1", v1::configure(state))
        .layer(
            TraceLayer::new_for_http().make_span_with(|request: &Request<_>| {
                // Regista o caminho da rota correspondida (com os marcadores por
                // preencher). Usa request.uri() ou o OriginalUri se quiseres o
                // caminho real.
                let matched_path = request
                    .extensions()
                    .get::<MatchedPath>()
                    .map(MatchedPath::as_str);

                tracing::info_span!(
                    "http_request",
                    method = ?request.method(),
                    matched_path,
                )
            }),
        )
}
```

(Esta `TraceLayer` substitui a que já tínhamos no `commands/serve.rs` desde o
capítulo *Compreender o Axum*; podes retirá-la de lá, já que agora o
`api::configure` trata disso.)

Também podemos instrumentar manualmente o nosso código com a *crate*
`tracing`. Por exemplo, num *endpoint* específico:

```rust
#[utoipa::path(
    get,
    path = "/hello",
    tag = "hello",
    responses(
        (status = 200, description = "Hello World", body = String),
    ),
)]
#[instrument(skip(state))]
pub async fn hello(State(state): State<Arc<ApplicationState>>) -> Result<String, StatusCode> {
    tracing::info!("Hello world!");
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

Tivemos de ignorar (*skip*) o parâmetro `state`, porque o atributo
`instrument` não suporta parâmetros que não sejam depuráveis (não implementem
`Debug`), e de qualquer forma ele não traz informação útil para o rastreio.

Para mais informação em pormenor sobre o atributo `instrument`, consulta a
[documentação](https://docs.rs/tracing/latest/tracing/attr.instrument.html).

Também podemos acrescentar mais eventos dentro da função instrumentada, como no
exemplo acima, na linha `tracing::info!("Hello world!");`.

## Executar e verificar

Agora já podemos iniciar a aplicação com a integração do OpenTelemetry ativa.

Para ativar o registo na consola, define a variável de ambiente `RUST_LOG`:

```bash
$ export RUST_LOG="info"
```

Para ativar a integração com o OpenTelemetry, define a variável de ambiente
`APP__LOGGING__OTLP_TARGET__ADDRESS`, apontando para o recetor OTLP do Jaeger
que arrancámos no início do capítulo:

```bash
$ export APP__LOGGING__OTLP_TARGET__ADDRESS="http://127.0.0.1:4318/v1/traces"
```

Se o teu coletor exigir autenticação (como seria o caso de um serviço na
nuvem), define também a variável `APP__LOGGING__OTLP_TARGET__AUTHORIZATION`:

```bash
$ export APP__LOGGING__OTLP_TARGET__AUTHORIZATION="<A_TUA_CHAVE_DE_API>"
```

O Jaeger local que arrancámos não precisa desta variável.

Agora já podemos compilar e executar a aplicação. Se extraíste o código-fonte
do GitHub, não te esqueças de arrancar e inicializar primeiro a base de dados;
vê a secção *Persistência* para mais informação.

```bash
$ cargo build
$ ./target/debug/cli_app serve
```

Para testar a integração, podemos usar o comando `curl` para enviar um pedido à
API:

```bash
$ curl -v http://127.0.0.1:8080/v1/hello
```

Na saída da consola já podes ver o evento de rastreio instrumentado:

```
2026-12-20T10:42:11.398214Z  INFO http_request{method=GET matched_path="/v1/hello"}:hello: cli_app::api::handlers::hello: Hello world!
```

Repara na estrutura: `http_request{...}` é o *span* criado pela nossa
`TraceLayer`, com o método e o caminho correspondido como campos; `hello` é o
*span* criado pelo atributo `#[instrument]` na nossa função; e, por fim, o
evento `Hello world!` que registámos manualmente lá dentro. Isto mostra a
hierarquia completa do rastreio: o pedido HTTP engloba a execução do
*handler*, que por sua vez contém o evento específico.

No site do Jaeger, em `http://127.0.0.1:16686/`, escolhe o serviço
`sample_application` na lista de serviços e clica em "Find Traces". Vais ver
na lista o *trace* do pedido que acabaste de enviar, com o nome do *span*
`http_request`, a sua duração e o momento em que ocorreu. Ao clicares nele,
vês os detalhes: o *span* principal `http_request`, com o *span* filho
`hello` lá dentro, e os atributos que associámos a cada um (o método HTTP, o
caminho correspondido).

Este é um exemplo muito básico de integração com o OpenTelemetry. Podes
acrescentar mais instrumentação à tua aplicação, para obteres rastreios mais
detalhados. Mas tem em mente que, quantos mais eventos enviares, mais dados
terás de guardar e processar. Deves considerar sempre os custos e os
benefícios dos dados que recolhes.
