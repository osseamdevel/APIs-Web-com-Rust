+++
title = "🇦🇴 Resiliência"
description = ""
date = 2026-12-18T09:39:48+01:00
updated = 2026-12-18T09:39:48+01:00
draft = false
weight = 1080
sort_by = "weight"
template = "docs/page.html"
slug = "resiliency"

[extra]
lead = ""
toc = true
top = false
+++

Resiliência significa que o teu software consegue adaptar-se a mudanças no
ambiente e continuar a funcionar corretamente quando o tráfego aumenta ou algo
corre mal.

Os componentes principais da resiliência são: segurança, disponibilidade,
observabilidade, escalabilidade e testabilidade.

Segurança significa que o teu software está protegido contra acessos não
autorizados e ataques maliciosos. Consegue manter a sua integridade e protege a
confidencialidade e a integridade dos dados que por ele passam.

Disponibilidade significa que o teu software está sempre operacional, ou, pelo
menos, tenta minimizar o tempo de inatividade. Falhas de equipamento, problemas
de rede e outros contratempos podem causar inatividade, mas o teu software deve
ser capaz de recuperar destes problemas e continuar a funcionar corretamente.

Observabilidade significa que consegues monitorizar e depurar o teu software em
tempo real. Consegues medir a sua carga e o seu desempenho, detetar problemas e
resolvê-los rapidamente.

Escalabilidade significa que o teu software consegue lidar com o aumento de
tráfego de forma flexível. Podes acrescentar mais recursos ao teu software para
lidar facilmente com mais utilizadores e pedidos. O teu software deve escalar
horizontalmente: assim, basta acrescentar mais nós a correr o teu software para
lidar com mais tráfego.

Testabilidade significa que consegues testar o teu software para garantir que
funciona corretamente. Podes escrever testes unitários, testes de integração e
testes ponta a ponta (*end-to-end*) para verificar que o teu software se
comporta como esperado.

## Segurança

A primeira parte da segurança é a integridade do próprio software. Com o Rust,
estamos em boas mãos, porque o Rust foi concebido para prevenir muitas classes
de vulnerabilidades de segurança típicas, como os transbordos de memória
(*buffer overflows*). Mesmo assim, temos de ter cuidado com muitas coisas, como
tratar e validar os dados introduzidos pelo utilizador, proteger as bases de
dados contra injeções de SQL, prevenir ataques XSS, e por aí fora.

A segunda parte da segurança é a proteção dos dados que passam pelo software.
Deves encriptar os dados em trânsito e em repouso. Também deves autenticar
devidamente os utilizadores e os serviços que acedem ao teu software, e manter
um princípio de privilégio mínimo ao autorizar o acesso a recursos e dados.

## Disponibilidade

A forma habitual de garantir a disponibilidade é correr o teu software em vários
nós e usar um balanceador de carga para distribuir o tráfego entre eles. Assim,
se um nó falhar, os outros nós podem assumir e continuar a servir os pedidos.
Isto é fácil de fazer com serviços *stateless* (sem estado), mas torna-se mais
complicado com coisas com estado (*stateful*), como bases de dados e
armazenamento de ficheiros. Tens de garantir mecanismos adequados de replicação
e de *failover*, para manter os dados consistentes e disponíveis.

## Observabilidade

Para alcançar a observabilidade, tens de instrumentar o teu software para
registo (*logging*), métricas e rastreio (*tracing*). Deves registar todos os
eventos e erros importantes do teu software, medir o seu desempenho e a sua
carga, e rastrear os pedidos ao longo do software, para detetares
estrangulamentos (*bottlenecks*) e problemas. Podes usar ferramentas como o
Prometheus e a pilha Grafana para guardar estes dados. O OpenTelemetry é um
padrão comum para o rastreio: podes recolher os teus dados de telemetria usando
a biblioteca `tracing` do tokio, exportá-los através do protocolo OTLP para um
coletor OpenTelemetry, e o coletor pode encaminhá-los para vários sistemas de
métricas e de rastreio.

## Escalabilidade

Para alcançar a escalabilidade, tens de desenhar o teu software para ser
*stateless* e escalável horizontalmente. Deves usar um balanceador de carga para
distribuir o tráfego entre vários nós a correr o teu software. Ao lidar com
bases de dados e armazenamento de ficheiros, tens várias opções. Podes apoiar-te
em serviços geridos, como o Amazon RDS Aurora e o S3. Podes usar bases de dados
distribuídas, como o TiKV, e sistemas de ficheiros distribuídos, como o Ceph.
Também podes usar particionamento (*sharding*) ao nível da aplicação, em que
divides os dados segundo algum critério e os distróis tu mesmo por vários nós ou
*clusters* de base de dados.

## Testabilidade

O Rust tem bom suporte para testes. Podes escrever testes unitários e testes de
integração com o sistema de testes embutido na linguagem. Também podes criar
testes de desempenho (*benchmarks*) para medir o desempenho do teu software. Mas
é sempre tua responsabilidade desenhar o teu software para ser facilmente
testável. Software com dependências fixadas no código (*hardcoded*) e
componentes fortemente acoplados é difícil de testar, por isso deves desenhar o
teu software tendo em mente a inversão de controlo e a injeção de dependências.
