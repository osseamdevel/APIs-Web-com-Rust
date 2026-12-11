+++
title = "🇦🇴 Prefácio"
description = ""
date = 2021-05-01T18:20:00+00:00
updated = 2021-05-01T18:20:00+00:00
draft = false
weight = 1001
sort_by = "weight"
template = "docs/page.html"
slug = "preface"

[extra]
unnumbered = true
lead = ""
toc = true
top = false
+++

Se és programador de Rust, tens conhecimentos básicos da linguagem e queres
alargar o teu saber para construir serviços de API REST resilientes, este livro
é para ti. Mesmo que já tenhas experiência em desenvolvimento de APIs, poderás
encontrar aqui ideias úteis. O livro pode ser valioso também para programadores
de APIs experientes que ponderam mudar para o Rust a partir de outras
linguagens.

Precisas de ter conhecimentos básicos da linguagem Rust, do compilador e do
ecossistema de *crates*. Lê o livro oficial de Rust, se ainda não o leste! Não
precisas de estar familiarizado com a programação assíncrona, vamos explicá-la
em breve.

Vais aprender os fundamentos das APIs REST, seguidos do ecossistema e da
arquitetura de sistema habitual em torno de uma API REST típica. Vamos explicar
como tornar a tua API segura, escalável e observável, para que a possas levar
para produção com confiança. Vamos também mostrar-te como implementar testes
automatizados, integração contínua e entrega contínua. Daremos ainda exemplos
para cenários de implantação na nuvem.

Procuramos dar-te primeiro uma base teórica sólida, explicando o que faz uma
boa API e o que a torna resiliente. Depois mostramos-te como alcançar esses
objetivos passo a passo, cumprindo um requisito de cada vez.

Os leitores aprenderão a construir um servidor de API REST assíncrono simples,
baseado em axum e tokio.rs. Depois acrescentaremos persistência em bases de
dados SQL e NoSQL, autenticação JWT e OAuth, autorização, *tracing* para
ficheiros de registo (*logs*) ou através do OpenTelemetry, recolha de métricas,
implementação de *caching* e limitação de pedidos (*request throttling*).

No final do livro, serás capaz de construir serviços de API REST sólidos e bem
concebidos e de os implantar por conta própria em fornecedores de nuvem.
