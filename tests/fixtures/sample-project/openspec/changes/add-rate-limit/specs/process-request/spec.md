## MODIFIED Requirements

### Requirement: UC-W1 A client sends a request and gets an answer
The system SHALL return an answer to each valid request and SHALL keep an audit record of it.
**Level:** White · **Primary actor:** Client · **Scope:** the service

#### Scenario: UC-W1.MS Main success
- **GIVEN** the service is running
- **WHEN** 1. the client submits a request
- **AND** 2. the system validates it
- **AND** 3. the system answers
- **THEN** the client has the answer and an audit record exists

#### Scenario: UC-W1.E1a Too many requests
- **WHEN** at step 1 the client has sent too many requests
- **THEN** the system rejects the request and names the wait

#### Scenario: UC-W1.E2a Invalid request
- **WHEN** at step 2 the request fails validation
- **THEN** the system rejects it with a reason and stores nothing

#### Scenario: UC-W1.E3a Store unavailable
- **WHEN** at step 3 the store is unavailable
- **THEN** the system answers with a typed error

## ADDED Requirements

### Requirement: UC-B1.2 The service counts requests per client
The system SHALL count the requests of each client.
**Level:** Blue · **Primary actor:** Client · **Scope:** the request handler

#### Scenario: UC-B1.2.MS Main success
- **WHEN** 1. a request arrives
- **THEN** the count of its client rises by one
