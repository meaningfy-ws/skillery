# UC-W1 A client sends a request and gets an answer

## Purpose
A client asks the service for an answer and relies on a record of what was answered.

## Requirements

### Requirement: UC-W1 A client sends a request and gets an answer
The system SHALL return an answer to each valid request and SHALL keep an audit record of it.
**Level:** White · **Primary actor:** Client · **Scope:** the service

#### Scenario: UC-W1.MS Main success
- **GIVEN** the service is running
- **WHEN** 1. the client submits a request
- **AND** 2. the system validates it
- **AND** 3. the system answers
- **THEN** the client has the answer and an audit record exists

#### Scenario: UC-W1.E2a Invalid request
- **WHEN** at step 2 the request fails validation
- **THEN** the system rejects it with a reason and stores nothing

#### Scenario: UC-W1.E3a Store unavailable
- **WHEN** at step 3 the store is unavailable
- **THEN** the system answers with a typed error

### Requirement: UC-B1.1 The service validates the request before it answers
The system SHALL validate each request against the contract before it answers.
**Level:** Blue · **Primary actor:** Client · **Scope:** the request handler

#### Scenario: UC-B1.1.MS Main success
- **WHEN** 1. the handler receives a request
- **THEN** the request is validated against the contract
