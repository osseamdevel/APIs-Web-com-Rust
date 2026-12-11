+++
title = "🇦🇴 Introdução"
description = ""
date = 2021-05-01T18:20:00+00:00
updated = 2021-05-01T18:20:00+00:00
draft = false
weight = 1010
sort_by = "weight"
template = "docs/page.html"
slug = "introduction"

[extra]
lead = ""
toc = true
top = false
+++


Porque razão consideraria sequer escrever um serviço web em Rust? Como diz o
sábio ditado: usa a ferramenta certa para cada trabalho. Mas será o Rust a
ferramenta certa? Muito provavelmente sim, mas, como sempre: depende. Se os
teus requisitos incluem segurança, eficiência e baixa latência, não precisas de
procurar mais, encontraste a ferramenta certa.

A linguagem Rust foi criada propositadamente com grande ênfase na segurança e
no desempenho. As linguagens de baixo nível, como o C, são menos restritivas e
dão ampla liberdade ao programador. Por isso, as soluções baseadas nestas
linguagens são notoriamente propensas a erros humanos.

As linguagens de alto nível, como o C# e o Java, oferecem salvaguardas e
tendem a ser mais seguras, mas tens de pagar o preço em desempenho e gestão de
memória: os coletores de lixo (*garbage collectors*) e os grandes ambientes de
execução (*runtimes*) das linguagens não saem de graça. O Rust oferece o melhor
dos dois mundos: uma eficiência comparável à das linguagens de baixo nível e
uma segurança ainda melhor do que a das linguagens de alto nível.

Os binários compilados a partir de Rust são pequenos em comparação com um
binário C# ou Java e arrancam muito mais depressa. Ambas as características,
sobretudo a última, podem ser importantes em ambientes de execução *serverless*
como o AWS Lambda, o GCP Cloud ou o Azure Functions. Os serviços *serverless*
são faturados com base no tempo de execução e nos recursos utilizados. Um
binário mais pequeno, mais eficiente no uso de recursos e de arranque mais
rápido pode reduzir significativamente os custos de computação *serverless*.
Este benefício de eficiência leva um número crescente de empresas a
reimplementar os seus serviços web em Rust, para reduzir as faturas de
computação em nuvem.

As APIs construídas com Rust como camada *backend-for-frontend* (BFF) ou de
*middleware* comportam-se como tradutor e *firewall* entre o *frontend* e os
sistemas subjacentes. Cada camada numa solução deste tipo acrescenta
complexidade e também latência. Com a sua eficiência e velocidade, o Rust é
muito bom a minimizar a latência adicionada entre camadas ligadas.

O Rust é uma linguagem de tipagem estrita. Ao construir APIs, isto é muito
útil quando desserializas os dados introduzidos pelo utilizador em *structs*:
obténs instantaneamente uma validação forte dos dados. Nem sempre é o que
acontece com linguagens de *scripting* como o PHP ou o JavaScript. Além disso,
é bastante simples gerar, a partir do código Rust, esquemas JSON e
semelhantes que os consumidores das tuas APIs podem usar para gerar os seus
modelos de dados.

Como podes ver, o Rust tem as características que fazem dele uma excelente
escolha para construir uma API. Antes de mergulharmos nas especificidades da
programação em Rust, vamos recordar alguns conceitos básicos de APIs!

## O que é uma API

A sigla API significa *Application Programming Interface* (Interface de
Programação de Aplicações). Quando uma aplicação disponibiliza um conjunto de
serviços a outras aplicações, tem de existir um contrato que defina uma forma
estável e documentada de aceder aos serviços da aplicação. Esse contrato é a
API, ou definição da API.

Existem muitas formas de APIs, mas, no âmbito deste livro, assumiremos sempre
que o serviço é prestado através da internet, usando um protocolo baseado na
pilha TCP/IP.

Muitos destes estilos de API assentam no protocolo HTTP, sendo os mais
populares o REST, o gRPC e o GraphQL. Mas há outros, como o WebSocket e o AMQP,
baseados diretamente no protocolo TCP.

A maior parte deste livro trata do estilo de API REST, mas abordaremos também,
de passagem, o GraphQL, o gRPC, o WebSocket e o AMQP.

## O estilo de API REST

A sigla REST significa *Representational State Transfer* (Transferência de
Estado Representacional) e baseia-se na dissertação de [Roy T.
Fielding](https://ics.uci.edu/~fielding/): [Architectural Styles and the Design
of Network-based Software Architectures](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm)

O REST é uma arquitetura cliente-servidor em que há duas partes a comunicar: o
cliente, responsável pela apresentação dos dados, e o servidor, responsável
pelas tarefas de gestão de dados, como a produção, o processamento, a
transformação e o armazenamento. As duas partes comunicam através de uma rede,
na maioria dos casos a internet, trocando pedidos e respostas.

O estilo REST pressupõe que a própria comunicação é *stateless* (sem estado).
Cada pedido é independente e transporta toda a informação necessária para ser
processado. O servidor não guarda qualquer informação contextual relativa aos
pedidos, daí que o estilo seja *stateless*. As vantagens da operação sem estado
revelam-se num contexto distribuído: quando temos muitos servidores a processar
pedidos em simultâneo, cada pedido pode ser processado com segurança por
qualquer um dos servidores, visto que os pedidos contêm toda a informação
necessária ao processamento e não precisam de ficar presos ao mesmo servidor ao
longo de chamadas consecutivas.

Os pedidos REST que consultam dados e não pretendem alterá-los são excelentes
candidatos a *caching* para melhorar o desempenho.

As APIs REST trabalham sobretudo com recursos. Um recurso é uma entidade, algo
que tem propriedades, relações com outras entidades e sobre o qual se podem
executar operações. Os recursos aparecem normalmente como substantivos nas
especificações. São as "coisas" em torno das quais a tua aplicação gira. Um
recurso pode ser uma fotografia, um livro, uma pessoa ou algo abstrato, como a
hora atual.

No REST, todo o recurso tem de ter um identificador. É assim que os
identificamos e referenciamos durante as operações que os clientes pedem e que
o servidor executa. As operações podem ser classificadas como de leitura ou de
escrita, consoante pretendam alterar a entidade ou obter informação.

As propriedades de um recurso podem ser representadas de várias formas, e as
partes que comunicam têm de acordar num formato de representação comum. Os
formatos de representação possíveis incluem JSON (*JavaScript Object
Notation*), XML (*Extensible Markup Language*) ou formas binárias simples (como
o conteúdo de uma imagem). Na maioria das vezes, usaremos a representação JSON.

O REST exige que as mensagens de pedido e de resposta sejam autodescritivas: os
clientes e os servidores devem conseguir interpretá-las sem qualquer informação
adicional.

O estilo REST pressupõe que um cliente nem sempre comunica diretamente com o
servidor. Podem existir vários conectores, componentes pelo caminho entre eles,
como *caches*, *proxies* e *gateways*. Uma resposta pode, por exemplo, ser
devolvida diretamente pela *cache* do navegador ou fornecida por um *proxy* de
*cache*. Podem existir vários *gateways*: tradutores de protocolo (como a
terminação TLS para o protocolo HTTPS), balanceadores de carga, *gateways* de
API, etc., no percurso do cliente até ao servidor.

A hipermédia como motor do estado da aplicação (*Hypermedia as the engine of
application state*, HATEOAS) é um aspeto do REST muitas vezes negligenciado: as
respostas devem incluir pistas para os clientes sobre as operações possíveis
nos recursos. Algo como isto:

```json
{
    "book": {
        "id": 12,
        "title": "The Title of the Book",
        "links": {
            "buy": "/book/12/buy",
            "rent": "/book/12/rent"
        }
    }
}
```

A secção `links` detalha as operações disponíveis para o livro e os URLs
específicos de cada uma.

## APIs RESTful - o REST aplicado a serviços web

Quando falamos de serviços web, referimo-nos normalmente a serviços prestados
através do protocolo HTTP. O HTTP é um protocolo cliente-servidor baseado em
texto, pelo menos até à versão 1.1 (a nova versão HTTP 2 é um pouco mais
complicada). Uma API RESTful é um serviço web baseado em HTTP que respeita os
princípios do REST.

### Noções básicas do protocolo HTTP

Para compreender como os dados de uma API RESTful viajam sobre HTTP, precisamos
de um conhecimento mais profundo do próprio protocolo.

Todo o pedido HTTP é enviado para um URL único (identificador uniforme de
recursos), como `http://sample.api.com/books`. O URL tem três partes
obrigatórias: o esquema, o domínio e o caminho. O esquema identifica o
protocolo de comunicação, `http` no nosso caso. A parte do domínio é um nome de
domínio DNS que identifica o sistema de destino. Por fim, o caminho (`/books`)
identifica o recurso exato com que queremos interagir.

Um exemplo de pedido ficaria assim:

```
GET /books HTTP/1.0
Host: sample.api.com
Accept: application/json

```

A primeira palavra, `GET`, é o chamado verbo HTTP, que exprime a nossa intenção
com o pedido: queremos obter algo do servidor. Segue-se `/books`, que é o
caminho do recurso com que queremos interagir, neste caso, sobre o qual
queremos obter informação. Por fim, a versão do protocolo HTTP, `HTTP/1.0`,
fecha a linha. As linhas seguintes contêm cabeçalhos HTTP. Os cabeçalhos são
pares chave-valor que acrescentam mais metadados ao pedido. O cabeçalho `Host`
identifica o domínio com o qual queremos comunicar. Este cabeçalho não é usado
para a resolução de domínio para IP; em vez disso, transporta para o sistema de
destino informação sobre o serviço pedido, uma vez que o servidor pode alojar
vários serviços no mesmo endereço IP. O servidor pode encaminhar o tráfego para
o serviço apropriado com base no cabeçalho `Host:`.

O cabeçalho `Accept:` indica o tipo de conteúdo MIME que queremos que o
servidor use na resposta. O tipo de conteúdo `application/json` significa que
queremos receber respostas formatadas em JSON. As alternativas incluem
`text/plain`, que é texto simples, ou `application/xml`, que é XML. Podes ler
mais sobre os tipos MIME na
[MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Basics_of_HTTP/MIME_Types)

A lista de cabeçalhos é seguida de uma linha em branco.

Um exemplo de resposta ao nosso pedido seria:

```
HTTP/1.0 200 OK
Content-Type: application/json

{
  "books": [
    {
        "id": 1,
        "title": "Book one"
    },
    {
        "id": 2,
        "title": "Book two"
    }
  ]
}
```

Na primeira linha, o texto `HTTP/1.0` indica a versão do protocolo HTTP. O
`200` é o código de estado. Estes códigos indicam se o pedido foi bem-sucedido
ou se ocorreu um erro. Os códigos de estado no intervalo 200..299 significam
sucesso. Segue-se uma descrição textual curta do estado: `OK` significa que
tudo correu bem e a operação foi bem-sucedida. Esta linha é seguida dos
cabeçalhos de resposta HTTP, pares chave-valor semelhantes aos cabeçalhos do
pedido. Aqui, o cabeçalho `Content-Type` indica o formato que o servidor usou
para gerar a resposta e como o destinatário deve interpretar o corpo da
resposta. O tipo de conteúdo `application/json` significa que deve ser
interpretado como JSON.

A lista de cabeçalhos é seguida de uma linha em branco. Depois dessa linha em
branco vem o corpo da resposta, formatado conforme indicado pelo cabeçalho
`Content-Type`, no nosso exemplo em JSON.

### Verbos HTTP

Os verbos HTTP mais comuns são `GET`, `POST`, `PUT`, `PATCH` e `DELETE`. O verbo
`GET` significa que queremos obter informação do sistema. O verbo `POST`
significa que queremos criar algo novo no sistema. O verbo `PUT` significa que
queremos atualizar ou substituir algo. O verbo `PATCH` é semelhante ao `PUT`:
atualiza algo, mas, enquanto o método `PUT` substitui completamente o seu
alvo, o `PATCH` altera apenas alguns atributos dele, e não a entidade inteira.
O verbo `DELETE` significa que queremos eliminar algo do servidor.

A utilização destes verbos em APIs RESTful é bastante direta. Vejamos um
exemplo com livros! Queremos implementar as operações CRUD básicas (*create*,
*read*, *update*, *delete*, ou seja, criar, ler, atualizar, eliminar) sobre
livros.

Para criar um livro, envia um pedido `POST`:

```
POST /books HTTP/1.0
Content-Type: application/json

{
  "title": "Book one"
}
```

Para atualizar um livro, envia um pedido `PUT` (repara que o ID do livro em
questão aparece no URL):

```
PUT /books/1 HTTP/1.0
Content-Type: application/json

{
  "title": "Book one fixed"
}
```

Para obter a lista de livros disponíveis, envia um pedido `GET` para o URL
geral `books`:

```
GET /books HTTP/1.0
Accept: application/json

```

Para obter informação sobre um livro específico, acrescenta o ID do livro ao
URL:

```
GET /books/1 HTTP/1.0
Accept: application/json

```

Por fim, para eliminar um livro, envia um pedido `DELETE`:

```
DELETE /books/1 HTTP/1.0

```

### Códigos de estado das respostas HTTP

As mensagens de resposta HTTP trazem um código de estado e uma mensagem de
texto curta que dá aos clientes informação sobre o resultado da operação
pedida. Os códigos de estado das respostas HTTP classificam-se nos seguintes
grupos:

- o intervalo 100..199 corresponde a mensagens informativas
- o intervalo 200..299 significa sucesso
- o intervalo 300..399 significa algum tipo de redirecionamento
- o intervalo 400..499 indica erros do lado do cliente
- o intervalo 500..599 indica erros do lado do servidor

Uma lista bastante exaustiva destes códigos de estado pode ser consultada na
[MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)

Alguns códigos de resposta de sucesso comuns:

- `200 OK`: correu tudo bem
- `201 Created`: a entidade enviada com `POST` foi criada com sucesso
- `204 No Content`: pedido processado com sucesso, mas não há conteúdo para
  devolver

Redirecionamentos:

- `301 Moved Permanently`: o URL do recurso pedido mudou permanentemente
- `302 Found`: o URL do recurso pedido mudou temporariamente
- `304 Not Modified`: indica que o cliente pode continuar a usar a versão em
  *cache* de uma resposta anterior

Erros do lado do cliente:

- `400 Bad Request`: o servidor não consegue interpretar o pedido
- `401 Unauthorized`: o *endpoint* exige autenticação e o cliente não está
  autenticado
- `403 Forbidden`: o cliente não tem permissões suficientes para aceder ao
  recurso
- `404 Not Found`: não foi encontrado nenhum recurso no URL indicado
- `405 Method Not Allowed`: o verbo HTTP indicado (como DELETE) não é suportado
  no recurso
- `422 Unprocessable Content`: frequentemente usado para indicar erros de
  validação

Erros do lado do servidor:

- `500 Internal Server Error`: estado genérico de erro do lado do servidor,
  quando nenhum outro estado é aplicável
- `501 Not Implemented`: o verbo HTTP indicado não é suportado pelo servidor
- `502 Bad Gateway`: um *proxy* ou *gateway* intermédio não conseguiu reencaminhar
  o pedido para o servidor de origem
- `503 Service Unavailable`: o serviço está, de momento, impossibilitado de
  processar o pedido
- `504 Gateway Timeout`: o servidor de origem não respondeu em tempo útil

Um erro comum nas implementações REST é devolver sempre o código de estado de
resposta HTTP 200 OK e contradizê-lo com uma mensagem de erro no corpo da
resposta. Usa sempre os códigos de estado HTTP para exprimir o resultado da
operação! Claro que podes incluir no corpo da resposta uma descrição
detalhada e mais códigos de erro, mas sempre em conformidade com o código de
estado HTTP.
