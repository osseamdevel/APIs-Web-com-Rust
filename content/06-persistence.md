+++
title = "🇦🇴 Persistência"
description = ""
date = 2026-12-12T14:07:05+01:00
updated = 2026-12-12T14:07:05+01:00
draft = false
weight = 1060
sort_by = "weight"
template = "docs/page.html"
slug = "persistence"

[extra]
lead = ""
toc = true
top = false
+++

No mundo das aplicações web, a persistência resume-se a lembrar coisas. Ao
contrário dos programas de computador normais, as aplicações web são, por
natureza, *stateless* (sem estado). Isto significa que cada interação com o
servidor web é tratada como um novo começo. É aqui que entra a persistência: é a
magia que permite às aplicações web guardar informação entre sessões diferentes.

Há dois tipos principais de persistência nas aplicações web: a persistência de
sessão e a persistência de dados.

A persistência de sessão foca-se em lembrar informação dentro da sessão de
navegação de um único utilizador. Imagina que estás a acrescentar artigos a um
carrinho de compras online. A aplicação web usa a persistência de sessão para
manter o registo dos artigos que acrescentaste, mesmo que navegues para páginas
de produtos diferentes. Isto consegue-se normalmente com cookies ou guardando os
dados do lado do servidor durante um período limitado.

A persistência de dados é a mais difícil: trata de guardar dados de forma
permanente, para além de uma única sessão de utilizador. É aqui que entram as
bases de dados. As aplicações web podem guardar numa base de dados informação de
utilizadores, detalhes de produtos ou qualquer outro tipo de dados, garantindo
que sobrevivem mesmo depois de o utilizador fechar o navegador ou de o servidor
reiniciar.

Tipos diferentes de dados podem exigir tipos diferentes de bases de dados. Os
dados mais simples de guardar são um blob binário: um bloco de dados que
guardamos tal como está e cujo conteúdo não temos de consultar regularmente. É o
tipo de dados que pode ser guardado num sistema de ficheiros, como um ficheiro.
Claro que guardar assim não é o ideal para a escalabilidade, embora, com um
sistema de ficheiros partilhado como o AWS EFS, seja possível. É muito mais
comum usar um mecanismo dedicado de armazenamento de objetos, como o AWS S3, que
foi concebido para guardar e servir grandes quantidades de dados. Vamos tratar
deste tema mais à frente.

Um caso mais comum é guardar simples pares chave-valor. É o tipo de dados que
pode ser guardado num armazenamento chave-valor (*key-value store*), como o Redis
ou o Memcached. As sessões são um bom exemplo deste tipo de dados. Também há
algumas soluções baseadas em Rust, como o TiKV, que é um armazenamento
chave-valor distribuído.

O caso mais comum é guardar dados estruturados, que podem ser guardados numa base
de dados relacional, como o MySQL, o PostgreSQL ou o SQLite, ou numa base de
dados NoSQL, como o MongoDB ou o DynamoDB.

As bases de dados relacionais são as mais comuns. Baseiam-se no modelo relacional
de dados, que assenta na ideia de tabela. Cada tabela tem um conjunto de
colunas, e cada linha da tabela tem um valor para cada coluna. As colunas são
definidas quando a tabela é criada, e as linhas são acrescentadas e removidas à
medida que os dados mudam. Usa-se a linguagem SQL para interagir com a base de
dados.

As bases de dados NoSQL são um tipo mais recente de base de dados, concebidas
para serem mais escaláveis e flexíveis do que as relacionais. Há muitos tipos
diferentes de bases de dados NoSQL, mas todas partilham a ideia de guardar os
dados de uma forma que não se baseia no modelo relacional. Isto significa que
podem ser mais flexíveis e escaláveis, mas também que podem ser mais difíceis de
usar, porque não têm o mesmo tipo de estrutura que as bases de dados
relacionais. Os desenhos mais comuns são os armazenamentos de documentos, como o
MongoDB, os armazenamentos chave-valor que mencionámos antes e as bases de dados
de grafos, como o Neo4j ou o Amazon Neptune. As bases de dados de grafos foram
concebidas para guardar e consultar dados que estão ligados de formas complexas,
como as redes sociais ou outros tipos de redes. Há ainda outro tipo, os
chamados armazenamentos de colunas largas (*wide-column stores*), como o
Cassandra ou o ScyllaDB. Foram concebidos para guardar e consultar grandes
quantidades de dados e são muitas vezes usados para dados de séries temporais,
como registos (*logs*) ou dados de sensores.

Temos de mencionar o conceito de **ACID**, que é um conjunto de propriedades que
garantem que as transações de uma base de dados são processadas de forma fiável.
ACID é um acrónimo de Atomicidade, Consistência, Isolamento e Durabilidade (em
inglês, *Atomicity, Consistency, Isolation, Durability*). Atomicidade significa
que as transações são "tudo ou nada": ou todas as alterações são feitas, ou
nenhuma é. Consistência significa que a base de dados está sempre num estado
consistente, mesmo que uma transação falhe. Isolamento significa que as
transações são processadas independentemente umas das outras, para que não
interfiram entre si. Durabilidade significa que, depois de uma transação ser
confirmada (*committed*), ela é permanente, mesmo que a base de dados falhe. O
ACID é um conceito muito importante no desenho de bases de dados e é uma das
razões pelas quais as bases de dados relacionais são tão populares.

As bases de dados NoSQL são muitas vezes concebidas para serem mais escaláveis do
que as relacionais, mas muitas vezes sacrificam algumas das propriedades ACID
para o conseguirem.

Outro tema que temos de mencionar é o teorema **CAP**, que afirma ser impossível
um sistema informático distribuído fornecer em simultâneo as três garantias
seguintes:

- Consistência (*Consistency*): cada leitura recebe a escrita mais recente ou um
  erro
- Disponibilidade (*Availability*): cada pedido recebe uma resposta, sem garantia
  de que ela contenha a escrita mais recente
- Tolerância a partições (*Partition tolerance*): o sistema continua a funcionar
  apesar de um número arbitrário de mensagens serem perdidas (ou atrasadas) pela
  rede entre os nós

Num sistema distribuído, só podes ter duas das três. Este é um conceito muito
importante no desenho de sistemas distribuídos e é uma das razões pelas quais os
sistemas distribuídos são tão difíceis de desenhar e construir.

As bases de dados relacionais são concebidas sobretudo para fornecer
consistência. A forma mais comum de replicação no mundo relacional é ter uma base
de dados primária, que é a única que pode aceitar escritas, e uma ou mais bases
de dados réplica, que podem aceitar leituras. A isto chama-se replicação
primário-réplica (antigamente, *master-slave*). Com componentes adicionais é
possível conseguir um *failover* automático, de modo a que, se a base de dados
primária falhar, uma das réplicas possa assumir o seu lugar. A isto chama-se uma
configuração de alta disponibilidade.

As bases de dados NoSQL oferecem uma variedade de compromissos entre consistência
e disponibilidade, e são muitas vezes concebidas para serem mais tolerantes a
partições de rede. Isto significa que podem oferecer melhor disponibilidade do
que as bases de dados relacionais, mas à custa da consistência. É por isso que as
bases de dados NoSQL são muitas vezes usadas em sistemas distribuídos, onde é
mais importante conseguir continuar a funcionar perante problemas de rede do que
ter uma visão consistente dos dados. Os compromissos entre as propriedades C-A-P
são, por vezes, configuráveis, pelo que podes escolher a melhor configuração para
o teu caso de uso.

Este capítulo vai tratar sobretudo da persistência de dados. Primeiro vamos
cobrir as bases de dados relacionais tradicionais. Podem ser usadas diretamente
com SQL ou através de uma biblioteca ORM (*Object-Relational Mapping*, mapeamento
objeto-relacional), como o Diesel ou o SeaORM.

Depois vamos cobrir as bases de dados NoSQL, sobretudo o MongoDB. Mais tarde
vamos apresentar o SurrealDB, uma base de dados NoSQL escrita em Rust. Esta pode
ser embutida diretamente na tua aplicação e oferece uma camada de armazenamento
de dados muito flexível. Pode usar armazenamento de dados em memória, armazenamento
local baseado no RocksDB ou ligar-se a um cluster de armazenamento distribuído
baseado no TiKV. O modelo de dados do SurrealDB é baseado em documentos, mas tem
uma linguagem de consulta parecida com SQL e também pode ser usado como base de
dados de grafos.

## Acrescentar uma base de dados

Vamos usar o docker e o `docker compose` para acrescentar uma base de dados ao
nosso projeto. Vamos usar o MariaDB (que é um *fork* do MySQL) como base de
dados. Um ficheiro `docker-compose.yml` de exemplo está disponível no diretório
`persistence/sqlx/` do código de exemplo.

```yaml
services:
  db:
    image: mariadb
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: sampledb
      MYSQL_USER: user
      MYSQL_PASSWORD: password
    volumes:
      - data:/var/lib/mysql
    ports:
      - "3306:3306"
volumes:
  data:
```

(Nas versões antigas do Compose, este ficheiro começava com a linha
`version: '3'`. Hoje o campo `version` é ignorado e o docker até avisa que está
obsoleto, por isso retirámo-lo.)

De acordo com este ficheiro, vamos ter uma base de dados MariaDB a correr num
contentor docker. A base de dados chama-se `sampledb` e tem um utilizador
chamado `user`, com a palavra-passe `password`. A base de dados fica acessível na
porta 3306.

Vamos arrancar a base de dados com o `docker compose`:

```bash
$ cd persistence/sqlx
$ docker compose up -d
```

(Se tiveres uma instalação mais antiga, o comando pode ser `docker-compose`, com
hífen.) Podemos verificar se a base de dados está a correr com o comando
`docker ps`:

```bash
$ docker ps
```

Também podemos verificar se a base de dados está acessível com o cliente de
linha de comandos `mysql`:

```bash
$ mysql -h 127.0.0.1 -u user -p sampledb
```

Quando pedir a palavra-passe, escreve `password`. Se tudo estiver bem configurado,
deves ver um *prompt* como este:

```bash
MariaDB [sampledb]>
```

Agora cria as tabelas da nossa aplicação. Vamos usar o cliente de linha de
comandos `mysql` para isso. Os comandos SQL estão no ficheiro
`persistence/sqlx/schema.sql`:

```SQL
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(255) NOT NULL,
  password VARCHAR(255) NOT NULL,
  status INT NOT NULL DEFAULT 1,
  created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  last_login TIMESTAMP NULL,
  UNIQUE (username)
);

CREATE TABLE posts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  author_id INT NOT NULL REFERENCES users(id),
  slug VARCHAR(255) NOT NULL,
  title VARCHAR(255) NOT NULL,
  content TEXT NOT NULL,
  status integer NOT NULL DEFAULT 1,
  created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE (slug)
);
```

(Acrescentámos `NULL` à coluna `last_login`, para que ela aceite valores nulos de
forma explícita em qualquer versão do MySQL ou do MariaDB, já que alguns
comportamentos por defeito das colunas `TIMESTAMP` variam entre versões. Repara
também que o `author_id` de um artigo tem de ser o `id` de um utilizador que
exista: a base de dados recusa artigos com autores inexistentes.)

Podemos executar estes comandos com o cliente de linha de comandos `mysql`:

```bash
$ mysql -h 127.0.0.1 -u user -p sampledb < schema.sql
```

Agora temos uma base de dados configurada e pronta a usar. Podemos usar o comando
`mysql` para verificar que as tabelas foram criadas:

```bash
$ mysql -h 127.0.0.1 -u user -p sampledb
MariaDB [sampledb]> SHOW TABLES;
```

## Usar o SQLx

O SQLx é um cliente SQL moderno para Rust, concebido para ser fácil de usar e
eficiente. Foi desenhado para operação assíncrona, por isso depende de executores
como o Tokio, o async-std ou o smol. Nós vamos usá-lo com o Tokio.

Podes encontrar o código de exemplo no
[GitHub](https://github.com/Rust-Book-Collective/rust-api-code/tree/main/persistence/sqlx)

Primeiro, acrescenta a dependência `sqlx` ao ficheiro `Cargo.toml` (as macros já
vêm incluídas, com a *feature* `macros`, por isso não precisas de acrescentar a
`sqlx-macros` à parte):

```bash
$ cargo add sqlx --features mysql,runtime-tokio,tls-rustls,chrono,macros --package cli_app
```

```toml
[dependencies]
sqlx = { version = "0.9.1", features = ["mysql", "runtime-tokio", "tls-rustls", "chrono", "macros"] }
```

Sobre as *features*:

- `mysql`: esta *feature* ativa o suporte para a base de dados MySQL (e MariaDB)
- `runtime-tokio`: esta *feature* ativa o suporte para o *runtime* `tokio`
- `tls-rustls`: esta *feature* ativa o suporte para a biblioteca TLS `rustls`
- `chrono`: esta *feature* ativa o suporte para a biblioteca de datas e horas
  `chrono`
- `macros`: esta *feature* ativa o suporte para as macros do `sqlx`, como a
  `query!`

Executa `cargo build` para descarregar e compilar as dependências.

Agora já podemos usar a biblioteca `sqlx` para nos ligarmos à base de dados e
executarmos consultas SQL. Vamos precisar também da ferramenta de linha de
comandos `sqlx`; para a instalar, executa:

```bash
$ cargo install sqlx-cli
```

(Para compilar só o necessário e evitar a dependência do OpenSSL, podes
instalar uma versão reduzida:
`cargo install sqlx-cli --no-default-features --features rustls,mysql`.)

Para usar a nossa base de dados com o `sqlx`, temos de criar uma variável de
ambiente `DATABASE_URL`. Esta variável deve conter a cadeia de ligação à base de
dados.

Por exemplo:

```bash
$ export DATABASE_URL=mysql://user:password@127.0.0.1/sampledb 
```

Esta variável é usada **ao compilar**: as macros `query!` ligam-se à base de dados
durante a compilação, para verificarem se as consultas SQL e os tipos das colunas
correspondem ao código. (O `sqlx` também lê a `DATABASE_URL` de um ficheiro
`.env`.) Por isso a base de dados tem de estar a correr e com as tabelas criadas
antes do `cargo build`.

Agora executa `cargo sqlx prepare --workspace` a partir do diretório raiz do
*workspace*, para verificar a nossa implementação e guardar a informação do
esquema da base de dados para utilização posterior. Isto cria uma pasta `.sqlx`,
que deves guardar no repositório git: com ela, o projeto compila sem base de dados
(por exemplo, num servidor de integração contínua), com a variável de ambiente
`SQLX_OFFLINE=true`.

Para executar de facto a nossa aplicação, temos de exportar o URL da base de
dados noutra variável de ambiente, `APP__DATABASE__URL`:

```bash
$ export APP__DATABASE__URL=mysql://user:password@127.0.0.1/sampledb
```

Já tínhamos uma configuração do `ApplicationState` em `src/commands/serve.rs`:

```rust
let state = Arc::new(ApplicationState::new(settings.clone()));
```

Agora temos de a estender com uma ligação à base de dados:

```rust
let db_url = settings
    .database
    .url
    .clone()
    .expect("Database URL is not set");
let pool = sqlx::MySqlPool::connect(&db_url).await?;

let state = Arc::new(ApplicationState::new(settings.clone(), pool));
```

Criamos um novo `MySqlPool` e passamo-lo ao construtor do `ApplicationState`. No
construtor, usamos o *pool* para configurar uma nova implementação de
`UserService`, desta vez baseada em MySQL:

```rust
pub struct ApplicationState {
    pub settings: ArcSwap<Settings>,
    pub user_service: Arc<MySQLUserService>,
    pub post_service: Arc<InMemoryPostService>,
}

impl ApplicationState {
    pub fn new(settings: Settings, pool: MySqlPool) -> Self {
        Self {
            settings: ArcSwap::from_pointee(settings),
            user_service: Arc::new(MySQLUserService::new(pool)),
            post_service: Arc::new(InMemoryPostService::default()),
        }
    }

    ...
}
```

A implementação `MySQLUserService` está em `src/services/user.rs`. Implementa a
mesma *trait* `UserService` que o `InMemoryUserService`, mas usa o `sqlx` para
interagir com a base de dados. O modelo de dados subjacente e as estruturas de
pedido e resposta são os mesmos. O construtor limita-se a criar uma nova
instância do serviço, guardando o *pool* da base de dados:

```rust
pub struct MySQLUserService {
    pub pool: MySqlPool,
}

impl MySQLUserService {
    pub fn new(pool: MySqlPool) -> Self {
        Self { pool }
    }
}
```

Agora a implementação da *trait* usa o *pool* para executar consultas SQL. O
método `get_user_by_id`, por exemplo, tem este aspeto:

```rust
impl UserService for MySQLUserService {
    async fn get_user_by_id(&self, id: i64) -> anyhow::Result<User> {
        let res = sqlx::query!(
            r#"
            SELECT id, username, password, status, created, updated, last_login
            FROM users
            WHERE id = ?
            "#,
            id
        );

        res.fetch_one(&self.pool)
            .await
            .map(|row| User {
                id: row.id as i64,
                username: row.username,
                password: row.password,
                status: UserStatus::from(row.status),
                created: row.created.unwrap_or_default(),
                updated: row.updated.unwrap_or_default(),
                last_login: row.last_login,
            })
            .map_err(|e| anyhow::anyhow!(e).context(format!("Failed to get user by id: {}", id)))
    }
    ...
}
```

A macro `sqlx::query!` serve para criar uma nova consulta SQL. Os pontos de
interrogação são marcadores para a ligação de parâmetros (*parameter binding*).
Aqui ligamos um único parâmetro, a variável `id`. O método `fetch_one` serve para
executar a consulta e obter uma única linha do conjunto de resultados. Essa linha
é depois convertida numa *struct* `User`. Se a consulta falhar, é devolvido um
erro.

A base de dados guarda o *enum* `status` como um inteiro, por isso temos de o
converter com a *trait* `From`, em `src/model.rs`:

```rust
impl From<i32> for UserStatus {
    fn from(value: i32) -> Self {
        match value {
            1 => UserStatus::Active,
            2 => UserStatus::Blocked,
            _ => UserStatus::Active,
        }
    }
}

impl From<UserStatus> for i32 {
    fn from(value: UserStatus) -> Self {
        match value {
            UserStatus::Active => 1,
            UserStatus::Blocked => 2,
        }
    }
}
```

O método `create_user` funciona de forma semelhante:

```rust
async fn create_user(&self, req: CreateUserRequest) -> anyhow::Result<User> {
    let query = sqlx::query!(
        r#"
            INSERT INTO users ( username, password, status, created, updated, last_login )
            VALUES ( ?, ?, ?, NOW(), NOW(), NULL )
        "#,
         req.username, req.password, i32::from(req.status));

    let res = query.execute(&self.pool)
        .await?
        .last_insert_id();

    let id: i64 = res.try_into().or_else(|_| anyhow::bail!("Failed to convert user id"))?;

    let user = self.get_user_by_id(id).await?;

    Ok(user)
}
```

Criamos uma nova consulta SQL com a macro `sqlx::query!`, ligamos os parâmetros do
`CreateUserRequest` e executamos a consulta. O método `last_insert_id` obtém o ID
atribuído ao utilizador acabado de criar. Temos de o converter para `i64`, porque
foi esse o tipo que usámos na *struct* `User` (outra abordagem é usar o tipo
`u64` nos campos de id).

Por fim, voltamos a ler o registo recém-criado, para o podermos devolver ao
cliente, incluindo os campos `created` e `updated`, calculados automaticamente.

Os métodos `update_user` e `delete_user` ainda não existem na nossa *trait*
`UserService`, que até aqui só tinha as operações de leitura e de criação.
Acrescentamo-los, juntamente com a estrutura do pedido de atualização, em
`src/services/user.rs`:

```rust
use chrono::{DateTime, Utc};

pub struct UpdateUserRequest {
    pub username: String,
    pub password: String,
    pub status: UserStatus,
    pub last_login: Option<DateTime<Utc>>,
}

#[allow(async_fn_in_trait)]
pub trait UserService {
    async fn get_all_users(&self) -> anyhow::Result<Vec<User>>;
    async fn get_user_by_id(&self, id: i64) -> anyhow::Result<User>;
    async fn get_user_by_name(&self, name: &str) -> anyhow::Result<User>;
    async fn create_user(&self, req: CreateUserRequest) -> anyhow::Result<User>;
    async fn update_user(&self, id: i64, req: UpdateUserRequest) -> anyhow::Result<User>;
    async fn delete_user(&self, id: i64) -> anyhow::Result<()>;
}
```

Como a *trait* cresceu, o `InMemoryUserService` também tem de implementar os dois
novos métodos:

```rust
async fn update_user(&self, id: i64, req: UpdateUserRequest) -> anyhow::Result<User> {
    let mut data = self.data.lock().await;
    let user = data
        .items
        .get_mut(&id)
        .ok_or(anyhow::anyhow!("User not found: {}", id))?;

    user.username = req.username;
    user.password = req.password;
    user.status = req.status;
    user.last_login = req.last_login;
    user.updated = chrono::offset::Utc::now();

    Ok(user.clone())
}

async fn delete_user(&self, id: i64) -> anyhow::Result<()> {
    let mut data = self.data.lock().await;
    match data.items.remove(&id) {
        None => anyhow::bail!("User not found: {}", id),
        Some(_) => Ok(()),
    }
}
```

O método `update_user` do `MySQLUserService` é, mais uma vez, bastante parecido:

```rust
async fn update_user(&self, id: i64, req: UpdateUserRequest) -> anyhow::Result<User> {
    let query = sqlx::query!(
        r#"
            UPDATE users
            SET username = ?, password = ?, status = ?, updated = NOW(), last_login = ?
            WHERE id = ?
        "#,
        req.username, req.password, i32::from(req.status), req.last_login, id);


    query.execute(&self.pool).await?;

    let user = self.get_user_by_id(id).await?;

    Ok(user)
}
```

O método `delete_user` é ainda mais simples, porque não temos de devolver nada:

```rust
async fn delete_user(&self, id: i64) -> anyhow::Result<()> {
    let query = sqlx::query!(
        r#"
            DELETE FROM users
            WHERE id = ?
        "#,
        id);

    query.execute(&self.pool).await?;

    Ok(())
}
```

Os dois métodos de leitura que faltam, `get_all_users` e `get_user_by_name`, seguem
o mesmo padrão (o primeiro usa `fetch_all`, que devolve todas as linhas):

```rust
async fn get_all_users(&self) -> anyhow::Result<Vec<User>> {
    let rows = sqlx::query!(
        r#"
        SELECT id, username, password, status, created, updated, last_login
        FROM users
        "#
    )
    .fetch_all(&self.pool)
    .await
    .map_err(|e| anyhow::anyhow!(e).context("Failed to get all users"))?;

    Ok(rows
        .into_iter()
        .map(|row| User {
            id: row.id as i64,
            username: row.username,
            password: row.password,
            status: UserStatus::from(row.status),
            created: row.created.unwrap_or_default(),
            updated: row.updated.unwrap_or_default(),
            last_login: row.last_login,
        })
        .collect())
}

async fn get_user_by_name(&self, name: &str) -> anyhow::Result<User> {
    let res = sqlx::query!(
        r#"
        SELECT id, username, password, status, created, updated, last_login
        FROM users
        WHERE username = ?
        "#,
        name
    );

    res.fetch_one(&self.pool)
        .await
        .map(|row| User {
            id: row.id as i64,
            username: row.username,
            password: row.password,
            status: UserStatus::from(row.status),
            created: row.created.unwrap_or_default(),
            updated: row.updated.unwrap_or_default(),
            last_login: row.last_login,
        })
        .map_err(|e| anyhow::anyhow!(e).context(format!("Failed to get user by name: {}", name)))
}
```

Agora que os utilizadores ficam guardados na base de dados, há uma alteração
necessária no arranque. No capítulo anterior criávamos o utilizador `admin` de
cada vez que a aplicação arrancava. Com uma base de dados que persiste, isso
falharia no segundo arranque, porque o nome de utilizador é único. Por isso, só o
criamos se ainda não existir, em `src/commands/serve.rs`:

```rust
if state.user_service.get_user_by_name("admin").await.is_err() {
    state
        .user_service
        .create_user(CreateUserRequest {
            username: "admin".to_string(),
            password: encrypt_password("admin")?,
            status: UserStatus::Active,
        })
        .await?;
}
```

Depois destas modificações, podes executar de novo `cargo sqlx prepare
--workspace` e `cargo build`, e a aplicação passa a usar a base de dados, em vez do
armazenamento em memória, para obter e guardar os dados dos utilizadores. O método
de início de sessão, por exemplo, só aceita um nome de utilizador quando ele
existe na base de dados. Experimenta: inicia a aplicação, faz um início de sessão
com o `admin`, para a aplicação e arranca-a de novo. O utilizador continua lá.

Podes implementar o `MysqlPostService` de forma semelhante. Tenta fazê-lo tu
próprio e, se ficares preso, consulta a solução nos exemplos de código. Para
poderes comparar, aqui fica uma solução possível, em `src/services/post.rs`. Para
os artigos, precisas também de converter o estado, com as mesmas `From<i32>` e
`From<PostStatus>` que fizemos para o `UserStatus` (no `model.rs`, com
`Draft = 1` e `Published = 2`):

```rust
use sqlx::MySqlPool;

pub struct MySQLPostService {
    pub pool: MySqlPool,
}

impl MySQLPostService {
    pub fn new(pool: MySqlPool) -> Self {
        Self { pool }
    }
}

impl PostService for MySQLPostService {
    async fn get_all_posts(&self) -> anyhow::Result<Vec<Post>> {
        let rows = sqlx::query!(
            r#"
            SELECT id, author_id, slug, title, content, status, created, updated
            FROM posts
            "#
        )
        .fetch_all(&self.pool)
        .await
        .map_err(|e| anyhow::anyhow!(e).context("Failed to get all posts"))?;

        Ok(rows
            .into_iter()
            .map(|row| Post {
                id: row.id as i64,
                author_id: row.author_id as i64,
                slug: row.slug,
                title: row.title,
                content: row.content,
                status: PostStatus::from(row.status),
                created: row.created.unwrap_or_default(),
                updated: row.updated.unwrap_or_default(),
            })
            .collect())
    }

    async fn get_post_by_id(&self, id: i64) -> anyhow::Result<Post> {
        let row = sqlx::query!(
            r#"
            SELECT id, author_id, slug, title, content, status, created, updated
            FROM posts
            WHERE id = ?
            "#,
            id
        )
        .fetch_one(&self.pool)
        .await
        .map_err(|e| anyhow::anyhow!(e).context(format!("Failed to get post by id: {}", id)))?;

        Ok(Post {
            id: row.id as i64,
            author_id: row.author_id as i64,
            slug: row.slug,
            title: row.title,
            content: row.content,
            status: PostStatus::from(row.status),
            created: row.created.unwrap_or_default(),
            updated: row.updated.unwrap_or_default(),
        })
    }

    async fn get_post_by_slug(&self, slug: &str) -> anyhow::Result<Post> {
        let row = sqlx::query!(
            r#"
            SELECT id, author_id, slug, title, content, status, created, updated
            FROM posts
            WHERE slug = ?
            "#,
            slug
        )
        .fetch_one(&self.pool)
        .await
        .map_err(|e| anyhow::anyhow!(e).context(format!("Failed to get post by slug: {}", slug)))?;

        Ok(Post {
            id: row.id as i64,
            author_id: row.author_id as i64,
            slug: row.slug,
            title: row.title,
            content: row.content,
            status: PostStatus::from(row.status),
            created: row.created.unwrap_or_default(),
            updated: row.updated.unwrap_or_default(),
        })
    }

    async fn create_post(&self, req: CreatePostRequest) -> anyhow::Result<Post> {
        let res = sqlx::query!(
            r#"
            INSERT INTO posts ( author_id, slug, title, content, status, created, updated )
            VALUES ( ?, ?, ?, ?, ?, NOW(), NOW() )
            "#,
            req.author_id,
            req.slug,
            req.title,
            req.content,
            i32::from(req.status)
        )
        .execute(&self.pool)
        .await?
        .last_insert_id();

        let id: i64 = res
            .try_into()
            .or_else(|_| anyhow::bail!("Failed to convert post id"))?;

        self.get_post_by_id(id).await
    }

    async fn update_post(&self, id: i64, req: UpdatePostRequest) -> anyhow::Result<Post> {
        let result = sqlx::query!(
            r#"
            UPDATE posts
            SET slug = ?, title = ?, content = ?, status = ?, updated = NOW()
            WHERE id = ?
            "#,
            req.slug,
            req.title,
            req.content,
            i32::from(req.status),
            id
        )
        .execute(&self.pool)
        .await?;

        // Se nenhuma linha foi alterada, o artigo não existe.
        if result.rows_affected() == 0 {
            anyhow::bail!("Post not found: {}", id);
        }

        self.get_post_by_id(id).await
    }

    async fn delete_post(&self, id: i64) -> anyhow::Result<()> {
        let result = sqlx::query!(
            r#"
            DELETE FROM posts
            WHERE id = ?
            "#,
            id
        )
        .execute(&self.pool)
        .await?;

        if result.rows_affected() == 0 {
            anyhow::bail!("Post not found: {}", id);
        }

        Ok(())
    }
}
```

Para a usares, troca no `ApplicationState` o tipo do `post_service` para
`Arc<MySQLPostService>` e cria-o com o mesmo *pool*:
`Arc::new(MySQLPostService::new(pool))` (como o *pool* também é usado pelo
serviço de utilizadores, passa-lhe um clone: `MySQLUserService::new(pool.clone())`).
Um `MySqlPool` é só um ponteiro com contagem de referências para o *pool* real, por
isso clonar é barato.

## Erros da base de dados: o que o cliente deve ver
 
Há um problema com o que construímos até aqui. Experimenta criar um artigo com um
`author_id` que não existe:
 
```bash
$ curl -X POST http://127.0.0.1:8080/v1/posts \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    -d '{"author_id":99,"slug":"x","title":"x","content":"x","status":"Draft"}'
error returned from database: 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`sampledb`.`posts`, CONSTRAINT `posts_ibfk_1` FOREIGN KEY (`author_id`) REFERENCES `users` (`id`))
```
 
A API respondeu com um erro 500 e **despejou na resposta a mensagem interna da base
de dados**: o nome da base de dados, o nome das tabelas, das colunas e das
restrições. Para um atacante, isto é um mapa do nosso esquema. E, para um cliente
legítimo, é uma mensagem inútil, porque o erro não foi do servidor: foi um pedido
com um autor que não existe.
 
Vamos resolver isto com três regras:
 
1. **Os detalhes ficam no servidor.** O erro completo é escrito no registo (*log*),
   onde só nós o vemos.
2. **O cliente só vê mensagens seguras**, escritas por nós. Num erro 500, vê apenas
   `Internal server error`.
3. **Cada tipo de erro tem o seu código de estado.** Um registo duplicado não é um
   erro do servidor, é um conflito.
 
Os erros que vamos reconhecer:
 
| Situação | Código | Mensagem ao cliente |
|---|---|---|
| Registo não encontrado | `404 Not Found` | `Resource not found` |
| Valor único repetido (por exemplo, o `slug`) | `409 Conflict` | `Resource already exists` |
| Referência inexistente (chave estrangeira) | `422 Unprocessable Entity` | `Referenced resource does not exist` |
| Base de dados indisponível | `503 Service Unavailable` | `Service temporarily unavailable` |
| Qualquer outro erro | `500 Internal Server Error` | `Internal server error` |
 
### Um erro para "não encontrado"
 
Quando um artigo não existe, a consulta `fetch_one` já devolve o erro
`sqlx::Error::RowNotFound`. Mas há casos em que somos nós a detetar a ausência,
como no `update_post` e no `delete_post`, quando nenhuma linha é alterada. Para
esses casos, criamos um tipo de erro próprio, em `src/services/mod.rs`:
 
```rust
use std::fmt;
 
pub mod post;
pub mod user;
 
/// Erro "não encontrado": o recurso pedido não existe.
#[derive(Debug)]
pub struct NotFound(pub String);
 
impl fmt::Display for NotFound {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.0)
    }
}
 
impl std::error::Error for NotFound {}
```
 
E usamo-lo no `MySQLPostService`, no lugar do `anyhow::bail!`, nos métodos
`update_post` e `delete_post` (com `use super::NotFound;` no topo do ficheiro):
 
```rust
// Se nenhuma linha foi alterada, o artigo não existe.
if result.rows_affected() == 0 {
    return Err(NotFound(format!("Post not found: {}", id)).into());
}
```
 
### O `AppError` passa a decidir
 
Substitui o conteúdo de `src/api/error.rs`. O `AppError` passa a guardar três
coisas: o código de estado, a mensagem **para o cliente** e o erro original, só
**para o registo**:
 
```rust
use crate::services::NotFound;
use axum::http::StatusCode;
use axum::response::{IntoResponse, Response};
use sqlx::error::ErrorKind;
 
pub struct AppError {
    status: StatusCode,
    // Mensagem segura, a única coisa que o cliente vê.
    message: String,
    // Erro original, com todos os detalhes: só vai para o registo do servidor.
    source: anyhow::Error,
}
 
impl AppError {
    fn new(status: StatusCode, message: impl Into<String>, source: anyhow::Error) -> Self {
        Self {
            status,
            message: message.into(),
            source,
        }
    }
 
    fn internal(source: anyhow::Error) -> Self {
        Self::new(StatusCode::INTERNAL_SERVER_ERROR, "Internal server error", source)
    }
}
```
 
A função `classify` reconhece os erros conhecidos. O `downcast_ref` procura, dentro
do erro do `anyhow`, o tipo original que estava lá embrulhado, mesmo que o erro
tenha recebido várias camadas de contexto com `.context(...)`:
 
```rust
// Reconhece alguns erros conhecidos e escolhe o código de estado adequado.
fn classify(error: &anyhow::Error) -> Option<(StatusCode, String)> {
    if let Some(not_found) = error.downcast_ref::<NotFound>() {
        return Some((StatusCode::NOT_FOUND, not_found.to_string()));
    }
 
    match error.downcast_ref::<sqlx::Error>()? {
        sqlx::Error::RowNotFound => {
            Some((StatusCode::NOT_FOUND, "Resource not found".to_string()))
        }
        sqlx::Error::Database(db_error) => match db_error.kind() {
            ErrorKind::UniqueViolation => {
                Some((StatusCode::CONFLICT, "Resource already exists".to_string()))
            }
            ErrorKind::ForeignKeyViolation => Some((
                StatusCode::UNPROCESSABLE_ENTITY,
                "Referenced resource does not exist".to_string(),
            )),
            _ => None,
        },
        // A base de dados não está disponível (em baixo ou sobrecarregada).
        sqlx::Error::PoolTimedOut | sqlx::Error::PoolClosed | sqlx::Error::Io(_) => Some((
            StatusCode::SERVICE_UNAVAILABLE,
            "Service temporarily unavailable".to_string(),
        )),
        _ => None,
    }
}
```
 
O `db_error.kind()` traduz os códigos de erro específicos de cada base de dados
(o `1062` do MySQL para valor duplicado, o `1452` para chave estrangeira...) num
tipo comum, o `ErrorKind`, por isso este código não depende do MySQL. O `ErrorKind`
pode ganhar novas variantes no futuro, e é por isso que há o ramo `_ => None`.
 
Agora as conversões. Tudo o que não for reconhecido torna-se um erro 500 genérico:
 
```rust
// Qualquer erro do anyhow converte-se num AppError: os erros conhecidos ganham o
// seu código de estado, todos os outros tornam-se um erro 500 genérico.
impl From<anyhow::Error> for AppError {
    fn from(error: anyhow::Error) -> Self {
        match classify(&error) {
            Some((status, message)) => Self::new(status, message, error),
            None => Self::internal(error),
        }
    }
}
 
// Quando queremos outro código de estado, indicamo-lo explicitamente. A mensagem
// do erro é escrita por nós, por isso pode ser mostrada ao cliente.
impl From<(StatusCode, anyhow::Error)> for AppError {
    fn from((status, error): (StatusCode, anyhow::Error)) -> Self {
        if status.is_server_error() {
            Self::new(status, "Internal server error", error)
        } else {
            Self::new(status, error.to_string(), error)
        }
    }
}
```
 
Repara que, na segunda conversão, o `error.to_string()` só mostra a mensagem
exterior do erro (sem a cadeia de causas). É o que acontece com o
`Invalid username or password` ou o `Missing bearer token` do nosso *middleware*.
 
Por fim, a resposta. É aqui que o erro completo vai para o registo:
 
```rust
impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        if self.status.is_server_error() {
            tracing::error!("request failed with {}: {:#}", self.status, self.source);
        } else {
            tracing::debug!("request failed with {}: {:#}", self.status, self.source);
        }
 
        (self.status, self.message).into_response()
    }
}
```
 
Os erros do servidor (5xx) são registados ao nível `ERROR`, porque alguém tem de
os investigar. Os erros do cliente (4xx) são registados ao nível `DEBUG`: são
normais e não devem encher o registo de alarmes.
 
### Os *handlers* ficam mais simples
 
Como o `AppError` já sabe transformar um registo não encontrado num 404, o
*handler* `get` deixa de precisar de o fazer à mão. O `?` chega:
 
```rust
pub async fn get(
    State(state): State<Arc<ApplicationState>>,
    Path(id): Path<i64>,
) -> Result<Json<SinglePostResponse>, AppError> {
    let post = state.post_service.get_post_by_id(id).await?;
 
    let response = SinglePostResponse { data: post };
 
    Ok(Json(response))
}
```
 
(Já nem precisas do `use axum::http::StatusCode;` neste ficheiro.) Isto corrige
também um erro subtil da versão anterior: ela respondia `404` a **qualquer** erro,
até a uma falha de ligação à base de dados. Agora só um registo realmente
inexistente dá 404.
 
O *handler* de início de sessão tinha o mesmo defeito: tratava qualquer erro como
"credenciais inválidas" (401). Com a base de dados em baixo, ninguém conseguia
entrar e a resposta dizia que a palavra-passe estava errada. Ficou assim:
 
```rust
let user = state
    .user_service
    .get_user_by_name(&payload.username)
    .await
    .map_err(|e| match e.downcast_ref::<sqlx::Error>() {
        // Utilizador inexistente: credenciais inválidas.
        Some(sqlx::Error::RowNotFound) => invalid_login(),
        // Qualquer outro erro (por exemplo, a base de dados em baixo) é um erro 500.
        _ => AppError::from(e),
    })?;
```
 
### Não esperar 30 segundos por uma base de dados que não responde
 
Quando a base de dados cai, o *pool* do `sqlx` fica à espera de uma ligação livre
durante 30 segundos por defeito. É exatamente o limite da nossa `TimeoutLayer`,
por isso o cliente esperava meio minuto para receber um `408 Request Timeout`, uma
resposta enganadora. Resolvemos reduzindo o tempo de espera por uma ligação, em
`src/commands/serve.rs`:
 
```rust
use sqlx::mysql::MySqlPoolOptions;
 
let pool = MySqlPoolOptions::new()
    .acquire_timeout(Duration::from_secs(5))
    .connect(&db_url)
    .await?;
```
 
Com cinco segundos, o cliente recebe depressa um `503 Service Unavailable`, que
diz com clareza que o problema é temporário e está do lado do servidor.
 
### O resultado
 
Repetimos as situações de há pouco:
 
```bash
# slug repetido
Resource already exists  -> 409
 
# autor inexistente
Referenced resource does not exist  -> 422
 
# GET, PUT e DELETE de um artigo que não existe
Resource not found  -> 404
Post not found: 99  -> 404
Post not found: 99  -> 404
 
# utilizador inexistente e palavra-passe errada (não revelam qual dos dois falhou)
Invalid username or password  -> 401
 
# a base de dados cai
Service temporarily unavailable  -> 503 em 5.003646s
 
# um erro não previsto: um slug com 300 caracteres, numa coluna VARCHAR(255)
Internal server error  -> 500
```
 
E, no registo do servidor, ficam os detalhes, só para quem administra a aplicação:
 
```
ERROR request{method=GET uri=/v1/posts version=HTTP/1.1}: cli_app::api::error: request failed with 503 Service Unavailable: Failed to get all posts: pool timed out while waiting for an open connection
ERROR request{method=POST uri=/v1/posts version=HTTP/1.1}: cli_app::api::error: request failed with 500 Internal Server Error: error returned from database: 1406 (22001): Data too long for column 'slug' at row 1
```
 
Quando a base de dados voltou, o servidor retomou sozinho, sem precisar de ser
reiniciado.
 
O último exemplo mostra uma limitação: o `slug` demasiado comprido é um erro do
cliente, mas ainda o tratamos como erro 500, porque a nossa lista de erros
conhecidos não o contém. A solução correta é **validar os dados antes de chegarem
à base de dados**, por exemplo limitando o tamanho dos campos no pedido. Fica como
exercício.

