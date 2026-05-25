# Family Finance Management App - Diagrams

This document contains UML and structural diagrams for the Family Finance Management App, generated using Mermaid.js syntax based on the Product Requirements Document (`prd.json`).

## 1. UML - Larman's Analysis Phase

### 1.1 Use Case Diagram
Describes the interactions between the system and its users (Admin and Member).

```plantuml
@startuml
left to right direction
actor "Admin (Family Head)" as Admin
actor "Member" as Member

package "Family Finance Management App" {
    usecase "Manage Users & Roles" as UC1
    usecase "Set Family Budgets" as UC2
    usecase "Set Family Goals" as UC3
    usecase "View Overall Family Finance" as UC4

    usecase "Add/Edit/Delete Transactions" as UC5
    usecase "View Budgets & Goals" as UC6
    usecase "Manage Loans/Debts" as UC7
    usecase "View Reports & Analytics" as UC8
    usecase "Interact with AI Chatbot" as UC9
    usecase "Sync Data (Offline/Online)" as UC10
}

Admin --> UC1
Admin --> UC2
Admin --> UC3
Admin --> UC4

Admin --> UC5
Admin --> UC6
Admin --> UC7
Admin --> UC8
Admin --> UC9

Member --> UC5
Member --> UC6
Member --> UC7
Member --> UC8
Member --> UC9

Admin --> UC10
Member --> UC10
@enduml
```

### 1.2 Domain Model (Conceptual Class Diagram)
Represents the real-world business concepts and their relationships (Analysis Phase).

```mermaid
classDiagram
    class User {
        role
        name
        email
    }

    class Transaction {
        type
        category
        amount
        description
        date
    }

    class Budget {
        category
        amount
        month
    }

    class Goal {
        goal_name
        target_amount
        current_amount
        deadline
    }

    class Loan {
        counterpart_name
        amount
        type
        due_date
        status
    }

    class AI_Insight {
        insight_text
        confidence_score
    }

    User "1" -- "*" Transaction : records
    User "1" -- "*" Budget : sets / views
    User "1" -- "*" Goal : tracks
    User "1" -- "*" Loan : manages
    Transaction "*" -- "1" AI_Insight : categorized_by
```

### 1.3 System Sequence Diagram (SSD) - Add Transaction
Shows the chronological sequence of events between an actor and the system (treated as a black box) during a specific use case.

```mermaid
sequenceDiagram
    actor User
    participant System

    User->>System: enterTransactionData(type, amount, category, description, date)
    System-->>User: acknowledgeDataReceived

    alt If network available
        System->>System: triggerAIAutoCategorization(description)
        System->>System: calculateCategoryConfidence()
        System-->>User: suggestCategory(category, confidence)
        User->>System: confirmCategory()
    end

    System->>System: saveToLocalDatabase(transaction)

    alt If online
        System->>System: syncWithCloud()
    end

    System-->>User: displaySuccessMessage()
```

---

## 2. UML - Larman's Design Phase

### 2.1 Design Class Diagram (DCD)
Represents the actual software classes that will be implemented, including attributes and methods.

```mermaid
classDiagram
    class UserEntity {
        +UUID id
        +String name
        +String email
        +String role
        +String auth_provider
        +Date created_at
        +Date last_updated
        +register()
        +login()
        +logout()
    }

    class TransactionEntity {
        +UUID id
        +UUID user_id
        +String type
        +String category
        +Double amount
        +String description
        +Date date
        +Boolean synced
        +Date last_updated
        +create()
        +update()
        +delete()
        +sync()
    }

    class BudgetEntity {
        +UUID id
        +UUID user_id
        +String category
        +Double amount
        +Date month
        +Boolean synced
        +calculateProgress()
    }

    class GoalEntity {
        +UUID id
        +UUID user_id
        +String goal_name
        +Double target_amount
        +Double current_amount
        +Date deadline
        +Boolean synced
        +updateProgress()
    }

    class LoanEntity {
        +UUID id
        +UUID user_id
        +String counterpart_name
        +Double amount
        +String type
        +Date due_date
        +String status
        +Boolean synced
        +markAsPaid()
    }

    class AIService {
        +categorizeTransaction(text)
        +predictCashflow()
        +generateInsights()
    }

    UserEntity "1" *-- "*" TransactionEntity
    UserEntity "1" *-- "*" BudgetEntity
    UserEntity "1" *-- "*" GoalEntity
    UserEntity "1" *-- "*" LoanEntity
    TransactionEntity ..> AIService : uses
```

---

## 3. Structural Diagrams

### 3.1 Entity-Relationship Diagram (ERD)
Represents the database structure, tables, and relationships.

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : creates
    USERS ||--o{ BUDGETS : manages
    USERS ||--o{ GOALS : tracks
    USERS ||--o{ LOANS : owes_or_lends

    USERS {
        uuid id PK
        string name
        string email
        string role
        string auth_provider
        date created_at
        date last_updated
    }

    TRANSACTIONS {
        uuid id PK
        uuid user_id FK
        string type
        string category
        double amount
        string description
        date date
        date last_updated
        boolean synced
    }

    BUDGETS {
        uuid id PK
        uuid user_id FK
        string category
        double amount
        date month
        date last_updated
        boolean synced
    }

    GOALS {
        uuid id PK
        uuid user_id FK
        string goal_name
        double target_amount
        double current_amount
        date deadline
        date last_updated
        boolean synced
    }

    LOANS {
        uuid id PK
        uuid user_id FK
        string counterpart_name
        double amount
        string type
        date due_date
        string status
        date last_updated
        boolean synced
    }
```

### 3.2 Data Flow Diagram (DFD) - Level 0 / Context Diagram
Shows the high-level data flow between external entities and the system.

```mermaid
flowchart TD
    %% External Entities
    User[Family Member / Admin]
    CloudDB[(Cloud Database / PostgreSQL)]
    OpenAI[OpenAI / AI Engine]

    %% Main System
    System((Family Finance\nManagement App))

    %% Data Flows
    User -- "Input Transactions, Budgets,\nGoals, Profile Info" --> System
    System -- "Display Reports, Dashboards,\nAI Insights, Notifications" --> User

    System -- "Sync Local Data\n(Transactions, Budgets)" --> CloudDB
    CloudDB -- "Fetch Remote Data\nConflict Resolution" --> System

    System -- "Transaction Description,\nFinancial Queries" --> OpenAI
    OpenAI -- "Predicted Categories,\nChat Responses, Insights" --> System
```
