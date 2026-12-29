---
tags: [draft, software-design]
created: 2023-12-21T09:40
modified: 2026-12-29T10:04
place: Bangkok, Thailand
---

# Software Design

[TOC]

Software design is mostly about managing complexity: deciding what belongs together, what should be kept apart, and how the parts communicate. This post covers the most useful patterns and when to use each of them.

## Principles

**Low coupling between modules and high cohesion within them.** Most of the patterns below are ways to achieve this. There is a limit to how many things a person can think about at once. Low coupling makes it possible to work on one module without keeping the others in mind.

**Design is discovered, not only planned.**

> The design is the code, and the code is the design. The design is how it works.
> Knowing the best code design comes through quick experimental models using an agile discovery process.
>
> Implementing Domain-Driven Design by Vaughn Vernon

**Think in terms of behavior**, rather than in terms of data or algorithms (responsibility-driven design).

**Be pragmatic.** Projects have to make trade-offs. A pattern that pays off in a complex domain is a burden in a simple one.

## Organizing business logic

The right pattern depends on how complex the business logic is. From the simplest to the most complex:

| Pattern                    | Use when                                                            |
|----------------------------|---------------------------------------------------------------------|
| Transaction script         | Logic is simple and procedural                                      |
| Active record              | Logic is simple, but data structures are complicated                |
| Domain model               | Logic is complex: many rules and invariants                         |
| Event-sourced domain model | Logic is complex, and the history of changes matters (audit, money) |

### Transaction script

> Organizes business logic by procedures where each procedure handles a single request from the presentation.
>
> Martin Fowler

Each operation should either succeed or fail but can never result in an invalid state.

### Active record

> An object that wraps a row in a database table or view, encapsulates the database access, and adds domain logic on that data.
>
> Martin Fowler

There is nothing wrong with using active records when the business logic is simple, even if it operates on complicated data structures. Trouble starts when complex rules get spread across the records and the code that calls them.

### Domain model

An object model of the domain that incorporates both behavior and data, and knows nothing about databases or frameworks. The main building blocks are:

- **value object**: defined by its values, immutable (money, address)
- **entity**: has an identity that persists as its attributes change (user, order)
- **aggregate**: a cluster of objects changed as a unit; it protects the invariants and defines the transaction boundary
- **domain event**: something important that has happened in the domain

### Event-sourced domain model

Instead of storing the current state, store the series of events that led to it. The current state is derived by replaying them. The database used for persisting events is called an **event store**.

This provides an audit log and the ability to rebuild past states. The price is more complexity, especially when event schemas change.

See the [Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) and [Versioning in an Event Sourced System](https://leanpub.com/esversioning/read) by Greg Young.

## Architecture

Business logic patterns describe what happens inside the core. Architecture describes how the core is connected to everything else.

### Layered architecture

From top to bottom:

- **Presentation layer** (user interface)
- **Service layer** (application, use case, orchestration layer): defines the application's boundary, establishes a set of available operations and coordinates the response in each of them
- **Business logic layer** (domain, model, core layer)
- **Data access layer** (infrastructure layer): also includes integration with external information providers

In the classic version, each layer depends on the one below, so the business logic depends on data access. This is fine for transaction scripts and active records, but gets in the way of a domain model.

### Ports and adapters

Also known as hexagonal architecture. Onion architecture and clean architecture are close relatives built on the same idea: dependencies point inwards, towards the business logic.

![ports and adapters](ports_and_adapters.png)

- **business logic layer**: entities, rules, processes
- **application layer**: actions
- **infrastructure layer**: database, UI framework, external providers, message bus

The outside reaches the inside through the application API, and there is an adapter for each of the outside types.

A **port** is the interface between the application and whatever needs to be abstracted away. An **adapter** is the implementation behind that interface. In Python, if you're using an abstract base class, that's the port:

```python
class OrderRepository(ABC):  # port
    @abstractmethod
    def get(self, order_id: str) -> Order: ...


class PostgresOrderRepository(OrderRepository):  # adapter
    def get(self, order_id: str) -> Order:
        ...


class InMemoryOrderRepository(OrderRepository):  # adapter for tests
    def get(self, order_id: str) -> Order:
        ...
```

Abstract ports are resolved into concrete adapters either through dependency injection or by bootstrapping. Passing arguments by hand is often enough. When it is not, there are frameworks: [Dependency Injector](https://python-dependency-injector.ets-labs.org/), [Punq](https://punq.readthedocs.io/en/latest/), [Dependencies](https://proofit404.github.io/dependencies/).

### Functional core, imperative shell

The same idea on a smaller scale. Decisions are made by pure functions (the core), and side effects are performed by a thin layer around them (the shell). The core is easy to test without mocks, and the shell has little logic left to test.

### Command-query responsibility segregation (CQRS)

It starts with a simple rule, command-query separation: functions should either modify state or answer questions, but never both.

CQRS applies this rule to the architecture, using separate models for commands (write) and queries (read), because the two sides have different needs:

|              | Read side        | Write side                         |
|--------------|------------------|------------------------------------|
| Behavior     | Simple read      | Complex business logic             |
| Cacheability | Highly cacheable | Uncacheable                        |
| Consistency  | Can be stale     | Must be transactionally consistent |

Separating reads and writes avoids awkward compromises and enables performance and scalability improvements. It is a natural fit for event sourcing, where querying the event store directly is impractical.

### Microservices

See [[2015/08/microservices|Notes on microservices]].

## Event-driven architecture

Event-driven architecture and event sourcing are easy to confuse:

- **event sourcing** is a method of capturing changes in state as a series of events; it happens inside a service
- **event-driven architecture** refers to the communication between services

### Events and commands

Both are messages. An event is a message, but a message is not necessarily an event.

|                | Event                      | Command                        |
|----------------|----------------------------|--------------------------------|
| Describes      | A change that has happened | An operation to be carried out |
| Named          | Past tense                 | Imperative mood                |
| Example        | `StockAllocated`           | `AllocateStock`                |
| Error handling | Fail independently         | Fail noisily                   |
| Sent to        | All listeners              | One recipient                  |

**Commands** capture intent. They are sent by one actor to another specific actor with the expectation that a particular thing will happen as a result.

**Events** are broadcast by an actor to all interested listeners. Use them to spread the knowledge about successful commands. Senders should not care about whether the receivers succeeded or failed.

Treating commands and events differently makes it clear which things have to succeed and which can be tidied up later.

### Types of events

- **Event notification**: something important has happened; the receiver asks for details if it needs them.
- **Event-carried state transfer**: a message-based data replication mechanism; the event contains the data the receiver needs.
- **Domain event**: describes an event in the producer's business domain. Domain events trigger workflows that cross consistency boundaries.

### Message bus

A message bus routes messages to handlers and provides a unified way of invoking use cases from any endpoint.

```python
@dataclass(frozen=True)
class StockAllocated(Event):
    order_id: str
    sku: str


HANDLERS = {
    StockAllocated: [send_confirmation, update_read_model],
}


def handle(event: Event):
    for handler in HANDLERS[type(event)]:
        handler(event)
```

Events can help with the single responsibility principle: the code that allocates stock does not need to know about confirmation emails.

There are a few options for getting events to the bus:

- the service layer raises events and passes them to the message bus
- the domain model raises events, and the service layer passes them to the message bus
- the unit of work collects events from aggregates and passes them to the message bus

> Moving from imperative to event-based flow control changes what used to be orchestration into choreography.
>
> Ed Jung

### Expect failure

Once messages cross the network, consider these:

- the network is going to be slow
- servers will fail at the most inconvenient moment
- events will arrive out of order
- events will be duplicated

In practice, this means that handlers should be idempotent and should not rely on ordering unless the infrastructure guarantees it.

## Consistency

Only the data within an aggregate's boundaries can be considered strongly consistent. Everything outside is eventually consistent. The following patterns help to work across that boundary.

### Outbox

How to commit changes to a database *and* publish a message, if the process can crash in between?

The outbox pattern saves events in the same transaction as the state change. A separate process then reads and publishes them. This ensures that domain events are always going to be published, even in the face of process failures. An event may be published more than once, which is another reason for idempotent handlers.

### Saga

A saga coordinates a long-running process that spans multiple transactions. If one of the steps fails, the saga is in charge of issuing relevant compensating actions to ensure the system state remains consistent. For example, if the delivery can't be scheduled, refund the payment.

### Process manager

Often confused with the saga pattern:

|              | Saga                                            | Process manager                                     |
|--------------|-------------------------------------------------|-----------------------------------------------------|
| Flow         | Simple, linear                                  | Complex, with branching logic                       |
| Instantiated | Implicitly, when a particular event is observed | Explicitly, can't be bound to a single source event |
| Use for      | Simple cross-component processes                | More complex business processes                     |

## Data

### OLTP and OLAP

These may require different representations of the same system data:

- **OLTP** (online transaction processing): models are optimized to support real-time business transactions
- **OLAP** (online analytical processing): models are optimized to answer analytical questions

### Analytical models

Analytical data is append-only.

- **Fact table**: business activities that have already happened (verbs).
- **Dimension table**: describes the facts (adjectives).

Schemas:

- **star**: many-to-one relationship between the facts and their dimensions; each dimension record is used by many facts
- **snowflake**: the same, but the dimensions are normalized into multiple tables

### Analytical data architectures

- **Data warehouse**: based primarily on extract-transform-load (ETL) scripts. The transformation steps may include removing sensitive data, deduplicating records, reordering events, etc.
- **Data lake**: instead of being transformed right away into an analytical model, the data is persisted in its raw form.
- **Data mesh**: domain-driven design for analytical data. Principles: decompose data around domains, data is a product, enable autonomy, build an ecosystem. Analytical data should be treated the same as any public API.

### Polyglot persistence

> All databases are flawed, each in its own way.
>
> Greg Young

An alternative to finding a perfect database is using multiple databases to implement different data-related requirements.

### Forgettable payload

How to delete sensitive data from an append-only store? Sensitive information is encrypted, with the key stored elsewhere. When the data has to be deleted, only the encryption key is deleted.

## API

Postel's law, or the robustness principle: be liberal in what you accept, and conservative in what you emit.

Validate as little as possible. Read only the fields you need, and don't overspecify their contents. This allows the producer to evolve without breaking its consumers. See [Tolerant Reader](https://martinfowler.com/bliki/TolerantReader.html) by Martin Fowler.

## Testing

The testing strategy follows from how the business logic is organized:

| Business logic             | Strategy                          | Focus on    |
|----------------------------|-----------------------------------|-------------|
| Transaction script         | Reversed pyramid (ice-cream cone) | End-to-end  |
| Active record              | Diamond                           | Integration |
| Domain model               | Pyramid                           | Unit        |
| Event-sourced domain model | Pyramid                           | Unit        |

The testing pyramid, top to bottom: end-to-end, integration, unit.

A domain model keeps the logic in objects without dependencies, so unit tests cover most of it. A transaction script has little logic to isolate, so it makes more sense to test the whole flow.

## How design decays

> A big ball of mud is a haphazardly structured, sloppy, duct-tape-and-baling-wire, spaghetti-code jungle. These systems show unmistakable signs of unregulated growth, and repeated, expedient repair.
>
> Brian Foote and Joseph Yoder

The unregulated growth that leads to big balls of mud results from extending a system's functionality without re-evaluating its design decisions. A transaction script that was the right choice a year ago may be the wrong one today.

The guiding principle for dealing with growth-driven complexity is to identify and eliminate accidental complexity caused by outdated design decisions.

## Vocabulary

- **Automation policy**: a scenario in which an event triggers the execution of a command.
- **Brownfield project**: one that has already proved its business viability and needs a shake-up to fight accumulated technical debt and design entropy.
- **REST**: Representational State Transfer (Roy T. Fielding coined the term). A means of exchanging and modifying resources that are uniquely identified using a distinct URI.

## Links

- [Domain-Driven Design](https://www.amazon.com/Domain-Driven-Design-Tackling-Complexity-Software-ebook/dp/B00794TAUG/) by Eric Evans
- [Learning Domain-Driven Design](https://www.amazon.com/Learning-Domain-Driven-Design-Vlad-Khononov-ebook/dp/B09J2CMJZY/) by Vlad Khononov
- [Architecture Patterns with Python](https://www.amazon.com/Architecture-Patterns-Python-Domain-Driven-Microservices-ebook/dp/B085KB31X3/) by Harry Percival, Bob Gregory
- [Design Patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/) at Azure Architecture Center
