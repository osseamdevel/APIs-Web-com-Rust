+++
title = "🇦🇴 Desenho de APIs"
description = ""
date = 2026-12-15T08:31:25+01:00
updated = 2026-12-15T08:31:25+01:00
draft = false
weight = 1070
sort_by = "weight"
template = "docs/page.html"
slug = "api-design"

[extra]
lead = ""
toc = true
top = false
+++

O desenho de APIs é um tema complexo, que exige muita reflexão e ponderação.
Nesta secção vamos discutir algumas boas práticas de desenho de APIs e dar
algumas dicas para desenhar APIs fáceis de usar e de manter. No entanto, isto é
apenas uma breve introdução ao tema: já foram escritos livros inteiros sobre o
assunto, e recomendamos a sua leitura para um conhecimento mais aprofundado. Um
ponto de partida pode ser o livro "RESTful Web API Patterns & Practices
Cookbook", da O'Reilly Media.

Também pode valer a pena olhares para especificações de APIs existentes, como a
[jsonapi.org](https://jsonapi.org/), para te inspirares. Outros recursos úteis
são as especificações [OpenAPI](https://www.openapis.org/) e
[json-schema.org](https://json-schema.org/).

O mais importante é que, antes de começares a desenhar a tua API, te sentes e
penses no que queres alcançar com ela. Tem em conta também a lógica e as
restrições dos teus sistemas de *backend*. Pensa nos dados que queres expor e na
forma como os queres expor. Considera as necessidades dos teus utilizadores e
como vão interagir com a tua API. Outro aspeto importante é a forma como os teus
utilizadores vão descobrir a tua API: através de documentação, de referências
cruzadas fornecidas nas respostas ou de um serviço como o
[Swagger](https://swagger.io/).

Procura sempre estabelecer convenções e respeitá-las. Isto torna a tua API mais
previsível e mais fácil de usar.

Os grandes fornecedores de APIs, como a Google, a Amazon ou a Microsoft, têm as
suas próprias diretrizes de desenho de APIs. Pode valer a pena consultá-las, para
te inspirares.

Algumas coisas a considerar:

- Como dar nomes às coisas? Usar camelCase ou snake_case?
- Como tratar os erros?
- Que tipos de erros podem ocorrer?
- Como representar os diferentes tipos de erros?
- Como representar estruturas de dados complexas?
- Como representar as relações entre recursos?
- Como tratar as respostas do tipo lista, a ordenação e a paginação?

Quando devolves uma resposta, a tua primeira ideia pode ser devolver
simplesmente os dados como um único objeto JSON. Vejamos um exemplo simples, um
utilizador:

```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@doe.com"
}
```

Por vezes isto chega. Mas, quando a tua API se torna mais complexa, podes querer
acrescentar mais informação à resposta. Por exemplo, podes querer incluir
metadados sobre a entidade devolvida. Para um único objeto, isto pode ser o tipo
do objeto e o seu URL canónico. Por exemplo:

```json
{
  "meta": {
    "type": "user",
    "url": "/users/1"
  },
  "data": {
    "id": 1,
    "name": "John Doe",
    "email": "john@doe.com"
  }
}
```

Para uma lista de objetos, isto pode ser o número total de elementos da lista ou
o número de páginas numa resposta paginada. Também podes querer incluir
ligações para recursos relacionados ou ligações para a página seguinte e para a
página anterior numa resposta paginada. Por exemplo:

```json
{
  "meta": {
    "total": 100,
    "page": 1,
    "per_page": 10
  },
  "data": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john@doe.com"
    }
  ],
  "links": {
    "self": "/users?page=1",
    "next": "/users?page=2",
    "prev": null
  }
}
```

## Limitações do JSON

Uma coisa a ter em conta ao trabalhar com JSON é que ele tem algumas
limitações. Primeiro, o tipo número do JavaScript é um número de ponto
flutuante de 64 bits, o que limita a precisão dos inteiros a 53 bits. Isto
significa que os inteiros maiores do que 2<sup>53</sup> não podem ser representados com
exatidão em JSON. Isto não é um problema na maioria dos casos de uso, mas é
algo a ter em mente.

Algumas implementações de analisadores e serializadores de JSON podem permitir
inteiros maiores do que 2<sup>53</sup>, mas não podes depender desse comportamento.

Se precisares de representar inteiros grandes com exatidão, podes querer usar uma
representação em texto (*string*) em vez de uma representação numérica.

### Datas e horas

Os valores de data e hora não têm uma representação especificada em JSON. Há
várias formas de os representar, e deves escolher uma e respeitá-la.

A forma mais fácil é representar as datas e horas como texto, de preferência num
dos formatos ISO 8601. É o formato mais usado para datas e horas e é suportado
pela maioria das linguagens de programação. Por exemplo, uma representação
completa de data e hora, com precisão ao segundo e com os dados do fuso horário,
teria este aspeto:

`"2021-05-01T18:20:00+02:00"`

Tem cuidado com os fusos horários e com o horário de verão ao trabalhar com
*timestamps* exatos. Podem ser difíceis de tratar corretamente. Podem ocorrer
erros ao converter entre UTC e a hora local, sobretudo quando a hora local é
ambígua devido às mudanças do horário de verão.

Por exemplo, na União Europeia, a hora muda duas vezes por ano, na primavera e
no outono. Na primavera, a hora avança uma hora e, no outono, recua uma hora.
Isto significa que há uma hora que ocorre duas vezes no outono e uma hora que não
ocorre de todo na primavera. As únicas formas de representar um instante com
exatidão são em UTC ou com uma diferença de fuso horário (*offset*) que inclua
também a informação sobre o estado do horário de verão.

## Null

Isto não é grande problema em Rust, porque o Rust não tem um valor `null`, só o
tipo `Option`, por isso estamos bastante conscientes da ausência de um valor.

Mas, em JSON, `null` é um valor especial que representa a ausência de um valor.
Por isso, sê sempre explícito sobre o facto de a tua API poder devolver um valor
`null` em algum sítio e documenta-o em conformidade.

Quando consomes uma API, deves verificar sempre se há valores `null` e tratá-los
de forma apropriada. Isto pode, por vezes, ser complicado, quando quem desenhou a
API se esqueceu de documentar o facto de um valor poder ser `null`.

## Estabilidade

Ao desenhar uma API, é importante considerar a sua estabilidade. Estabilidade
significa que a API não deve mudar inesperadamente e que as alterações devem ser
comunicadas aos utilizadores com antecedência. Isto é especialmente importante
nas APIs públicas, onde as alterações podem quebrar os clientes existentes.

Uma forma de garantir a estabilidade é usar versionamento. Ao versionar a tua
API, podes fazer alterações sem quebrar os clientes existentes. Quando fazes uma
alteração incompatível, podes lançar uma nova versão da API e permitir que os
clientes migrem para a nova versão ao seu próprio ritmo.

Outra forma de garantir a estabilidade é usar a descontinuação (*deprecation*).
Quando descontinuas uma funcionalidade, sinalizas aos utilizadores que ela vai
ser removida numa versão futura da API. Isto dá tempo aos utilizadores para
migrarem para uma nova funcionalidade antes de a antiga ser removida.

Uma técnica de versionamento é incluir o número da versão no URL. Por exemplo,
podes ter URLs como `/v1/users` e `/v2/users` para versões diferentes da API.
Isto facilita aos clientes a mudança entre versões, bastando alterar o URL.

Uma coisa importante a notar: normalmente não quebras os clientes existentes ao
acrescentar novos campos a uma resposta. É uma forma segura de estender a tua
API sem lançar uma nova versão.

## Documentação

Se escreves APIs que são usadas por outros para além de ti, esses utilizadores
têm de aprender de algum modo a usar a tua API. É aqui que entra a documentação.

Uma forma de documentar a tua API pode ser simplesmente escrever um documento de
texto que descreva os *endpoints* da API, os formatos dos pedidos e das
respostas e o comportamento esperado da API. É um bom começo, mas é muito mais
eficiente produzir documentação legível por máquinas, que pode ser usada para
gerar automaticamente documentação legível por humanos e bibliotecas cliente.

Basicamente, tens de descrever:

- que *endpoints* estão disponíveis
- que métodos estão disponíveis em cada *endpoint*
- que parâmetros podem ser passados a cada *endpoint*
- o que se pode esperar na resposta

Há dois formatos muito usados para a documentação de APIs JSON:
[JSON Schema](https://json-schema.org/) e [OpenAPI](https://www.openapis.org).
O JSON Schema é uma especificação para descrever a estrutura de dados JSON, e o
OpenAPI é uma especificação para descrever APIs RESTful. Os dois formatos são
em grande parte compatíveis, mas há algumas diferenças. (Desde a versão 3.1 do
OpenAPI, os esquemas de dados do OpenAPI são JSON Schema, na versão 2020-12, o
que aproxima ainda mais os dois formatos.)

### JSON Schema

O JSON Schema é usado sobretudo para descrever a estrutura dos objetos JSON
enviados e recebidos no corpo dos pedidos e das respostas HTTP. Uma
implementação de JSON Schema é a *crate* [schemars](https://docs.rs/schemars/latest/schemars)
para Rust. É bastante simples de usar. Primeiro, acrescenta-a ao projeto (a
*feature* `chrono04` é necessária para ela conhecer os tipos de data e hora da
`chrono`, e a `serde_json` serve para mostrar o resultado):

```bash
$ cargo add schemars --features chrono04 --package cli_app
$ cargo add serde_json --package cli_app
```

```rust
use chrono::{DateTime, Utc};
use schemars::{schema_for, JsonSchema};

#[derive(JsonSchema)]
pub enum PostStatus {
    Draft = 1,
    Published = 2,
}

#[derive(JsonSchema)]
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

fn main() {
    let schema = schema_for!(Post);
    println!("{}", serde_json::to_string_pretty(&schema).unwrap());
}
```

A macro `JsonSchema` oferece uma forma de construir automaticamente um esquema
JSON (*JSON schema*) a partir de uma estrutura de dados Rust. A macro
`schema_for!` gera a representação JSON propriamente dita do esquema, que pode ser
partilhada com os consumidores da tua API.

O esquema real tem este aspeto:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Post",
  "type": "object",
  "properties": {
    "author_id": {
      "type": "integer",
      "format": "int64"
    },
    "content": {
      "type": "string"
    },
    "created": {
      "type": "string",
      "format": "date-time"
    },
    "id": {
      "type": "integer",
      "format": "int64"
    },
    "slug": {
      "type": "string"
    },
    "status": {
      "$ref": "#/$defs/PostStatus"
    },
    "title": {
      "type": "string"
    },
    "updated": {
      "type": "string",
      "format": "date-time"
    }
  },
  "required": [
    "id",
    "author_id",
    "slug",
    "title",
    "content",
    "status",
    "created",
    "updated"
  ],
  "$defs": {
    "PostStatus": {
      "type": "string",
      "enum": [
        "Draft",
        "Published"
      ]
    }
  }
}
```

(Nas versões antigas do `schemars`, o esquema usava a versão "draft-07" do JSON
Schema e o `$ref` apontava para `#/definitions/...`. Na versão 1, usa-se a
versão 2020-12 e o caminho é `#/$defs/...`.)

Como podes ver, o esquema descreve a estrutura da estrutura de dados `Post` e do
*enum* `PostStatus`. O esquema inclui informação sobre os campos obrigatórios, os
tipos dos campos e quaisquer restrições sobre eles.

Podes usar este esquema para validar dados JSON. Por exemplo, quando
desserializas dados JSON de um pedido HTTP `POST`, podes validar os dados contra
o esquema, para garantir que correspondem à estrutura esperada, e devolver
mensagens de erro apropriadas se não corresponderem. É muito mais informativo do
que devolver simplesmente uma mensagem de "falha na desserialização".

Quando trabalhas com uma API remota, como consumidor, podes usar o JSON Schema
para gerar código cliente que consegue serializar pedidos à API ou desserializar
as respostas da API. Isto pode poupar-te muito tempo e esforço, porque não tens
de escrever o código cliente à mão. Além disso, podes validar cada resposta que
recebes da API, para garantir que ela corresponde à estrutura esperada. Por
exemplo, quando um atributo não é opcional, mas a API o devolve como `null`,
podes levantar um erro.

Os consumidores da tua API baseados em navegador podem usar o JSON Schema para
gerar tipos TypeScript e esquemas [zod](https://zod.dev/) para validar os dados
que recebem da tua API. O TypeScript também permite o preenchimento automático
dos nomes dos atributos na maioria dos IDEs, o que facilita a vida aos
programadores de *frontend*.

### OpenAPI

O OpenAPI é uma especificação para descrever APIs RESTful. É mais complexo do que
o JSON Schema. O OpenAPI consegue descrever não só a estrutura dos dados JSON
enviados e recebidos no corpo dos pedidos e das respostas HTTP, mas também a
estrutura dos próprios pedidos e respostas HTTP. Isto inclui o método HTTP, o
caminho do URL, os parâmetros de consulta (*query*), os cabeçalhos do pedido, os
códigos de estado da resposta e os cabeçalhos da resposta.

O OpenAPI descreve a estrutura da API num formato legível por máquinas, que pode
ser usado para gerar automaticamente documentação legível por humanos e
bibliotecas cliente. O formato é um ficheiro JSON, algo como isto:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "cli_app",
    "description": "",
    "license": {
      "name": ""
    },
    "version": "0.1.0"
  },
  "servers": [
    {
      "url": "/v1",
      "description": "Local server"
    }
  ],
  "paths": {
    "/hello": {
      "get": {
        "tags": [
          "hello"
        ],
        "operationId": "hello",
        "responses": {
          "200": {
            "description": "Hello World",
            "content": {
              "text/plain": {
                "schema": {
                  "type": "string"
                }
              }
            }
          }
        }
      }
    }
  },
  "components": {},
  "tags": [
    {
      "name": "hello",
      "description": "Hello"
    }
  ]
}
```

Este ficheiro OpenAPI descreve uma API simples, com um único *endpoint*, o
`/hello`. O *endpoint* responde a um pedido `GET` com um código de estado `200` e
um tipo de conteúdo `text/plain`. O corpo da resposta é um texto.

Para gerar este ficheiro, podemos usar a *crate* `utoipa`. Primeiro,
acrescentamos as dependências ao `Cargo.toml` (o `utoipa-swagger-ui` serve para
o Swagger UI, que vamos ver já a seguir):

```bash
$ cargo add utoipa --features axum_extras,chrono --package cli_app
$ cargo add utoipa-swagger-ui --features axum --package cli_app
```

```toml
[dependencies]
utoipa = { version = "6.0.0", features = ["axum_extras", "chrono"] }
utoipa-swagger-ui = { version = "10.0.2", features = ["axum"] }
```

Podemos descrever um único *endpoint* como este em `src/api/handlers/hello.rs`:

```rust
use crate::state::ApplicationState;
use axum::extract::State;
use axum::http::StatusCode;
use std::sync::Arc;

#[utoipa::path(
    get,
    path = "/hello",
    tag = "hello",
    responses(
        (status = 200, description = "Hello World", body = String),
    ),
)]
pub async fn hello(State(state): State<Arc<ApplicationState>>) 
        -> Result<String, StatusCode> {
    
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

A macro `utoipa::path` define um *endpoint* no formato OpenAPI. Primeiro
indicamos que este *endpoint* usa o método `GET` e se encontra em `/hello`.
Também etiquetamos este *endpoint* com a etiqueta (*tag*) `hello`, para podermos
agrupar os *endpoints* mais tarde. O atributo `responses` define as respostas
possíveis do *endpoint*. Neste caso, só temos uma resposta, com o código de
estado `200`, a descrição "Hello World" e um corpo do tipo `String`.

Para construir a especificação OpenAPI de toda a aplicação, criamos uma *struct*
em `src/api/v1.rs` e acrescentamos-lhe a macro `#[derive(OpenApi)]`:

```rust
use utoipa::OpenApi;

#[derive(OpenApi)]
#[openapi(
    paths(
        handlers::hello::hello,
    ),
    components(
        schemas(
            
        ),
    ),
    tags(
        (name = "hello", description = "Hello"),
    ),
    servers(
        (url = "/v1", description = "Local server"),
    ),
)]
pub struct ApiDoc;
```

Primeiro listamos os *endpoints* documentados no atributo `paths`. Depois
listamos as etiquetas que usámos, no atributo `tags`. Também definimos o
servidor disponível para testar a API, no atributo `servers`. O atributo
`components` serve para definir componentes reutilizáveis, como os esquemas,
mas neste exemplo não temos nenhum.

Por fim, em `src/api/mod.rs`, acrescentamos o seguinte excerto, para gerar ao
mesmo tempo a especificação OpenAPI e uma interface
[Swagger UI](https://swagger.io/tools/swagger-ui/):

```rust
use utoipa::OpenApi;
use utoipa_swagger_ui::SwaggerUi;

pub fn configure(state: Arc<ApplicationState>) -> Router {
    Router::new()
        .merge(SwaggerUi::new("/swagger-ui").url(
            "/v1/api-docs/openapi.json",
            crate::api::v1::ApiDoc::openapi(),
        ))
        .nest("/v1", v1::configure(state))
}
```

Depois de compilares e iniciares a aplicação, podes aceder ao Swagger UI em
`http://127.0.0.1:8080/swagger-ui` (o servidor redireciona para
`/swagger-ui/`) e à especificação OpenAPI em
`http://127.0.0.1:8080/v1/api-docs/openapi.json`. (O primeiro compilar demora um
pouco mais, porque o `utoipa-swagger-ui` descarrega os ficheiros do Swagger UI.)

A interface terá este aspeto (clicámos no `GET /hello` para o expandir; o texto
da interface do Swagger UI é sempre em inglês):

![A interface do Swagger UI, com o endpoint GET /hello documentado](images/swagger-hello.png)

Agora podemos documentar *endpoints* mais complexos, como o *endpoint* de criar
artigos, em `src/api/handlers/posts.rs`:

```rust
#[utoipa::path(
    post,
    path = "/posts",
    tag = "posts",
    request_body = CreatePostRequest,
    responses(
        (status = 200, description = "Post create", body = SinglePostResponse),
    ),
)]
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

Este *endpoint* usa o método `POST` e fica em `/posts`. O corpo do pedido é
definido pela *struct* `CreatePostRequest`. A resposta é um código de estado
`200`, com um corpo do tipo `SinglePostResponse`.

Ainda não documentámos estas *structs* para o OpenAPI. Para o fazer, vamos usar a
macro derivada `utoipa::ToSchema`:

```rust
use utoipa::ToSchema;

#[derive(Deserialize, ToSchema)]
pub struct CreatePostRequest {
    pub author_id: i64,
    pub slug: String,
    pub title: String,
    pub content: String,
    pub status: PostStatus,
}
```

A macro consegue gerar automaticamente o esquema JSON para os tipos básicos,
como `i64` e `String`, mas, para os nossos próprios tipos, como o `PostStatus`,
temos de implementar nós mesmos a *trait* `ToSchema`, acrescentando também lá a
macro derivada `ToSchema`:

```rust
#[derive(Copy, Clone, Serialize, Deserialize, ToSchema)]
pub enum PostStatus {
    Draft = 1,
    Published = 2,
}
```

Temos de repetir o mesmo na *struct* `SinglePostResponse` e em todos os tipos a
que ela faz referência (no nosso caso, o `Post`).

Depois disso, podemos acrescentar o nosso novo *endpoint* e todos os tipos
referenciados à *struct* `ApiDoc`, em `src/api/v1.rs`:

```rust
#[derive(OpenApi)]
#[openapi(
    paths(
        handlers::hello::hello,
        handlers::posts::create,
    ),
    components(
        schemas(
            crate::services::post::CreatePostRequest,
            crate::api::response::posts::SinglePostResponse,
            crate::model::Post,
            crate::model::PostStatus,
        ),
    ),
    tags(
        (name = "hello", description = "Hello"),
        (name = "posts", description = "Posts"),
    ),
    servers(
        (url = "/v1", description = "Local server"),
    ),
)]
pub struct ApiDoc;
```

Agora o Swagger UI mostra também o novo *endpoint* e a lista de esquemas. Ao
expandires o `POST /posts`, vês o corpo do pedido, com um exemplo gerado a partir
da `CreatePostRequest`, e o exemplo da resposta:

![O Swagger UI com os endpoints GET /hello e POST /posts e a lista de esquemas](images/swagger-posts.png)

Também podemos usar o OpenAPI para descrever parâmetros de caminho:

```rust
#[utoipa::path(
    put,
    path = "/posts/{id}",
    params(
        ("id" = i64, Path, description = "ID of the post"),
    ),
    tag = "posts",
    request_body = UpdatePostRequest,
    responses(
        (status = 200, description = "Post updates", body = SinglePostResponse),
    ),
)]
pub async fn update() {
    // ...
}
```

Aqui especificamos que o parâmetro `id` é um parâmetro de caminho do tipo `i64`.

Também podemos descrever parâmetros de consulta (*query*), de forma semelhante:

```rust
use utoipa::{IntoParams, ToSchema};

#[derive(Deserialize, Debug, IntoParams)]
#[into_params(parameter_in = Query)]
pub struct PagingParams {
    /// Page number
    pub page: i64,
    /// Items per page
    pub per_page: i64,
}

#[utoipa::path(
    get,
    path = "/posts",
    params(PagingParams),
    tag = "posts",
    responses(
        (status = 200, description = "Posts list", body = ListPostsResponse),
    ),
)]
pub async fn list() {
    // ...
}
```

Os comentários `///` do `PagingParams` não são comentários comuns: o `utoipa`
usa-os como descrição dos parâmetros na documentação, e é por isso que ficam em
inglês neste exemplo. A especificação gerada para os dois parâmetros de
consulta tem este aspeto:

```json
[
  {
    "name": "page",
    "in": "query",
    "description": "Page number",
    "required": true,
    "schema": { "type": "integer", "format": "int64" }
  },
  {
    "name": "per_page",
    "in": "query",
    "description": "Items per page",
    "required": true,
    "schema": { "type": "integer", "format": "int64" }
  }
]
```

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/api-design/openapi/)

## Validar pedidos com JSON Schema
 
Na secção sobre JSON Schema vimos que o `schemars` consegue gerar o esquema de uma
estrutura. Falámos de o usar para documentar a API, mas há outra utilização, mais
poderosa: **usar o mesmo esquema para validar os pedidos que chegam à API**.
 
Porquê? Lembra-te do capítulo *Persistência*: um `slug` com 300 caracteres passava
pelo nosso código, chegava à base de dados e resultava num erro 500. E, mesmo com os
tipos certos, o extrator `Json` do axum só diz uma coisa de cada vez, e numa
linguagem pouco amigável para quem consome a API:
 
```bash
$ curl -X PUT http://127.0.0.1:8080/v1/posts/1 \
    -H 'Content-Type: application/json' -d '{"slug":"x"}'
Failed to deserialize the JSON body into the target type: missing field `title` at line 1 column 12
```
 
Falta o `title`, mas também faltam o `content` e o `status`. Quem usa a API só
descobre isso depois de corrigir o primeiro erro, e depois o segundo, e depois o
terceiro. Vamos fazer melhor: validar o corpo do pedido contra o esquema e devolver
**todos os problemas de uma só vez**, com o caminho de cada campo.
 
### Acrescentar restrições ao esquema
 
O `schemars` permite descrever restrições com atributos `#[schemars(...)]`. Vamos
aplicá-las à `CreatePostRequest`, em `src/services/post.rs`:
 
```rust
use schemars::JsonSchema;
 
#[derive(Deserialize, ToSchema, JsonSchema)]
#[serde(deny_unknown_fields)]
pub struct CreatePostRequest {
    #[schemars(range(min = 1))]
    #[schema(minimum = 1)]
    pub author_id: i64,
    #[schemars(length(min = 1, max = 255), regex(pattern = r"^[a-z0-9]+(-[a-z0-9]+)*$"))]
    #[schema(min_length = 1, max_length = 255, pattern = r"^[a-z0-9]+(-[a-z0-9]+)*$")]
    pub slug: String,
    #[schemars(length(min = 1, max = 255))]
    #[schema(min_length = 1, max_length = 255)]
    pub title: String,
    pub content: String,
    pub status: PostStatus,
}
```
 
Há aqui três coisas a explicar:
 
- **`range`, `length` e `regex`** são restrições do `schemars`: o `author_id` tem de
  ser pelo menos 1, o `slug` e o `title` têm entre 1 e 255 caracteres (o tamanho da
  coluna `VARCHAR(255)` da base de dados) e o `slug` só pode ter letras minúsculas,
  números e hífenes, como em `hello-rust`.
- **`#[serde(deny_unknown_fields)]`** faz com que um pedido com campos que não
  existem na estrutura seja recusado. Reflete-se no esquema como
  `additionalProperties: false`.
- **Os atributos `#[schema(...)]`** são do `utoipa` e repetem as mesmas restrições.
  Tens de os repetir porque cada macro derivada lê apenas os seus próprios
  atributos. Em troca, o Swagger UI passa a mostrar exatamente as mesmas regras que
  a API aplica. Também o `PostStatus` precisa de `#[derive(JsonSchema)]`, tal como
  já tinha o `ToSchema`.
 
O esquema que o `schemars` gera para esta estrutura é:
 
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "CreatePostRequest",
  "type": "object",
  "properties": {
    "author_id": { "type": "integer", "format": "int64", "minimum": 1 },
    "content": { "type": "string" },
    "slug": {
      "type": "string",
      "maxLength": 255,
      "minLength": 1,
      "pattern": "^[a-z0-9]+(-[a-z0-9]+)*$"
    },
    "status": { "$ref": "#/$defs/PostStatus" },
    "title": { "type": "string", "maxLength": 255, "minLength": 1 }
  },
  "additionalProperties": false,
  "required": ["author_id", "slug", "title", "content", "status"],
  "$defs": {
    "PostStatus": { "type": "string", "enum": ["Draft", "Published"] }
  }
}
```
 
### A *crate* `jsonschema`
 
Para validar dados contra um esquema, precisamos de uma biblioteca que o interprete.
Usamos a *crate* `jsonschema`:
 
```bash
$ cargo add jsonschema --no-default-features --package cli_app
```
 
```toml
[dependencies]
jsonschema = { version = "0.66.1", default-features = false }
```
 
O `--no-default-features` é deliberado. As *features* por defeito desta *crate*
incluem `resolve-http` e `resolve-file`, que lhe permitem **ir buscar esquemas
referenciados a endereços HTTP e a ficheiros locais**. Num servidor, não queremos
que um esquema desencadeie pedidos de rede ou leituras de ficheiros. Os nossos
esquemas são gerados no próprio código e não precisam disso.
 
### Um extrator que valida
 
No capítulo *Compreender o Axum* usámos o extrator `Json`. Agora vamos criar o nosso
próprio extrator, o `ValidatedJson<T>`, que se usa exatamente da mesma forma, mas
valida o corpo antes de o entregar ao *handler*. Cria o ficheiro
`src/api/extract.rs` (e acrescenta `pub mod extract;` ao `src/api/mod.rs`):
 
```rust
use super::error::AppError;
use axum::extract::{FromRequest, Request};
use axum::http::StatusCode;
use axum::response::{IntoResponse, Response};
use axum::Json;
use jsonschema::Validator;
use schemars::{schema_for, JsonSchema};
use serde::de::DeserializeOwned;
use serde::Serialize;
use serde_json::Value;
use std::any::TypeId;
use std::collections::HashMap;
use std::sync::{Arc, Mutex, OnceLock};
 
/// Um extrator `Json` que valida o corpo do pedido contra o esquema JSON de `T`.
pub struct ValidatedJson<T>(pub T);
 
#[derive(Serialize)]
struct FieldError {
    // Onde está o problema, por exemplo "/slug"
    path: String,
    message: String,
}
 
#[derive(Serialize)]
struct ValidationErrors {
    errors: Vec<FieldError>,
}
 
/// Devolve o validador do esquema de `T`. É gerado e compilado só na primeira
/// vez que o tipo é usado, e fica guardado para os pedidos seguintes.
fn validator_for<T: JsonSchema + 'static>() -> anyhow::Result<Arc<Validator>> {
    static CACHE: OnceLock<Mutex<HashMap<TypeId, Arc<Validator>>>> = OnceLock::new();
 
    let mut cache = CACHE.get_or_init(Default::default).lock().unwrap();
    if let Some(validator) = cache.get(&TypeId::of::<T>()) {
        return Ok(validator.clone());
    }
 
    let schema = serde_json::to_value(schema_for!(T))?;
    let validator = jsonschema::validator_for(&schema).map_err(|e| anyhow::anyhow!(e.to_string()))?;
    let validator = Arc::new(validator);
    cache.insert(TypeId::of::<T>(), validator.clone());
 
    Ok(validator)
}
 
impl<S, T> FromRequest<S> for ValidatedJson<T>
where
    S: Send + Sync,
    T: DeserializeOwned + JsonSchema + 'static,
{
    type Rejection = Response;
 
    async fn from_request(req: Request, state: &S) -> Result<Self, Self::Rejection> {
        // 1. O extrator Json normal trata do 400 (JSON inválido) e do 415
        //    (cabeçalho Content-Type em falta).
        let Json(value) = Json::<Value>::from_request(req, state)
            .await
            .map_err(|rejection| rejection.into_response())?;
 
        // 2. Valida o corpo contra o esquema de `T`.
        let validator = validator_for::<T>().map_err(|e| AppError::from(e).into_response())?;
 
        let errors: Vec<FieldError> = validator
            .iter_errors(&value)
            .map(|error| FieldError {
                path: error.instance_path().to_string(),
                message: error.to_string(),
            })
            .collect();
 
        if !errors.is_empty() {
            return Err(
                (StatusCode::UNPROCESSABLE_ENTITY, Json(ValidationErrors { errors })).into_response(),
            );
        }
 
        // 3. O corpo é válido: agora a conversão para `T` não deve falhar.
        let data = serde_json::from_value(value)
            .map_err(|e| AppError::from(anyhow::Error::from(e)).into_response())?;
 
        Ok(ValidatedJson(data))
    }
}
```
 
Vamos percorrer o código.
 
- **`FromRequest`** é a *trait* que o axum usa para transformar o pedido num
  argumento do *handler*. O `Rejection` é o tipo devolvido quando a extração falha;
  usamos uma `Response` completa, para podermos devolver o código de estado e o
  corpo que quisermos.
- **Primeiro passo:** em vez de interpretarmos o JSON à mão, reaproveitamos o
  extrator `Json`, mas para um `serde_json::Value`, isto é, um valor JSON genérico,
  sem estrutura. Assim herdamos de graça as respostas `400 Bad Request` (JSON mal
  formado) e `415 Unsupported Media Type` (sem o cabeçalho `Content-Type`).
- **Segundo passo:** validamos o valor genérico contra o esquema de `T`. O
  `iter_errors` percorre **todas** as violações, e não só a primeira, e o
  `instance_path` indica onde está cada uma. Se houver erros, respondemos
  `422 Unprocessable Entity` com a lista.
- **Terceiro passo:** só depois de o corpo passar a validação o convertemos para `T`,
  com o `serde_json::from_value`.
- **A função `validator_for`** guarda os validadores numa *cache* partilhada,
  indexada pelo tipo (`TypeId`). Sem ela, gerávamos e compilávamos o esquema a cada
  pedido. O `OnceLock` inicializa a *cache* uma única vez, e o `Mutex` protege o
  acesso entre *threads*. Medimos pedidos inválidos numa compilação de depuração:
  **1,87 ms por pedido sem a *cache* e 0,64 ms com ela**. Os números são só
  indicativos, mas mostram que vale a pena.
 
Agora, no *handler* `create`, só temos de trocar o extrator:
 
```rust
use crate::api::extract::ValidatedJson;
 
pub async fn create(
    Extension(_claims): Extension<TokenClaims>,
    State(state): State<Arc<ApplicationState>>,
    ValidatedJson(payload): ValidatedJson<CreatePostRequest>,
) -> Result<Json<SinglePostResponse>, AppError> {
    let post = state.post_service.create_post(payload).await?;
 
    let response = SinglePostResponse { data: post };
 
    Ok(Json(response))
}
```
 
O resto do *handler* não muda: o `payload` continua a ser uma `CreatePostRequest`,
mas agora já sabemos que está dentro das regras.
 
### O resultado
 
Um pedido com **vários** problemas ao mesmo tempo:
 
```bash
$ curl -X POST http://127.0.0.1:8080/v1/posts \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    -d '{"author_id":0,"slug":"Olá Mundo","title":"","content":"x","status":"Foo"}'
```
 
```json
{
  "errors": [
    { "path": "/author_id", "message": "0 is less than the minimum of 1" },
    { "path": "/slug", "message": "\"Olá Mundo\" does not match \"^[a-z0-9]+(-[a-z0-9]+)*$\"" },
    { "path": "/status", "message": "\"Foo\" is not one of \"Draft\" or \"Published\"" },
    { "path": "/title", "message": "\"\" is shorter than 1 character" }
  ]
}
```
 
Resposta `422`, com todos os erros de uma só vez. Outros casos que testámos:
 
| Pedido | Resposta |
|---|---|
| `{"author_id":1}` (campos em falta) | `422`, com um erro por campo em falta (`"slug" is a required property`, `"title" is a required property`...) |
| `slug` com 300 caracteres | `422` com `path: "/slug"`. Antes era um erro 500 vindo da base de dados |
| `"author_id": "um"` | `422`: `"um" is not of type "integer"` |
| campo extra (`"admin": true`) | `422`: `Additional properties are not allowed ('admin' was unexpected)` |
| `{oops` (JSON mal formado) | `400 Bad Request` |
| sem o cabeçalho `Content-Type` | `415 Unsupported Media Type` |
| pedido válido | `200`, como antes |
 
E o Swagger UI, através do `utoipa`, mostra as mesmas restrições: o
`/v1/api-docs/openapi.json` inclui agora `minimum`, `minLength`, `maxLength` e
`pattern` no esquema da `CreatePostRequest`. A documentação e a validação dizem a
mesma coisa.
 
### Alguns cuidados
 
- **Os erros de campos em falta têm o caminho vazio.** O `"path": ""` significa "a
  raiz do objeto": o campo em falta está na própria mensagem (`"slug" is a required
  property`). Se preferires, podes extrair o nome do campo da mensagem, mas
  normalmente não é necessário.
- **As mensagens repetem o valor enviado.** No caso do `slug` de 300 caracteres, a
  resposta inclui os 300 caracteres. Isto é aceitável para valores pequenos, mas
  convém limitar o tamanho dos corpos dos pedidos (com o `RequestBodyLimitLayer`
  que vimos no capítulo *Compreender o Axum*), para ninguém enviar megabytes só para
  os receber de volta.
- **As mensagens estão em inglês.** São geradas pela biblioteca. Para uma API
  pública em português, podes usar o `path` e o tipo de erro para construíres as tuas
  próprias mensagens.
- **O esquema e a estrutura têm de andar juntos.** Se acrescentares um campo
  obrigatório à `struct`, o esquema gerado muda automaticamente, porque vem da mesma
  fonte. Mas os atributos `#[schema(...)]` do `utoipa` e `#[schemars(...)]` repetem
  as restrições à mão, e tens de os manter iguais.
- **Há alternativas.** Bibliotecas como a `validator` e a `garde` validam a estrutura
  **já desserializada**, com atributos próprios. São mais simples de usar, mas não
  partilham o esquema com a documentação. A vantagem do JSON Schema é que o mesmo
  esquema serve para documentar, validar e gerar código para os clientes.
 
### Exercícios
 
1. Aplica o `ValidatedJson` também ao *handler* `update`: acrescenta `JsonSchema` e
   as restrições à `UpdatePostRequest` e troca o extrator.
2. Valida também os parâmetros de consulta do `PagingParams`: `page` tem de ser pelo
   menos 1 e `per_page` tem de estar entre 1 e 100.
3. Escreve um teste que gere o esquema com `schema_for!` e confirme que um pedido
   válido e um inválido são aceite e recusado pelo `jsonschema::validator_for`.
